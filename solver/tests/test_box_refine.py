"""Image refinement of static detection boxes (worldmodel/box_refine.py, docs/box-refine-default.md).

    python -m unittest solver/tests/test_box_refine.py -v
"""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'solver'))
from worldmodel import box_refine, settings as settings_mod  # noqa: E402
from worldmodel.runner import run  # noqa: E402

W, H = 640, 360


def scene(objects):
    """A noisy grey image with flat-coloured rectangles [x0, y0, x1, y1] (inclusive)."""
    rng = np.random.default_rng(0)
    img = (90 + rng.integers(0, 12, (H, W, 3))).astype(np.uint8)
    for (x0, y0, x1, y1), colour in objects:
        img[y0:y1 + 1, x0:x1 + 1] = colour
    return img


class Settings(unittest.TestCase):
    def test_default_flag_is_on_and_complete(self):
        self.assertIn('box_refine', settings_mod.default_flags())
        s = settings_mod.with_flags(settings_mod.load())
        self.assertTrue(s['box_refine']['enabled'])
        self.assertEqual(set(s['box_refine']), set(box_refine.KEYS))
        self.assertEqual(set(s['box_refine']['classes']), {'pallet', 'container', 'case', 'drum'})
        settings_mod.validate(s)

    def test_absent_or_disabled_means_off(self):
        base = settings_mod.load()
        self.assertNotIn('box_refine', base)                            # settings.json stays the baseline
        self.assertIsNone(box_refine.of(base, '.'))
        self.assertIsNone(box_refine.of(settings_mod.with_flags(base, off=['box_refine']), '.'))
        s = settings_mod.with_flags(base)
        self.assertIsNone(box_refine.of({**s, 'box_refine': {**s['box_refine'], 'enabled': False}}, '.'))

    def test_wrong_keys_or_types_are_errors(self):
        s = settings_mod.with_flags(settings_mod.load())
        bad = {**s, 'box_refine': {k: v for k, v in s['box_refine'].items() if k != 'workers'}}
        with self.assertRaises(ValueError):
            settings_mod.validate(bad)
        with self.assertRaises(ValueError):
            settings_mod.validate({**s, 'box_refine': {**s['box_refine'], 'roi_px': 3.0}})


class RefineBox(unittest.TestCase):
    cfg = settings_mod.flags()['box_refine']['values']

    def test_loose_box_shrinks_to_the_object(self):
        img = scene([((200, 100, 320, 200), (30, 60, 200))])
        self.assertEqual(box_refine.refine_box(img, [190, 92, 330, 210], [], self.cfg), [200, 100, 320, 200])

    def test_edge_at_the_image_border_keeps_the_detection_edge(self):
        img = scene([((0, 100, 120, 200), (30, 60, 200))])
        est = box_refine.refine_box(img, [0, 92, 130, 210], [], self.cfg)
        self.assertEqual(est[0], 0)
        self.assertEqual(est[1:], [100, 120, 200])

    def test_edge_inside_a_person_box_keeps_the_detection_edge(self):
        img = scene([((200, 100, 320, 200), (30, 60, 200))])
        est = box_refine.refine_box(img, [190, 92, 330, 210], [[320, 60, 360, 260]], self.cfg)
        self.assertEqual(est, [200, 100, 330, 200])

    def test_no_object_falls_back_to_the_detection(self):
        img = scene([])
        self.assertEqual(box_refine.refine_box(img, [200, 100, 320, 200], [], self.cfg), [200, 100, 320, 200])

    def test_threads_do_not_change_the_result(self):
        import cv2
        objs = [((40 + 120 * k, 80 + 10 * k, 120 + 120 * k, 170 + 15 * k), (30 + 40 * k, 60, 200 - 30 * k))
                for k in range(5)]
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / 'recording' / 'images').mkdir(parents=True)
            cv2.imwrite(str(tmp / 'recording' / 'images' / '0.png'), scene(objs))
            (tmp / 'recording' / 'images.jsonl').write_text(json.dumps({'timestamp_ns': 0, 'image': 'recording/images/0.png'}) + '\n')
            dets = [{'class': 'pallet', 'bbox': [b[0] - 6, b[1] - 5, b[2] + 7, b[3] + 8], 'confidence': 0.9} for b, _ in objs]
            dets.append({'class': 'person', 'bbox': [615, 10, 635, 300], 'confidence': 0.9})
            outs = []
            for workers in (1, 4):
                r = box_refine.BoxRefiner(tmp, {**self.cfg, 'workers': workers})
                outs.append(r(0, dets))
                r.close()
            self.assertEqual(outs[0], outs[1])
            self.assertEqual([d['bbox'] for d in outs[0][:5]], [list(b) for b, _ in objs])
            self.assertEqual(outs[0][5], dets[5])                           # the person is not refined
            self.assertEqual(r(1, dets), dets)                              # no image at that instant
        finally:
            shutil.rmtree(tmp)


def prefix_with_images(tmp, n):
    """The first ``n`` images of session_a's input, with the images (linked)."""
    src = REPO / 'session_a' / 'input'
    rows = [json.loads(line) for line in open(src / 'detections.jsonl')][:n]
    end = rows[-1]['timestamp_ns']
    (tmp / 'detections.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in rows))
    (tmp / 'robot_poses.jsonl').write_text(''.join(
        line for line in open(src / 'robot_poses.jsonl') if json.loads(line)['timestamp_ns'] <= end))
    shutil.copy(src / 'calibration.json', tmp / 'calibration.json')
    (tmp / 'evaluation_timestamps.json').write_text(json.dumps({'timestamps_ns': [r['timestamp_ns'] for r in rows]}))
    (tmp / 'recording').symlink_to(src / 'recording')
    return tmp


class CommandLine(unittest.TestCase):
    def test_on_by_default_off_by_default_with_rt(self):
        import subprocess
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / 'in').mkdir()
            inp = prefix_with_images(tmp / 'in', 6)

            def solve(*extra):
                out = tmp / ('out' + '_'.join(extra) + '.jsonl')
                subprocess.run([sys.executable, str(REPO / 'solver' / 'solve.py'), str(inp), str(out), *extra],
                               check=True, capture_output=True)
                return out.read_text()
            self.assertEqual(solve(), solve('--flag', 'box_refine'))
            self.assertNotEqual(solve(), solve('--no-flag', 'box_refine'))
            self.assertEqual(solve('--rt'), solve('--rt', '--no-flag', 'box_refine'))
            self.assertNotEqual(solve('--rt'), solve('--rt', '--flag', 'box_refine'))
        finally:
            shutil.rmtree(tmp)


class Runner(unittest.TestCase):
    def test_refinement_reaches_the_world_model_and_the_switch_turns_it_off(self):
        src = REPO / 'session_a' / 'input'
        tmp = Path(tempfile.mkdtemp())
        try:
            rows = [json.loads(line) for line in open(src / 'detections.jsonl')][:6]
            end = rows[-1]['timestamp_ns']
            (tmp / 'detections.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in rows))
            (tmp / 'robot_poses.jsonl').write_text(''.join(
                line for line in open(src / 'robot_poses.jsonl') if json.loads(line)['timestamp_ns'] <= end))
            shutil.copy(src / 'calibration.json', tmp / 'calibration.json')
            (tmp / 'evaluation_timestamps.json').write_text(json.dumps({'timestamps_ns': [r['timestamp_ns'] for r in rows]}))
            (tmp / 'recording').symlink_to(src / 'recording')
            s = settings_mod.with_flags(settings_mod.load(), defaults=False, on=['box_refine'])
            on1, _ = run(str(tmp), s)
            on2, _ = run(str(tmp), s)
            off, _ = run(str(tmp), settings_mod.load())
            self.assertEqual(json.dumps(on1), json.dumps(on2))              # deterministic
            self.assertNotEqual(json.dumps(on1), json.dumps(off))           # the boxes changed the fit
        finally:
            shutil.rmtree(tmp)


if __name__ == '__main__':
    unittest.main()
