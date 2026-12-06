"""The restructured solver reproduces baseline/solve.py byte for byte, with the image refinement
of static boxes off (``box_refine``, on by default since it080; the baseline has no such step).

    python -m unittest discover -s solver/tests -v                  # quick: prefixes of a few inputs
    REPRO_FULL=1 python -m unittest discover -s solver/tests -v     # every non-held-out variant, whole

Quick mode cuts three inputs (session_a, speed_1p5, noise_s0) after 12 images and
asks for a snapshot at every image. Full mode runs both programs as subprocesses on
the whole of session_a and of every non-held-out variant, on the official evaluation
instants and on every image (as the experiment runner does), in parallel
(REPRO_JOBS, default 6). Both compare the submission files' bytes. Held-out
variants are never run.
"""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / 'solver'), str(REPO / 'benchmark'), str(REPO / 'tools')]
import build_variants as bv  # noqa: E402
import run as bench  # noqa: E402
from worldmodel import settings as settings_mod  # noqa: E402
from worldmodel.runner import run as run_new  # noqa: E402
from worldmodel.trace import Trace, read as read_trace  # noqa: E402

BASELINE = REPO / 'baseline' / 'solve.py'
SOLVER = REPO / 'solver' / 'solve.py'
FULL = os.environ.get('REPRO_FULL') == '1'


def load_baseline():
    import importlib.util
    spec = importlib.util.spec_from_file_location('baseline_solve', BASELINE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def text(snapshots):
    """The bytes solve.py writes for these snapshots."""
    return ''.join(json.dumps(o) + '\n' for o in snapshots)


def prefix_input(inp: Path, images: int, out: Path) -> Path:
    """A copy of ``inp`` cut after ``images`` images, with a snapshot at every image."""
    out.mkdir(parents=True)
    dets = bv.read_jsonl(inp / 'detections.jsonl')[:images]
    end = dets[-1]['timestamp_ns']
    bv.write_jsonl(out / 'detections.jsonl', dets)
    bv.write_jsonl(out / 'robot_poses.jsonl', [p for p in bv.read_jsonl(inp / 'robot_poses.jsonl')
                                               if p['timestamp_ns'] <= end])
    (out / 'calibration.json').write_text((inp / 'calibration.json').read_text())
    (out / 'evaluation_timestamps.json').write_text(json.dumps({'timestamps_ns': [d['timestamp_ns'] for d in dets]}))
    return out


class Sessions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        definition = bv.load_definition(bv.DEFAULT_DEFINITION)
        cls.names, cls.held_out = bench.select(definition, None, include_held_out=False)
        wanted = cls.names if FULL else ['speed_1p5', 'noise_s0']
        bv.build(bv.DEFAULT_DEFINITION, cls.root / 'sessions', wanted)
        cls.inputs = {'session_a': REPO / 'session_a' / 'input',
                      **{n: cls.root / 'sessions' / n / 'input' for n in wanted}}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()


class QuickReproduction(Sessions):
    def test_prefixes_identical_in_process(self):
        base = load_baseline()
        settings = settings_mod.without_box_refine(settings_mod.load())
        for name, inp in self.inputs.items():
            if FULL and name not in ('session_a', 'speed_1p5', 'noise_s0'):
                continue
            with self.subTest(input=name):
                cut = prefix_input(inp, 12, self.root / 'prefix' / name)
                expected, _ = base.run(str(cut))
                got, _ = run_new(str(cut), settings)
                self.assertEqual(text(got), text(expected))

    def test_tracing_changes_nothing(self):
        settings = settings_mod.load()
        cut = prefix_input(self.inputs['session_a'], 8, self.root / 'prefix_trace')
        plain, _ = run_new(str(cut), settings)
        path = self.root / 'trace.jsonl.gz'
        trace = Trace(path, {'settings_sha256': settings_mod.digest(settings)})
        traced, _ = run_new(str(cut), settings, trace)
        trace.close()
        self.assertEqual(text(traced), text(plain))
        rows = read_trace(path)
        self.assertEqual(rows[0]['type'], 'header')
        steps = [r for r in rows if r['type'] == 'step']
        self.assertEqual(len(steps), 8)
        self.assertTrue(any(f['starts'] for s in steps for f in s['fits']))

    def test_output_does_not_depend_on_the_folder_name(self):
        import shutil
        settings = settings_mod.load()
        cut = prefix_input(self.inputs['noise_s0'], 6, self.root / 'name_a')
        other = self.root / 'some' / 'other_recording_name'
        shutil.copytree(cut, other)
        first, _ = run_new(str(cut), settings)
        second, _ = run_new(str(other), settings)
        self.assertEqual(text(first), text(second))

    def test_solver_source_never_touches_ground_truth_or_evaluation_code(self):
        import re
        forbidden = re.compile(r'^\s*(import|from)\s+(benchmark|tools|experiments|viewer|evaluate_submission|'
                               r'build_variants|all_frames|ceiling|wm_frames|score_session)\b', re.M)
        for path in (REPO / 'solver').rglob('*.py'):
            if 'tests' in path.parts:
                continue
            source = path.read_text()
            with self.subTest(file=path.name):
                self.assertNotIn('ground_truth', source)
                self.assertNotIn('session_a', source)
                self.assertIsNone(forbidden.search(source))

    def test_held_out_variants_not_selected(self):
        self.assertEqual(sorted(self.held_out), ['later_start_b', 'reversed'])
        self.assertFalse(set(self.held_out) & set(self.inputs))


@unittest.skipUnless(FULL, 'set REPRO_FULL=1 to run both programs on every non-held-out input')
class FullReproduction(Sessions):
    def test_every_input_identical(self):
        env = {**os.environ, 'OMP_NUM_THREADS': '1', 'PYTHONDONTWRITEBYTECODE': '1'}
        no_refine = self.root / 'settings_no_box_refine.json'
        no_refine.write_text(json.dumps(settings_mod.without_box_refine(settings_mod.load())))
        jobs = []
        for name, inp in self.inputs.items():
            every = bench.all_frames_input(inp.parent if name != 'session_a' else REPO / 'session_a',
                                           self.root / 'every' / name)
            for kind, folder in (('official', inp), ('all_frames', every)):
                for program in (BASELINE, SOLVER):
                    out = self.root / 'out' / f'{name}.{kind}.{program.parent.name}.jsonl'
                    jobs.append((name, kind, program, folder, out))
        (self.root / 'out').mkdir()

        def solve(job):
            _, _, program, folder, out = job
            extra = ['--settings', str(no_refine)] if program == SOLVER else []
            subprocess.run([sys.executable, str(program), str(folder), str(out)] + extra, env=env, check=True,
                           capture_output=True)
        with ThreadPoolExecutor(int(os.environ.get('REPRO_JOBS', '6'))) as pool:
            list(pool.map(solve, jobs))
        report = {}
        for name, kind, program, _, out in jobs:
            if program == SOLVER:
                base = self.root / 'out' / f'{name}.{kind}.baseline.jsonl'
                report[f'{name}/{kind}'] = out.read_bytes() == base.read_bytes()
        print('\nbyte-identical:', json.dumps(report, indent=1))
        self.assertEqual(len(report), 2 * len(self.inputs))
        self.assertTrue(all(report.values()), report)


if __name__ == '__main__':
    unittest.main()
