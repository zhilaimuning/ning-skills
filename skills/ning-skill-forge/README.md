# ning-skill-forge

> 本文件不被 SKILL.md 引用，运行时不进上下文，成本为 0。
> 用途：出问题或要改进时读它。**改本 skill 前先读第 4 节「已否决的方案」。**

## 主要作用

把「创建、内化、改造 Agent Skill」这三件事固定成同一套家规，使任何一个 skill 交付时都必然带有：英文 `SKILL.md`、中文 `SKILL.zh.md`、记录决策与否决理由的 `README.md`，且能通过同一个校验脚本。

判据（可证伪）：新建或改造后的 skill，跑 `scripts/01_01_01_技能规范校验_260823.py` 必须零 FAIL。

## 主要应用场景

- **新建**：「我每次都要做 xx 这套流程，做成 skill 吧」→ 先逼出边界，判 A/B/C 类型，按类型裁剪骨架，生成三件套
- **内化**：「别人这个 skill 不错，但要按我的习惯改」→ 逐项过 13 条家规冲突表，补齐三件套，记录来源与许可证
- **改造**：「这个 skill 老是不触发 / 产出不对」→ 先读 README 的否决记录，按故障分诊表定位是触发词问题还是流程问题

**不适用**：直接执行某个已有 skill 的业务任务（那是那个 skill 自己的事）、写普通脚本、写普通文档、关于 skill 机制的纯知识问答。

## 实现流程框架

```
用户请求
   │
   ├─ 判断模式 ──┬── 新建 ──► 归根(问1个边界问题) ──► 判A/B/C ──► 裁剪骨架
   │             │                                                    │
   │             ├── 内化 ──► 读全部文件 ──► 过13条冲突表 ──────────┤
   │             │                                                    │
   │             └── 改造 ──► 读README否决记录 ──► 故障分诊 ────────┤
   │                                                                  │
   │                                                                  ▼
   │                                              写 SKILL.zh.md（中文源）
   │                                                        │
   │                                                        ▼
   │                                              生成 SKILL.md（英文产物）
   │                                                        │
   │                                                        ▼
   │                                              写/追加 README.md
   │                                                        │
   │                                                        ▼
   └───────────────────────────────────────────► 跑校验脚本 ──► 零FAIL才交付
```

## 1 目录结构

```
ning-skill-forge/
├── SKILL.md                              英文入口，只放三模式路由 + 铁律，重资料全下沉
├── SKILL.zh.md                           中文源，★ 唯一手改入口
├── README.md                             本文件
├── references/
│   ├── skill-anatomy.md                  三级加载机制、A/B/C 判定表、各目录职责、反模式清单
│   ├── trigger-writing.md                description 四段式、触发词写法、冲突区、故障诊断表
│   ├── adopt-checklist.md                内化他人 skill 的 13 条家规冲突表与来源记录要求
│   └── quality-bar.md                    七条交付标准：Onboarding/Token/程序化/弱模型/跨平台/README/主观评估
├── templates/
│   ├── SKILL.md.tmpl                     英文入口骨架
│   ├── SKILL.zh.md.tmpl                  中文源骨架
│   └── README.md.tmpl                    本 README 的结构模板（八个必需章节）
├── scripts/
│   └── 01_01_01_技能规范校验_260823.py   14 项断言，三级回退定位，退出码 0/1，可挂 CI
└── evals/
    └── evals.json                        7 条用例：4 正例（三模式）+ 3 反例（近邻误触发）
```

**规则源在哪**：`SKILL.zh.md`。英文 `SKILL.md` 是它的译本，`references/` 是它的展开。改规则只改 `SKILL.zh.md`，改完让 AI 同步英文版。规则写两份必然漂移，这是本 skill 结构上的核心约束。

## 2 创建信息

- 创建日期：2026-08-23
- 类型：**A 规范型**。判定理由：产出物（一个 skill 目录）的合规性可以用代码断言——name 是否等于目录名、三件套是否齐全、README 章节是否完整、中英标题数是否一致，全部是确定性判断，因此必须配校验脚本
- 来源：自建。设计借鉴了三处公开材料的思路，**未复制任何文件**，逐条对应见第 7 节：
  - 触发词需在保留集上排名 → `references/trigger-writing.md` 与 evals 反例用例［1］
  - 归根：先找真实问题再定形态 → SKILL.md §2.1 的单一边界问题［2］
  - 三级加载与骨架分层 → `references/skill-anatomy.md` §1［3］［4］
- 前置事件：同日先将三个自建 skill 由 `mn-` 前缀统一改名为 `ning-`（commit `0f51196`）

## 3 与 AI 的关键问答记录

**Q：SKILL.md 用英文还是中文？**
A：英文。触发词匹配与 frontmatter 常驻上下文都走这份，英文对模型的路由准确率更高。影响：确立「英文是产物」这一方向，且不可反转。

**Q：中文版叫什么名字？**
A：`SKILL.zh.md`。曾考虑按 AGENTS.md §4 命名为 `01_01_01_技能框架中文版_260823.md`，否决——见第 4 节。影响：需要往 §4 豁免清单加一条。

**Q：中英两份都能手改吗？**
A：不能。两份都可手改必然漂移，且漂移后无法判断哪份是对的。定为「中文是唯一手改入口，英文由中文生成」。影响：SKILL.md 正文首行强制标注 `Generated from SKILL.zh.md`，校验脚本第 7、9 项就是查这件事。

**Q：README 里除了变更记录还要记什么？**
A：加一节「已否决的方案 + 理由」。变更记录 git log 已有，真正会丢的是「试过什么、为什么放弃」——没有它，同一个被否过的方案会被反复提出来。影响：成为 README 模板的必需章节，校验脚本会检查它是否存在。

**Q：每个 skill 单独做 git 版本控制？**
A：否决——见第 4 节。改用 `git log -- skills/<name>/` 加 commit message 前缀 `skill(<name>):`。影响：写进 SKILL.md §5 交付流程。

**Q：目录结构要不要写进 README？**
A：要，且要标注每个文件负责什么、规则源在哪一个文件。影响：成为 README 模板的第 1 节，是八个必需章节之一。

## 4 已否决的方案

> **本节是本文件最有价值的部分。** git log 记得住改了什么，记不住试过什么、为什么放弃。

| 方案 | 否决理由 | 日期 |
|---|---|---|
| 每个 skill 建独立 git 仓库 | 外层仓库已跟踪 `skills/` 全部 674 个文件，嵌套仓库会变成 embedded repository，外层只记空指针、内容不进版本库（`punk-ip-article-illustrations` 已实际触发该警告）；且云盘会同步 `.git` 本身，双机同时写有损坏风险。`git log -- <path>` 能给出同等的独立历史 | 260823 |
| 中文版按 §4 命名为 `01_01_01_技能框架中文版_260823.md` | 一是断了与 `SKILL.md` 的视觉配对，二是该文件每次改 SKILL.md 都要动，日期后缀永远是过期的 | 260823 |
| skill 名用 `ning-skills-creater` | `creater` 拼写应为 `creator`；`skills` 应为单数以对齐既有 `nature-figure`、`punk-cover` 惯例；且 `creator` 只覆盖三分之一职能，漏掉内化与改造 | 260823 |
| 把设计初衷、变更史写进 SKILL.md | SKILL.md 触发后整份读入，每次都要付一遍 token，还会稀释模型对当前任务的注意力。README 不被引用，运行时成本恒为 0 | 260823 |
| 校验脚本用 PyYAML 解析 frontmatter | 增加跨机依赖（双电脑环境需各自安装）。frontmatter 结构固定，手写 20 行解析足够 | 260823 |
| 骨架统一六目录，所有 skill 一致 | C 类（只被别的 skill 读）不需要 scripts/evals，造空目录只会给人「结构完整」的错觉，且无人会补。改为 A/B/C 分档裁剪 | 260823 |
| 一并把 `00_00_配套说明_YYMMDD.md` 迁成 README | 属于本次请求范围外的改动。等下次动那两个 skill 时用「改造」模式一并处理 | 260823 |

## 5 变更记录

| 日期 | 改了什么 | 为什么 |
|---|---|---|
| 2026-08-23 | 创建。三模式路由 + A/B/C 分档 + 强制三件套 + 11 项校验 + 7 条 evals | 需要一套固定家规，使自建与内化的 skill 结构一致、可校验 |
| 2026-08-24 | 新增 `references/quality-bar.md` 七条交付标准；SKILL 增设 §5 交付前自检 | 采纳［6］的清单。原框架只管「结构对不对」，不管「好不好用」 |
| 2026-08-24 | 校验脚本改三级回退定位，找不到目录时打印用法而非 traceback；修正崩溃时退出码错报为 0 | 实测装到非标准目录会崩溃且 CI 会误判通过，属七条标准第 1 条 Onboarding 断点 |
| 2026-08-24 | 校验新增 3 项：正文行数上限 500、硬编码盘符、模糊措辞 | 把七条标准中可机械化的部分变成断言（第 2、4、5 条） |
| 2026-08-24 | `adopt-checklist.md` 13 条出处列改写为「你的 X（作者处：AGENTS.md §N）」 | 公开后别人没有作者的 AGENTS.md，原写法对其无意义 |
| 2026-08-24 | 修盘符检查误伤 `https://`（`s:/` 被当成盘符）；`quality-bar.md` 跨平台反例改用占位写法 | 发布替换会把反例里的真实路径也替掉，导致「不兼容写法」一栏失去意义 |

## 6 待修改调整

- [ ] `AGENTS.md` §4 豁免清单尚未加入 `SKILL.zh.md` 与 `*.tmpl`。未加之前，这两类文件在字面上违反 §4 命名规则
- [ ] 现有 `ning-research-plot-standard`、`ning-session-digest` 用的是 `00_00_配套说明_YYMMDD.md`，与 README 职能重叠，尚未迁移
- [ ] 现有全部 skill 均无 `SKILL.zh.md`，跑全量校验会大面积 FAIL。这是预期结果，不是脚本的问题；迁移节奏由使用者定
- [x] ~~装到非标准目录会崩溃~~ 已于 260824 修复，三种布局实测通过
- [ ] `quality-bar.md` 因自身举例含盘符，会触发第 13 项 WARN。属自指噪声，暂不处理
- [ ] 七条标准中第 1、3、6、7 条无法机械化，仍靠人工过清单。第 7 条（主观评估）尤其弱，目前只做到「结构可断言 + 固定输入人工对照」
- [ ] 校验脚本第 9 项「中英二级标题数一致」只是同步性的弱校验，标题数相同但内容漂移检查不出来。若日后成为实际问题，考虑加标题文本的逐条对照
- [ ] 校验脚本第 8 项英文度阈值定为 CJK 占比 15%，是拍脑袋定的。样本积累后再校准
- [ ] evals.json 目前只是用例清单，没有自动跑评的机制。是否要做，看后续是否真的会频繁改触发词

## 7 参考来源

> 按学术引用规范标注。凡本 skill 借鉴了外部思路的，一律在此列出可核查的地址；
> **借鉴思路 ≠ 复制文件**——本 skill 未包含任何来自下列来源的代码或文本。

［1］yaojingang. *yao-meta-skill: A rigorous engineering system for authoring, evaluating, packaging and governing reusable agent skills*. GitHub, MIT License.
　　https://github.com/yaojingang/yao-meta-skill
　　**借鉴点**：description 需在 dev / 盲测保留集 / 对抗集上排名，以对抗「该触发不触发、不该触发乱触发」。
　　**落到本 skill**：`references/trigger-writing.md` §5 冲突检查、§6 诊断表；`evals/evals.json` 中 id 5–7 三条反例用例。
　　**未采纳**：Skill IR 与多平台编译器（本仓库只服务 Claude Code + Codex 两个入口，编译层收益不足以抵消维护成本）。

［2］gnipbao. *dao-skill: Skill 元设计器*. GitHub.
　　https://github.com/gnipbao/dao-skill
　　**借鉴点**：「归根」阶段——先从模糊需求逼出真实问题，再决定实现形态。
　　**落到本 skill**：SKILL.md §2.1 的单一边界问题「这个 skill 在什么情况下**不该**被触发？」。
　　**未采纳**：道→一→二→三→器→万物的六段式递进（阶段过多，单人使用场景下走不完就会被跳过）。

［3］Anthropic. *Introduction to Agent Skills*（官方课程）.
　　https://anthropic.skilljar.com/introduction-to-agent-skills
　　**借鉴点**：progressive disclosure 三级加载（Discovery / Activation / Execution）；`references/`、`scripts/`、`assets/` 目录约定；SKILL.md 建议控制在 500 行以内。
　　**落到本 skill**：`references/skill-anatomy.md` §1 三级加载机制、§3 各目录职责边界。

［4］用户于 2026-08-23 对话中提供的截图：`agent-ui-screenshot-annotator/` 目录树（含 `references/ scripts/ templates/ evals/ reports/`）。
　　**来源状态**：仅有截图，无公开仓库地址，**待核实**。
　　**借鉴点**：`templates/` 与 `evals/` 应与 `references/` 平级独立成目录。
　　**落到本 skill**：本 skill 的 `templates/` 与 `evals/` 目录划分。
　　**未采纳**：`reports/`（评分证据目录）。单人使用不需要沉淀评分报告，校验脚本的标准输出即够。

［6］七条 skill 交付标准（Onboarding / Token / 程序化 / 弱模型 / 跨平台 / README 与安装 / 主观评估）。
　　来源：X 平台，由用户于 2026-08-24 转述，**无原始帖链接与作者信息，待核实**。
　　**借鉴点**：好用的 skill 不止于写好 SKILL.md，还要过这七关。
　　**落到本 skill**：`references/quality-bar.md` 全文；SKILL.md §5 交付前自检；
　　校验脚本新增第 12–14 项（正文行数 / 硬编码盘符 / 模糊措辞）。
　　**已有重合**：第 3 条（程序化）与第 2 条（Token）本 skill 创建时已覆盖，
　　第 7 条（主观评估）已覆盖一半（B 类必须 templates + evals），本次为补全。

［5］Anthropic. *Claude Code / Agent Skills 加载行为*，实测于本机 2026-08-23：仅 `SKILL.md` 被加载器识别，同目录其余文件不被自动扫描。
　　**落到本 skill**：README.md 运行时成本为 0 这一结论，及由此确立的「决策与变更史一律放 README、不进 SKILL.md」原则。
