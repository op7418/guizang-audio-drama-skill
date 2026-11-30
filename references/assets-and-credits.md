# Assets, consistency, credits

## Shot list density (5-minute piece, measured on the first film and its review)

| Kind | How many | Ratio | Notes |
|---|---|---|---|
| Character definition sheet | 1 per recurring character | 3:2 | front + side, plain background; every later image of them refs it |
| Character poses (cut-out) | 4–8 per main character | 3:4 / 1:1 / 3:2 | cover every prop state: holding, dropping, empty-handed, reaching, down |
| Close-ups / inserts (plates) | 8–12 | 16:9 | faces at named emotions, objects when looked at, feet on counted steps |
| Background plates | 1 per scene + variants | 16:9 | |
| Parallax strips (cut-out) | 2–3 per moving scene | 21:9 | far silhouettes, mid façades (two variants to alternate), ground |
| Foreground props (cut-out) | 2–4 | 9:16 / 21:9 | lamp posts, crates, branches; pass faster than the world |
| Sprite sheets | 1–3 | 21:9 | blisters, ink blots, leaves; "N 个互相分开的…横向排开，彼此留很大空隙" |
| Cover | 1 | 16:9 | i2i with the main character, the antagonist/object and the place as refs |

The first film used 41 good stills (+1 failed): 20 in the first pass, 21 after review. The review's
complaints were exactly what the first pass lacked: few layers, no inserts, a prop duplicated by a pose
image, a visible tile seam, and a blank first frame. Plan for those up front.

## Consistency

- i2i with `--ref node:<id>` of the sheet plus the closest existing image; list refs in shots.json.
- Repeat the same physical description words in every prompt of a character; add "服装…与参考图完全一致".
- Never ask the model for text in images; the style lock already says so.

## Transparency

- seedream t2i: asking for "透明背景的PNG…" returns real alpha (check: alpha min 0).
- i2i usually returns an opaque white/paper background → `unwhite` (flood fill from the border; raise or lower
  the threshold until no holes appear in light parts of the subject).
- Silhouettes printed on paper → `lumakey`. Paid cutout (`node cutout image`) only as a last resort.

## Tiling strips that scroll

1. Ask for a frontal view: "正面平视…横带…从最左到最右高度一致…没有消失点…左右两端可以首尾无缝拼接".
   The model still adds perspective, so:
2. `unwhite` → crop to the stretch where the kerb/edge thickness is even → `level` (top edge to a level line)
   → `loop` 300 (tail cross-fades into head). Result tiles end to end.
3. Different strips side by side (two façade rows): give each later tile a CSS mask fade of ~110 px over the
   previous one (`--fade` in the street template).
Tried and failed: rolling the strip by half and asking i2i to mend the middle seam — the model kept the seam.

## Credits (quoted 2026-11-30 with `node quote`; re-quote, prices change)

| Item | Quote |
|---|---|
| Seedream 5.5 still, 2K, count 1 | 6 |
| The 5-minute audio drama itself (SeedAudio 1.5, one take) | 72 |
| Seedance 2.5 video, 720p, 5 s / 10 s | 100 / 200 (20 per second) |
| Seedance 2.5 video, 1080p, 5 s / 10 s | 320 / 640 (64 per second) |

For a 5-minute film, no re-rolls: ~40 stills ≈ 240 + the audio 72 ≈ 312 (the first film: 252 + 72 = 324);
Seedance 2.5 at 720p ≈ 6,000, at 1080p ≈ 19,200 with its own sound (clip length does not change the total,
price is linear in seconds); add the 72 if the drama audio is also used as its reference.
`scripts/quote_video.py --audio-credits 72` re-prices it live.

Spending rules: estimate first, the person approves a ceiling, every run carries `--credit-ceiling`, the job
total lives in tools/job-state.json and the generator stops before passing it. Expired login, a quote above
the ceiling, or needing to delete/overwrite someone else's files → stop and ask.
