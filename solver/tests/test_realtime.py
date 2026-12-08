"""Real-time mode (``--rt``): the mechanics of path selection, not its accuracy.

    python -m unittest solver.tests.test_realtime -v     (or discover -s solver/tests)

Runs the mode on a 30-image prefix of session_a with a snapshot at every image.
Accuracy and work on the development variants are measured by iteration
it070_rt_path_selection (docs/rt-mode.md).
"""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / 'solver'), str(REPO / 'benchmark'), str(REPO / 'tools'), str(REPO / 'solver' / 'tests')]
from test_reproduction import prefix_input, text  # noqa: E402
from worldmodel import settings as settings_mod  # noqa: E402
from worldmodel.realtime import RtPathSelection  # noqa: E402
from worldmodel.runner import run  # noqa: E402
from worldmodel.trace import Trace, read as read_trace  # noqa: E402

IMAGES = 30


class RealTimeMode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.inp = prefix_input(REPO / 'session_a' / 'input', IMAGES, cls.root / 'prefix')
        cls.default = settings_mod.load()
        cls.rt = settings_mod.with_rt(cls.default)
        cls.trace_path = cls.root / 'rt.trace.gz'
        trace = Trace(cls.trace_path, {})
        cls.out, cls.model = run(str(cls.inp), cls.rt, trace)
        trace.close()
        cls.steps = [r for r in read_trace(cls.trace_path) if r['type'] == 'step']
        cls.fits = [f for s in cls.steps for f in s['fits']]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_off_by_default_and_flag_turns_it_on(self):
        self.assertFalse(self.default['rt']['enabled'])
        self.assertTrue(self.rt['rt']['enabled'])
        self.assertFalse(self.default['rt']['enabled'], 'with_rt must not change its argument')
        self.assertNotIsInstance(run(str(prefix_input(self.inp, 2, self.root / 'two')), self.default)[1]
                                 .seams['start_generation'], RtPathSelection)
        self.assertIsInstance(self.model.seams['start_generation'], RtPathSelection)

    def test_settings_without_rt_section_are_valid_and_off(self):
        old = {k: v for k, v in self.default.items() if k != 'rt'}
        settings_mod.validate(old)
        cut = prefix_input(self.inp, 6, self.root / 'six')
        self.assertEqual(text(run(str(cut), old)[0]), text(run(str(cut), self.default)[0]))
        self.assertEqual(settings_mod.with_rt(old)['rt'], self.rt['rt'])

    def test_rt_keys_added_later_default_to_off(self):
        older = copy.deepcopy(self.rt)
        for key in [k for k in older['rt'] if k.startswith('freeze_')]:
            del older['rt'][key]
        settings_mod.validate(older)
        self.assertFalse(settings_mod.rt_of(older)['freeze_size'])
        bare = {**older, 'rt': {k: v for k, v in older['rt'].items() if k not in settings_mod.RT_ADDED_LATER}}
        self.assertEqual({k: settings_mod.rt_of(bare)[k] for k in settings_mod.RT_ADDED_LATER},
                         settings_mod.RT_ADDED_LATER, 'an older definition keeps the mode as it was')
        self.assertIsNone(settings_mod.rt_of(self.default))
        cut = prefix_input(self.inp, 24, self.root / 'older')
        self.assertEqual(text(run(str(cut), older)[0]), text(self.out[:24]))

    def test_rt_section_is_validated(self):
        bad = copy.deepcopy(self.default)
        bad['rt']['unknown_threshold'] = 1.0
        with self.assertRaises(ValueError):
            settings_mod.validate(bad)
        bad = copy.deepcopy(self.default)
        bad['rt']['skip_min_hits'] = 20.0
        with self.assertRaises(ValueError):
            settings_mod.validate(bad)

    def test_every_fit_records_a_path_and_its_work(self):
        self.assertTrue(self.fits)
        for f in self.fits:
            self.assertIn(f['rt']['path'], ('skip', 'refine', 'full'))
            runs = len(f['starts'])
            if f['rt']['path'] == 'skip':
                self.assertEqual((runs, f['nres'], f['chosen']), (0, 0, None))
            elif f['rt']['path'] == 'refine':
                self.assertEqual([s['kind'] for s in f['starts']], ['current'])
                self.assertGreater(f['nres'], 0)
            else:
                self.assertGreaterEqual(runs, 1)
        paths = {f['rt']['path'] for f in self.fits}
        self.assertEqual(paths, {'skip', 'refine', 'full'}, 'the prefix should exercise all three paths')

    def test_young_tracks_get_the_default_starts(self):
        young = self.default['params']['multistart_hits']
        for f in self.fits:
            if f['hits'] <= young:
                self.assertEqual((f['rt']['path'], f['rt']['reason']), ('full', 'young'))
            if f['hits'] <= self.rt['rt']['fan_boxes']:      # the fan phase (cheap_fits; else all young boxes)
                self.assertIn('fan', [s['kind'] for s in f['starts']])

    def test_skip_rules(self):
        rt = self.rt['rt']
        run_length = {}
        for f in self.fits:
            if f['rt']['path'] == 'skip':
                self.assertGreaterEqual(f['hits'], rt['skip_min_hits'])
                self.assertLessEqual(f['rt']['innovation'], rt['skip_innovation'])
                self.assertTrue(f['rt']['settled'])
                run_length[f['id']] = run_length.get(f['id'], 0) + 1
                self.assertLessEqual(run_length[f['id']], rt['skip_max_run'])
            else:
                run_length[f['id']] = 0

    def test_a_skipped_box_is_stored_and_the_estimate_kept(self):
        before = {}
        checked = 0
        for s in self.steps:
            after = {k['id']: k for k in s['tracks']}
            for f in s['fits']:
                if f['rt']['path'] == 'skip' and f['id'] in before and f['id'] in after:
                    self.assertEqual(after[f['id']]['p'], before[f['id']]['p'])
                    self.assertEqual(after[f['id']]['hits'], before[f['id']]['hits'] + 1)
                    self.assertEqual(after[f['id']]['last_seen'], s['t'])
                    checked += 1
            before = after
        self.assertGreater(checked, 0)

    def test_less_work_than_the_default(self):
        path = self.root / 'default.trace.gz'
        trace = Trace(path, {})
        run(str(self.inp), self.default, trace)
        trace.close()
        default = sum(f['nres'] for r in read_trace(path) if r['type'] == 'step' for f in r['fits'])
        self.assertLess(sum(f['nres'] for f in self.fits), default)

    def test_deterministic_and_causal(self):
        again, _ = run(str(self.inp), self.rt)
        self.assertEqual(text(again), text(self.out))
        shorter, _ = run(str(prefix_input(self.inp, IMAGES - 8, self.root / 'shorter')), self.rt)
        self.assertEqual(text(shorter), text(self.out[:IMAGES - 8]))

    def test_command_line_flag(self):
        cut = prefix_input(self.inp, 8, self.root / 'cli')
        outs = {}
        for name, extra in (('default', []), ('rt', ['--rt'])):
            outs[name] = self.root / f'cli_{name}.jsonl'
            subprocess.run([sys.executable, str(REPO / 'solver' / 'solve.py'), str(cut), str(outs[name]), *extra],
                           check=True, capture_output=True)
        flagged = settings_mod.with_flags     # the command line adds the default flags
        self.assertEqual(outs['default'].read_text(), text(run(str(cut), flagged(self.default))[0]))
        self.assertEqual(outs['rt'].read_text(), text(run(str(cut), flagged(self.rt))[0]))


class FrozenSizes(unittest.TestCase):
    """``freeze_size``: a refine fit that keeps l, w, h (docs/rt-mode.md, section 7)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.inp = prefix_input(REPO / 'session_a' / 'input', 45, cls.root / 'prefix')
        cls.settings = settings_mod.with_rt(settings_mod.load())
        # loose thresholds so that the short prefix exercises the path; the rule is the same
        cls.settings['rt'].update(freeze_size=True, freeze_size_tol_m=0.05, freeze_bearing_deg=0.0, freeze_window=1)
        path = cls.root / 'trace.gz'
        trace = Trace(path, {})
        cls.out, _ = run(str(cls.inp), cls.settings, trace)
        trace.close()
        cls.steps = [r for r in read_trace(path) if r['type'] == 'step']

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_a_frozen_fit_moves_position_only(self):
        rt = self.settings['rt']
        before, frozen, run_length = {}, 0, {}
        for s in self.steps:
            after = {k['id']: k for k in s['tracks']}
            for f in s['fits']:
                if not f['rt'].get('frozen'):
                    if f['starts']:
                        run_length[f['id']] = 0
                    continue
                frozen += 1
                self.assertEqual(f['rt']['path'], 'refine')
                self.assertGreaterEqual(f['hits'], rt['freeze_min_hits'])
                run_length[f['id']] = run_length.get(f['id'], 0) + 1
                self.assertLessEqual(run_length[f['id']], rt['freeze_max_run'])
                sizes = slice(2, None) if after[f['id']]['cls'] == 'drum' else slice(3, None)
                self.assertEqual(after[f['id']]['p'][sizes], before[f['id']]['p'][sizes])
                self.assertEqual(f['starts'][0]['x'][sizes], f['starts'][0]['p0'][sizes])
            before = after
        self.assertGreater(frozen, 0, 'the prefix should exercise frozen fits')

    def test_deterministic(self):
        self.assertEqual(text(run(str(self.inp), self.settings)[0]), text(self.out))


class BatchedJacobian(unittest.TestCase):
    """``batched_jacobian``: scipy's forward difference, all columns from one projection."""

    def test_same_jacobian_as_scipy_and_same_output(self):
        from scipy.optimize._numdiff import approx_derivative
        from worldmodel import static
        with tempfile.TemporaryDirectory() as tmp:
            inp = prefix_input(REPO / 'session_a' / 'input', 24, Path(tmp) / 'prefix')
            plain = settings_mod.with_rt(settings_mod.load())
            plain['rt'].update(batched_jacobian=False, lean=False, fit_workers=0)     # counted in this process
            batched = copy.deepcopy(plain)
            batched['rt']['batched_jacobian'] = True
            lean = copy.deepcopy(batched)
            lean['rt']['lean'] = True
            worst, count = [0.0], [0]
            original = static._batched_jacobian

            def checked(many, p0, free, lo, hi, last=None):
                jac = original(many, p0, free, lo, hi, last)
                idx = np.arange(len(p0)) if free is None else np.asarray(free)

                def fun(q):
                    p = np.array(p0, float)
                    p[idx] = q
                    return many(p[None])[0]

                def both(q):
                    ours = jac(q)
                    ref = approx_derivative(fun, q, method='2-point', bounds=(np.asarray(lo)[idx], np.asarray(hi)[idx]))
                    worst[0] = max(worst[0], float(np.max(np.abs(ours - ref) / (1 + np.abs(ref)))))
                    count[0] += 1
                    return ours
                return both
            static._batched_jacobian = checked
            try:
                out, _ = run(str(inp), batched)
                seen = count[0]
                out_lean, _ = run(str(inp), lean)      # base row reused, fan costs batched
            finally:
                static._batched_jacobian = original
            self.assertGreater(count[0], 1000)
            self.assertLess(worst[0], 1e-9)
            self.assertEqual(count[0], 2 * seen)
            self.assertEqual(text(out), text(run(str(inp), plain)[0]))
            self.assertEqual(text(out_lean), text(out))


class CheapFits(unittest.TestCase):
    """``cheap_fits``: looser convergence on refine fits, the fan on the first boxes only."""

    def test_refine_steps_are_capped_and_the_fan_phase_is_short(self):
        with tempfile.TemporaryDirectory() as tmp:
            inp = prefix_input(REPO / 'session_a' / 'input', 30, Path(tmp) / 'prefix')
            settings = settings_mod.with_rt(settings_mod.load())
            settings['rt'].update(cheap_fits=True, batched_jacobian=True)
            path = Path(tmp) / 'trace.gz'
            trace = Trace(path, {})
            out, _ = run(str(inp), settings, trace)
            trace.close()
            fits = [f for r in read_trace(path) if r['type'] == 'step' for f in r['fits']]
            rt = settings['rt']
            refine = [f for f in fits if f['rt']['path'] == 'refine']
            self.assertTrue(refine)
            for f in refine:
                self.assertLessEqual(f['starts'][0]['nfev'], rt['refine_max_nfev'])
            late_fan = [f for f in fits if rt['fan_boxes'] < f['hits'] <= settings['params']['multistart_hits']
                        and 'fan' in [s['kind'] for s in f['starts']]]
            early = [f for f in fits if f['hits'] <= rt['fan_boxes']]
            self.assertTrue(all('fan' in [s['kind'] for s in f['starts']] for f in early))
            young = [f for f in fits if rt['fan_boxes'] < f['hits'] <= settings['params']['multistart_hits']]
            self.assertLess(len(late_fan), len(young), 'past fan_boxes only a cut box brings the fan')
            self.assertEqual(text(run(str(inp), settings)[0]), text(out))


class ParallelFits(unittest.TestCase):
    """``fit_workers``: independent fits in worker processes, same result as in turn."""

    def test_same_output_and_trace_as_sequential_and_fallbacks(self):
        from worldmodel import parallel
        with tempfile.TemporaryDirectory() as tmp:
            inp = prefix_input(REPO / 'session_a' / 'input', 24, Path(tmp) / 'prefix')
            base = settings_mod.with_rt(settings_mod.load())
            rows = {}
            for workers in (0, 2):
                settings = copy.deepcopy(base)
                settings['rt']['fit_workers'] = workers
                path = Path(tmp) / f'trace{workers}.gz'
                trace = Trace(path, {})
                out, model = run(str(inp), settings, trace)
                trace.close()
                self.assertIsNone(model.pool, 'the runner stops the workers')
                steps = [r for r in read_trace(path) if r['type'] == 'step']
                rows[workers] = (text(out), [(r['fits'], r['tracks']) for r in steps])
            self.assertEqual(rows[2], rows[0])
            self.assertEqual(parallel.usable(base, 2), parallel.cpus() >= 2)
            self.assertFalse(parallel.usable(base, 1))
            other = copy.deepcopy(base)
            other['algorithms']['observation_model'] = {'name': 'view_quality', 'params': {}}
            self.assertFalse(parallel.usable(other, 4), 'only with seams that keep no state and read no other track')
            cpus, parallel.cpus = parallel.cpus, lambda: 1      # no spare CPU: the sequential path
            try:
                self.assertFalse(parallel.usable(base, 4))
            finally:
                parallel.cpus = cpus


class Signals(unittest.TestCase):
    def test_same_minimum_treats_a_swapped_footprint_as_one_state(self):
        class Track:
            cls = 'pallet'
        gate = RtPathSelection(None, {}, {'same_minimum_m': 0.05, 'same_minimum_deg': 10.0})
        a = np.array([1.0, 2.0, 0.3, 1.2, 1.0, 0.8])
        swapped = np.array([1.0, 2.0, 0.3 - np.pi / 2, 1.0, 1.2, 0.8])      # the same box, described the other way
        turned = np.array([1.0, 2.0, 0.3 + np.pi / 2, 1.2, 1.0, 0.8])
        self.assertTrue(gate.same_minimum(Track, a, swapped))
        self.assertFalse(gate.same_minimum(Track, a, turned))
        self.assertFalse(gate.same_minimum(Track, a, a + np.array([0.06, 0, 0, 0, 0, 0])))


if __name__ == '__main__':
    unittest.main()
