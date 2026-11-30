#!/usr/bin/env python3
"""Price "make the whole thing with a video model" against the stills approach, with live quotes.

    python3 quote_video.py --minutes 5 [--model seedance_2.5] [--res 720p 1080p] [--clip 5 10] [--images 42]

Saves draft video nodes (never runs them) on the current canvas and asks `node quote` for
each resolution and clip length; quoting is read-only and spends nothing. The drafts stay
on the canvas (deleting nodes needs the user's approval). Prices change: always re-quote.
"""

import argparse
import json
import subprocess


def dc(*args):
    out = json.loads(subprocess.run(["dreamina-canvas", *args, "--format", "json"], capture_output=True, text=True).stdout)
    if not out.get("ok"):
        raise SystemExit(json.dumps(out, ensure_ascii=False)[:400])
    return out


ap = argparse.ArgumentParser()
ap.add_argument("--minutes", type=float, default=5)
ap.add_argument("--model", default="seedance_2.5")
ap.add_argument("--res", nargs="+", default=["720p", "1080p"])
ap.add_argument("--clip", nargs="+", type=int, default=[5, 10])
ap.add_argument("--images", type=int, default=40, help="stills the image approach needs")
ap.add_argument("--image-price", type=int, default=6, help="one 2K Seedream still")
ap.add_argument("--audio-credits", type=int, default=0, help="what the audio drama itself cost")
a = ap.parse_args()

total_s = a.minutes * 60
rows = []
for res in a.res:
    for clip in a.clip:
        node = dc("node", "create", "video", "--title", f"quote-probe {a.model} {res} {clip}s (draft, not run)", "--mode", "t2v",
                  "--model", a.model, "--ratio", "16:9", "--resolution", res, "--duration", str(clip), "--count", "1",
                  "--prompt", "报价探针，不运行。")["data"]["node"]["nodeId"]
        price = dc("node", "quote", "--node-id", node)["data"]["totalMaxCredits"]
        n = int(-(-total_s // clip))
        rows.append((res, clip, price, n, n * price))
print(f"| 方案 | 单条 | 单条报价 | 条数（{a.minutes:g} 分钟，不抽卡） | 合计 |")
print("|---|---|---|---|---|")
print(f"| 静态图 + 代码动画 | 1 张 2K 图 + 音频 | {a.image_price} / {a.audio_credits} | {a.images} 张 + 1 段 | {a.images * a.image_price + a.audio_credits} |")
for res, clip, price, n, tot in rows:
    print(f"| {a.model} {res} | {clip} 秒 | {price} | {n} 条 | {tot} |")
