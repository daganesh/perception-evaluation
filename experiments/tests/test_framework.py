"""Tests of the experiment framework: definitions, runner, metrics, comparison.

    python -m unittest discover -s experiments/tests -v

No real solver runs here (solver/tests/test_reproduction.py does that); the runner
is exercised end to end with a stand-in solver on one variant.
"""
import contextlib
import copy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / 'experiments'), str(REPO / 'solver')]
import compare  # noqa: E402
import iterations  # noqa: E402
import metrics  # noqa: E402
import new_iteration  # noqa: E402
import run_iteration  # noqa: E402
from worldmodel import seams  # noqa: E402

BASELINE_SUMMARY = json.loads((REPO / 'results' / 'baseline' / 'summary.json').read_text())


def fake_full_result(variant='identity'):
    """A runner-shaped full result from the recorded baseline benchmark summary."""
    v = BASELINE_SUMMARY['variants'][variant]
    return {'official': v['official'], 'all_frames': v['all_frames'],
            'timing': {'official_s': 60.0, 'all_frames_s': 70.0, 'step': {'p50_ms': 400.0, 'p95_ms': 800.0, 'max_ms': 1200.0}}}


def fake_record(name, parent=None, change=None):
    variants = {}
    for v in ('identity', 'loop', 'noise_s0', 'noise_s1', 'noise_s2'):
        r = fake_full_result(v)
        variants[v] = {'base_variant': v, 'metrics': metrics.flat(r), 'objects': metrics.objects(r),
                       'episodes': {'wrong_yaw_over_45deg': r['all_frames']['static']['episodes']['yaw_over_45deg'],
                                    'person_extra': r['all_frames']['person']['episodes']['extra']}}
    if change:
        change(variants)
    return {'iteration': name, 'parent': parent, 'hypothesis': 'h', 'expected_effect': 'e', 'change': 'c',
            'git': {'commit': '0' * 40, 'dirty': False}, 'inputs': {'set': 'dev', 'held_out_not_run': ['reversed']},
            'environment': {'parallel_jobs': 6, 'cpus': 8}, 'settings_diff_vs_parent': [], 'variants': variants}


class Definitions(unittest.TestCase):
    def test_every_definition_is_valid(self):
        defs = iterations.all_definitions()
        self.assertIn('it000_baseline_refactor', defs)
        for name, d in defs.items():
            with self.subTest(iteration=name):
                self.assertEqual(d['name'], name)
                self.assertTrue(d['hypothesis'] and d['change'] and d['expected_effect'])
                if d['status'] == 'planned':
                    self.assertTrue(d['acceptance'], 'a planned iteration fixes its criteria in advance')

    def test_baseline_iteration_runs_the_released_settings(self):
        d = iterations.load('it000_baseline_refactor')
        released = json.loads((REPO / 'solver' / 'settings.json').read_text())
        self.assertFalse(released.pop('rt')['enabled'])      # real-time mode is off unless asked for
        refine = released.pop('box_refine')                   # it080: GrabCut-refined boxes by default
        self.assertEqual(d['settings'], released)
        self.assertEqual(d['checks']['byte_identical_to'], 'baseline/solve.py')
        self.assertEqual(iterations.load('it080_box_refine_grabcut')['settings'], {**released, 'box_refine': refine})

    def test_runnable_definitions_name_implemented_strategies(self):
        for name, d in iterations.all_definitions().items():
            if d['status'] not in ('planned', 'dropped'):
                with self.subTest(iteration=name):
                    seams.build(d['settings']['algorithms'], dict(d['settings']['params']))

    def test_unknown_setting_is_rejected(self):
        d = copy.deepcopy(iterations.load('it000_baseline_refactor'))
        d['settings']['params']['no_such_knob'] = 1.0
        self.assertTrue(any('unknown' in p for p in iterations.validate(d)))
        d = copy.deepcopy(iterations.load('it000_baseline_refactor'))
        d['settings']['params']['max_obs'] = 300.0          # int expected
        self.assertTrue(iterations.validate(d))

    def test_settings_diff(self):
        a = {'params': {'x': 1, 'y': 2}, 'algorithms': {'s': {'name': 'baseline', 'params': {}}}}
        b = copy.deepcopy(a)
        b['params']['y'] = 3
        b['algorithms']['s'] = {'name': 'other', 'params': {'k': 1}}
        paths = {d['path'] for d in iterations.settings_diff(a, b)}
        self.assertEqual(paths, {'params.y', 'algorithms.s.name', 'algorithms.s.params.k'})


class Runner(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.patches = [mock.patch.object(iterations, 'RUNS', root / 'runs'),
                        mock.patch.object(iterations, 'RESULTS', root / 'results')]
        for p in self.patches:
            p.start()
        d = copy.deepcopy(iterations.load('it000_baseline_refactor'))
        d.update(name='zz_fake', solver='experiments/tests/fake_solver.py', checks={})
        self.definition = root / 'zz_fake.json'
        self.definition.write_text(json.dumps(d))
        self.planned = root / 'zz_planned.json'
        self.planned.write_text(json.dumps({**d, 'name': 'zz_planned', 'status': 'planned'}))

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def test_refuses_planned(self):
        with self.assertRaises(run_iteration.Refused):
            run_iteration.prepare(self.planned, partial=False, allow_dirty=True)

    def test_refuses_dropped(self):
        d = json.loads(self.definition.read_text())
        self.definition.write_text(json.dumps({**d, 'status': 'dropped'}))
        with self.assertRaises(run_iteration.Refused):
            run_iteration.prepare(self.definition, partial=False, allow_dirty=True)

    def test_refuses_an_existing_folder(self):
        _, out = run_iteration.prepare(self.definition, partial=False, allow_dirty=True)
        self.assertTrue(out.is_dir())
        with self.assertRaises(run_iteration.Refused):
            run_iteration.prepare(self.definition, partial=False, allow_dirty=True)

    def test_refuses_a_recorded_iteration(self):
        iterations.RESULTS.mkdir(parents=True)
        (iterations.RESULTS / 'zz_fake.json').write_text('{}')
        with self.assertRaises(run_iteration.Refused):
            run_iteration.prepare(self.definition, partial=False, allow_dirty=True)

    def test_refuses_an_unimplemented_strategy(self):
        d = json.loads(self.definition.read_text())
        d['settings']['algorithms']['yaw_selection']['name'] = 'not_there_yet'
        self.definition.write_text(json.dumps(d))
        with self.assertRaises(run_iteration.Refused):
            run_iteration.prepare(self.definition, partial=False, allow_dirty=True)

    def test_partial_run_end_to_end(self):
        with contextlib.redirect_stdout(io.StringIO()):
            code = run_iteration.main([str(self.definition), '--variants', 'later_start_a', 'reversed', '--jobs', '2'])
        self.assertEqual(code, 0)
        runs = list((iterations.RUNS / '_partial').iterdir())
        self.assertEqual(len(runs), 1)
        out = runs[0]
        for name in ('definition.json', 'resolved_settings.json', 'git.json', 'environment.json', 'run.log',
                     'summary.json', 'variants/later_start_a/trace.jsonl.gz', 'variants/later_start_a/all_frames.json',
                     'variants/later_start_a/official/summary.json', 'variants/later_start_a/result.json',
                     'viewer/later_start_a/zz_fake.jsonl', 'viewer/later_start_a/zz_fake.all_frames.jsonl',
                     'sessions/later_start_a/input/detections.jsonl'):
            self.assertTrue((out / name).exists(), name)
        self.assertFalse((out / 'variants' / 'reversed').exists(), 'held-out variant must not run')
        summary = json.loads((out / 'summary.json').read_text())
        self.assertEqual(summary['inputs']['held_out_not_run'], ['reversed'])
        m = summary['variants']['later_start_a']['metrics']
        self.assertEqual(m['off_in_view_found'], 0)          # the stand-in reports nothing
        self.assertFalse((iterations.RESULTS / 'zz_fake.json').exists(), 'partial runs are not recorded')
        # the run folder is a layout the debug viewer loads, unchanged
        sys.path.insert(0, str(REPO))
        from viewer import sessions as viewer_sessions
        loaded, errors = viewer_sessions.load_all(out / 'sessions', out / 'viewer')
        self.assertEqual(errors, [])
        self.assertEqual(sorted(loaded), ['later_start_a'])
        runs = loaded['later_start_a'].runs
        self.assertEqual(sorted(runs), ['zz_fake', 'zz_fake.all_frames'])
        self.assertTrue(all(r.error is None and r.summary is not None for r in runs.values()))


class Metrics(unittest.TestCase):
    def test_flat_reads_the_recorded_baseline(self):
        m = metrics.flat(fake_full_result('identity'))
        self.assertEqual(set(m), set(metrics.METRICS))
        self.assertAlmostEqual(m['off_pos_mean'], 0.1129)
        self.assertEqual(m['af_yaw_flips'], 25)
        self.assertEqual(m['af_person_images_extra'], 7)
        self.assertEqual(m['off_within_25cm'], 0.8711)
        self.assertGreater(m['af_wrong_yaw_longest'], 50)       # row_5

    def test_worse(self):
        self.assertTrue(metrics.worse('off_fp', 1, 2))
        self.assertFalse(metrics.worse('off_fp', 2, 1))
        self.assertTrue(metrics.worse('off_mem_found', 93, 92))
        self.assertFalse(metrics.worse('off_mem_pos_mean', 0.05, 0.055, 0.01))
        self.assertFalse(metrics.worse('time_official_s', 1, 100))


class Compare(unittest.TestCase):
    def test_guardrail_regression_and_criteria(self):
        base = fake_record('it000_baseline_refactor')

        def change(variants):
            variants['loop']['metrics']['af_id_switches'] = 1
            for v in variants.values():
                v['metrics']['af_yaw45_share'] -= 0.05
        this = fake_record('zz_this', 'it000_baseline_refactor', change)
        regs = compare.guardrails(this, base, 'parent', set())
        self.assertEqual([(r['variant'], r['metric']) for r in regs], [('loop', 'af_id_switches')])
        crit = {'id': 'A', 'text': '', 'metric': 'af_yaw45_share', 'variants': 'dev', 'aggregate': 'mean',
                'against': 'parent', 'max_delta': -0.03}
        self.assertTrue(compare.evaluate(crit, this, {'parent': base})['holds'])
        self.assertFalse(compare.evaluate({**crit, 'max_delta': -0.06}, this, {'parent': base})['holds'])
        each = {**crit, 'aggregate': 'each', 'variants': 'noise'}
        self.assertTrue(compare.evaluate(each, this, {'parent': base})['holds'])
        absolute = {'id': 'B', 'text': '', 'metric': 'af_id_switches', 'variants': ['loop'], 'aggregate': 'each',
                    'against': 'absolute', 'max': 0}
        self.assertFalse(compare.evaluate(absolute, this, {})['holds'])
        anywhere = {**absolute, 'variants': 'dev', 'aggregate': 'any', 'min': 1, 'max': 99}
        self.assertTrue(compare.evaluate(anywhere, this, {})['holds'])
        counted = {**crit, 'aggregate': 'each', 'max_delta': -0.04, 'min_count': 5}
        self.assertTrue(compare.evaluate(counted, this, {'parent': base})['holds'])
        self.assertFalse(compare.evaluate({**counted, 'max_delta': -0.06}, this, {'parent': base})['holds'])

    def test_object_checks(self):
        base = fake_record('it000_baseline_refactor')

        def change(variants):
            variants['identity']['objects']['row_5']['yaw_over_45deg'] -= 50
            variants['loop']['objects']['row_2']['yaw_over_45deg'] -= 12
            variants['noise_s0']['objects']['row_6']['yaw_over_45deg'] += 11
        this = fake_record('zz_this', 'it000_baseline_refactor', change)
        refs = {'parent': base}
        regress = {'id': 'O', 'text': '', 'check': 'object_regressions', 'max_yaw_images': 10}
        result = compare.evaluate(regress, this, refs)
        self.assertFalse(result['holds'])
        self.assertIn('noise_s0/row_6', result['detail'])
        self.assertTrue(compare.evaluate({**regress, 'max_yaw_images': 11}, this, refs)['holds'])
        improved = {'id': 'I', 'text': '', 'check': 'objects_improved', 'min_objects': 2, 'min_yaw_images': 10}
        self.assertTrue(compare.evaluate(improved, this, refs)['holds'])
        self.assertFalse(compare.evaluate({**improved, 'min_objects': 3}, this, refs)['holds'])

    def test_metrics_reproduced(self):
        base = fake_record('it000_baseline_refactor')
        this = fake_record('zz_this', 'it000_baseline_refactor')
        crit = {'id': 'R', 'text': '', 'check': 'metrics_reproduced'}
        this['variants']['loop']['metrics']['time_official_s'] = 1.0       # run time does not count
        this['variants']['noise_s3'] = copy.deepcopy(this['variants']['noise_s0'])     # not shared
        self.assertTrue(compare.evaluate(crit, this, {'parent': base})['holds'])
        this['variants']['loop']['metrics']['off_pos_mean'] += 0.001
        result = compare.evaluate(crit, this, {'parent': base})
        self.assertFalse(result['holds'])
        self.assertIn('loop/off_pos_mean', result['detail'])

    def test_markdown_renders(self):
        base = fake_record('it000_baseline_refactor')
        this = fake_record('zz_this', 'it000_baseline_refactor')
        for rec in (base, this):
            for v in rec['variants'].values():
                v['episodes'].setdefault('person_extra', [])
        with mock.patch.object(iterations, 'load', side_effect=ValueError):
            c = compare.compare(this, base, base)
        text = compare.markdown(this, base, base, c, detail=True)
        self.assertIn('Guardrail regressions', text)
        self.assertIn('af_yaw_flips', text)


class NewIteration(unittest.TestCase):
    def test_draft_from_parent(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(iterations, 'DEFINITIONS', Path(tmp)), \
                contextlib.redirect_stdout(io.StringIO()):
            (Path(tmp) / 'it000_baseline_refactor.json').write_text(
                (REPO / 'experiments/iterations/it000_baseline_refactor.json').read_text())
            code = new_iteration.main(['zz_draft', '--parent', 'it000_baseline_refactor',
                                       '--set', 'params.switch_margin=2.0', '--strategy', 'yaw_selection=hysteresis'])
            self.assertEqual(code, 0)
            d = json.loads((Path(tmp) / 'zz_draft.json').read_text())
            self.assertEqual(d['status'], 'planned')
            self.assertEqual(d['settings']['params']['switch_margin'], 2.0)
            self.assertEqual(d['settings']['algorithms']['yaw_selection']['name'], 'hysteresis')
            self.assertEqual(new_iteration.main(['zz_draft', '--parent', 'it000_baseline_refactor']), 2)


if __name__ == '__main__':
    unittest.main()
