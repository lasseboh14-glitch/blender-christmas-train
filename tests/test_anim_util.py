"""Unit tests for train_scene/anim_util.py (no Blender required).

Run with:  python -m unittest discover -s tests -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from train_scene.anim_util import puff_end_hide_frame

FRAMES = 528  # DUR * FPS, see train_scene/p01.py


class TestPuffEndHideFrame(unittest.TestCase):
    def test_mid_life_puff_hides_two_frames_after_life(self):
        self.assertEqual(puff_end_hide_frame(45, FRAMES), 47)

    def test_puff_dying_just_before_the_end_still_gets_a_hide_key(self):
        # k = 67 in build_puffs(): life ends at frame 527
        self.assertEqual(puff_end_hide_frame(527, FRAMES), 528)

    def test_puff_still_alive_on_last_frame_gets_no_hide_key(self):
        # k = 68..72 in build_puffs(): life ends past the render range
        # (k=68 -> f1=534, k=72 -> f1=563). A hide key at frame 528 would
        # overwrite their live keyframe on the video's final frame.
        for f_life_end in (528, 529, 534, 563):
            self.assertIsNone(puff_end_hide_frame(f_life_end, FRAMES))

    def test_hide_frame_is_never_inside_the_visible_life(self):
        for f1 in range(1, FRAMES + 60):
            hide = puff_end_hide_frame(f1, FRAMES)
            if hide is not None:
                self.assertGreater(hide, min(FRAMES, f1))


if __name__ == "__main__":
    unittest.main()
