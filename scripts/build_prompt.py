#!/usr/bin/env python3
"""Turn novel / story text into SeedAudio 1.5 audio-drama prompts, with a verbatim guarantee.

The agent writes one template per segment (prompts/段1.tpl ...): the full prompt (head
sections + 正文 lines), but every stretch of original text is an anchor {{开头几个字~结尾几个字}}
instead of the text itself. This script fills the anchors from the source file, so the text
the model reads is copied, never retyped, and checks that the segments together cover the
source exactly once: nothing skipped, nothing repeated.

    python3 build_prompt.py fill <source.txt> [--from 第二百六十三章 --to 第二百六十四章] [--skip ……]
        reads prompts/*.tpl in the cwd, writes prompts/<name>.txt, prints chars and estimated length
    python3 build_prompt.py check <source.txt> <prompt.txt> [...]
        for a prompt written by hand: strip 【…】 tags and 〔…〕 cue lines from the 正文 and compare
        with the source; prints the first difference

Source encoding is detected (utf-8, then gb18030). --from/--to cut one chapter out of a whole
book (lines starting with those markers); --skip drops separator lines such as ……
"""

import pathlib
import re
import sys

CHARS_PER_MIN = 215  # measured: 1085 chars of narration + roles + sound design = 5:00


def read_text(path):
    raw = pathlib.Path(path).read_bytes()
    for enc in ("utf-8-sig", "gb18030"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    raise SystemExit(f"cannot decode {path}")


def source_text(path, start=None, stop=None, skip=()):
    lines = [l.strip() for l in read_text(path).splitlines()]
    if start:
        i0 = next(i for i, l in enumerate(lines) if l.startswith(start)) + 1
        i1 = next((i for i, l in enumerate(lines) if i > i0 and stop and l.startswith(stop)), len(lines))
        lines = lines[i0:i1]
    return "".join(l for l in lines if l and l not in skip)


def body_of(prompt):
    starts = [m.end() for m in re.finditer(r"^===正文开始===\s*$", prompt, re.M)]
    ends = [m.start() for m in re.finditer(r"^===正文结束===\s*$", prompt, re.M)]
    if not starts or not ends:
        raise SystemExit("prompt needs ===正文开始=== / ===正文结束=== lines")
    return prompt[starts[-1]:ends[-1]]


def spoken_text(prompt):
    out = []
    for ln in body_of(prompt).split("\n"):
        ln = ln.strip()
        if not ln or re.match(r"^〔.*〕$", ln):
            continue
        out.append(re.sub(r"^【[^】]*】", "", ln))
    return "".join(out)


def fill(src, tpls):
    pos = 0
    total = 0

    def put(m):
        nonlocal pos
        head, _, tail = m.group(1).partition("~")
        if not src.startswith(head, pos):
            raise SystemExit(f"anchor mismatch: expected 「{head}」, source here is 「{src[pos:pos + 20]}」")
        stop = pos + len(head)
        if tail:
            found = src.find(tail, pos)
            if found < 0:
                raise SystemExit(f"end anchor 「{tail}」 not found (start 「{head}」)")
            stop = max(stop, found + len(tail))
        piece, pos = src[pos:stop], stop
        return piece

    for tpl in tpls:
        before = pos
        prompt = re.sub(r"\{\{(.+?)\}\}", put, tpl.read_text(encoding="utf-8"))
        out = tpl.with_suffix(".txt")
        out.write_text(prompt, encoding="utf-8")
        n = pos - before
        total += n
        warn = "  (over 6 minutes: split this segment)" if n / CHARS_PER_MIN > 6 else ""
        print(f"{out.name}: {n} chars of original text, ~{n / CHARS_PER_MIN:.1f} min, prompt {len(prompt)} / 10000 chars{warn}")
    if pos != len(src):
        raise SystemExit(f"source not used up: {len(src) - pos} chars left, from 「{src[pos:pos + 20]}」")
    print(f"verbatim check passed: {total} chars, segments cover the source exactly once")


def check(src, prompts):
    said = "".join(spoken_text(read_text(p)) for p in prompts)
    if said == src:
        print(f"verbatim check passed: {len(src)} chars")
        return
    i = next((k for k in range(min(len(said), len(src))) if said[k] != src[k]), min(len(said), len(src)))
    raise SystemExit(f"differs at char {i}: prompt 「{said[i:i + 20]}」 vs source 「{src[i:i + 20]}」 "
                     f"(prompt {len(said)} chars, source {len(src)})")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("fill", "check"):
        raise SystemExit(__doc__)
    opts = {}
    rest = []
    it = iter(a[1:])
    for x in it:
        if x in ("--from", "--to", "--skip"):
            opts[x] = next(it)
        else:
            rest.append(x)
    src = source_text(rest[0], opts.get("--from"), opts.get("--to"), tuple(filter(None, [opts.get("--skip")])))
    if a[0] == "fill":
        tpls = sorted(pathlib.Path("prompts").glob("*.tpl"))
        if not tpls:
            raise SystemExit("no prompts/*.tpl in the current folder")
        fill(src, tpls)
    else:
        check(src, rest[1:])
