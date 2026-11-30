# Pitfalls met on the first film (and the fix)

| Symptom | Cause | Fix |
|---|---|---|
| Whole scene rotated / moved | an element id equal to the scene host id (`#s2-quill`); `querySelector` returned the host | ids never equal a host id; prefix with the scene's short id |
| Puppet drawn off-frame below its anchor | container held only `position:absolute` children → height 0 | the image inside the anchored box is `display:block` |
| Figure vanished during a push-in | its opacity was multiplied by another layer's fade | one fade per layer |
| `require is not defined` | package.json `"type":"module"` | Node helper scripts as `.cjs` |
| Caption times stuck to the next line / a word 5 s long | whisper stretches tokens over pauses | RMS-envelope onset refinement (in align.py) |
| Re-transcribing a slice gave nonsense ("请不吝点赞…") | whisper hallucinates on music-only openings | use the full char-level pass; check slices by energy |
| First word of a slice at the slice start | same | ignore a match at t = slice start; use energy |
| Gasp/laugh lines with zero length | no spoken characters to match | placed in the gap between neighbours (align.py) |
| A tile seam in the road "上下对不齐" | perspective in the strip; mirrored tiles | level + loop recipe (assets-and-credits.md) |
| Light hairline between tiles | fractional widths | whole pixels and a 2 px overlap |
| The prop appears twice | the pose image still holds it after it dropped | pose set without the prop; swap on the drop frame |
| Frame 0 blank / white | opening on a flash | cover frame for 0.5 s |
| Tower invisible | dark silhouette on the dark top of the sky plate | move the sky so its light band sits behind the skyline |
| Actors washed out at the end | haze layers at full fog over the actors | reduce near haze once the action is close and low |
| Contrast warnings on light paper | small light text | dark plate behind labels and the footer |
| Another agent writing the same folder | two sessions on one project | stop and ask; never overwrite what you did not create |
| `t2i accepts only Text canvas references` | image refs in t2i | i2i whenever refs are images |
| Login expires mid-job | Dreamina OAuth has an `expiresAt` | check it at the start; stop and ask when it lapses |
