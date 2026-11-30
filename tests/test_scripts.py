"""Regression tests for the deterministic scripts (no network, no credits, no whisper)."""

import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

SKILL = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / "scripts"))

from PIL import Image, ImageDraw  # noqa: E402

import imgtools  # noqa: E402

SCRIPT = """测试用提示词。

【总体要求】
1. “0-08”读作“零杠零八”。

【角色与音色】
旁白：低沉的男声。
小明：年轻的男声。

【声场与环境设计】
第一场，小屋：安静。

【配乐】
钢琴。

===正文开始===
〔开头：雨声〕
【旁白｜压低】外面下着雨。
【小明】“我们走吧。”
〔音效：与上一句同步，开门声〕
【旁白】他推开了门。
===正文结束===
"""


def fake_transcript(text, t0=1.0, step=0.3):
    segs, t = [], t0
    for ch in text:
        segs.append({"text": ch, "offsets": {"from": int(t * 1000), "to": int((t + step) * 1000)}})
        t += step
    return {"transcription": segs}


class AlignTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = pathlib.Path(tempfile.mkdtemp())
        (cls.tmp / "script.txt").write_text(SCRIPT, encoding="utf-8")
        (cls.tmp / "drama.json").write_text(json.dumps({
            "script": "script.txt", "duration": 12.0,
            "anchors": [{"key": "door", "line": 2, "needle": "门"}]}, ensure_ascii=False), encoding="utf-8")
        work = cls.tmp / "tools" / "work"
        work.mkdir(parents=True)
        (work / "full_ml1.json").write_text(json.dumps(fake_transcript("外面下着雨我们走吧他推开了门"), ensure_ascii=False))
        (work / "rms50.json").write_text(json.dumps([-20.0] * 240))
        cls.proc = subprocess.run([sys.executable, str(SKILL / "scripts" / "align.py")], cwd=cls.tmp, capture_output=True, text=True)
        cls.data = json.loads((cls.tmp / "tools" / "timing.json").read_text(encoding="utf-8"))

    def test_runs(self):
        self.assertEqual(self.proc.returncode, 0, self.proc.stderr)

    def test_lines_and_cues(self):
        self.assertEqual([l["role"] for l in self.data["lines"]], ["旁白", "小明", "旁白"])
        self.assertEqual(self.data["lines"][0]["direction"], "压低")
        self.assertEqual([c["cueType"] for c in self.data["cues"]], ["开头", "音效"])

    def test_sync_cue_starts_with_previous_line(self):
        cue = next(c for c in self.data["cues"] if c["cueType"] == "音效")
        self.assertAlmostEqual(cue["t0"], self.data["lines"][1]["t0"], places=2)

    def test_anchor_and_cards(self):
        self.assertGreater(self.data["sync"]["door"], self.data["lines"][2]["t0"])
        titles = [c["title"] for c in self.data["cards"]]
        self.assertIn("角色音色 · 小明", titles)
        self.assertIn("配乐", titles)

    def test_text_comes_from_script(self):
        html = (self.tmp / "compositions" / "captions.html").read_text(encoding="utf-8")
        self.assertIn("“我们走吧。”", html)
        self.assertIn("开门声", html)


class ImgtoolsTest(unittest.TestCase):
    def strip(self):
        im = Image.new("RGBA", (400, 100), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.polygon([(0, 40), (399, 20), (399, 99), (0, 99)], fill=(120, 110, 90, 255))  # a sloping top edge
        return im

    def test_level_makes_top_edge_flat(self):
        lev = imgtools.level(self.strip())
        a = lev.getchannel("A")
        tops = [a.crop((x, 0, x + 1, lev.height)).getbbox()[1] for x in (10, 200, 390)]
        self.assertLessEqual(max(tops) - min(tops), 2)

    def test_loop_shortens_by_overlap(self):
        im = Image.new("RGBA", (500, 50), (200, 0, 0, 255))
        self.assertEqual(imgtools.loop(im, 100).size, (400, 50))

    def test_split_separates_figures(self):
        im = Image.new("RGBA", (360, 80), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for x in (10, 130, 250):
            d.rectangle((x, 10, x + 80, 70), fill=(0, 0, 0, 255))
        self.assertEqual(len(imgtools.split(im)), 3)

    def test_unwhite_removes_border_white_only(self):
        im = Image.new("RGBA", (100, 100), (255, 255, 255, 255))
        d = ImageDraw.Draw(im)
        d.rectangle((30, 30, 70, 70), fill=(20, 20, 20, 255))
        d.rectangle((45, 45, 55, 55), fill=(255, 255, 255, 255))  # white inside the subject stays
        out = imgtools.unwhite(im)
        self.assertEqual(out.getpixel((5, 5))[3], 0)
        self.assertGreater(out.getpixel((50, 50))[3], 200)


class BuildPromptTest(unittest.TestCase):
    def test_fill_and_check(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        (tmp / "novel.txt").write_text("第一章\n外面下着雨。\n……\n“我们走吧。”他推开了门。\n第二章\n别的\n", encoding="utf-8")
        (tmp / "prompts").mkdir()
        (tmp / "prompts" / "段1.tpl").write_text(
            "开头。\n===正文开始===\n【旁白】{{外面~雨。}}\n〔转场：雨声渐弱〕\n【小明】{{“我们~走吧。”}}\n【旁白】{{他推~门。}}\n===正文结束===\n",
            encoding="utf-8")
        script = str(SKILL / "scripts" / "build_prompt.py")
        args = ["novel.txt", "--from", "第一章", "--to", "第二章", "--skip", "……"]
        r = subprocess.run([sys.executable, script, "fill", *args], cwd=tmp, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = (tmp / "prompts" / "段1.txt").read_text(encoding="utf-8")
        self.assertIn("【小明】“我们走吧。”", out)
        r = subprocess.run([sys.executable, script, "check", *args, "prompts/段1.txt"], cwd=tmp, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        (tmp / "prompts" / "段1.txt").write_text(out.replace("推开", "打开"), encoding="utf-8")
        r = subprocess.run([sys.executable, script, "check", *args, "prompts/段1.txt"], cwd=tmp, capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)


class StylesTest(unittest.TestCase):
    def test_presets_complete(self):
        styles = json.loads((SKILL / "assets" / "styles.json").read_text(encoding="utf-8"))
        self.assertIn(styles["default"], styles["presets"])
        for key, p in styles["presets"].items():
            for field in ("name", "lock", "cutout", "captions", "fog"):
                self.assertIn(field, p, key)
            self.assertIn("没有任何文字", p["lock"], key)


if __name__ == "__main__":
    unittest.main()
