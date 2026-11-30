#!/usr/bin/env python3
"""Generate the stills with Dreamina (dreamina-canvas, Seedream) from a shot list.

Run from the project root:
    python3 <skill>/scripts/gen_images.py tools/shots.json --estimate     # count and price, spend nothing
    python3 <skill>/scripts/gen_images.py tools/shots.json                # make everything still missing
    python3 <skill>/scripts/gen_images.py tools/shots.json kohler-walk    # only these keys
    python3 <skill>/scripts/gen_images.py tools/shots.json --redo bag     # a new node for this key (counts again)

tools/shots.json:
    {
      "style": "copperplate",             # a preset in assets/styles.json, or the full style sentence
      "model": "seedream_5.5", "resolution": "2K",
      "ceiling": 2000,                    # the job's credit ceiling, approved by the user
      "shots": {
        "kohler-ref":  {"ratio": "3:2", "prompt": "原创人物定妆图：……"},
        "kohler-walk": {"ratio": "3:4", "transparent": true, "refs": ["kohler-ref"], "prompt": "……"}
      }
    }
A shot with refs runs as i2i against those nodes (keep characters and places consistent);
refs must be earlier keys. A shot may also give "refFile": a local image uploaded as the reference.

State (canvas, node, submit, resource ids, running credit total) lives in tools/job-state.json,
so an interrupted run resumes with the same identities instead of paying twice. Every node
is quoted, confirmed with an explicit per-node --credit-ceiling, and only run while the job
total stays under the ceiling. Downloads go to assets/raw/<key>.png.
"""

import concurrent.futures as cf
import json
import pathlib
import subprocess
import sys
import threading
import uuid

SKILL = pathlib.Path(__file__).resolve().parent.parent
ROOT = pathlib.Path.cwd()
RAW = ROOT / "assets" / "raw"
STATE_PATH = ROOT / "tools" / "job-state.json"
STYLES = json.loads((SKILL / "assets" / "styles.json").read_text(encoding="utf-8"))
CUTOUT = "透明背景的PNG图片，主体完整不被裁切，四周留出空白，背景完全透明，没有地面、没有阴影投射在背景上。"
PER_NODE_CEILING = 40
LOCK = threading.Lock()


def dc(*args):
    p = subprocess.run(["dreamina-canvas", *args, "--format", "json"], capture_output=True, text=True)
    try:
        out = json.loads(p.stdout)
    except json.JSONDecodeError:
        raise SystemExit(f"non-JSON from {args[:3]}: {p.stdout[:300]} {p.stderr[:300]}")
    if not out.get("ok"):
        raise SystemExit(f"FAILED {' '.join(args[:3])}: {json.dumps(out, ensure_ascii=False)[:500]}")
    return out


def load_state():
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text())
    return {"jobKey": ROOT.name, "canvasId": None, "creditsQuoted": 0, "items": {}}


def save_state(st):
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(st, ensure_ascii=False, indent=2))


def ensure_canvas(st):
    if st.get("canvasId"):
        return st["canvasId"]
    out = dc("canvas", "create", "--use")
    data = out["data"]
    canvas = data.get("canvas") or data.get("currentCanvas", {}).get("canvas") or data
    st["canvasId"] = canvas.get("projectId") or canvas.get("id")
    st["canvasUrl"] = canvas.get("webUrl")
    save_state(st)
    print(f"canvas: {st['canvasUrl']}")
    return st["canvasId"]


def style_lock(spec):
    return STYLES["presets"][spec]["lock"] if spec in STYLES["presets"] else spec


def make(key, shot, cfg, st, redo=False):
    with LOCK:
        item = st["items"].get(key, {})
    if item.get("downloaded") and not redo:
        print(f"  [skip] {key}")
        return
    pid = st["canvasId"]
    if not item.get("nodeId") or redo:
        refs = shot.get("refs", [])
        body = (CUTOUT if shot.get("transparent") else "") + shot["prompt"] + style_lock(shot.get("style", cfg["style"]))
        args = ["node", "create", "image", "--title", key, "--model", cfg.get("model", "seedream_5.5"),
                "--ratio", shot.get("ratio", "16:9"), "--resolution", cfg.get("resolution", "2K"), "--count", "1",
                "--prompt", body]
        refargs = []
        for r in refs:
            with LOCK:
                node = st["items"].get(r, {}).get("nodeId")
            if not node:
                raise SystemExit(f"{key}: reference {r} has no node yet; generate it first")
            refargs += ["--ref", f"node:{node}"]
        if shot.get("refFile"):
            up = dc("resource", "upload", "--file", str(ROOT / shot["refFile"]), "--project-id", pid)
            refargs += ["--ref", f"res:{up['data']['resourceId']}"]
        args[3:3] = ["--mode", "i2i" if refargs else "t2i"]  # t2i only accepts text references
        out = dc(*args, *refargs)
        with LOCK:
            item = {"nodeId": out["data"]["node"]["nodeId"], "ratio": shot.get("ratio"), "refs": refs,
                    "transparent": bool(shot.get("transparent"))}
            st["items"][key] = item
            save_state(st)
    if not item.get("ran"):
        price = dc("node", "quote", "--node-id", item["nodeId"])["data"]["totalMaxCredits"]
        with LOCK:
            if price > PER_NODE_CEILING:
                raise SystemExit(f"{key}: quote {price} > per-node ceiling {PER_NODE_CEILING}")
            if st["creditsQuoted"] + price > cfg.get("ceiling", 2000):
                raise SystemExit(f"{key}: would pass the job ceiling {cfg.get('ceiling', 2000)}; stop and ask the user")
            st["creditsQuoted"] += price  # reserved before running
            item["quotedCredits"] = price
            item["submitId"] = item.get("submitId") or str(uuid.uuid4())
            save_state(st)
        tok = dc("node", "confirm", "--node-id", item["nodeId"], "--credit-ceiling", str(PER_NODE_CEILING))["data"]["creditConfirmationToken"]
        dc("node", "run", "--node-id", item["nodeId"], "--submit-id", item["submitId"], "--credit-token", tok)
        with LOCK:
            item["ran"] = True
            save_state(st)
        print(f"  [run ] {key} {price} credits (job total {st['creditsQuoted']})", flush=True)
    w = dc("operation", "wait", item["submitId"], "--project-id", pid)
    res = [r for r in w["data"]["resources"] if r["state"] == "succeeded"]
    if w["data"]["state"] != "succeeded" or not res:
        raise SystemExit(f"{key}: operation {w['data']['state']}")
    RAW.mkdir(parents=True, exist_ok=True)
    dest = RAW / f"{key}.png"
    dc("resource", "download", res[0]["resourceId"], "-o", str(dest))
    with LOCK:
        item["resourceId"] = res[0]["resourceId"]
        item["downloaded"] = str(dest.relative_to(ROOT))
        save_state(st)
    print(f"  [get ] {key}", flush=True)


def waves(keys, shots):
    """Order keys so every reference is made before the shots that use it."""
    done, out, left = set(), [], list(keys)
    while left:
        wave = [k for k in left if all(r in done or r not in keys for r in shots[k].get("refs", []))]
        if not wave:
            raise SystemExit(f"reference cycle among {left}")
        out.append(wave)
        done.update(wave)
        left = [k for k in left if k not in wave]
    return out


def main():
    argv = sys.argv[1:]
    cfg = json.loads((ROOT / argv.pop(0)).read_text(encoding="utf-8"))
    shots = cfg["shots"]
    redo = "--redo" in argv
    estimate = "--estimate" in argv
    keys = [a for a in argv if not a.startswith("--")] or list(shots)
    st = load_state()
    todo = [k for k in keys if redo or not st["items"].get(k, {}).get("downloaded")]
    if estimate:
        per = 6 if cfg.get("resolution", "2K") in ("1.5K", "2K") else 10
        print(f"{len(todo)} image(s) to make; about {per} credits each at {cfg.get('resolution', '2K')} "
              f"(re-quote: the server price wins) -> ~{len(todo) * per}; spent so far {st['creditsQuoted']}, "
              f"ceiling {cfg.get('ceiling', 2000)}")
        return
    ensure_canvas(st)
    for wave in waves(todo, shots):
        with cf.ThreadPoolExecutor(max_workers=6) as ex:
            futs = {ex.submit(make, k, shots[k], cfg, st, redo): k for k in wave}
            for f in cf.as_completed(futs):
                try:
                    f.result()
                except SystemExit as e:
                    print(f"  [FAIL] {futs[f]}: {e}", flush=True)
    print(f"job credits so far: {st['creditsQuoted']}")


if __name__ == "__main__":
    main()
