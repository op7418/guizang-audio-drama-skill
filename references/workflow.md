# Workflow detail

The order matters: timing before pictures (shots are cut to the words), definition sheets before poses
(consistency), placeholders before effects (the contract is checked early), review before render.

## 1. Inputs and the one round of questions

Needed: the finished audio file; the prompt script that generated it (format in `scripts/align.py`'s
docstring). Optional: a style preset, a credit ceiling, the output path, a title for the cover.

Ask once, in one message, only what you cannot infer: style (list the presets, default `copperplate`),
credit ceiling (suggest 3× the estimate from step 4, never above what the person approved), output path.
If they said "no questions", take the defaults and say so in the report.

Hard rules that hold for every project:
- Every word on screen (captions, labels, cues, cards, plaques, any text drawn in a scene) is read from
  the script by a script. Never type it, never use the transcript as text (it has homophone errors).
- Characters and places are original designs from the script's own descriptions. Image prompts never
  name a work, an artist or "X 动画风格" — describe looks instead.
- Stills only; no video or audio generation unless the person asks (then quote first, see costs).

## 2. Environment

`bash scripts/check_env.sh`. Missing Dreamina CLI: tell the person the official source
(`https://jimeng.jianying.com/canvas-cli/install.sh`, installs to `~/.local/bin` plus the
`dreamina-canvas-cli` skill), ask once, then `check_env.sh --install-dreamina`. Not logged in:
follow the `dreamina-canvas-cli` skill (`auth login`, `auth wait`); note `expiresAt` — a long job can
outlive the login. Read the `hyperframes`, `hyperframes-cli` and `dreamina-canvas-cli` skills before
their first command.

## 3. Timing (tools/timing.json, timing-report.md)

1. `new_project.py init` → `align.py --transcribe` (whisper large-v3, char level, plus a 50 ms RMS
   envelope used to fix whisper's habit of stretching a token over the pause beside it).
2. Read timing-report.md. Lines with no spoken characters (gasps, laughter) are placed in the gap
   between neighbours automatically — check them.
3. `spotcheck.py` (≥10 points), then `align.py` again so the report carries the spot check.
4. Read the RMS envelope where the script promises a sound with no words (a thud, a bell, the three
   gasps): print it as an ASCII strip around the spot and take the peak, e.g.
   `' .:-=+*#%@'[int((db+60)/5)]` per 50 ms frame. Record these as numbers in the scene code with a
   comment saying they came from the envelope.
5. Add named anchors to drama.json (`{"key", "line", "needle", "edge"}`) for every beat a picture must
   hit, re-run align.py; scenes read them from `SYNC`.

## 4. Storyboard (SPEC.md in the project)

- Scenes: one per 〔转场〕 (or per place). Scene boundaries at the anchor times, not the guesses.
- Shots: change framing every 3–8 s (wide → medium → insert → back). A 5-minute piece wants roughly
  8–12 insert shots on top of the moving scenes. Insert on concrete nouns and actions in the text
  (a face when an emotion is named, the object when it is looked at, feet when steps are counted).
- Layers per moving shot: background, one or two mid planes, the character, a foreground element,
  atmosphere (fog/light/particles), a subjective layer (vignette, tint) — at least four.
- Frame 0: a complete picture (cover or the strongest still + title) held 0.5 s, then the opening.
- List every asset: key, ratio, transparent?, refs, prompt. Estimate cost (`gen_images.py --estimate`).

## 5. Art

1. Definition sheet for each recurring character (front + side, plain background) — t2i.
2. Every pose / close-up of that character: i2i with the sheet (and the nearest existing pose) as refs.
   Pose sets must cover every state the story needs, especially prop states: holding it, dropping it,
   empty-handed, reaching for it. A pose image that still holds a prop that is now on the floor reads
   as a mistake.
3. Places: background plates (16:9), then cut-out strips (21:9, transparent) for parallax planes.
   Anything that scrolls must tile — see the tiling recipe in assets-and-credits.md.
4. Sprites: small repeated things (blisters, ink blots, sparks, leaves) as one sheet of separated items,
   split locally.
5. After each download: look at it. Check style, alpha (`imgtools.py --preview`), complete subject,
   no stray text or frames. Fix locally first (unwhite, lumakey, trim, level, loop); regenerate at most once.
6. `imgtools.py tools/prep.json` → assets/img + manifest.json.

## 6. Build

1. drama.json `scenes` → `new_project.py scenes` (stubs) → `npx hyperframes check --json` passes.
2. Replace stubs one scene at a time. Start from the closest file in `assets/examples/` (copy, rename
   ids, adapt) or write a new effect following references/effects.md. Several scenes that are one
   continuous place: one template + `build_from_template.py`.
3. After every scene: `node tools/syntax_check.cjs`, `check --json`, `snapshot --at` its key beats, look.

## 7. Review, render, report

- Snapshot the beat list from SPEC.md (and at least every scene midpoint). Look for: tofu, captions over
  the subject, label readability, feet on the ground, prop continuity, effects actually visible.
- Determinism: snapshot the same times in forward and reverse order; pixel-diff. ≤ 2/255 is GPU noise.
- `npx hyperframes preview --background` and give the URL; then
  `HYPERFRAMES_RENDER_DETACHED=1 npx hyperframes render --quality delivery --output <out>` with a log;
  wait on `grep -q 'Render complete'`. 5 min of 1080p30 takes 15–20 min locally.
- ffprobe duration ≈ audio, audio stream present, mean volume equal to the source; extract the first
  5 frames and look at them.
- Report: output, what was generated / regenerated / skipped, credits, spot-check numbers and uncertain
  spans, weakest frames with paths, deviations from the storyboard, what was not verified (sound was
  measured, not heard).
