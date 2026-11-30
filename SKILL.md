---
name: guizang-audio-drama-skill
license: "AGPL-3.0"
description: Turn a novel chapter or story text into an AI audio drama and then a video - writes the SeedAudio 1.5 multi-voice prompt (verbatim text, roles, acting, sound design, music), and once the audio is generated turns audio + prompt into a captioned, illustrated 1080p video, cheaply - Dreamina/Seedream stills (backgrounds, transparent cut-outs, sprites) animated by HyperFrames code instead of a video model. Shows the prompt on screen (who speaks, how it is acted, the sound cues) for model reviews. Seven built-in art styles (default 铜版画纸偶剧场). Use when someone wants an audio drama or a video from a novel/story, a video for an existing audio drama / radio play, "小说转广播剧", "一键直出广播剧", "给广播剧配画面", "音频转视频", "把提示词展示出来", or asks what it costs versus a video model.
argument-hint: "[novel/story text | audio + prompt] [style]"
---

# 歸藏 audio drama skill · 广播剧配画面

The picture is built from stills, the motion from code: every layer is an image the program moves
(parallax planes, paper-puppet poses, sprites, fog drawn once on canvas), every beat is pinned to the
words by char-level alignment. ~40 stills (≈240 credits) + the audio (72) ≈ 320 for 5 minutes, against
≈6,000–19,000 for Seedance 2.5 clips (see references/assets-and-credits.md).

Read these other skills before their first command: `hyperframes`, `hyperframes-cli`, `dreamina-canvas-cli`.
`<skill>` below is this skill's folder.

## Defaults

1920×1080, 30 fps, length = the audio. Style `copperplate`. Captions + prompt labels + sound cues +
setting cards on. Frame 0 is a cover. Credit ceiling: the estimate ×3, approved by the person.

## Non-negotiable

- On-screen words come only from the script, read by `align.py`; never typed, never from the transcript.
- Characters and places are original, from the script's descriptions; prompts never name a work or artist style.
- Stills only (no video/audio generation) unless the person asks; quote before any spend; every run has
  `--credit-ceiling`; the running total lives in `tools/job-state.json`.
- Stop and ask when: the Dreamina login expired, the total would pass the ceiling, or you would delete or
  overwrite files you did not create (including another session working in the same folder).
- HyperFrames contract: picture = pure function of timeline time (seeded randomness, no timers/CSS loops).

## Steps

1. **Environment.** `bash <skill>/scripts/check_env.sh`. If `dreamina-canvas` is missing, tell the person it
   comes from the official installer at `jimeng.jianying.com/canvas-cli/install.sh` (→ `~/.local/bin`), ask once,
   then `check_env.sh --install-dreamina`. Log in via the `dreamina-canvas-cli` skill; note when it expires.
2. **One round of questions** (skip if they said no stops): style (list presets from references/styles.md),
   ceiling, output path, cover title; from text only: which part, how many voices to lock. Everything else: decide
   and record in SPEC.md.
3. **The audio prompt** (skip when they already have audio + its prompt). Write the SeedAudio 1.5 prompt from their
   text by references/prompt-writing.md: segments of ~1,100–1,250 chars at scene breaks, `prompts/段N.tpl` with
   `{{起~止}}` anchors, then `build_prompt.py fill <text>` (verbatim check). Hand off: which file to paste in 即梦
   (SeedAudio 1.5 → 全能配音), which reference voice goes in which `@音频N`; wait for the audio file. If
   `dreamina-canvas model list --type audio` ever lists SeedAudio 1.5, generate it there (quote → ceiling → run).
4. **Project.** `python3 <skill>/scripts/new_project.py init <dir> --audio <a> --script <s> --style <k>`, then `cd <dir>`.
5. **Timing first.** `python3 <skill>/scripts/align.py --transcribe` → read `timing-report.md` (line numbers,
   cues, cards). `python3 <skill>/scripts/spotcheck.py` (≥10 points) → `align.py` again. For wordless sounds
   (thuds, bells, gasps) read the RMS envelope (references/workflow.md §3). Put every beat a picture must hit into
   drama.json `anchors`; lines the picture writes/traces into `charTracks`; re-run align.py.
6. **Storyboard → SPEC.md.** Scenes at the anchor times; framing changes every 3–8 s; 8–12 inserts on concrete
   nouns/actions; ≥4 layers per moving shot; a cover for frame 0; a pose set that covers every prop state.
   Write the asset list as `tools/shots.json` and price it: `gen_images.py tools/shots.json --estimate`.
7. **Art.** `python3 <skill>/scripts/gen_images.py tools/shots.json` (definition sheets first; poses and
   close-ups i2i with refs; independent shots in parallel). Look at every image (`imgtools.py --preview`);
   fix locally (`tools/prep.json` ops: unwhite, lumakey, trim, level, loop, split, puppet, grade, tint);
   regenerate at most once. `python3 <skill>/scripts/imgtools.py tools/prep.json` → assets/img + manifest.
8. **Build.** drama.json `scenes` → `new_project.py scenes` (index.html + stubs) → `npx hyperframes check --json`.
   Then each scene: start from the nearest file in `<skill>/assets/examples/` (see references/effects.md), or
   write the effect from the heuristics there. One continuous place across scenes → a template +
   `build_from_template.py`. After each: `node tools/syntax_check.cjs`, `check --json`, `snapshot --at` its beats.
9. **Review.** Snapshot SPEC's beat list; look for tofu, captions over subjects, unreadable labels, floating feet,
   duplicated props, invisible effects, a weak first frame. Forward vs reverse snapshot diff (≤2/255 is fine).
10. **Deliver.** `npx hyperframes preview --background` (give the URL), then a detached
   `render --quality delivery --output <out>` with a log (≈15–20 min for 5 min). ffprobe duration and audio,
   mean volume equals the source, look at frames 0–5. Write REVIEW.md and report: output, images made /
   redone / skipped, credits, spot-check numbers and uncertain spans, weakest frames with paths, deviations,
   and what was not verified.

## What to read when

| Need | Read |
|---|---|
| Writing the SeedAudio 1.5 prompt from text | references/prompt-writing.md, `scripts/build_prompt.py` |
| Detail of any step, review list, delivery note | references/workflow.md |
| Choosing or adding a style | references/styles.md, assets/styles.json |
| An effect: reuse one or write a new one | references/effects.md, assets/examples/ |
| Shot counts, consistency, transparency, tiling, credits | references/assets-and-credits.md |
| Something looks wrong | references/pitfalls.md |
| Price against a video model, live | `python3 <skill>/scripts/quote_video.py --minutes 5` |
