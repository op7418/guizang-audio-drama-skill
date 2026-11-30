#!/usr/bin/env python3
"""assets/raw/*.png -> assets/img/*.png, driven by a recipe, plus assets/img/manifest.json.

Run from the project root:
    python3 <skill>/scripts/imgtools.py tools/prep.json
    python3 <skill>/scripts/imgtools.py --preview assets/raw/x.png   # composite on green to eyeball alpha

tools/prep.json: {"style": "copperplate", "items": [ {"out": "...", "src": "...", "ops": [[op, args...], ...]}, ... ]}
Ops (applied in order):
    ["fit", w, h, crop]          cover-fit a background (crop = share trimmed off each edge first)
    ["unwhite", thr]             white/paper background connected to the border -> transparent (i2i rarely returns alpha)
    ["lumakey", lo, hi]          light paper -> transparent (silhouettes printed on paper)
    ["trim", pad]                crop to the opaque box; the bottom edge becomes the contact line
    ["h", px] / ["w", px]        scale to a height / width
    ["grade", "cold"|"warm"|"mono", keep]   recolour; keep mixes some original colour back
    ["tint", [r,g,b], detail]    flatten to one colour (silhouettes, figures in fog)
    ["puppet"]                   paper rim + soft drop shadow from the style preset (records foot padding)
    ["split", min_gap]           one file per figure in a strip of separate figures: out-0, out-1, ...
    ["level"]                    shift columns so the top edge of a strip is a level line
    ["loop", overlap]            close a horizontal strip on itself: the tail fades into the head
Every output is recorded with its size (and puppet padding) in the manifest, which the
compositions read to lay images out by their real size.
"""

import json
import pathlib
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

SKILL = pathlib.Path(__file__).resolve().parent.parent
ROOT = pathlib.Path.cwd()
RAW, OUT = ROOT / "assets" / "raw", ROOT / "assets" / "img"
STYLES = json.loads((SKILL / "assets" / "styles.json").read_text(encoding="utf-8"))


def lum(im):
    return im.convert("RGB").convert("L")


def unwhite(im, thr=215):
    cand = lum(im).point(lambda v: 255 if v > thr else 0)
    cand = ImageChops.lighter(cand, im.getchannel("A").point(lambda v: 255 if v < 20 else 0))
    pad = Image.new("L", (im.width + 2, im.height + 2), 255)
    pad.paste(cand, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)
    bg = pad.crop((1, 1, pad.width - 1, pad.height - 1)).point(lambda v: 255 if v == 128 else 0)
    keep = ImageOps.invert(bg).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.1))
    out = im.copy()
    out.putalpha(ImageChops.multiply(im.getchannel("A"), keep))
    return out


def lumakey(im, lo, hi):
    ramp = lum(im).point(lambda v: 255 if v <= lo else 0 if v >= hi else int(255 * (hi - v) / (hi - lo)))
    out = im.copy()
    out.putalpha(ImageChops.multiply(im.getchannel("A"), ramp))
    return out


def trim(im, pad=6):
    box = im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
    return im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + 1)))


def grade(im, kind="cold", keep=0.0):
    pal = {"cold": ((6, 8, 12), (88, 98, 112), (232, 230, 220)), "warm": ((14, 9, 5), (120, 90, 60), (244, 230, 200)),
           "mono": ((8, 8, 8), (120, 120, 120), (240, 240, 240))}[kind]
    g = ImageOps.colorize(lum(im), black=pal[0], mid=pal[1], white=pal[2]).convert("RGBA")
    if keep:
        g = Image.blend(g, im, keep)
    g.putalpha(im.getchannel("A"))
    return g


def tint(im, rgb, detail=0.0):
    flat = Image.new("RGBA", im.size, (*rgb, 255))
    if detail:
        shade = ImageOps.colorize(lum(im), black=tuple(max(0, c - 40) for c in rgb), white=tuple(min(255, c + 60) for c in rgb)).convert("RGBA")
        flat = Image.blend(flat, shade, detail)
    flat.putalpha(im.getchannel("A"))
    return flat


def puppet(im, cut):
    rim, (sx, sy), sa, blur = cut["rim"], cut["shadow"], cut["shadowAlpha"], 7
    m = rim + max(sx, sy) + blur * 2
    W, H = im.width + 2 * m, im.height + m + rim + 2
    a = Image.new("L", (W, H), 0)
    a.paste(im.getchannel("A"), (m, rim + 1))
    rim_a = a.filter(ImageFilter.MaxFilter(rim * 2 + 1)).filter(ImageFilter.GaussianBlur(0.8)) if rim else a
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if sa:
        canvas.putalpha(ImageChops.offset(rim_a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * sa)), sx, sy))
    if rim:
        canvas = Image.alpha_composite(canvas, Image.merge("RGBA", (*[Image.new("L", (W, H), c) for c in cut["rimColor"]], rim_a)))
    body = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    body.paste(im, (m, rim + 1))
    return Image.alpha_composite(canvas, body), {"padX": m, "padTop": rim + 1, "padBottom": H - (rim + 1) - im.height}


def split(im, min_gap=12, min_w=60):
    a = im.getchannel("A").point(lambda v: 255 if v > 24 else 0)
    cols = [a.crop((x, 0, x + 1, a.height)).getbbox() is not None for x in range(a.width)]
    parts, start, gap = [], None, 0
    for x, filled in enumerate(cols + [False] * (min_gap + 1)):
        if filled:
            start = x if start is None else start
            gap = 0
        elif start is not None:
            gap += 1
            if gap > min_gap:
                if x - gap + 1 - start >= min_w:
                    parts.append((start, x - gap + 1))
                start, gap = None, 0
    if not parts:
        return [im]
    med = sorted(b - a_ for a_, b in parts)[len(parts) // 2]
    out = []
    for x0, x1 in parts:  # two that touch come out as one wide part: cut at the thinnest column
        if x1 - x0 > 1.6 * med:
            lo, hi = x0 + (x1 - x0) // 3, x0 + 2 * (x1 - x0) // 3
            cut = min(range(lo, hi), key=lambda x: a.crop((x, 0, x + 1, a.height)).histogram()[255])
            out += [(x0, cut), (cut, x1)]
        else:
            out.append((x0, x1))
    return [trim(im.crop((x0, 0, x1, im.height)), 2) for x0, x1 in out]


def level(im):
    a = im.getchannel("A")
    pts = []
    for x in range(0, im.width, 8):
        bb = a.crop((x, 0, x + 1, im.height)).point(lambda v: 255 if v > 128 else 0).getbbox()
        if bb:
            pts.append((x, bb[1]))
    n = len(pts)
    mx, my = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    slope = sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for x in range(im.width):
        out.paste(im.crop((x, 0, x + 1, im.height)), (x, -round(slope * (x - mx))))
    return trim(out, 0)


def loop(im, overlap=300):
    w, h = im.size
    head, tail = im.crop((0, 0, overlap, h)), im.crop((w - overlap, 0, w, h))
    ramp = Image.linear_gradient("L").rotate(90).resize((overlap, h))  # 0 on the left -> 255 on the right
    out = im.crop((0, 0, w - overlap, h))
    out.paste(Image.composite(head, tail, ramp), (0, 0))
    return out


def run(recipe):
    cut = STYLES["presets"][recipe.get("style", STYLES["default"])]["cutout"]
    OUT.mkdir(parents=True, exist_ok=True)
    man_path = OUT / "manifest.json"
    manifest = json.loads(man_path.read_text()) if man_path.exists() else {}
    for item in recipe["items"]:
        ims = [Image.open(RAW / f"{item['src']}.png").convert("RGBA")]
        meta = [{}]
        for op, *args in item.get("ops", []):
            if op == "split":
                ims = [p for im in ims for p in split(im, *args)]
                meta = [{} for _ in ims]
                continue
            nxt = []
            for i, im in enumerate(ims):
                if op == "fit":
                    w, h = args[0], args[1]
                    c = args[2] if len(args) > 2 else 0
                    if c:
                        im = im.crop((int(im.width * c), int(im.height * c), im.width - int(im.width * c), im.height - int(im.height * c)))
                    im = ImageOps.fit(im, (w, h), Image.LANCZOS)
                elif op == "unwhite":
                    im = unwhite(im, *args)
                elif op == "lumakey":
                    im = lumakey(im, *args)
                elif op == "trim":
                    im = trim(im, *args)
                elif op == "h":
                    im = im.resize((round(im.width * args[0] / im.height), args[0]), Image.LANCZOS)
                elif op == "w":
                    im = im.resize((args[0], round(im.height * args[0] / im.width)), Image.LANCZOS)
                elif op == "grade":
                    im = grade(im, *args)
                elif op == "tint":
                    im = tint(im, tuple(args[0]), *args[1:])
                elif op == "puppet":
                    im, pm = puppet(im, cut)
                    meta[i] = pm
                elif op == "level":
                    im = level(im)
                elif op == "loop":
                    im = loop(im, *args)
                else:
                    raise SystemExit(f"unknown op {op}")
                nxt.append(im)
            ims = nxt
        for i, im in enumerate(ims):
            name = item["out"] if len(ims) == 1 else f"{item['out']}-{i}"
            im.save(OUT / f"{name}.png", compress_level=6)
            manifest[name] = {"w": im.width, "h": im.height, **meta[i]}
            print(f"{name:22s} {im.width}x{im.height}")
    man_path.write_text(json.dumps(manifest, indent=1))


def preview(path):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (60, 150, 80, 255))
    bg.alpha_composite(im)
    bg = bg.convert("RGB")
    bg.thumbnail((1400, 1400))
    dest = ROOT / "tools" / "work" / "preview" / (pathlib.Path(path).stem + ".jpg")
    dest.parent.mkdir(parents=True, exist_ok=True)
    bg.save(dest, quality=85)
    a = im.getchannel("A")
    print(dest, "alpha", a.getextrema(), "opaque box", a.point(lambda v: 255 if v > 24 else 0).getbbox())


if __name__ == "__main__":
    if sys.argv[1] == "--preview":
        for p in sys.argv[2:]:
            preview(p)
    else:
        run(json.loads((ROOT / sys.argv[1]).read_text(encoding="utf-8")))
