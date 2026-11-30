# Writing the SeedAudio 1.5 prompt from text

The person gives a novel chapter, a story or any script. You write the audio-drama prompt; they generate the
audio in 即梦 (SeedAudio 1.5 → 全能配音) and hand the file back. SeedAudio 1.5 is not in the dreamina-canvas CLI
yet (check `dreamina-canvas model list --type audio`); when it appears, generate the audio there instead, with the
usual quote → ceiling → run.

## Limits that shape the plan

- One generation: up to 6 minutes; prompt up to 10,000 characters; up to 6 reference voices (`@音频1`…), each 2–30 s.
- Density measured on the first film: about **215 characters of original text per minute** with sound design
  between lines (1085 chars → 5:00). Plan ~1,100–1,250 chars per segment; never more than ~1,300.
- Cut segments at scene changes, never inside a conversation. Start and end each segment with 2 s of ambience only,
  so segments cross-fade (`ffmpeg … acrossfade=d=1.5`).
- Voices that span segments must be locked with reference audio (`@音频N`): generate a 15–25 s sample for each first
  (全能配音, dry, no music, no reverb), keep the one the person likes, use the same set in every segment.

## Structure (copy this order; it is what the model followed)

1. **One opening sentence**: length, language, "多人广播剧", stereo, what the segment contains (scenes), and that
   narration, acting, ambience, foley and music are all generated together.
2. **【总体要求】** numbered:
   1. Between `===正文开始===` and `===正文结束===` is the script; 【】 says who reads and how, 〔〕 is sound design;
      neither is read aloud; everything else is original text, read verbatim — no additions, cuts, rewording or reordering.
   2. Readings: every code, number, symbol or foreign name that has one right reading (“0-08”读作“零杠零八”;
      “55%”读作“百分之五十五”). The caption pipeline parses these sentences, keep the form `“X”读作“Y”`.
   3. Mix: voices always in front; ambience, foley and music duck while someone speaks and rise in the gaps; tight
      hand-offs, no mechanical equal pauses.
   4. Space: the narrator dry, close and centred; characters inside their scene's room with its reverb and distance.
   5. Inner monologue: close to the ear, breathy, quieter than spoken lines, a light head-reverb — clearly different.
3. **【角色与音色】** one line per role: `名字：@音频N 的音色。` + age, gender, timbre, habits, and how they change
   across this segment. Non-human speakers get a described voice and placement ("没有固定方位，带轻微金属质感回声").
4. **【声场与环境设计】** one line per scene (`第一场，地点：…`), plus any long process the scene goes through
   ("雾变浓的处理：远处的声音逐渐发闷…自己的呼吸心跳越来越近").
5. **【配乐】** per scene, and changes pinned to a phrase of the text ("在“雾气浓了不少”之后手风琴逐渐走调…").
6. **正文** between the markers, one item per line:
   - `【角色｜演绎指示】原文` — direction from the text's own description, never invented; omit `｜…` when none.
   - `〔音效：…〕` `〔环境声：…〕` `〔转场：…〕` `〔开头：…〕` `〔结尾：…〕` — only sounds the text makes happen; say when:
     `与上一句同步` / `与上一句同时` (starts with that line), `在句尾` (lands at its end), otherwise in the gap after it.
   - Quotation marks inside the original stay as they are.

## Choices to make (and to tell the person)

- Narration outside quotes, including "他说" tags → 旁白. Quoted speech → the role. Unquoted thoughts → the role as
  inner monologue, the tag half stays with 旁白.
- Onomatopoeia that is a body sound (喘息, 咳嗽) → the role performs it (`【老科勒｜不是念字，而是三声艰难的喘息】荷，荷，荷，`);
  a narrated word like 扑通 stays narrated and gets a matching 〔音效〕.
- Scene separator lines (……) are not read: drop them and put a 〔转场：…〕 there.
- Unclear speaker → ask, or mark and decide with the person.

## Verbatim guarantee

Do not type the original text into the prompt. Write `prompts/段1.tpl` with anchors in its place:
`【旁白｜压低，缓慢】{{因斯·赞格威尔消失~最深沉的黑暗。}}` (first few chars ~ last few chars of the stretch), then

    python3 <skill>/scripts/build_prompt.py fill <novel.txt> [--from 第N章 --to 第N+1章] [--skip ……]

It writes `prompts/段1.txt` (the prompt to paste), reports chars / estimated minutes / prompt length per segment,
and fails if the segments skip or repeat any text. For a prompt written another way, `build_prompt.py check` strips
the tags and compares with the source.

## Hand-off message to the person (fill in)

- Which file to paste (`prompts/段1.txt`), the mode (即梦 → 音频生成 → SeedAudio 1.5 → 全能配音), which reference
  audio goes in which `@音频N` slot.
- Expected length, and to send back the downloaded audio file (and say if they re-rolled: it changes the cost).
- Then continue at the project step with that audio and this prompt as the script.
