---
name: ning-repo-publish
description: >-
  把私人仓库里的东西安全地发布到公开 GitHub 仓库：白名单准入、发布时脱敏、
  身份分离、推送前终检。触发词：开源、公开发布、推到 GitHub、发布仓库、
  开源我的 skill、公开这个项目、脱敏、去掉个人信息再上传、白名单、
  推之前检查、commit 用哪个账号、push 显示的是别的账号、不小心推了不该推的、
  重写历史、force push、删库重建。产出为准入判定 + 脱敏后的公开副本 + 推送前终检报告。
  不用于：私人仓库内部的日常 commit、创建或改造 skill 本身（用 ning-skill-forge）、
  常规 git 操作答疑、CI 配置调试。
---

> 本文件是**唯一手改入口**。改规则只改这里，改完说「同步」，由我译成 `SKILL.md`。

# ning-repo-publish

## 0 铁律

1. **默认不公开。** 白名单里没有的，一律不推。安全默认值是白名单，不是黑名单。
2. **推送不可逆。** git 历史一旦公开，删文件也清不掉；有人 clone 之后连重写历史都补不回来。所以推送前的终检必须由人确认，不能自动化跳过。
3. **工具不跟着产物走。** 发布脚本含敏感串黑名单，而黑名单本身由敏感信息组成——它只能留在私人库。

## 1 三种模式

| 模式 | 用户说了什么 | 走第几节 |
|---|---|---|
| **首次发布** | 「把这个开源」「推到 GitHub」 | §2 |
| **增量发布** | 「再加一个 skill 上去」「更新一下公开库」 | §3 |
| **事故补救** | 「不小心推了不该推的」「commit 里有我的邮箱」 | §4 |

判断不了就问一句，只问这一句。

## 2 首次发布

### 2.1 准入判定：先决定哪些能公开

**逐项过三条判据，有一条中就不能公开**（细则见 `references/pre-push-checklist.md`）：

```
1 含第三方版权材料吗？   音频、视频、他人文稿、爬取数据、无 LICENSE 的第三方代码
2 含私人路径或身份信息吗？ 本机绝对路径、云盘目录名、真实姓名、邮箱、研究方向
3 自身校验通过吗？        公开一个自己都不合规的东西，等于砸招牌
```

**第 1 条最容易被低估**：无 LICENSE 文件的第三方仓库，默认保留全部权利，**不可再分发**。不是「大家都在传」就没事。

### 2.2 物理隔离：公开库独立成目录，不在私人库里加 remote

```
私人库/                      ← 有 remote 就有误推的可能，且不可逆
公开库/                      ← 独立目录，独立 git，只装白名单内容
```

**不要在私人库执行 `git remote add`。** 一次手滑 `git push` 就把全部内容推出去了。

### 2.3 白名单 + 发布脚本

白名单模板见 `templates/publish-whitelist.txt.tmpl`，`.gitignore` 模板见 `templates/gitignore.tmpl`。

```bash
# 先看清单，不写盘
python skills/ning-repo-publish/scripts/01_01_01_白名单发布_260824.py

# 确认无误再写入公开库
python skills/ning-repo-publish/scripts/01_01_01_白名单发布_260824.py --apply
```

脚本做四件事：跑校验 → 按规则排除运行产物与媒体文件 → **发布时确定性替换脱敏** → 扫描敏感串，命中即拒绝写盘。

**脱敏用替换管道，不要手改公开副本。** 手改会产生两份都能改的副本，必然漂移。单一源 + 确定性变换才可重复。

**已知坑**：替换表分不清「要脱敏的真实路径」和「故意展示的反例」。文档里凡要展示错误的路径写法，一律用占位符（`<盘符>:/<你的路径>/`），否则反例会被替换成正确写法而失去意义。

### 2.4 身份：两个维度，分别处理

细则见 `references/identity-and-history.md`。

```
commit 作者（user.email）  → 决定 Commits 列表显示谁、贡献记给谁
push 执行者（凭据/密钥）    → 决定 Actions 与 Activity 里「X pushed」显示谁
```

**这两个互相独立。** 只改 commit 作者，push 事件里仍会露出另一个账号，而且 `--amend` 删不掉它。

多账号场景的推荐配置：

```bash
git config user.name  "<公开身份>"          # 仓库级，不动全局
git config user.email "<公开身份邮箱>"
git config core.sshCommand "ssh -i ~/.ssh/<专用密钥> -o IdentitiesOnly=yes"
git remote set-url origin git@github.com:<账号>/<仓库>.git
```

SSH 专用密钥只绑这一个仓库，本机原有的 HTTPS 凭据和编辑器登录都不受影响。

**commit 尾注**：`Co-Authored-By` 之类的署名在公开前必须确认。默认加上、推完才发现，只能重写历史。

### 2.5 推送前终检（人工确认，不可跳过）

```
[ ] 完整文件清单与总体积，逐行看过
[ ] 敏感串全库扫描，零命中
[ ] commit 作者字段正确
[ ] commit 消息尾部无意外署名
[ ] 仓库可见性确认（Public / Private）
[ ] LICENSE 与署名正确
```

打印清单给用户，**等确认再 push**。

### 2.6 推送

```bash
git remote add origin <地址>
git push -u origin main
```

推完线上核对：Commits 列表的作者、Actions 的触发者、README 渲染、CI 状态。

## 3 增量发布

1. 改私人库的源（**永远只改私人库**，公开库是产物）
2. 需要新增内容时，往白名单加一行
3. 重跑发布脚本：先 dry-run，再 `--apply`
4. 公开库 commit / push

**公开库永不回写私人库。** 单向同步，避免两边打架。

## 4 事故补救

按「已推的东西是否已被 clone」分诊：

```
刚推、无 star/fork/clone   → 可救。amend 或删库重建，见下
已被 clone 或已有 fork      → 救不回来。内容已在别人手里，只能作废凭据、
                              更换泄露的密钥/令牌，并在 README 说明
```

**能救时的三种手段，适用范围不同**（细则见 `references/identity-and-history.md`）：

| 手段 | 能改什么 | 改不了什么 |
|---|---|---|
| `git commit --amend --reset-author` | 最新一个 commit 的作者、消息 | 更早的 commit、push 事件 |
| `git push --force-with-lease` | 覆盖远端分支 | 已产生的 Actions 运行记录、Activity 事件 |
| **删库重建** | 一切，包括 push 事件 | 已被别人 clone 的副本 |

**优先 `--force-with-lease` 而非 `--force`**：远端若在此期间被改动过就会拒绝，不会盲覆盖。

**泄露了密钥或令牌，第一步永远是作废它**，不是删 commit。删了也要当作已泄露处理。

## 5 交付前七条自检

沿用 `ning-skill-forge/references/quality-bar.md` 的七条标准。本 skill 尤其关注：

```
[ ] 1 Onboarding  别人 clone 后能否直接跑通？安装说明是否可复制粘贴？
[ ] 5 跨平台      公开副本里有无硬编码盘符、平台专属命令？
[ ] 6 README      前三段是否回答了「是什么 / 怎么装 / 装完干嘛」？
```

## 6 本 skill 不做的事

- 不做私人仓库内部的日常 commit（那是普通 git 操作）
- 不创建或改造 skill 本身（用 `ning-skill-forge`）
- **不自动执行 push**。推送是对外的不可逆动作，必须由人明确确认
- 不自动删除任何文件（AGENTS.md §5 硬约束）
