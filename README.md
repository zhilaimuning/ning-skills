# ning-skills

> A house standard for building Agent Skills that can validate themselves.
> 一套能自检的 Agent Skill 家规。每个 skill 交付时必须带中英双版入口 + 决策记录，并通过同一个校验脚本。

[![validate](https://github.com/zhilaimuning/ning-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/zhilaimuning/ning-skills/actions/workflows/validate.yml)

## 这个仓库解决什么

社区里的 Agent Skill 大多是一份 `SKILL.md` 加几份参考资料。用久了会遇到三个问题：

1. **不知道当初为什么这么设计**——半年后觉得某条约束多余，删掉，然后踩回原来的坑
2. **同一个被否决过的方案反复被提出来**——因为「试过什么、为什么放弃」从来没被记下来
3. **改完不知道有没有改坏**——尤其是误触发，你不会主动去试错误情况

本仓库的做法是把这三件事变成**强制结构 + 可执行断言**：

```
强制三件套              SKILL.md（英文入口）
                        SKILL.zh.md（中文源，唯一手改入口）
                        README.md（决策 / 否决记录 / 变更史 / 参考来源）

可执行断言              scripts/ 里的校验脚本，退出码 0/1
                        CI 上跑，PR 不合规直接红
```

## 快速开始

```bash
git clone https://github.com/zhilaimuning/ning-skills.git
cd ning-skills

# 1. 先看会改动什么（不写入任何文件）
python scripts/install.py --dry-run

# 2. 确认无误后安装（默认装到 ~/.claude/skills/）
python scripts/install.py

# 3. 验证：跑一遍自带的校验脚本，应输出 FAIL 0
python ~/.claude/skills/ning-skill-forge/scripts/01_01_01_技能规范校验_260823.py
```

只依赖 Python 标准库，无需先装任何依赖。**安装后无需重启，当前会话即可用。**

装完第一件事：对着 Claude 说「做个 xx 的 skill」或「这个 skill 老是不触发」，
`ning-skill-forge` 会自动接管，走「新建 / 内化 / 改造」三条路径之一。

其他用法：

```bash
python scripts/install.py ning-skill-forge      # 只装指定的一个
python scripts/install.py --target ~/my-skills  # 装到自定义目录
```

卸载：删除 `~/.claude/skills/` 下对应的目录即可。

## 已收录的 skill

| skill | 类型 | 作用 |
|---|---|---|
| [`ning-skill-forge`](skills/ning-skill-forge) | A 规范型 | 新建 / 内化 / 改造 Agent Skill 的固定家规，含 14 项自动校验与七条交付标准 |
| [`ning-repo-publish`](skills/ning-repo-publish) | A 规范型 | 把私人仓库内容安全发布到公开 GitHub：白名单准入、发布时脱敏、身份分离、推送前终检 |

> 本仓库是**展示库**，按白名单准入，不是作者全部 skill 的镜像。
> 白名单见 [`publish-whitelist.txt`](publish-whitelist.txt)。

## 核心概念

### 三级加载决定了什么放哪

```
第 1 级  frontmatter（name + description）  常驻上下文，每次会话都付 token
第 2 级  SKILL.md 正文                      命中触发词才读
第 3 级  同目录其他文件                      只有被显式引用才读
```

推论：`README.md` 只要不被 `SKILL.md` 引用，**运行时成本恒为 0**。所以设计初衷、否决记录、变更史全部放 README，不塞进 SKILL.md。

### A / B / C 三档，骨架按类型裁剪

判定只问一句：**产出物的对错，能不能用代码断言？**

| | A 规范型 | B 流程型 | C 知识型 |
|---|---|---|---|
| 判定 | 能断言（尺寸/字号/字段齐全） | 不能，靠人看 | 自身不产出 |
| `scripts/` | 必须 | 可选 | 无 |
| `templates/` | 可选 | 必须 | 无 |
| `evals/` | 必须 | 必须 | 无 |

**判不准就往低档放。** 骨架可以后加，过度设计造出来的空目录不会有人补。

### 中文是源，英文是产物

`SKILL.zh.md` 是唯一手改入口，`SKILL.md` 由它译出并在正文首行标注 `Generated from SKILL.zh.md`。

英文之所以仍是 `SKILL.md`：触发词匹配与 frontmatter 常驻上下文都走这份，英文对模型的路由准确率更高。两份都可手改必然漂移——校验脚本第 7、9 两项专门查这条是否被破坏。

### 交付前的七条标准

结构对了不等于好用。每个 skill 交付前还要过七关，细则见
[`quality-bar.md`](skills/ning-skill-forge/references/quality-bar.md)：

```
1 Onboarding    陌生人能否 5 分钟跑出第一个正确产物？失败路径是否都给了下一步？
2 Token         description <= 1800 字符？正文 <= 500 行？重资料是否已下沉？
3 程序化        能写成 if/else 的判断，是否都进了 scripts/？
4 弱模型        有无「合理/适当/按需」？每处能否换成具体判据？
5 跨平台        有无硬编码盘符、反斜杠路径、平台专属命令？
6 README        前三段是否回答了「是什么 / 怎么装 / 装完干嘛」？
7 主观评估      结构断言是否已拆出？evals/ 有无反例？
```

其中第 2、4、5 条中可机械化的部分已进校验脚本，其余四条人工过。

## 前置依赖：你自己的规则文件

收录的 skill 会引用 `AGENTS.md`（Claude Code 的 `CLAUDE.md` / Codex 的 `AGENTS.md`）中的若干节，例如文件命名规则、Python 解释器路径、绘图规格。

**这些是作者本机的个人规则，不是本仓库的一部分。** 你需要按自己的环境改写引用处，或在自己的规则文件里建立对应章节。`ning-skill-forge/references/adopt-checklist.md` 里的 13 条冲突表就是干这件事的模板——把「作者的家规」换成「你的家规」即可。

## 贡献

欢迎 issue 和 PR。提 PR 前请本地跑一遍：

```bash
python skills/ning-skill-forge/scripts/01_01_01_技能规范校验_260823.py
```

CI 会跑同一个脚本，有 FAIL 就不会合并。

## 致谢

本仓库的设计借鉴了以下公开材料的思路，**未复制任何文件**。逐条对应关系（借鉴了什么、落到哪个文件、哪些部分没采纳及理由）记录在各 skill 的 `README.md` 第 7 节：

［1］yaojingang. *yao-meta-skill*. GitHub, MIT License.
　　https://github.com/yaojingang/yao-meta-skill

［2］gnipbao. *dao-skill*. GitHub.
　　https://github.com/gnipbao/dao-skill

［3］Anthropic. *Introduction to Agent Skills*.
　　https://anthropic.skilljar.com/introduction-to-agent-skills

## 许可证

[MIT](LICENSE)
