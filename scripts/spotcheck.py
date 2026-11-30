#!/usr/bin/env python3
"""Spot-check caption timing two independent ways, at N line starts (default 14, at least 10).

1. cut [t-1.5, t+2.5] and transcribe it alone, find where the line's first characters land;
2. the RMS envelope: first sustained burst above the speech level near t.
Both have known blind spots (a slice that opens on music makes whisper put its first word at
the slice start; quiet inner monologue barely rises above the music), so report both and
treat a point as uncertain when they disagree. Writes tools/work/spotcheck.md; re-run
align.py afterwards so the report includes it.

    python3 <skill>/scripts/spotcheck.py [N]
"""

import difflib
import json
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import align  # noqa: E402  (reads drama.json from the cwd)

ROOT = align.ROOT
WORK = ROOT / "tools" / "work" / "spot"
PRE, POST = 1.5, 2.5


def slice_chars(t0):
    WORK.mkdir(parents=True, exist_ok=True)
    base = WORK / f"s{round(t0 * 100):06d}"
    js = pathlib.Path(str(base) + ".json")  # not with_suffix(): "12.34" would be taken as a suffix
    if not js.exists():
        wav = pathlib.Path(str(base) + ".wav")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{max(0, t0 - PRE):.2f}", "-t", f"{PRE + POST:.2f}",
                        "-i", str(align.AUDIO), "-ar", "16000", "-ac", "1", str(wav)], check=True)
        subprocess.run(["whisper-cli", "-m", align.WHISPER_MODEL, "-l", align.CFG.get("language", "zh"), "-ml", "1", "-oj",
                        "-of", str(base), str(wav)], check=True, capture_output=True)
    segs = json.loads(js.read_bytes().decode("utf-8", "surrogateescape"))["transcription"]
    buf, edges = b"", []
    for s in segs:
        buf += s["text"].encode("utf-8", "surrogateescape")
        edges.append((len(buf), s["offsets"]["from"] / 1000.0, s["offsets"]["to"] / 1000.0))
    out, nb, k, bt = [], 0, 0, max(0, t0 - PRE)
    for ch in buf.decode("utf-8", "replace"):
        nb += len(ch.encode("utf-8"))
        while k < len(edges) - 1 and edges[k][0] < nb:
            k += 1
        if align.SPOKEN.match(ch):
            s, e = bt + edges[k][1], bt + edges[k][2]
            if e - s > 0.5 or s <= bt + 0.05:
                s = align.refine_onset(s, e)
            out.append((ch, s))
    return out


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    d = json.loads((ROOT / "tools" / "timing.json").read_text(encoding="utf-8"))
    lines = d["lines"]
    picks = sorted({round(i * (len(lines) - 1) / max(1, n - 1)) for i in range(n)})
    _, _, readings = align.parse_source()
    rows = ["| 对齐起点 | 角色 | 原文前 4 字 | 切片重转 | 切片首字 | 偏差 | 能量起点 | 偏差 |", "|---|---|---|---|---|---|---|---|"]
    devs, edevs = [], []
    for i in picks:
        l, t = lines[i], lines[i]["t0"]
        chars = slice_chars(t)
        heard = "".join(c for c, _ in chars)
        want = "".join(c for c in l["text"] if align.SPOKEN.match(c))[:4]
        for lit, say in readings:
            if l["text"].lstrip("“\"").startswith(lit):
                want = say[:4]
        blocks = [b for b in difflib.SequenceMatcher(None, want, heard, autojunk=False).get_matching_blocks() if b.size]
        if blocks:
            b = blocks[0]
            m = chars[max(0, b.b - b.a)][1]
            devs.append(abs(m - t))
            mt, dt = f"{m:.2f}", f"{m - t:+.2f}s"
        else:
            mt, dt = "未找到", "—"
        runs = align.speech_runs(t - 0.5, t + 1.2, min_frames=3)
        if runs:
            edevs.append(abs(runs[0][0] - t))
            et, edt = f"{runs[0][0]:.2f}", f"{runs[0][0] - t:+.2f}s"
        else:
            et, edt = "无明显起音", "—"
        rows.append(f"| {align.mmss(t)} | {l['role']} | {l['text'][:4]} | {heard[:16]} | {mt} | {dt} | {et} | {edt} |")
        print(rows[-1], flush=True)
    med = lambda v: sorted(v)[len(v) // 2] if v else float("nan")
    summary = (f"抽查 {len(picks)} 个台词起点。切片重转 |偏差| 中位数 {med(devs):.2f}s、最大 {max(devs or [0]):.2f}s；"
               f"能量包络 |偏差| 中位数 {med(edevs):.2f}s、最大 {max(edevs or [0]):.2f}s。两者不一致的点算“不确定”。")
    (ROOT / "tools" / "work" / "spotcheck.md").write_text(summary + "\n\n" + "\n".join(rows) + "\n", encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
