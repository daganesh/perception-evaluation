# Skill: write a test

The kit has no test suite. Use stdlib `unittest` in a top-level `tests/`
directory (no new dependency).

1. Decide what to test. Prefer deterministic, fast units:
   - frame math in `tools/wm_frames.py` (`world_to_robot`, `interpolate_pose`);
   - `Camera.project_point` / `Camera.ray_floor` round-trips;
   - causality (truncating detections after t leaves snapshot t unchanged);
   - schema validity of solver output;
   - synthetic scenes: known prisms projected through `Camera` into boxes.
2. Create the package once:
   ```bash
   mkdir -p tests && touch tests/__init__.py
   ```
3. Write `tests/test_frames.py (one file per area)`. Import kit modules by path:
   ```python
   import sys, unittest, math
   from pathlib import Path
   ROOT = Path(__file__).resolve().parents[1]
   sys.path.insert(0, str(ROOT / "tools"))
   import wm_frames

   class TestWorldToRobot(unittest.TestCase):
       def test_robot_at_origin_facing_y(self):
           x, y, yaw = wm_frames.world_to_robot(0.0, 1.0, 0.0, (0.0, 0.0, math.pi / 2))
           self.assertAlmostEqual(x, 1.0); self.assertAlmostEqual(y, 0.0)

   if __name__ == "__main__":
       unittest.main()
   ```
4. Run the one test, then all:
   ```bash
   python -m unittest tests.test_frames -v
   python -m unittest discover -s tests -v
   ```
5. Verify the test fails without the fix / feature (temporarily revert or
   break the code) and passes with it.
6. For solver-level checks too slow for unit tests (~110 s per run), put
   them in a separate benchmark script beside `tools/` and document the
   command in `.agents/knowledge/testing.md`.
7. Keep tuning data (session_a) separate from data used for conclusions;
   label which a test or benchmark case belongs to.
8. Commit the tests with the code they cover.
