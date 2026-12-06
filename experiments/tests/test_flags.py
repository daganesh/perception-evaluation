"""Tests of the flag-level rule R2 (flags.py) and of the combination tool (combine.py).

    python -m unittest discover -s experiments/tests -v
"""
from pathlib import Path
import sys
import unittest

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / 'experiments'), str(REPO / 'solver'), str(REPO / 'experiments' / 'tests')]
import combine  # noqa: E402
import compare  # noqa: E402
import flags  # noqa: E402
import iterations  # noqa: E402
from test_paired import changed, record, shift  # noqa: E402

GAIN = [-0.003] * 10 + [0.001]


class FlagRule(unittest.TestCase):
    def setUp(self):
        self.base = record()

    def test_one_significant_gain_and_no_harm_is_a_flag(self):
        this = changed(self.base)
        shift(this, 'af_pos_mean', GAIN)
        f = flags.judge(this, self.base, rt=False)
        self.assertEqual(f['verdict'], 'accepted as a flag')
        self.assertEqual(f['gains'], ['af_pos_mean'])
        self.assertFalse(f['promotion']['candidate'])                       # run time not judged
        self.assertEqual(f['promotion']['failed'], ['run time judged (real-time run)'])
        self.assertTrue(flags.judge(this, self.base, rt=True)['promotion']['candidate'])

    def test_no_gain_is_not_a_flag(self):
        this = changed(self.base)
        shift(this, 'af_pos_mean', [-0.08] + [0.0] * 10)                    # a large mean from one variant
        self.assertEqual(flags.judge(this, self.base, rt=True)['verdict'], 'not accepted as a flag: no significant gain')
        self.assertEqual(flags.judge(changed(self.base), self.base, rt=True)['verdict'],
                         'not accepted as a flag: no significant gain')

    def test_significant_harm_to_another_primary_blocks(self):
        this = changed(self.base)
        shift(this, 'af_pos_mean', GAIN)
        shift(this, 'af_yaw45_share', [0.01] * 9 + [0.0, 0.0])
        f = flags.judge(this, self.base, rt=True)
        self.assertEqual(f['verdict'], 'not accepted as a flag: significant harm')
        self.assertTrue(any(h.startswith('af_yaw45_share') for h in f['harms']))

    def test_an_insignificant_worsening_keeps_the_flag_but_not_the_promotion(self):
        this = changed(self.base)
        shift(this, 'af_pos_mean', GAIN)
        shift(this, 'af_yaw45_share', [0.05, -0.04, 0.03, -0.02, 0.01] + [0.0] * 6)   # both ways, mean worse
        f = flags.judge(this, self.base, rt=True)
        self.assertEqual(f['verdict'], 'accepted as a flag')
        self.assertIn('no primary metric worse on the mean', f['promotion']['failed'])

    def test_guardrail_and_object_harm_block(self):
        this = changed(self.base)
        shift(this, 'af_pos_mean', GAIN)
        shift(this, 'off_dup', [1] * 7 + [0] * 4)
        self.assertTrue(any('off_spurious' in h for h in flags.judge(this, self.base, rt=True)['harms']))
        this = changed(self.base)
        shift(this, 'af_pos_mean', GAIN)
        for n in this['variants']:
            this['variants'][n]['objects']['b']['pos_mean'] += 0.07
        f = flags.judge(this, self.base, rt=True)
        self.assertEqual(f['verdict'], 'not accepted as a flag: significant harm')
        self.assertTrue(any(h.startswith('object b pos_mean') for h in f['harms']))

    def test_object_worse_on_the_mean_and_single_object_gain_stop_promotion_only(self):
        this = changed(self.base)
        shift(this, 'af_pos_mean', GAIN)
        for n, d in zip(this['variants'], [64, 49, 37, 21, 5, 5, 2, 0, -2, -8, -56]):
            this['variants'][n]['objects']['a']['yaw_over_45deg'] += d       # mean over 10, both ways
        for n in this['variants']:
            this['variants'][n]['objects']['c']['pos_mean'] -= 0.04          # the only object that gains
        f = flags.judge(this, self.base, rt=True)
        self.assertEqual(f['verdict'], 'accepted as a flag')
        self.assertEqual(set(f['promotion']['failed']), {'no object worse on its mean beyond the limits',
                                                         'the gain does not rest on one object'})
        self.assertEqual(f['rests_on'], ['pos_mean: c'])

    def test_run_time_counts_only_in_real_time_mode(self):
        this = changed(self.base)
        shift(this, 'af_pos_mean', GAIN)
        shift(this, 'time_step_p50_ms', [700] * 11)
        self.assertEqual(flags.judge(this, self.base, rt=False)['verdict'], 'accepted as a flag')
        f = flags.judge(this, self.base, rt=True)
        self.assertEqual(f['verdict'], 'not accepted as a flag: significant harm')
        self.assertTrue(any(h.startswith('time_step_p50_ms') for h in f['harms']))

    def test_post_hoc_and_markdown(self):
        this = changed(self.base)
        shift(this, 'af_pos_mean', GAIN)
        f = flags.judge(this, self.base, rt=False)
        self.assertTrue(f['post_hoc'])
        self.assertFalse(flags.judge(changed(self.base, finished_utc='2026-12-07T00:00:00+00:00'), self.base, False)['post_hoc'])
        text = '\n'.join(flags.markdown(f))
        for needle in ('Level 1, opt-in flag: accepted as a flag', 'not a candidate for promotion', 'Post hoc',
                       'promotion checklist', 'the default settings stay'):
            self.assertIn(needle, text)

    def test_recorded_iterations(self):
        parent = compare.load('it001_baseline_dev11')
        want = {'it020_obs_view_quality': 'not accepted as a flag: significant harm',
                'it022_obs_online_bottom_shortfall': 'not accepted as a flag: no significant gain',
                'it030_report_person_three_boxes': 'accepted as a flag',          # with the owner's guardrail exception
                'it031_person_suppress_near_tracked': 'not accepted as a flag: no significant gain',
                'it060_obs_predicted_occlusion': 'accepted as a flag'}
        for name, verdict in want.items():
            with self.subTest(iteration=name):
                c = compare.compare(compare.load(name), parent, parent)
                self.assertEqual(c['verdict_flag'], verdict)
                self.assertFalse(c['promotion_candidate'])
                self.assertTrue(c['flag']['post_hoc'])

    def test_an_exception_passes_the_flag_level_only(self):
        parent = compare.load('it001_baseline_dev11')
        this = compare.load('it030_report_person_three_boxes')
        f = flags.judge(this, parent, rt=True, exceptions={'af_person_images_missing'})
        self.assertEqual(f['verdict'], 'accepted as a flag')
        self.assertEqual(f['excepted'], ['af_person_images_missing'])
        self.assertIn('no guardrail breach passed by an exception', f['promotion']['failed'])
        self.assertIn('passed by an exception', '\n'.join(flags.markdown(f)))
        self.assertEqual(flags.judge(this, parent, rt=True)['verdict'], 'not accepted as a flag: significant harm')

    def test_recorded_combinations(self):
        base = compare.load('lx001_baseline_x86')
        want = {'cmb01_it030_it060': ('accepted as a flag', ['af_pos_mean', 'af_person_images_extra']),
                'cmb02_rt_it030': ('accepted as a flag', ['af_person_images_extra', 'time_step_p50_ms', 'time_step_p95_ms']),
                'cmb03_rt_it060': ('not accepted as a flag: significant harm', ['time_step_p50_ms']),
                'lx076_rt_released': ('accepted as a flag', ['time_step_p50_ms', 'time_step_p95_ms'])}   # speed is a gain
        for name, (verdict, gains) in want.items():
            with self.subTest(combination=name):
                this = compare.load(name)
                f = flags.judge(this, base, combine.r1.real_time(this, None), combine.exceptions(name))
                self.assertEqual((f['verdict'], f['gains']), (verdict, gains))
                self.assertFalse(f['promotion']['candidate'])
                self.assertFalse(f['post_hoc'])                               # R2 was written before these runs


class Combination(unittest.TestCase):
    def setUp(self):
        self.base = record()

    def flag(self, name, metric, deltas):
        f = changed(self.base, name=name)
        shift(f, metric, deltas)
        return f

    def reading(self, c, metric):
        return next(a for a in c['additivity'] if a['metric'] == metric)

    def test_additive_larger_and_smaller(self):
        a = self.flag('a', 'af_pos_mean', [-0.004] * 11)
        b = self.flag('b', 'af_pos_mean', [-0.002] * 11)
        for extra, want in ((0.0, 'no departure from additive shown'), (0.003, 'smaller than additive'),
                            (-0.003, 'larger than additive')):
            combo = self.flag('ab', 'af_pos_mean', [-0.006 + extra] * 11)
            got = self.reading(combine.combine(combo, {'a': a, 'b': b}, self.base), 'af_pos_mean')
            self.assertEqual(got['reading'], want)
            self.assertAlmostEqual(got['sum_of_flags_mean'], -0.006)
            self.assertAlmostEqual(got['interaction']['mean'], extra)

    def test_interaction_that_swings_is_not_called(self):
        a = self.flag('a', 'af_pos_mean', [-0.004] * 11)
        b = self.flag('b', 'af_pos_mean', [-0.002] * 11)
        combo = self.flag('ab', 'af_pos_mean', [-0.006 + x for x in (0.004, -0.004, 0.003, -0.003, 0.001, 0, 0, 0, 0, 0, 0)])
        self.assertEqual(self.reading(combine.combine(combo, {'a': a, 'b': b}, self.base), 'af_pos_mean')['reading'],
                         'no departure from additive shown')

    def test_combination_is_judged_against_baseline_and_each_flag(self):
        a = self.flag('a', 'af_pos_mean', [-0.004] * 11)
        b = self.flag('b', 'af_yaw45_share', [-0.01] * 11)
        combo = self.flag('ab', 'af_pos_mean', [-0.004] * 11)
        shift(combo, 'af_yaw45_share', [-0.01] * 11)
        c = combine.combine(combo, {'a': a, 'b': b}, self.base)
        self.assertEqual(c['combination_level']['gains'], ['af_pos_mean', 'af_yaw45_share'])
        self.assertTrue(c['vs_each_flag']['a']['af_yaw45_share']['gain'])
        self.assertFalse(c['vs_each_flag']['a']['af_pos_mean']['gain'])
        self.assertIsNone(c['declared'])
        self.assertIn('Not pre-declared: exploratory', combine.markdown(c))

    def test_recorded_ceilings_do_not_add(self):
        names = ['c01_ceiling_no_false_boxes', 'c02_ceiling_true_edges', 'c03_ceiling_fill_missing']
        c = combine.combine(combine.load('c04_ceiling_all_three'), {n: combine.load(n) for n in names},
                            combine.load('it000_baseline_refactor'))
        self.assertEqual(self.reading(c, 'af_pos_mean')['reading'], 'smaller than additive')
        self.assertEqual(self.reading(c, 'af_pos_mean')['n'], 8)
        self.assertEqual(c['declared']['status'], 'demonstration')
        self.assertEqual(c['vs_each_flag']['c02_ceiling_true_edges']['af_pos_mean']['n'], 8)

    def test_two_strategies_on_one_seam_conflict(self):
        base = iterations.load('it001_baseline_dev11')['settings']
        s = {n: iterations.load(n)['settings'] for n in ('it060_obs_predicted_occlusion', 'it020_obs_view_quality')}
        bad = combine.conflicts(s, base)
        self.assertEqual(bad['seams'], {'observation_model': sorted(s)})
        with self.assertRaises(ValueError):
            combine.merged(s, base)

    def test_flags_on_different_seams_merge(self):
        base = iterations.load('it001_baseline_dev11')['settings']
        s = {n: iterations.load(n)['settings'] for n in ('it060_obs_predicted_occlusion', 'it030_report_person_three_boxes')}
        self.assertEqual(combine.conflicts(s, base), {'paths': {}, 'seams': {}})
        m = combine.merged(s, base)
        self.assertEqual(m['algorithms']['observation_model']['name'], 'predicted_occlusion')
        self.assertEqual(m['algorithms']['reporting']['name'], 'person_min_boxes')
        self.assertEqual(m['params'], base['params'])
        from worldmodel.settings import validate
        validate(m)

    def test_declared_file_is_within_its_own_limit(self):
        import json
        d = json.loads(combine.DECLARED.read_text())
        open_ = [c for c in d['combinations'] if c.get('status', 'declared') == 'declared']
        self.assertLessEqual(len(open_), d['max_open'])


if __name__ == '__main__':
    unittest.main()
