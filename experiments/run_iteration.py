#!/usr/bin/env python3
"""Run one iteration on every non-held-out input and record everything.

    python experiments/run_iteration.py experiments/iterations/<name>.json [--jobs 6]
           [--allow-dirty] [--variants NAME ...]

Writes experiments/runs/<name>/ (git-ignored) and refuses if it exists:

    definition.json, resolved_settings.json, git.json (+ git.diff if dirty),
    environment.json, run.log, inputs_definition.json (ceiling set only)
    sessions/<variant>/{input,ground_truth}/   the inputs, rebuilt (images are links)
    variants/<variant>/
        submission.jsonl                  official run (evaluation instants), untraced
        submission_all_frames.jsonl       a snapshot at every image, traced
        trace.jsonl.gz                    per-step intermediate state of the traced run
        official/{summary.json,per_timestamp.jsonl,report.txt}
        official_upper_evidence.json      prediction counts with upper-bound evidence
        all_frames.json                   all-frames metrics
        solver_*.log                      solver stdout/stderr
        result.json                       everything above that is scalar, and timings
    viewer/<variant>/<name>.jsonl, <name>.all_frames.jsonl
                                          for viewer/server.py --inputs sessions --outputs viewer
    summary.json                          full result
and the compact result experiments/results/<name>.json (committed).

``--variants`` runs a subset as a partial run under experiments/runs/_partial/;
partial runs are never recorded as results. Held-out variants are never run.
Status ``planned`` is refused (the owner approves an iteration by setting ``ready``),
and so is ``dropped``.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO / 'experiments'), str(REPO / 'benchmark'), str(REPO / 'tools'), str(REPO / 'solver')]
import all_frames  # noqa: E402
import build_variants as bv  # noqa: E402
import ceiling  # noqa: E402
from evaluate_submission import report, validate_submission, write_results  # noqa: E402
import iterations  # noqa: E402
import metrics  # noqa: E402
import run as bench  # noqa: E402
from worldmodel import seams, settings as settings_mod  # noqa: E402
from worldmodel.trace import read as read_trace  # noqa: E402

SOURCE_RUN = '_source'
RECORDED_BASELINE = REPO / 'docs' / 'evidence' / 'outputs' / 'baseline_summary.json'


class Refused(Exception):
    pass


def rel(path: Path) -> str:
    """A path relative to the repository when it lies inside it."""
    try:
        return str(path.relative_to(REPO))
    except ValueError:
        return str(path)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args: str) -> str:
    return subprocess.run(['git', '-C', str(REPO), *args], capture_output=True, text=True, check=True).stdout


def git_info() -> tuple[dict, str]:
    status = git('status', '--porcelain', '--untracked-files=all')
    diff = git('diff', 'HEAD')
    info = {'commit': git('rev-parse', 'HEAD').strip(), 'branch': git('rev-parse', '--abbrev-ref', 'HEAD').strip(),
            'dirty': bool(status.strip()), 'changed_files': [line[3:] for line in status.splitlines()],
            'diff_sha256': hashlib.sha256(diff.encode()).hexdigest() if diff else None}
    return info, diff


def environment(jobs: int) -> dict:
    import numpy
    import scipy
    return {'python': platform.python_version(), 'numpy': numpy.__version__, 'scipy': scipy.__version__,
            'system': platform.system(), 'release': platform.release(), 'machine': platform.machine(),
            'cpus': os.cpu_count(), 'parallel_jobs': jobs, 'OMP_NUM_THREADS': '1',
            'load_average_at_start': [round(x, 2) for x in os.getloadavg()]}


class Log:
    def __init__(self, path: Path):
        self.fh = open(path, 'a', encoding='utf-8')

    def __call__(self, *parts):
        line = f'{dt.datetime.now(dt.timezone.utc).strftime("%H:%M:%S")} ' + ' '.join(str(p) for p in parts)
        print(line, flush=True)
        self.fh.write(line + '\n')
        self.fh.flush()


def solve(program: Path, inp: Path, out: Path, log_stem: Path, settings: Path | None = None,
          trace: Path | None = None) -> float:
    """Run a solver as ``program <input> <submission>``; returns wall seconds."""
    env = {**os.environ, 'OMP_NUM_THREADS': '1', 'PYTHONDONTWRITEBYTECODE': '1'}
    cmd = [sys.executable, str(program), str(inp), str(out)]
    if settings is not None:
        cmd += ['--settings', str(settings)]
    if trace is not None:
        cmd += ['--trace', str(trace)]
    start = time.monotonic()
    done = subprocess.run(cmd, env=env, capture_output=True, text=True)
    seconds = time.monotonic() - start
    log_stem.with_suffix('.stdout.log').write_text(done.stdout)
    log_stem.with_suffix('.stderr.log').write_text(done.stderr)
    if done.returncode != 0:
        raise RuntimeError(f'{program.name} failed on {inp} (exit {done.returncode}):\n{done.stderr[-2000:]}')
    return seconds


def link(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(src, dst)
    except OSError:
        shutil.copyfile(src, dst)


def input_digests(session: Path) -> dict:
    inp = session / 'input'
    return {name: sha256(inp / name) for name in ('calibration.json', 'detections.jsonl', 'robot_poses.jsonl',
                                                  'evaluation_timestamps.json')}


def score_variant(name: str, session: Path, work: Path, source: bv.Source, seconds: dict) -> dict:
    submission, every = work / 'submission.jsonl', work / 'submission_all_frames.jsonl'
    summary, details = bench.official(submission, session)
    write_results(work / 'official', summary, details)
    (work / 'official' / 'report.txt').write_text(report(summary) + '\n')
    upper, _ = bench.official(submission, session, 'ground_truth_evidence_upper.jsonl')
    upper = {'predictions': upper['detection']['predictions'], 'beyond_detections': upper['detection']['beyond_detections']}
    (work / 'official_upper_evidence.json').write_text(json.dumps(upper, indent=1) + '\n')
    snapshots = bv.read_jsonl(every)
    validate_submission(snapshots, json.loads(bench.SCHEMA.read_text()))
    af = all_frames.evaluate_session(session, snapshots, source)
    (work / 'all_frames.json').write_text(json.dumps(af, indent=1) + '\n')
    at = {s['timestamp_ns']: s for s in snapshots}
    differing = [s['timestamp_ns'] for s in bv.read_jsonl(submission) if at.get(s['timestamp_ns']) != s]
    trace_rows = read_trace(work / 'trace.jsonl.gz')
    footer = next((r for r in trace_rows if r['type'] == 'footer'), {})
    summary = json.loads(json.dumps(summary))     # float keys -> the strings summary.json has
    del summary['config']
    result = {
        'official': summary, 'official_upper_evidence': upper, 'all_frames': af,
        'snapshots_differing_between_runs': len(differing),
        'timing': {'official_s': round(seconds['official'], 2), 'all_frames_s': round(seconds['all_frames'], 2),
                   'step': {k: (round(v, 2) if isinstance(v, float) else v)
                            for k, v in metrics.step_times(trace_rows).items()}},
        'trace': {'bytes': (work / 'trace.jsonl.gz').stat().st_size,
                  'lookups_without_pose': footer.get('lookups_without_pose')},
    }
    (work / 'result.json').write_text(json.dumps(result, indent=1) + '\n')
    return result


def compact(name: str, result: dict, spec: dict, build: dict, digests: dict) -> dict:
    s, p = result['all_frames']['static'], result['all_frames']['person']
    return {
        'base_variant': spec.get('base_variant', name), 'oracle_set': spec.get('oracle_set'),
        'build': build, 'input_sha256': digests,
        'metrics': metrics.flat(result), 'objects': metrics.objects(result),
        'episodes': {'wrong_yaw_over_45deg': s['episodes']['yaw_over_45deg'], 'static_missed': s['episodes']['missed'],
                     'static_false_positive': s['episodes']['false_positive'],
                     'static_duplicate': s['episodes']['duplicate'], 'person_extra': p['episodes']['extra'],
                     'person_missing': p['episodes']['missing']},
        'yaw_flip_events': s['yaw_flip_events'], 'id_switch_events': s['id_switch_events'],
        'official_never_found': result['official']['detection']['objects']['never_found'],
        'official_upper_evidence': result['official_upper_evidence'],
        'snapshots_differing_between_runs': result['snapshots_differing_between_runs'],
        'timing': result['timing'], 'trace': result['trace'],
        **({'reproduction': result['reproduction']} if 'reproduction' in result else {}),
    }


def prepare(definition_path: Path, partial: bool, allow_dirty: bool) -> tuple[dict, Path]:
    d = iterations.load(definition_path)
    if d['status'] == 'dropped':
        raise Refused(f'{d["name"]} is dropped and is not run')
    if d['status'] == 'planned':
        raise Refused(f'{d["name"]} is planned, not approved: set "status": "ready" after review')
    try:
        seams.build(d['settings']['algorithms'], dict(d['settings']['params']))
    except ValueError as exc:
        raise Refused(f'{d["name"]}: {exc}')
    if partial:
        out = iterations.RUNS / '_partial' / f'{d["name"]}-{dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")}'
    else:
        out = iterations.RUNS / d['name']
        if (iterations.RESULTS / f'{d["name"]}.json').exists():
            raise Refused(f'experiments/results/{d["name"]}.json exists: this iteration has been recorded')
    info, _ = git_info()
    if info['dirty'] and not allow_dirty and not partial:
        raise Refused('the working tree has uncommitted changes (commit them, or pass --allow-dirty; '
                      'the diff is then saved with the run)')
    try:
        out.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        raise Refused(f'{rel(out)} exists: an iteration folder is never overwritten '
                      '(give the iteration a new name)')
    return d, out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('definition', type=Path)
    ap.add_argument('--jobs', type=int, default=6)
    ap.add_argument('--allow-dirty', action='store_true')
    ap.add_argument('--variants', nargs='+', help='partial run on these variants (never recorded)')
    args = ap.parse_args(argv)
    try:
        d, out = prepare(args.definition, bool(args.variants), args.allow_dirty)
    except Refused as exc:
        print('refused:', exc, file=sys.stderr)
        return 2
    started = dt.datetime.now(dt.timezone.utc)
    log = Log(out / 'run.log')
    name = d['name']
    log('iteration', name, '->', rel(out))
    (out / 'definition.json').write_text(json.dumps(d, indent=1) + '\n')
    settings_path = out / 'resolved_settings.json'
    settings_path.write_text(json.dumps(d['settings'], indent=1) + '\n')
    info, diff = git_info()
    (out / 'git.json').write_text(json.dumps(info, indent=1) + '\n')
    if diff:
        (out / 'git.diff').write_text(diff)
    env = environment(args.jobs)
    (out / 'environment.json').write_text(json.dumps(env, indent=1) + '\n')
    log('commit', info['commit'][:12], 'dirty' if info['dirty'] else 'clean')

    # --- inputs --------------------------------------------------------------------
    if d['inputs']['set'] == 'dev':
        definition_path = bv.DEFAULT_DEFINITION
    else:
        definition_path = out / 'inputs_definition.json'
        definition_path.write_text(json.dumps(ceiling.definition(oracles=[d['inputs']['oracle']]), indent=1) + '\n')
    definition = bv.load_definition(definition_path)
    names, skipped = bench.select(definition, args.variants, include_held_out=False)
    specs = {v['name']: v for v in definition['variants']}
    sessions = out / 'sessions'
    built = {r['name']: r for r in bv.build(definition_path, sessions, names)}
    source = bv.Source(REPO / definition['source_session'])
    log('variants:', ', '.join(names), '| held out, not run:', ', '.join(skipped) or '-')

    # --- solver runs ---------------------------------------------------------------
    program = REPO / d['solver']
    reference = d.get('checks', {}).get('byte_identical_to')
    tasks = []
    for v in names:
        work = out / 'variants' / v
        work.mkdir(parents=True)
        every = bench.all_frames_input(sessions / v, work / 'all_frames_input')
        tasks.append((v, 'official', program, sessions / v / 'input', work / 'submission.jsonl', work / 'solver_official', None))
        tasks.append((v, 'all_frames', program, every, work / 'submission_all_frames.jsonl', work / 'solver_all_frames',
                      work / 'trace.jsonl.gz'))
        if reference:
            ref = out / 'reference' / v
            ref.mkdir(parents=True)
            tasks.append((v, 'reference_official', REPO / reference, sessions / v / 'input', ref / 'submission.jsonl',
                          ref / 'official', None))
            tasks.append((v, 'reference_all_frames', REPO / reference, every, ref / 'submission_all_frames.jsonl',
                          ref / 'all_frames', None))
    if 'identity' in names:
        work = out / 'variants' / SOURCE_RUN
        work.mkdir(parents=True)
        tasks.append((SOURCE_RUN, 'official', program, source.session / 'input', work / 'submission.jsonl',
                      work / 'solver_official', None))
    seconds: dict = {}
    failures = {}

    def execute(task):
        v, kind, prog, inp, dst, log_stem, trace = task
        own = prog == program
        s = solve(prog, inp, dst, log_stem, settings_path if own else None, trace)
        log(f'{v:28} {kind:20} {s:7.1f} s')
        return s

    log(f'{len(tasks)} solver runs, {args.jobs} in parallel')
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = {(t[0], t[1]): pool.submit(execute, t) for t in tasks}
        for key, future in futures.items():
            try:
                seconds[key] = future.result()
            except Exception as exc:
                failures[f'{key[0]}/{key[1]}'] = str(exc)
                log('FAILED', key, exc)

    # --- scoring -------------------------------------------------------------------
    results, compacts = {}, {}
    for v in names:
        if f'{v}/official' in failures or f'{v}/all_frames' in failures:
            continue
        work = out / 'variants' / v
        try:
            r = score_variant(v, sessions / v, work, source,
                              {'official': seconds[(v, 'official')], 'all_frames': seconds[(v, 'all_frames')]})
        except Exception as exc:
            failures[f'{v}/scoring'] = repr(exc)
            log('FAILED scoring', v, repr(exc))
            continue
        if reference:
            ref = out / 'reference' / v
            r['reproduction'] = {
                'reference': reference,
                'official_bytes_equal': (work / 'submission.jsonl').read_bytes() == (ref / 'submission.jsonl').read_bytes(),
                'all_frames_bytes_equal': (work / 'submission_all_frames.jsonl').read_bytes()
                == (ref / 'submission_all_frames.jsonl').read_bytes()}
            (work / 'result.json').write_text(json.dumps(r, indent=1) + '\n')
        results[v] = r
        compacts[v] = compact(v, r, specs[v], built[v], input_digests(sessions / v))
        link(work / 'submission.jsonl', out / 'viewer' / v / f'{name}.jsonl')
        link(work / 'submission_all_frames.jsonl', out / 'viewer' / v / f'{name}.all_frames.jsonl')
        m = {k: (round(x, 3) if isinstance(x, float) else x) for k, x in compacts[v]['metrics'].items()}
        log(f'{v:28} pos {m["off_pos_mean"]} m  yaw {m["off_yaw_mean"]} rad  yaw>45 {m["af_yaw45_share"]}  '
            f'flips {m["af_yaw_flips"]}  FP {m["off_fp"]}/{m["af_static_fp"]}  missed {m["af_static_missed"]}  '
            f'person extra {m["af_person_images_extra"]}  idsw {m["af_id_switches"]}'
            + (f'  identical {r["reproduction"]["official_bytes_equal"]}/{r["reproduction"]["all_frames_bytes_equal"]}'
               if reference else ''))

    identity = None
    if 'identity' in results and (SOURCE_RUN, 'official') in seconds:
        identity = bench.validate_identity(source.session, sessions / 'identity', out / 'variants' / SOURCE_RUN,
                                           out / 'variants' / 'identity',
                                           RECORDED_BASELINE if reference == 'baseline/solve.py' else None)
        log('identity validation:', 'PASSED' if identity['passed'] else 'FAILED')
    reproduction = None
    if reference:
        per = {v: r['reproduction'] for v, r in results.items()}
        reproduction = {'reference': reference, 'variants': per,
                        'passed': len(per) == len(names) and all(x['official_bytes_equal'] and x['all_frames_bytes_equal']
                                                                 for x in per.values())}
        log('byte-identical to', reference + ':', 'PASSED' if reproduction['passed'] else 'FAILED')

    finished = dt.datetime.now(dt.timezone.utc)
    env['load_average_at_end'] = [round(x, 2) for x in os.getloadavg()]
    parent = iterations.result(d['parent']) if d['parent'] else None
    parent_settings = parent['settings'] if parent else (iterations.load(d['parent'])['settings'] if d['parent'] else None)
    record = {
        'iteration': name, 'parent': d['parent'], 'hypothesis': d['hypothesis'], 'change': d['change'],
        'expected_effect': d['expected_effect'], 'interfaces': d['interfaces'],
        'definition_sha256': sha256(args.definition), 'settings': d['settings'],
        'settings_sha256': settings_mod.digest(d['settings']),
        'settings_diff_vs_parent': iterations.settings_diff(parent_settings, d['settings']),
        'solver': {'path': d['solver'], 'sha256': sha256(program)},
        'git': info, 'environment': env,
        'started_utc': started.isoformat(timespec='seconds'), 'finished_utc': finished.isoformat(timespec='seconds'),
        'wall_total_s': round((finished - started).total_seconds(), 1),
        'inputs': {'set': d['inputs']['set'], 'oracle': d['inputs'].get('oracle'),
                   'definition_sha256': sha256(definition_path), 'held_out_not_run': skipped},
        'identity_validation': identity, 'reproduction': reproduction, 'failures': failures,
        'variants': compacts,
    }
    (out / 'summary.json').write_text(json.dumps({**record, 'variants_full': results}, indent=1) + '\n')
    complete = not failures and len(compacts) == len(names)
    if not args.variants and complete:
        iterations.RESULTS.mkdir(parents=True, exist_ok=True)
        stored = {**bench.rounded(record), 'settings': record['settings']}     # settings exact, metrics rounded
        (iterations.RESULTS / f'{name}.json').write_text(json.dumps(stored, indent=1) + '\n')
        log('result written to', f'experiments/results/{name}.json')
    elif not complete:
        log('not recorded: failures', json.dumps(failures))
    log(f'done in {record["wall_total_s"]} s; viewer: python viewer/server.py --inputs {rel(out / "sessions")} '
        f'--outputs {rel(out / "viewer")}')
    log.fh.close()
    ok = complete and (identity is None or identity['passed']) and (reproduction is None or reproduction['passed'])
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
