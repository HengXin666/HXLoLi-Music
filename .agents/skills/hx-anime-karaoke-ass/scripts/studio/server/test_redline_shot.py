# -*- coding: utf-8 -*-
"""红线真实截帧的纯逻辑单测 (不开浏览器): 换色只动命中色, 截帧时刻落在命中色真可见的那一刻, 裁带跟着这句的位置.
   python3 test_redline_shot.py"""
import os, tempfile, unittest

import redline_shot as RS

ASS = """[Script Info]
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: JP,Arial,80,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,5,0,0,0,1
Style: GOLD,Arial,80,&H0078D9FF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:10.00,0:00:10.02,JP,ly:L1,0,0,0,,{\\pos(900,900)\\1c&H78D9FF&\\1a&HFF&}a
Dialogue: 0,0:00:11.00,0:00:13.00,JP,ly:L1,0,0,0,,{\\pos(900,900)\\1c&H78D9FF&\\3c&H78D9FF&}b
Dialogue: 0,0:00:11.50,0:00:12.00,GOLD,ly:L1,0,0,0,,{\\pos(900,900)}c
Dialogue: 0,0:00:11.00,0:00:13.00,JP,ly:L2,0,0,0,,{\\pos(900,200)\\1c&H78D9FF&}d
"""


class Shot(unittest.TestCase):
    def setUp(self):
        fd, self.f = tempfile.mkstemp(suffix=".ass")
        os.write(fd, ASS.encode())
        os.close(fd)
        self.info = RS.parse(self.f)

    def tearDown(self):
        os.remove(self.f)

    def test_recolor_only_the_hit_colour(self):
        out = RS.recolor(r"{\1c&H78D9FF&\3c&H000000&\t(0,10,\4c&H0078D9FF&)}x", {}, "#FFD978", "#F6D27A")
        self.assertEqual(out, r"{\1c&H7AD2F6&\3c&H000000&\t(0,10,\4c&H7AD2F6&)}x")

    def test_recolor_style_colour_gets_an_override(self):
        st = self.info["styles"]["GOLD"]
        self.assertEqual(RS.recolor("{\\pos(1,1)}c", st, "#FFD978", "#F6D27A"), "{\\1c&H7AD2F6&}{\\pos(1,1)}c")

    def test_time_is_when_the_colour_is_visible(self):
        t = RS.pick_time(self.info, "ly:L1", "#FFD978")
        self.assertTrue(11.5 <= t < 12.0, t)        # 不是第一个 (全透明) 事件, 而是可见的两条同时在场

    def test_band_follows_the_line(self):
        self.assertEqual(RS.band_y(self.info, "ly:L1"), 1080 - int(1080 * RS.BAND))
        self.assertEqual(RS.band_y(self.info, "ly:L2"), 0)


if __name__ == "__main__":
    unittest.main()
