# Style presets

Machine-readable in `assets/styles.json` (style-lock sentence appended to every image prompt, cut-out rim and
shadow used by `imgtools.py puppet`, caption palette used by `new_project.py init`). Pick one per film and keep
the lock sentence identical on every image. A person's own style: write a new preset entry the same shape.

| Key | Look | Suits | Motion character | Caption plate |
|---|---|---|---|---|
| `copperplate` (default) | Victorian etching, cross-hatching, aged paper; coal black, iron grey, sickly yellow, a little dark red | period drama, horror, fog, cities | paper puppets: anticipation, a quick swap, overshoot; jointed, not smooth | dark ink bar, bone text, letterpress role chip |
| `ink-shadow` | shadow-puppet leather cut-outs on xuan paper, ink washes, vermilion/indigo | wuxia, folklore, myth | rod-puppet swings from the joints, backlit flicker | warm dark bar, rice-paper card |
| `papercut` | layered coloured card, torn fibre edges, soft drop shadows | children's stories, comedy, fables | pop-up planes, slides on card hinges | dark navy bar, cream card |
| `storybook-cel` | bright warm illustration, clean lines, lots of props and lamps, bokeh foreground | slice of life, romance, songs | squash-and-stretch, bounces, hearts/sparkles | violet bar, white card |
| `noir-manga` | black-and-white ink, screentone, speed lines | thriller, action, sci-fi | hard cuts, speed lines, impact frames | black bar, white card, one accent colour |
| `woodcut` | expressionist woodcut, gouged lines, one red | tragedy, war, social drama | heavy, slow, tilted camera | black bar, paper card |
| `oil-storybook` | classical impasto, chiaroscuro, warm key light | literary drama, history | slow push-ins, candle flicker, dust in light | brown bar, cream card |

Per style, also decide (write it into SPEC.md):
- palette limits per scene (the copperplate film kept its first scene to black, grey-blue and bone);
- what the atmosphere layer is (fog, dust motes, rain, petals, smoke);
- the colour of the "inner voice" tint and the heat/pain accent;
- caption fonts: Chinese needs local fonts via `@font-face local()`; macOS has `Songti SC` and
  `Hiragino Sans GB`, often no `PingFang SC` — check, then confirm in a snapshot that nothing renders as tofu.
