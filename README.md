# 歸藏 audio drama skill

**广播剧做好了，画面也该有了。**

[![GitHub stars](https://img.shields.io/github/stars/op7418/guizang-audio-drama-skill?style=flat-square)](https://github.com/op7418/guizang-audio-drama-skill/stargazers)
[![License](https://img.shields.io/github/license/op7418/guizang-audio-drama-skill?style=flat-square)](LICENSE)
![Agent Skill](https://img.shields.io/badge/Agent-Skill-252525?style=flat-square)
![Claude Code](https://img.shields.io/badge/Claude-Code-D97757?style=flat-square)
![Codex](https://img.shields.io/badge/Codex-supported-252525?style=flat-square)
![Devin](https://img.shields.io/badge/Devin-supported-252525?style=flat-square)
[![即梦 CLI](https://img.shields.io/badge/%E5%8D%B3%E6%A2%A6-CLI-1F6FEB?style=flat-square)](https://jimeng.jianying.com/ai-tool/install)

把一段小说或故事文本交给 AI，它先帮你写好 SeedAudio 1.5 的多人广播剧提示词；你用即梦生成音频后发回给它，它再做成一支带插画、带完整字幕、还把提示词“演”给观众看的 1080p 视频。

手里已经有广播剧音频和它的提示词，也可以直接从做视频这一步开始。

我在测评 SeedAudio 1.5 时想证明一件事：**提示词怎么写，声音就怎么出来。** 所以画面里不只有字幕，还有每句话是谁在读、怎么演，以及此刻的音效指示。做完发现这套流程能复用，就整理成了这个 skill。

最大的特点是便宜：**只用即梦的图像模型出静态图，所有运动和特效都由代码完成，不调用视频模型。** 一支 5 分钟的成片，出图加音频一共 324 积分；同样的长度用 Seedance 2.5 直接生成要 6,000–19,200 积分。

![歸藏 audio drama skill：首帧封面](assets/readme/hero.jpg)

<!-- 在这里粘贴上传到 GitHub 后的演示视频附件地址。演示视频不随 skill 安装包分发。 -->

## 30 秒开始

在终端安装：

```bash
npx skills add https://github.com/op7418/guizang-audio-drama-skill --skill guizang-audio-drama-skill
```

然后对支持 skill 的 AI 工具说：

> 用 guizang-audio-drama-skill，把 `小说.txt` 第三章做成广播剧视频。先帮我写 SeedAudio 1.5 的提示词，我生成音频后发给你，再做成视频。默认铜版画风格，积分上限 600，做完渲染到 `成片.mp4`。

已经有音频的话：

> 用 guizang-audio-drama-skill，把 `广播剧.mp3` 配成一支视频，生成它的提示词在 `提示词.txt`。

也可以直接把仓库地址发给它：

> 帮我安装这个 skill：https://github.com/op7418/guizang-audio-drama-skill ，然后用它给我这段广播剧做视频。

首次使用会检查 Node.js、FFmpeg、Python（Pillow）、whisper、HyperFrames 和即梦 CLI。缺即梦 CLI 时，会先说明来源（即梦官方安装脚本）和安装位置，经你同意再装；登录走即梦官方授权页。

## 它能帮你做什么？

| 你手里的东西 | 它会怎么处理 |
| --- | --- |
| 一段小说或故事文本 | 写好 SeedAudio 1.5 提示词：旁白和角色分工、演绎指示、音效和环境声、配乐变化，按场景切成每段 5 分钟左右；原文由脚本逐字填入并校验，一个字都不会改 |
| 一段多人广播剧音频 | 字级转写取时间，再用音量包络修正停顿，让字幕、动作和音效指示都落在对的那一帧 |
| 生成它的提示词脚本 | 解析出每句台词、角色、演绎指示、音效/环境声/转场指示，以及角色音色、声场、配乐的设定 |
| 提示词里的人物描写 | 先出定妆图，再用图生图垫图出各种姿态和特写，同一个人物从头到尾长得一样 |
| 一个故事 | 拆成场景和镜头：每 3–8 秒换一次景别，在关键名词和动作上切特写，首帧是一张完整的封面 |
| 一张张静态图 | 代码让它们动起来：视差布景、提线纸偶走路、道具落地弹跳、雾越来越浓、羽毛笔一字一字写下 |
| 想在测评里展示提示词 | 每句字幕上方显示角色牌和演绎指示，左上角打字机式弹出音效指示，右上角在合适时机放出设定卡 |

画面里出现的每一个字都由脚本从提示词文件里读出来，不手打、不用转写结果（转写有错字）。

![提示词展示：角色牌、演绎指示、音效指示和字幕](assets/readme/prompt-on-screen.jpg)

## 7 种画风，默认铜版画纸偶剧场

第一次制作时，AI 会问你用哪种。说过的选择会沿用。

| 风格 | 适合什么故事 |
| --- | --- |
| **铜版画纸偶剧场 `copperplate`** · 默认 | 年代剧、悬疑、恐怖、雾都。细密排线，角色像剪下来的纸偶，带一圈纸白边 |
| **水墨皮影 `ink-shadow`** | 武侠、民间故事、神话 |
| **彩色剪纸 `papercut`** | 童话、寓言、轻喜剧 |
| **明亮绘本 `storybook-cel`** | 日常、恋爱、歌曲 |
| **黑白网点漫画 `noir-manga`** | 惊悚、动作、科幻 |
| **表现主义木刻 `woodcut`** | 悲剧、战争、社会题材 |
| **厚涂油画 `oil-storybook`** | 文学剧、历史剧 |

每种风格自带一句统一的“风格锁定语”（每张图的提示词末尾都会加上），以及纸偶描边、投影和字幕配色。想要自己的风格，照同样的格式加一条就行。

## 积分对比：静态图方案 vs 直接用视频模型

![5 分钟视频的积分对比](assets/readme/credits.jpg)

按不抽卡、每次只出一张图或一段视频来算（2026-11-30 在即梦上实时报价，价格会变）：

| 方案 | 合计 |
| --- | --- |
| 静态图 + 代码动画（演示片实际：出图 252 + 音频 72） | **324** |
| Seedance 2.5，720p（5 秒或 10 秒一段，按秒计价） | 6,000 |
| Seedance 2.5，1080p | 19,200 |

skill 里带了一个比价脚本，会用你账号的实时报价重新算一遍。

## 从文本到成片

1. **查环境。** 缺什么补什么；即梦 CLI 经你同意后用官方脚本安装。
2. **写音频提示词。** 从你的文本写出 SeedAudio 1.5 提示词，告诉你粘贴哪个文件、参考音频放在哪个位置；你在即梦里生成音频后发回来。等即梦 CLI 支持 SeedAudio 1.5，这一步也会自动完成。
3. **先定时间。** 转写、对齐、抽查至少 10 个点，并把每个画面需要卡住的地方记成同步锚点。
4. **写分镜。** 场景、镜头、插入特写、每个镜头至少 4 层（背景、中景、人物、前景、氛围）、首帧封面，列出全部素材并预估积分。
5. **出图。** 定妆图优先，姿态和特写垫图生成，互不依赖的图并行出；每张都看一遍，能本地修的就不重出（去白底、拉平、首尾相接、拆分精灵图、加纸偶描边）。
6. **搭场景。** 先用占位场景跑通检查，再逐场写真实画面；已经做过的效果直接改用，没做过的按规则让 AI 自己写。
7. **审片。** 按分镜里的关键时间点截图，检查缺字、遮挡、脚底悬空、道具重复、特效看不见；同一时间点正序倒序各截一次，结果必须一致。
8. **渲染交付。** 先给你一个可以在浏览器里看和改的预览，再渲染成片，核对时长、音轨和前 5 帧。

![演示片里的几个镜头](assets/readme/frames.jpg)

## 已经做好、可以直接复用的效果

- 首帧封面被强光吞没后接入开场
- 水面光纹、光幕、远处雾带、前景水波
- 水下一排手臂各自抓挠，再慢慢停下
- 远处剪影踏水走近，过渡成有细节的纸偶
- 切到伤口特写，脓泡一个接一个鼓起、破掉
- 羽毛笔按台词的每一个字书写，停顿时抬笔；盖章溅出墨点
- 句号墨点扩大吞没画面，裂开一道光进入下一场
- 多层视差街道：楼房两种立面交替、路面首尾无缝相接、前景路灯和木箱掠过
- 走路循环（步频变化不跳帧）、换姿态时的预备和回弹、踉跄
- 纸袋滞空、下坠、压扁、弹起、歪倒，再被一下一下拖回怀里
- 巷口阴影里的眼睛转向他，说到“狼”时拉长成兽瞳
- 一个“雾量”参数同时驱动雾层、远近景被吞没的程度、去饱和和镜头远近
- 插入特写镜头系统：火腿、钟楼、皮靴、发烧的脸、贴地的脸……
- 主观视角：内心独白暖调、随呼吸收缩的暗角、头部热晕、重影

没做过的效果，AI 会按 skill 里的规则现写（画面必须是时间的纯函数，随机都带种子），并附了一批可以直接拿来做的点子：雨、雪、落叶、光柱里的灰尘、闪电、心跳、纸张燃烧转场、墨水晕开转场、翻页……

## 最后会拿到什么？

- 一支可以发布的 **1080p MP4**，音轨就是你原来的音频，不重新编码原文件。
- 一个可以继续修改、重新渲染的 **HyperFrames 视频工程**。
- 字幕对齐报告（每句起止时间、抽查结果、哪些时间段不太准）。
- 出图记录（每张图的画布节点、用了哪些参考图、花了多少积分）。
- 一份审片记录：哪些已经验证，哪些还没验证（比如声音只测了响度，没有人听过）。

## 安装与更新

### 用 skills CLI 安装

```bash
npx skills add https://github.com/op7418/guizang-audio-drama-skill --skill guizang-audio-drama-skill
```

### 手动安装

**Codex：**

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/op7418/guizang-audio-drama-skill.git \
  ~/.agents/skills/guizang-audio-drama-skill
```

**Claude Code：**

```bash
mkdir -p ~/.claude/skills
git clone https://github.com/op7418/guizang-audio-drama-skill.git \
  ~/.claude/skills/guizang-audio-drama-skill
```

**Devin：**

```bash
mkdir -p ~/.config/devin/skills
git clone https://github.com/op7418/guizang-audio-drama-skill.git \
  ~/.config/devin/skills/guizang-audio-drama-skill
```

重新打开会话，让工具读取新安装的 skill。手动 clone 且没有本地修改时，在安装目录里运行 `git pull --ff-only` 更新。

## 需要什么环境？

| 依赖 | 用途 |
| --- | --- |
| Node.js ≥ 22 | 运行 HyperFrames（`npx hyperframes`）检查、截图、预览和渲染 |
| Python ≥ 3.9 + Pillow | 对齐、出图调度、本地修图脚本 |
| FFmpeg / ffprobe | 音频切片、音量包络、成片检查 |
| whisper.cpp（`whisper-cli`）+ `ggml-large-v3.bin` | 字级转写，只用来取时间 |
| 即梦画布 CLI（`dreamina-canvas`）和即梦账号 | 用 Seedream 出图，会消耗你账号的积分 |
| 中文字体 | 字幕用本机字体（macOS 自带宋体和冬青黑体） |

所有出图都先报价、按你批准的积分上限执行，累计花费记在工程里；预计超出上限时会停下来问你。

## 仓库里有什么？

```text
LICENSE                  GNU AGPL-3.0
COMMERCIAL_LICENSING.md  单独商业授权的合作入口
SKILL.md                 工作流、硬约束和工具入口
agents/                  Codex 的展示信息
references/              音频提示词写法、详细流程、画风、效果清单与写法、素材与积分、踩坑记录
scripts/                 环境检查、写音频提示词（逐字校验）、建工程、对齐、抽查、出图、修图、模板构建、比价
assets/styles.json       7 种画风的风格锁定语、纸偶参数和字幕配色
assets/examples/         演示片的三个场景，作为可改写的效果参考实现
assets/captions.tpl.html 字幕、提示词标签、音效指示、设定卡的模板
assets/readme/           本页使用的演示片画面
tests/                   脚本的回归测试
```

维护这个 skill 时可以运行：

```bash
python3 -m unittest discover -s tests
```

## 常见问题

**提示词要自己写吗？**

不用。给它小说或故事文本，它会按 SeedAudio 1.5 的写法生成提示词，原文用锚点从你的文件里逐字填进去，再校验有没有漏字、重字。你也可以自己写，格式如下。

**提示词脚本要什么格式？**

正文放在 `===正文开始===` 和 `===正文结束===` 之间，每行一条：`【角色｜演绎指示】原文` 是台词，`〔音效：……〕` 这类是声音指示。正文之前可以有 `【角色与音色】`、`【声场与环境设计】`、`【配乐】` 三节，会做成设定卡。像 `“0-08”读作“零杠零八”` 这样的读法说明会被自动识别。

**一定要是 SeedAudio 生成的吗？**

不一定。任何能和脚本逐句对上的音频都可以，真人录的广播剧也行。

**是让模型直接生成视频吗？**

不是。图像模型只出静态图，画面的运动全部由代码完成，所以能继续改时间、镜头和特效，再重新渲染。

**改编有版权的小说可以吗？**

人物和场景都按提示词里的文字描述做原创设计，出图提示词里不写作品名、不模仿已有的动画或插画形象。但故事和文字本身的版权仍然属于原作者，公开发布前请自己确认授权。

## 反馈与改进

欢迎在 [Issues](https://github.com/op7418/guizang-audio-drama-skill/issues) 分享作品、问题和改进建议。反馈时最好带上使用的 AI 工具、画风、失败的阶段，以及脱敏后的日志或画面。

如果你还想让 AI 做软件宣传片，可以看看 [歸藏 product video skill](https://github.com/op7418/guizang-product-video-skill)。

## License

GNU AGPL-3.0 © 2026 [op7418](https://github.com/op7418)

本仓库的工作流、文档、脚本、模板和演示画面采用 **GNU AGPL-3.0**，完整条款见 [LICENSE](LICENSE)。

- 复制或分发时保留版权、许可证和相关声明；发布修改版时说明修改内容。
- 分发修改版或衍生程序时，遵守 AGPL-3.0 对许可和对应源码的要求；修改后的程序支持远程网络交互时，应按第 13 条提供对应源码。
- AGPL-3.0 允许商业使用和收费分发；收费不会免除适用的许可证与源码提供义务。

用这个 skill 做出来的视频不会因此自动成为 AGPL 作品；其中的音频、原著文字和第三方素材依各自的授权使用。即梦、Seedream、SeedAudio、HyperFrames 等服务和工具按各自的条款使用。

如需闭源集成、白标、平台内置等单独授权，请参阅 [商业授权合作说明](COMMERCIAL_LICENSING.md)。
