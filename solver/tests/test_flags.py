"""Flags: named accepted variants (solver/flags.json), some on by default.

    python -m unittest discover -s solver/tests -p "test_flags.py"
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / 'solver')]
from test_reproduction import prefix_input, text  # noqa: E402
from worldmodel import settings as settings_mod  # noqa: E402
from worldmodel.runner import run  # noqa: E402
from worldmodel.seams import SEAMS  # noqa: E402

SOLVER = REPO / 'solver' / 'solve.py'


def definition(name):
    return json.loads((REPO / 'experiments' / 'iterations' / f'{name}.json').read_text())['settings']


class Resolution(unittest.TestCase):
    def setUp(self):
        self.base = settings_mod.load()

    def test_settings_file_stays_the_baseline(self):
        self.assertTrue(all(c == {'name': 'baseline', 'params': {}} for c in self.base['algorithms'].values()))

    def test_flags_file(self):
        flags = settings_mod.flags()
        self.assertEqual(settings_mod.default_flags(), ['person_three_boxes', 'box_refine'])
        for name, f in flags.items():
            self.assertIsInstance(f['default'], bool)
            got = settings_mod.with_flags(self.base, [name], defaults=False)
            want = definition(f['from'])
            # each flag is exactly the settings of the iteration it was accepted from
            self.assertEqual(got['algorithms'], want['algorithms'], name)
            if 'section' in f:
                self.assertNotIn(f['section'], self.base, name)
                self.assertEqual(got[f['section']], want[f['section']], name)
            else:
                self.assertIn(f['seam'], SEAMS, name)

    def test_defaults_on_off(self):
        default = settings_mod.with_flags(self.base)
        self.assertEqual(default['algorithms']['reporting']['name'], 'person_min_boxes')
        self.assertEqual(default['algorithms']['observation_model']['name'], 'baseline')
        self.assertTrue(default['box_refine']['enabled'])
        self.assertEqual(settings_mod.with_flags(self.base, off=['person_three_boxes', 'box_refine']), self.base)
        both = settings_mod.with_flags(self.base, on=['predicted_occlusion'])
        self.assertEqual((both['algorithms']['reporting']['name'], both['algorithms']['observation_model']['name']),
                         ('person_min_boxes', 'predicted_occlusion'))
        settings_mod.validate(both)
        self.assertEqual(self.base, settings_mod.load())        # the input is not modified
        rt = settings_mod.with_flags(settings_mod.with_rt(self.base))
        self.assertTrue(rt['rt']['enabled'])                    # the default flag is on in real-time mode too
        self.assertEqual(rt['algorithms']['reporting']['name'], 'person_min_boxes')
        self.assertNotIn('box_refine', rt)                      # ... but box_refine is off by default there
        self.assertEqual(settings_mod.default_flags(rt=True), ['person_three_boxes'])
        rt_on = settings_mod.with_flags(settings_mod.with_rt(self.base), on=['box_refine'])
        self.assertTrue(rt_on['box_refine']['enabled'])         # and --flag box_refine turns it on
        self.assertNotIn('box_refine', settings_mod.with_flags(self.base, rt=True))

    def test_refusals(self):
        with self.assertRaisesRegex(ValueError, 'unknown flag'):
            settings_mod.with_flags(self.base, on=['nope'])
        with self.assertRaisesRegex(ValueError, 'both on and off'):
            settings_mod.with_flags(self.base, on=['predicted_occlusion'], off=['predicted_occlusion'])
        other = {**self.base, 'algorithms': {**self.base['algorithms'],
                                             'observation_model': {'name': 'view_quality', 'params': {}}}}
        with self.assertRaisesRegex(ValueError, 'already view_quality'):
            settings_mod.with_flags(other, on=['predicted_occlusion'])


class CommandLine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.inp = prefix_input(REPO / 'session_a' / 'input', 12, cls.root / 'prefix')

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def solve(self, *extra, ok=True):
        out = self.root / ('out' + '_'.join(extra).replace('/', '_') + '.jsonl')
        done = subprocess.run([sys.executable, str(SOLVER), str(self.inp), str(out), *extra], capture_output=True, text=True)
        self.assertEqual(done.returncode == 0, ok, done.stderr)
        return out.read_text() if ok else done.stderr

    def test_default_is_the_flagged_settings(self):
        base = settings_mod.load()
        self.assertEqual(self.solve(), text(run(str(self.inp), settings_mod.with_flags(base))[0]))

    def test_flag_off_is_the_baseline_program(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'baseline.jsonl'
            subprocess.run([sys.executable, str(REPO / 'baseline' / 'solve.py'), str(self.inp), str(out)], check=True,
                           capture_output=True)
            self.assertEqual(self.solve('--no-flag', 'person_three_boxes', '--no-flag', 'box_refine'), out.read_text())

    def test_settings_file_is_taken_as_written(self):
        path = self.root / 'baseline_settings.json'
        path.write_text(json.dumps(settings_mod.load()))
        self.assertEqual(self.solve('--settings', str(path)),
                         self.solve('--no-flag', 'person_three_boxes', '--no-flag', 'box_refine'))

    def test_unknown_flag_is_an_error(self):
        self.assertIn('unknown flag', self.solve('--flag', 'nope', ok=False))


if __name__ == '__main__':
    unittest.main()
