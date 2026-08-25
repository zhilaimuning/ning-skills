```
【文件作用】：commit 身份与历史重写的边界，SKILL.md §2.4 与 §4 的展开
【何时读取】：多账号场景配置身份时；已推了不该推的东西需要补救时
【上级文件】：../SKILL.zh.md
```

# 身份与历史

## 1 两个独立维度

最常见的误解是「改了 commit 作者就干净了」。实际有两条独立链路：

```
┌─ commit 作者 ─────────────────────────────────────────┐
│  来自 git config user.name / user.email               │
│  决定：Commits 列表显示谁、贡献绿格子记给谁            │
│  与「谁执行 push」完全无关                             │
│  可改：git commit --amend --reset-author               │
└────────────────────────────────────────────────────────┘

┌─ push 执行者 ─────────────────────────────────────────┐
│  来自本次推送使用的凭据（HTTPS token / SSH key）       │
│  决定：Actions 的 actor、Activity 里「X pushed」        │
│  与 commit 里写了谁完全无关                            │
│  改不掉：事件已记录，amend 与 force-push 都无效         │
└────────────────────────────────────────────────────────┘
```

**平台按 commit 邮箱归属贡献**。用 A 账号的邮箱提交、B 账号的凭据推送，绿格子记 A，push 事件记 B——两处显示不同的账号，这不是 bug。

## 2 多账号的推荐配置

场景：编辑器与凭据管理器长期登录**主账号**，但某个仓库要以**另一个账号**对外。

不要动全局配置，用仓库级 + 专用密钥：

```bash
cd <公开库>

# ① commit 身份（仓库级，不影响其他仓库）
git config user.name  "<对外账号名>"
git config user.email "<对外账号邮箱>"

# ② 专用 SSH 密钥（一次性生成，无口令便于自动化）
ssh-keygen -t ed25519 -C "<对外账号邮箱>" -f ~/.ssh/id_ed25519_<账号> -N ""
cat ~/.ssh/id_ed25519_<账号>.pub        # 把这一整行粘到该账号的 SSH keys

# ③ 让这个仓库只用这把密钥
git config core.sshCommand "ssh -i ~/.ssh/id_ed25519_<账号> -o IdentitiesOnly=yes"

# ④ remote 换成 SSH
git remote set-url origin git@github.com:<账号>/<仓库>.git

# ⑤ 验证：应回显对外账号的名字
ssh -i ~/.ssh/id_ed25519_<账号> -o IdentitiesOnly=yes -T git@github.com
```

`IdentitiesOnly=yes` 是关键——不加的话 ssh 会把 `~/.ssh` 下所有密钥挨个试，可能用错身份成功认证。

**为什么不换 HTTPS 凭据**：凭据管理器是全机共用的，换掉会让主账号名下所有仓库推不动。SSH 密钥可以按仓库绑定，互不干扰。

**邮箱要不要用真实地址**：commit 邮箱永久公开，会被爬虫收集。平台一般提供 noreply 代理地址（形如 `12345678+账号@users.noreply.github.com`），归属正确且不暴露真实邮箱。用真实地址是可以的，但那是一个不可撤销的选择。

## 3 commit 尾注

工具链常在 commit 消息尾部自动加署名（`Co-Authored-By:`、`Signed-off-by:`、`Generated with ...`）。私人仓库无所谓，**公开前必须确认**。

```bash
git log -1 --format=%B | tail -5      # 推之前看一眼尾部
```

发现得晚只能重写历史。**默认行为不等于用户同意**——凡是会出现在公开产物里的自动署名，都要在推送前单独提出来问一句。

## 4 三种补救手段的边界

```
                        改最新 commit  改更早 commit  改 push 事件  收回已 clone
git commit --amend           ✓              ✗              ✗            ✗
git rebase / filter-branch   ✓              ✓              ✗            ✗
删库重建                     ✓              ✓              ✓            ✗
```

**最后一列全是 ✗。** 内容一旦被 clone 或 fork，任何手段都收不回来。

### 4.1 `--amend`：只够改最新一个

```bash
git log -1 --format=%B | grep -v "^Co-Authored-By:" > /tmp/msg.txt
git commit --amend --reset-author -F /tmp/msg.txt
git push --force-with-lease origin main
```

`--reset-author` 会把作者字段刷成当前 `user.name/user.email`；不加的话只改消息、作者照旧。

### 4.2 `--force-with-lease` 优于 `--force`

```
--force              盲覆盖远端，别人在此期间推的东西直接没了
--force-with-lease   远端若已变动则拒绝，先让你看清再决定
```

**默认用 `--force-with-lease`。** 只有在明确知道要丢弃远端某个版本时才用 `--force`。

### 4.3 删库重建：唯一能清掉 push 事件的手段

代价与前提：

```
前提：0 star、0 fork、无人 clone、commit 数少
代价：issue、PR、star、watch 全部丢失；已有的外链全部 404
时机：越早越好。上线几小时内几乎无成本，几周后代价陡增
```

**判断口诀**：只有作者信息错了 → amend 就够；**push 事件里有不想暴露的账号** → 只能删库重建。

### 4.4 泄露了密钥或令牌

顺序不能颠倒：

```
1 立刻作废该密钥/令牌     ← 第一步，永远
2 生成新的并替换          
3 再处理 git 历史         ← 删 commit 是善后，不是止损
```

删掉 commit 不代表没被抓走。**推上去的那一刻就要当作已泄露。**

## 5 一条预防原则

上面所有补救手段都有代价，唯一零成本的是**推之前就不要推错**。所以：

- 公开库与私人库物理隔离，私人库永不加 remote
- 白名单默认为空，加什么公开什么
- 推送前的终检由人确认，不允许自动跳过
