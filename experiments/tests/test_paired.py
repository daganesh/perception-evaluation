"""Tests of the paired statistics (paired.py) and of the revised rules R1 (revised_rules.py).

    python -m unittest discover -s experiments/tests -v
"""
import copy
from pathlib import Path
import sys
import unittest

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / 'experiments'), str(REPO / 'solver')]
import compare  # noqa: E402
import paired  # noqa: E402
import revised_rules as r1  # noqa: E402

OBJECTS = ('a', 'b', 'c')
SEED_YAW = (0.10, 0.20, 0.30, 0.15, 0.25, 0.12)       # seed range 0.20
SEED_POS = (0.100, 0.110, 0.120, 0.105, 0.115, 0.108)  # seed range 0.020


def record(name='base', parent=None, finished='2026-12-04T00:00:00+00:00', **top):
    """A minimal recorded result: 5 clean variants and 6 noise seeds, 3 objects."""
    variants = {}
    names = ['identity', 'loop', 'speed_1p5', 'later_start_a', 'no_bottom_bias'] + [f'noise_s{i}' for i in range(6)]
    for n in names:
        i = int(n[-1]) if n.startswith('noise_') else None
        m = {k: 0 for k in ('off_fp', 'off_dup', 'af_static_fp', 'af_static_dup', 'af_static_missed',
                            'af_person_images_missing', 'off_id_switches', 'af_id_switches')}
        m.update({'off_in_view_found': 255, 'off_mem_found': 93, 'off_person_ooview_found': 7,
                  'off_person_contained': 1.0, 'off_mem_pos_mean': 0.08,
                  'af_yaw45_share': SEED_YAW[i] if i is not None else 0.12,
                  'af_pos_mean': SEED_POS[i] if i is not None else 0.10, 'off_pos_mean': 0.14,
                  'time_step_p50_ms': 500.0, 'time_step_p95_ms': 900.0})
        for k in r1.PAIRED_HEADLINE:
            m.setdefault(k, 1.0)
        variants[n] = {'base_variant': n, 'metrics': m,
                       'objects': {g: {'pos_mean': 0.10, 'yaw_over_45deg': 20} for g in OBJECTS}}
    return {'iteration': name, 'parent': parent, 'finished_utc': finished, 'variants': variants, **top}


def changed(base, name='it', **top):
    return {**copy.deepcopy(base), 'iteration': name, 'parent': base['iteration'], **top}


def shift(result, metric, deltas):
    for n, d in zip(result['variants'], deltas):
        result['variants'][n]['metrics'][metric] += d


GAIN = {'id': 'A1', 'text': 't', 'metric': 'af_pos_mean', 'aggregate': 'mean', 'max_delta': -0.005}
OLD = {'holds': False, 'detail': ''}


class SignTest(unittest.TestCase):
    def test_exact_p_values(self):
        self.assertAlmostEqual(paired.sign_test([-1] * 10 + [1], 'lower')['p'], 24 / 2048)        # 10 of 11
        self.assertAlmostEqual(paired.sign_test([-1] * 9 + [1] * 2, 'lower')['p'], 134 / 2048)    # 9 of 11
        self.assertAlmostEqual(paired.sign_test([-1] * 6, 'lower')['p'], 2 / 64)
        self.assertEqual(paired.sign_test([1, -1], 'lower')['p'], 1.0)

    def test_ties_are_dropped_and_direction_counts(self):
        s = paired.sign_test([-2, -1, 0, 0, 3], 'lower')
        self.assertEqual((s['gains'], s['losses'], s['ties']), (2, 1, 2))
        s = paired.sign_test([-2, -1, 0, 0, 3], 'higher')
        self.assertEqual((s['gains'], s['losses']), (1, 2))
        self.assertEqual(paired.sign_test([0, 0], 'lower')['p'], 1.0)
        self.assertEqual(paired.sign_test([], 'lower')['p'], 1.0)

    def test_size_does_not_matter(self):
        self.assertEqual(paired.sign_test([-100, 1, 1], 'lower'), paired.sign_test([-1, 1, 1], 'lower'))

    def test_a_direction_is_required(self):
        with self.assertRaises(ValueError):
            paired.sign_test([1], None)


class Bootstrap(unittest.TestCase):
    def test_deterministic_and_brackets_the_mean(self):
        d = [-0.006, -0.010, -0.004, -0.005, -0.019, 0.001, -0.001, -0.003, -0.002, -0.002, -0.006]
        a, b = paired.bootstrap_mean(d), paired.bootstrap_mean(d)
        self.assertEqual(a, b)
        self.assertLess(a[0], sum(d) / len(d))
        self.assertLess(sum(d) / len(d), a[1])
        self.assertLess(a[1], 0)

    def test_constant_and_short_inputs(self):
        self.assertEqual(paired.bootstrap_mean([2.0] * 5), (2.0, 2.0))
        self.assertIsNone(paired.bootstrap_mean([1.0]))
        self.assertIsNone(paired.bootstrap_mean([]))

    def test_one_outlier_gives_an_interval_that_includes_zero(self):
        lo, hi = paired.bootstrap_mean([0] * 10 + [-50])
        self.assertEqual(hi, 0)
        self.assertLess(lo, -4)

    def test_width_shrinks_with_more_pairs(self):
        few = paired.bootstrap_mean([-1, 1, -2, 2, 0, 1, -1])
        many = paired.bootstrap_mean([-1, 1, -2, 2, 0, 1, -1] * 20)
        self.assertLess(many[1] - many[0], few[1] - few[0])

    def test_clusters_resample_whole_variants(self):
        # the same values: independent pairs give a narrow interval, two clusters a wide one
        flat = paired.bootstrap_mean([-1.0] * 10 + [1.0] * 10)
        clustered = paired.bootstrap_clusters([[-1.0] * 10, [1.0] * 10])
        self.assertEqual(clustered, (-1.0, 1.0))
        self.assertLess(flat[1] - flat[0], 1.5)
        self.assertIsNone(paired.bootstrap_clusters([[1.0, 2.0]]))


class Decisions(unittest.TestCase):
    def test_gain_needs_both_tests(self):
        self.assertTrue(paired.summary([-1] * 10 + [0.5], 'lower')['gain'])
        # significant by sign, but one large loss puts zero inside the interval
        s = paired.summary([-1] * 10 + [30], 'lower')
        self.assertLess(s['sign']['p'], 0.05)
        self.assertFalse(s['gain'])
        # interval excludes zero, sign test does not reach 0.05 (8 of 11)
        s = paired.summary([-10] * 8 + [1] * 3, 'lower')
        self.assertLess(s['interval'][1], 0)
        self.assertFalse(s['gain'])
        self.assertFalse(paired.summary([0] * 11, 'lower')['gain'])

    def test_harm_needs_either_test_and_a_material_mean(self):
        # +1 on 7 variants: the sign test says so
        s = paired.summary([1] * 7 + [0] * 4, 'lower')
        self.assertTrue(paired.systematic_harm(s))
        self.assertFalse(paired.systematic_harm(s, material=1))
        # large on five, equal on six: only the interval says so
        s = paired.summary([100] * 5 + [0] * 6, 'lower')
        self.assertGreater(s['sign']['p'], 0.05)
        self.assertTrue(paired.systematic_harm(s, material=10))
        # swings both ways: neither
        self.assertFalse(paired.systematic_harm(paired.summary([64, 49, 37, 21, 5, 5, 2, 0, -2, -8, -56], 'lower'), 10))
        # higher is better: a fall is the harm
        self.assertTrue(paired.systematic_harm(paired.summary([-1] * 7 + [0] * 4, 'higher')))
        self.assertFalse(paired.systematic_harm(paired.summary([1] * 7 + [0] * 4, 'higher')))

    def test_spread(self):
        self.assertAlmostEqual(paired.spread([0.132, 0.359, None, 0.2]), 0.227)
        self.assertIsNone(paired.spread([1.0, None]))


class Objects(unittest.TestCase):
    def pairs(self, carrier_only=True):
        rows = {}
        for i in range(11):
            rows[f'v{i}'] = {'a': -30.0 - i, 'b': 0.0 if carrier_only else -5.0 - i % 3,
                             'c': (1.0 if i % 2 else -1.0) if carrier_only else -4.0 - i % 2}
        return rows

    def test_object_pairs_skip_missing_objects_and_values(self):
        base = record()
        this = changed(base)
        this['variants']['identity']['objects']['a']['yaw_over_45deg'] = 5
        del this['variants']['loop']['objects']['b']
        this['variants']['speed_1p5']['objects']['c']['pos_mean'] = None
        matched = compare.pair(this, base)
        yaw = paired.object_pairs(this, matched, 'yaw_over_45deg')
        self.assertEqual(yaw['identity'], {'a': -15, 'b': 0, 'c': 0})
        self.assertNotIn('b', yaw['loop'])
        self.assertNotIn('c', paired.object_pairs(this, matched, 'pos_mean')['speed_1p5'])

    def test_one_object_carrying_the_gain_is_named(self):
        o = paired.object_summary(self.pairs(), 'lower')
        self.assertEqual(o['rests_on'], 'a')
        self.assertEqual(o['objects_better'], ['a', 'c'])       # c: -1 on six variants, +1 on five
        self.assertTrue(o['per_object']['a']['gain'])
        self.assertLess(o['pooled']['mean'], -10)
        self.assertAlmostEqual(o['leave_one_out']['a']['mean'], sum(1.0 if i % 2 else -1.0 for i in range(11)) / 22)

    def test_a_gain_shared_by_objects_names_none(self):
        o = paired.object_summary(self.pairs(carrier_only=False), 'lower')
        self.assertIsNone(o['rests_on'])
        self.assertEqual(o['objects_better'], ['a', 'b', 'c'])

    def test_no_gain_names_none(self):
        o = paired.object_summary({f'v{i}': {'a': 3.0, 'b': 0.0} for i in range(5)}, 'lower')
        self.assertIsNone(o['rests_on'])
        self.assertEqual(o['objects_worse'], ['a'])


class RevisedCriteria(unittest.TestCase):
    def setUp(self):
        self.base = record()
        self.refs = {'parent': self.base}

    def test_gain_replaces_a_threshold_finer_than_the_noise(self):
        this = changed(self.base)
        shift(this, 'af_pos_mean', [-0.003] * 10 + [0.001])            # small, on 10 of 11
        got = r1.evaluate(GAIN, OLD, this, self.refs, rt=False)
        self.assertEqual((got['form'], got['holds'], got['not_worse']), ('gain', True, True))
        self.assertIn('not reached', got['detail'])
        this = changed(self.base)
        shift(this, 'af_pos_mean', [-0.08] + [0.0] * 6 + [0.002] * 4)  # a large mean from one variant
        got = r1.evaluate(GAIN, {'holds': True, 'detail': ''}, this, self.refs, rt=False)
        self.assertEqual((got['holds'], got['not_worse']), (False, True))
        self.assertIn('reached', got['detail'])

    def test_no_harm_mean_and_absolute_criteria_are_unchanged(self):
        this = changed(self.base)
        for c in ({'id': 'A', 'text': 't', 'metric': 'af_pos_mean', 'aggregate': 'mean', 'max_delta': 0.005},
                  {'id': 'A', 'text': 't', 'metric': 'af_pos_mean', 'aggregate': 'sum', 'against': 'absolute', 'max': 7},
                  {'id': 'A', 'text': 't', 'metric': 'af_pos_mean', 'aggregate': 'each', 'max_delta': -0.001, 'min_count': 9},
                  {'id': 'A', 'text': 't', 'check': 'objects_improved'}):
            for old in (True, False):
                got = r1.evaluate(c, {'holds': old, 'detail': ''}, this, self.refs, rt=False)
                self.assertEqual((got['form'], got['holds']), ('unchanged', old), c)

    def test_each_seed_within_the_seed_range(self):
        c = {'id': 'A4', 'text': 't', 'metric': 'af_yaw45_share', 'variants': 'noise', 'aggregate': 'each',
             'max_delta': 0.01}
        this = changed(self.base)
        for n, d in zip([f'noise_s{i}' for i in range(6)], [0.06, -0.11, 0.05, -0.01, -0.03, -0.005]):
            this['variants'][n]['metrics']['af_yaw45_share'] += d
        got = r1.evaluate(c, OLD, this, self.refs, rt=False)
        self.assertEqual((got['form'], got['holds']), ('each-in-spread', True))     # swings both ways, mean better
        this['variants']['noise_s0']['metrics']['af_yaw45_share'] += 0.20           # beyond the seed range (0.20)
        self.assertFalse(r1.evaluate(c, OLD, this, self.refs, rt=False)['holds'])
        this = changed(self.base)
        for i in range(6):                                                          # each small, all worse
            this['variants'][f'noise_s{i}']['metrics']['af_yaw45_share'] += 0.02
        self.assertFalse(r1.evaluate(c, OLD, this, self.refs, rt=False)['holds'])

    def test_rejection_on_any_variant_must_exceed_the_seed_range(self):
        c = {'id': 'R1', 'text': 't', 'metric': 'af_pos_mean', 'aggregate': 'any', 'min_delta': 0.015}
        this = changed(self.base)
        this['variants']['loop']['metrics']['af_pos_mean'] += 0.018                 # over 0.015, inside 0.020
        got = r1.evaluate(c, {'holds': True, 'detail': ''}, this, self.refs, rt=False)
        self.assertEqual((got['form'], got['holds']), ('any-beyond-spread', False))
        this['variants']['loop']['metrics']['af_pos_mean'] += 0.010
        self.assertTrue(r1.evaluate(c, OLD, this, self.refs, rt=False)['holds'])
        # higher is better: a fall of one where no seed moves the count still fires
        c = {'id': 'R2', 'text': 't', 'metric': 'off_person_ooview_found', 'aggregate': 'any', 'max_delta': -1}
        this = changed(self.base)
        self.assertFalse(r1.evaluate(c, OLD, this, self.refs, rt=False)['holds'])
        this['variants']['loop']['metrics']['off_person_ooview_found'] -= 1
        self.assertTrue(r1.evaluate(c, OLD, this, self.refs, rt=False)['holds'])

    def test_objects_block_only_when_systematically_worse(self):
        c = {'id': 'A5', 'text': 't', 'check': 'object_regressions', 'max_yaw_images': 10, 'max_pos_m': 0.05}
        this = changed(self.base)
        for n, d in zip(this['variants'], [64, 49, 37, 21, 5, 5, 2, 0, -2, -8, -56]):
            this['variants'][n]['objects']['a']['yaw_over_45deg'] += d              # mean over the limit, both ways
        got = r1.evaluate(c, OLD, this, self.refs, rt=False)
        self.assertEqual((got['form'], got['holds']), ('objects', True))
        self.assertIn('4 object-variant pairs', got['detail'])
        for n in this['variants']:
            this['variants'][n]['objects']['b']['pos_mean'] += 0.07                 # every variant, over 5 cm
        got = r1.evaluate(c, OLD, this, self.refs, rt=False)
        self.assertFalse(got['holds'])
        self.assertIn('b pos_mean', got['detail'])
        self.assertNotIn('a yaw', got['detail'])
        this = changed(self.base)
        for n in this['variants']:
            this['variants'][n]['objects']['b']['pos_mean'] += 0.02                 # consistent but under the limit
        self.assertTrue(r1.evaluate(c, OLD, this, self.refs, rt=False)['holds'])

    def test_run_time_only_in_real_time_mode(self):
        c = {'id': 'R3', 'text': 't', 'metric': 'time_step_p50_ms', 'aggregate': 'mean', 'min_delta': 500}
        this = changed(self.base)
        got = r1.evaluate(c, {'holds': True, 'detail': ''}, this, self.refs, rt=False)
        self.assertEqual((got['applicable'], got['holds']), (False, None))
        got = r1.evaluate(c, {'holds': True, 'detail': ''}, this, self.refs, rt=True)
        self.assertEqual((got['applicable'], got['holds']), (True, True))

    def test_real_time_is_read_from_the_record_or_overridden(self):
        self.assertFalse(r1.real_time(record()))
        self.assertTrue(r1.real_time(record(real_time=True)))
        self.assertTrue(r1.real_time(record(settings={"rt": {"enabled": True}})))
        self.assertFalse(r1.real_time(record(settings={"rt": {"enabled": False}})))
        self.assertTrue(r1.real_time(record(solver={'path': 'solver/solve.py', 'args': ['--rt']})))
        self.assertTrue(r1.real_time(record(solver={'path': 'solver/solve.py', 'real_time': True})))
        self.assertTrue(r1.real_time(record(), 'on'))
        self.assertFalse(r1.real_time(record(real_time=True), 'off'))


class RevisedGuardrails(unittest.TestCase):
    def setUp(self):
        self.base = record()

    def rows(self, this, exceptions=()):
        return {g['guardrail']: g for g in r1.guardrails(this, self.base, 'parent', set(exceptions))}

    def test_every_original_guardrail_metric_is_covered(self):
        import metrics
        covered = {m for g in r1.GUARDRAILS.values() for m in g['metrics']}
        self.assertEqual(covered, set(metrics.GUARDRAILS))
        for g in r1.GUARDRAILS.values():
            self.assertTrue(g['why'])
            self.assertGreaterEqual(g['floor'], metrics.GUARDRAILS[g['metrics'][0]])   # never stricter than before

    def test_nothing_changed_is_no_breach(self):
        self.assertFalse(any(g['breach'] or g['changed'] for g in self.rows(changed(self.base)).values()))

    def test_relabelled_event_and_single_events_are_tolerated(self):
        this = changed(self.base)
        shift(this, 'af_static_dup', [1] * 11)
        self.base = this                                    # the reference has one duplicate image everywhere
        that = changed(this)
        shift(that, 'af_static_dup', [-1, -1] + [0] * 9)    # a duplicate becomes a false positive on two variants
        shift(that, 'af_static_fp', [1, 1, 0, 1] + [0] * 7)  # and one new false-positive image on a third
        shift(that, 'off_dup', [0, 0, 0, 1] + [0] * 7)
        rows = self.rows(that)
        self.assertFalse(rows['af_static_spurious']['breach'])
        self.assertEqual(rows['af_static_spurious']['sum_worsening'], 1)
        self.assertFalse(rows['off_spurious']['breach'])
        self.assertTrue(rows['off_spurious']['changed'])

    def test_one_variant_beyond_the_tolerance(self):
        this = changed(self.base)
        this['variants']['loop']['metrics']['af_id_switches'] += 2
        this['variants']['identity']['metrics']['af_static_missed'] += 5       # at the floor of 5 object-images
        rows = self.rows(this)
        self.assertEqual(rows['af_id_switches']['single'], ['loop'])
        self.assertTrue(rows['af_id_switches']['breach'])
        self.assertFalse(rows['af_static_missed']['breach'])
        this['variants']['identity']['metrics']['af_static_missed'] += 1
        self.assertEqual(self.rows(this)['af_static_missed']['single'], ['identity'])

    def test_the_seed_range_of_the_reference_widens_the_tolerance(self):
        for i, n in enumerate(f'noise_s{i}' for i in range(6)):
            self.base['variants'][n]['metrics']['af_static_missed'] = 8 + 2 * i    # seed range 10
        this = changed(self.base)
        this['variants']['loop']['metrics']['af_static_missed'] += 9
        row = self.rows(this)['af_static_missed']
        self.assertEqual((row['tolerance'], row['breach']), (10, False))

    def test_systematic_small_worsening_is_a_breach(self):
        this = changed(self.base)
        shift(this, 'off_dup', [1] * 7 + [0] * 4)
        shift(this, 'off_mem_pos_mean', [0.03] * 10 + [-0.05])
        shift(this, 'off_in_view_found', [-1, -1] + [0] * 9)
        rows = self.rows(this)
        self.assertTrue(rows['off_spurious']['systematic'] and not rows['off_spurious']['single'])
        self.assertTrue(rows['off_mem_pos_mean']['systematic'])
        self.assertFalse(rows['off_in_view_found']['breach'])
        that = changed(self.base)
        shift(that, 'off_mem_pos_mean', [0.008] * 11)                           # consistent, under 1 cm on the mean
        self.assertFalse(self.rows(that)['off_mem_pos_mean']['breach'])

    def test_exception_is_carried(self):
        this = changed(self.base)
        shift(this, 'off_dup', [1] * 7 + [0] * 4)
        row = self.rows(this, {'off_dup'})['off_spurious']
        self.assertTrue(row['breach'] and row['excepted'])


class Judge(unittest.TestCase):
    def setUp(self):
        self.base = record()

    def judge(self, this, acceptance, rejection=(), rt='auto'):
        refs = {'parent': self.base, 'baseline': self.base}
        old = {kind: [{**c, **compare.evaluate(c, this, refs)} for c in crit]
               for kind, crit in (('acceptance', acceptance), ('rejection', rejection))}
        return r1.judge({'guardrail_exceptions': None}, this, refs, old, rt)

    YAW = {'id': 'A0', 'text': 't', 'metric': 'af_yaw45_share', 'aggregate': 'mean', 'max_delta': -0.03}
    TIME = {'id': 'R3', 'text': 't', 'metric': 'time_step_p50_ms', 'aggregate': 'mean', 'min_delta': 500}

    def good(self):
        this = changed(self.base)
        shift(this, 'af_pos_mean', [-0.003] * 10 + [0.001])
        return this

    def test_one_consistent_gain_and_no_gain_criterion_worse(self):
        this = self.good()
        j = self.judge(this, [GAIN, self.YAW])
        self.assertEqual(j['verdict'], 'meets revised acceptance criteria, no guardrail breach')
        self.assertTrue(any(c.startswith('A0: no consistent gain') for c in j['concerns']))
        shift(this, 'af_yaw45_share', [0.001] * 11)                     # the other gain criterion is worse
        self.assertEqual(self.judge(this, [GAIN, self.YAW])['verdict'], 'inconclusive')

    def test_no_gain_shown_is_inconclusive(self):
        this = changed(self.base)
        shift(this, 'af_pos_mean', [-0.08] + [0.0] * 10)
        self.assertEqual(self.judge(this, [GAIN])['verdict'], 'inconclusive')

    def test_guardrail_breach_blocks(self):
        this = self.good()
        shift(this, 'off_dup', [1] * 7 + [0] * 4)
        self.assertEqual(self.judge(this, [GAIN])['verdict'], 'revised acceptance met but guardrail breach')

    def test_run_time_rejects_only_real_time_runs(self):
        this = self.good()
        shift(this, 'time_step_p50_ms', [700] * 11)
        j = self.judge(this, [GAIN], [self.TIME])
        self.assertEqual(j['verdict'], 'meets revised acceptance criteria, no guardrail breach')
        self.assertTrue(any('R3' in c for c in j['concerns']))
        self.assertEqual(self.judge(this, [GAIN], [self.TIME], rt='on')['verdict'], 'meets rejection criteria')
        this['real_time'] = True
        j = self.judge(this, [GAIN], [self.TIME])
        self.assertEqual(j['verdict'], 'meets rejection criteria')
        self.assertIn('time_step_p50_ms', j['headline'])

    def test_post_hoc_is_decided_by_when_the_run_finished(self):
        self.assertTrue(self.judge(self.good(), [GAIN])['post_hoc'])
        later = changed(self.base, finished_utc='2026-12-06T00:00:00+00:00')
        self.assertFalse(self.judge(later, [GAIN])['post_hoc'])
        self.assertTrue(r1.post_hoc({'finished_utc': '2026-12-05T01:56:37+00:00'}))    # the same day, before R1
        self.assertTrue(r1.post_hoc({}))

    def test_markdown_shows_both_verdicts_and_the_post_hoc_note(self):
        j = self.judge(self.good(), [GAIN, self.YAW], [self.TIME])
        text = '\n'.join(r1.markdown(j, 'inconclusive'))
        for needle in ('Verdict under R1: meets revised acceptance criteria', 'Pre-registered verdict: inconclusive',
                       'Post hoc', 'not a pre-registered pass', 'sign p', 'not applicable: not a real-time run',
                       'What still argues against it'):
            self.assertIn(needle, text)


class RecordedIterations(unittest.TestCase):
    """The pre-registered verdict of every re-judged iteration is still computed, unchanged."""
    OLD = {'it020_obs_view_quality': 'inconclusive', 'it022_obs_online_bottom_shortfall': 'meets rejection criteria',
           'it030_report_person_three_boxes': 'meets rejection criteria',
           'it031_person_suppress_near_tracked': 'inconclusive',
           'it060_obs_predicted_occlusion': 'meets rejection criteria'}

    def test_old_verdict_kept_and_revised_verdict_marked_post_hoc(self):
        parent = compare.load('it001_baseline_dev11')
        for name, old in self.OLD.items():
            with self.subTest(iteration=name):
                c = compare.compare(compare.load(name), parent, parent)
                self.assertEqual(c['verdict'], old)
                self.assertTrue(c['r1']['post_hoc'])
                self.assertEqual(c['verdict_r1'], c['r1']['verdict'])
                text = compare.markdown(compare.load(name), parent, parent, c, detail=False)
                self.assertIn('post hoc', text)
                self.assertIn(f'pre-registered criteria and guardrails): {old}', text)


if __name__ == '__main__':
    unittest.main()
