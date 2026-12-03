#!/usr/bin/env python3
"""Build the variants, run a solver on them and score both metric sets.

    python benchmark/run.py [--solver baseline/solve.py] [--name baseline] [--jobs 6]
                            [--variants NAME ...] [--include-held-out]

For each variant the solver is called twice as `solve.py <input> <submission>`:
on the variant's input (official scorer, evaluation snapshots) and on a copy of
it asking for a snapshot at every image (all-frames metrics). It also runs on the
source session itself to check that the rebuilt `identity` variant is equivalent.
Held-out variants are built but neither run nor scored without --include-held-out.

Raw outputs go to benchmark_out/ (git-ignored); the summary to
results/<name>/summary.json.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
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
sys.path[:0] = [str(REPO / "tools"), str(REPO / "benchmark")]
import all_frames  # noqa: E402
import build_variants as bv  # noqa: E402
from evaluate_submission import Config, report, score, validate_submission, write_results  # noqa: E402

SCHEMA = REPO / "submission_schema" / "submission.schema.json"


def select(definition: dict, names: list[str] | None, include_held_out: bool) -> tuple[list[str], list[str]]:
    """``(variants to run, held-out variants skipped)``."""
    specs = definition["variants"]
    unknown = set(names or []) - {v["name"] for v in specs}
    if unknown:
        raise ValueError(f"unknown variants: {sorted(unknown)}")
    wanted = [v for v in specs if names is None or v["name"] in names]
    run = [v["name"] for v in wanted if include_held_out or not v.get("held_out")]
    return run, [v["name"] for v in wanted if v["name"] not in run]


def solve(solver: Path, inp: Path, out: Path) -> float:
    """Run the solver; returns wall seconds."""
    env = {**os.environ, "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    out.unlink(missing_ok=True)
    start = time.monotonic()
    done = subprocess.run([sys.executable, str(solver), str(inp), str(out)], env=env,
                          capture_output=True, text=True)
    seconds = time.monotonic() - start
    if done.returncode != 0:
        raise RuntimeError(f"solver failed on {inp.parent.name} (exit {done.returncode}):\n{done.stderr[-2000:]}")
    return seconds


def all_frames_input(session: Path, out: Path) -> Path:
    """A copy of the variant's input, by links, that asks for a snapshot at every image."""
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for name in ("calibration.json", "detections.jsonl", "robot_poses.jsonl", "recording"):
        os.symlink((session / "input" / name).resolve(), out / name)
    clock = json.loads((session / "input" / "evaluation_timestamps.json").read_text())
    clock["timestamps_ns"] = [r["timestamp_ns"] for r in
                              bv.read_jsonl(session / "input" / "recording" / "images.jsonl")]
    (out / "evaluation_timestamps.json").write_text(json.dumps(clock, indent=2) + "\n")
    return out


def official(submission: Path, session: Path, truth: str = "ground_truth.jsonl") -> tuple[dict, list]:
    return score(submission, session / "ground_truth" / truth, session / "input", SCHEMA, Config())


def run_variant(solver: Path, session: Path, work: Path, source: bv.Source) -> dict:
    work.mkdir(parents=True, exist_ok=True)
    submission = work / "submission.jsonl"
    seconds = solve(solver, session / "input", submission)
    summary, details = official(submission, session)
    write_results(work / "official", summary, details)
    (work / "official" / "report.txt").write_text(report(summary) + "\n")
    upper, _ = official(submission, session, "ground_truth_evidence_upper.jsonl")

    every = work / "submission_all_frames.jsonl"
    seconds_all = solve(solver, all_frames_input(session, work / "all_frames_input"), every)
    snapshots = bv.read_jsonl(every)
    validate_submission(snapshots, json.loads(SCHEMA.read_text()))
    metrics = all_frames.evaluate_session(session, snapshots, source)
    (work / "all_frames.json").write_text(json.dumps(metrics, indent=2) + "\n")
    at = {s["timestamp_ns"]: s for s in snapshots}
    differing = [s["timestamp_ns"] for s in bv.read_jsonl(submission) if at.get(s["timestamp_ns"]) != s]

    del summary["config"]
    del summary["memory"]["identity"]["by_object"]
    return {
        "wall_s": {"official_run": round(seconds, 1), "all_frames_run": round(seconds_all, 1)},
        "official": summary,
        "official_with_upper_bound_evidence": {
            "predictions": upper["detection"]["predictions"],
            "beyond_detections": upper["detection"]["beyond_detections"],
        },
        "snapshots_differing_between_the_two_runs": len(differing),
        "all_frames": metrics,
    }


def validate_identity(source_session: Path, session: Path, source_work: Path, identity_work: Path,
                      recorded: Path | None) -> dict:
    """Is the rebuilt identity variant the original, for the data and for the solver's score?"""
    files = ["input/calibration.json", "input/detections.jsonl", "input/robot_poses.jsonl",
             "input/evaluation_timestamps.json", "input/recording/images.jsonl",
             "ground_truth/ground_truth.jsonl", "ground_truth/detection_associations.jsonl"]
    parsed, raw = {}, {}
    for name in files:
        a, b = (source_session / name).read_bytes(), (session / name).read_bytes()
        raw[name] = a == b
        load = (lambda x: json.loads(x)) if name.endswith(".json") else (
            lambda x: [json.loads(line) for line in x.splitlines() if line.strip()])
        parsed[name] = load(a) == load(b)
    result = {"files_equal_parsed": parsed, "files_equal_bytes": raw}
    if source_work is not None:
        original = source_work / "submission.jsonl"
        rebuilt = identity_work / "submission.jsonl"
        first, _ = score(original, source_session / "ground_truth" / "ground_truth.jsonl",
                         source_session / "input", SCHEMA, Config())
        second, _ = official(rebuilt, session)
        result["submission_bytes_equal"] = original.read_bytes() == rebuilt.read_bytes()
        result["official_summary_equal"] = first == second
        if recorded and recorded.exists():
            before = json.loads(recorded.read_text())
            result["matches_recorded_baseline_summary"] = all(
                before[key] == json.loads(json.dumps(second[key]))
                for key in ("snapshots", "detection", "localization", "memory"))
    result["passed"] = all(parsed.values()) and all(
        v for k, v in result.items() if k in ("submission_bytes_equal", "official_summary_equal",
                                               "matches_recorded_baseline_summary"))
    return result


def rounded(value):
    if isinstance(value, float):
        return round(value, 4)
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [rounded(v) for v in value]
    return value


def headline(name: str, r: dict) -> str:
    o, s, p = r["official"], r["all_frames"]["static"], r["all_frames"]["person"]
    det, loc = o["detection"], o["localization"]
    return (f"{name:16} in view {det['in_view']['found']}/{det['in_view']['ground_truth']} "
            f"FP {det['predictions']['false_positive']} dup {det['predictions']['duplicate']} "
            f"pos {loc['position_error_m']['mean']:.3f} m yaw {loc['yaw']['error_rad']['mean']:.3f} rad "
            f"idsw {o['memory']['identity']['id_switches']} | all frames: static miss {s['missed']} "
            f"FP {s['false_positive']} dup {s['duplicate']} flips {s['yaw_flips']} idsw {s['id_switches']} "
            f"person missing/extra {p['images_missing']}/{p['images_extra']}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--solver", type=Path, default=REPO / "baseline" / "solve.py")
    ap.add_argument("--name", default="baseline", help="names the output directories")
    ap.add_argument("--definition", type=Path, default=bv.DEFAULT_DEFINITION)
    ap.add_argument("--work", type=Path, default=REPO / "benchmark_out")
    ap.add_argument("--summary", type=Path, help="default: results/<name>/summary.json")
    ap.add_argument("--variants", nargs="+")
    ap.add_argument("--include-held-out", action="store_true",
                    help="also run and score held-out variants (final evaluation only)")
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    args = ap.parse_args()

    definition = bv.load_definition(args.definition)
    names, skipped = select(definition, args.variants, args.include_held_out)
    sessions = args.work / "sessions"
    built = {r["name"]: r for r in bv.build(args.definition, sessions)}
    source = bv.Source(REPO / definition["source_session"])
    runs = args.work / "runs" / args.name
    solver = args.solver.resolve()
    if skipped:
        print("held out, not run:", ", ".join(skipped))

    results, failures = {}, {}
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        source_run = None
        if "identity" in names:
            (runs / "_source").mkdir(parents=True, exist_ok=True)
            source_run = pool.submit(solve, solver, source.session / "input",
                                     runs / "_source" / "submission.jsonl")
        futures = {n: pool.submit(run_variant, solver, sessions / n, runs / n, source) for n in names}
        for name, future in futures.items():
            try:
                results[name] = {**built[name], **future.result()}
                print(headline(name, results[name]), flush=True)
            except Exception as exc:    # report every variant that can be scored
                failures[name] = str(exc)
                print(f"{name}: FAILED: {exc}", file=sys.stderr, flush=True)
        if source_run is not None:
            source_run.result()

    validation = None
    if "identity" in results:
        recorded = (REPO / "docs" / "evidence" / "outputs" / "baseline_summary.json"
                    if solver == (REPO / "baseline" / "solve.py").resolve() else None)
        validation = validate_identity(source.session, sessions / "identity", runs / "_source",
                                       runs / "identity", recorded)
        print("identity validation:", "PASSED" if validation["passed"] else "FAILED")

    import numpy, scipy
    summary = {
        "solver": {"name": args.name,
                   "path": str(solver.relative_to(REPO)) if solver.is_relative_to(REPO) else solver.name,
                   "sha256": hashlib.sha256(solver.read_bytes()).hexdigest()},
        "definition_sha256": hashlib.sha256(args.definition.read_bytes()).hexdigest(),
        "environment": {"python": platform.python_version(), "numpy": numpy.__version__,
                        "scipy": scipy.__version__, "machine": platform.machine(),
                        "system": platform.system(), "cpus": os.cpu_count(), "parallel_jobs": args.jobs},
        "identity_validation": validation,
        "held_out_included": args.include_held_out,
        "held_out_not_run": {n: built[n] for n in skipped},
        "failures": failures,
        "variants": results,
    }
    target = args.summary or REPO / "results" / args.name / "summary.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(rounded(summary), indent=1) + "\n")
    print("summary written to", target)
    return 1 if failures or (validation and not validation["passed"]) else 0


if __name__ == "__main__":
    sys.exit(main())
