# -*- coding: utf-8 -*-
# ============================================================
# 【建议命名】：
#   01_01_01_技能规范校验_260823.py
#
# 【需求】：
#   对一个或多个 skill 目录做家规合规校验，把"有确定答案的判断"
#   从模型眼力里拿出来，交给断言。ning-skill-forge 交付前必跑。
#
# 【算法逻辑】：
#   1. 收集待检目录（三级回退：命令行 -> 最近的 skills/ -> 本 skill 自身）
#   2. 逐个目录顺序执行 14 项检查，每项产出 PASS / FAIL / WARN
#   3. 手写解析 frontmatter（不引入 yaml 依赖，跨机免安装）
#   4. 英文度用 CJK 字符占比估计，排除代码块与触发词行
#   5. 汇总打印；只要有一项 FAIL，退出码置 1，便于挂 CI 或 hook
#
# 【关键路径】：
#   - 输入：
#       命令行参数 argv[1:]，每个为一个 skill 目录路径（相对或绝对）
#       缺省时按三级回退自动定位；全找不到则打印用法并退出码 1
#   - 输出：
#       仅标准输出，不写任何文件（本脚本不产生副作用）
#
# 【结果输出】：
#   逐 skill 的检查明细 + 末尾汇总统计；退出码 0 全通过 / 1 存在 FAIL
# ============================================================

import os
import re
import sys

# ------------------------------------------------------------
# 0 参数与待检目录收集
# ------------------------------------------------------------
# 三级回退：装在哪都能跑，不假设固定的目录层级
脚本目录 = os.path.dirname(os.path.abspath(__file__))
本skill目录 = os.path.abspath(os.path.join(脚本目录, ".."))


def 扫描skills目录(根):
    """列出 <根> 下所有含 SKILL.md 的子目录；跳过 _ 和 . 开头的杂项目录。"""
    收集 = []
    for 名字 in sorted(os.listdir(根)):
        路径 = os.path.join(根, 名字)
        if not os.path.isdir(路径):
            continue
        if 名字.startswith("_") or 名字.startswith("."):
            continue
        if os.path.isfile(os.path.join(路径, "SKILL.md")):
            收集.append(路径)
    return 收集


if len(sys.argv) > 1:
    # 第 1 级：命令行显式指定
    待检目录列表 = [os.path.abspath(p) for p in sys.argv[1:]]
else:
    待检目录列表 = []
    # 第 2 级：从本脚本位置向上找最近的 skills/ 目录（仓库内或 ~/.claude/skills 下）
    当前 = 本skill目录
    while True:
        父 = os.path.dirname(当前)
        if 父 == 当前:
            break  # 已到盘符根
        if os.path.basename(当前) == "skills":
            待检目录列表 = 扫描skills目录(当前)
            break
        候选 = os.path.join(父, "skills")
        if os.path.isdir(候选):
            待检目录列表 = 扫描skills目录(候选)
            break
        当前 = 父
    # 第 3 级：找不到 skills/，就只校验本脚本所属的这一个 skill
    if not 待检目录列表 and os.path.isfile(os.path.join(本skill目录, "SKILL.md")):
        待检目录列表 = [本skill目录]

if not 待检目录列表:
    # 第 4 级：给出下一步该做什么，而不是抛 traceback
    print("未找到可校验的 skill 目录。请任选一种方式：")
    print("  1) 显式指定：  python %s <skill目录> [<skill目录> ...]"
          % os.path.basename(__file__))
    print("  2) 把本 skill 放到 skills/ 或 ~/.claude/skills/ 下，再直接运行本脚本")
    sys.exit(1)

# ------------------------------------------------------------
# 1 逐目录检查
# ------------------------------------------------------------
CJK正则 = re.compile(r"[一-鿿]")
汇总 = []  # 每项为 (skill名, FAIL数, WARN数)

for skill目录 in 待检目录列表:
    skill名 = os.path.basename(skill目录.rstrip(os.sep))
    结果 = []  # 每项为 (级别, 说明)

    # --- 检查 1：SKILL.md 存在 ---
    skill_md路径 = os.path.join(skill目录, "SKILL.md")
    if os.path.isfile(skill_md路径):
        with open(skill_md路径, "r", encoding="utf-8") as f:
            skill_md原文 = f.read()
        结果.append(("PASS", "SKILL.md 存在"))
    else:
        skill_md原文 = ""
        结果.append(("FAIL", "SKILL.md 缺失 —— skill 不会被加载"))

    # --- 解析 frontmatter（手写，不依赖 yaml）---
    frontmatter名 = ""
    frontmatter描述 = ""
    正文 = skill_md原文
    if skill_md原文.startswith("---"):
        分段 = skill_md原文.split("---", 2)
        if len(分段) >= 3:
            头部块 = 分段[1]
            正文 = 分段[2]
            当前键 = ""
            for 行 in 头部块.splitlines():
                if re.match(r"^[A-Za-z_]+\s*:", 行):
                    当前键 = 行.split(":", 1)[0].strip()
                    值 = 行.split(":", 1)[1].strip()
                    if 当前键 == "name":
                        frontmatter名 = 值
                    elif 当前键 == "description":
                        frontmatter描述 = 值.lstrip(">-").strip()
                elif 当前键 == "description":
                    frontmatter描述 += " " + 行.strip()

    # --- 检查 2：name 必须等于目录名 ---
    if frontmatter名 == skill名:
        结果.append(("PASS", "frontmatter name 与目录名一致"))
    else:
        结果.append(("FAIL", "name='%s' 与目录名 '%s' 不一致 —— skill 不会被加载"
                     % (frontmatter名, skill名)))

    # --- 检查 3：description 非空且长度合理 ---
    描述长度 = len(frontmatter描述)
    if 描述长度 == 0:
        结果.append(("FAIL", "description 为空 —— 永远不会被触发"))
    elif 描述长度 > 1800:
        结果.append(("WARN", "description 长 %d 字符，常驻上下文开销偏大" % 描述长度))
    else:
        结果.append(("PASS", "description 长度 %d 字符" % 描述长度))

    # --- 检查 4：description 必须有触发词表 ---
    if "触发词" in frontmatter描述:
        结果.append(("PASS", "description 含触发词表"))
    else:
        结果.append(("WARN", "description 无「触发词：」段 —— 中文输入命中率会下降"))

    # --- 检查 5：description 必须有排除项 ---
    有排除项 = ("不用于" in frontmatter描述
              or "Not for" in frontmatter描述
              or "Do not use" in frontmatter描述)
    if 有排除项:
        结果.append(("PASS", "description 含排除项"))
    else:
        结果.append(("FAIL", "description 无排除项 —— 误触发的头号原因"))

    # --- 检查 6：三件套齐全 ---
    zh路径 = os.path.join(skill目录, "SKILL.zh.md")
    readme路径 = os.path.join(skill目录, "README.md")
    if os.path.isfile(zh路径):
        结果.append(("PASS", "SKILL.zh.md 存在"))
    else:
        结果.append(("FAIL", "SKILL.zh.md 缺失 —— 无中文手改入口"))
    if os.path.isfile(readme路径):
        结果.append(("PASS", "README.md 存在"))
    else:
        结果.append(("FAIL", "README.md 缺失 —— 无决策与变更记录"))

    # --- 检查 7：SKILL.md 必须声明由中文版生成 ---
    if "Generated from SKILL.zh.md" in 正文:
        结果.append(("PASS", "SKILL.md 已标注由中文版生成"))
    else:
        结果.append(("WARN", "SKILL.md 未标注来源 —— 会诱发直接手改英文版导致漂移"))

    # --- 检查 8：SKILL.md 英文度（正文去掉代码块与触发词行后统计 CJK 占比）---
    正文无代码块 = re.sub(r"```.*?```", "", 正文, flags=re.S)
    正文无触发词 = "\n".join(
        行 for 行 in 正文无代码块.splitlines() if "触发词" not in 行)
    CJK数 = len(CJK正则.findall(正文无触发词))
    有效字符数 = len(re.sub(r"\s", "", 正文无触发词))
    if 有效字符数 == 0:
        结果.append(("FAIL", "SKILL.md 正文为空"))
    else:
        CJK占比 = CJK数 / 有效字符数
        if CJK占比 < 0.15:
            结果.append(("PASS", "SKILL.md 英文度合格（CJK 占比 %.1f%%）" % (CJK占比 * 100)))
        else:
            结果.append(("WARN", "SKILL.md CJK 占比 %.1f%% —— 家规要求英文版"
                         % (CJK占比 * 100)))

    # --- 检查 9：中英二级标题数量一致（同步性弱校验）---
    if os.path.isfile(zh路径) and 正文:
        with open(zh路径, "r", encoding="utf-8") as f:
            zh原文 = f.read()
        英文标题数 = len(re.findall(r"^## ", 正文, flags=re.M))
        中文标题数 = len(re.findall(r"^## ", zh原文, flags=re.M))
        if 英文标题数 == 中文标题数:
            结果.append(("PASS", "中英二级标题均 %d 个，结构同步" % 英文标题数))
        else:
            结果.append(("FAIL", "中英二级标题数不等（中 %d / 英 %d）—— 两版已漂移"
                         % (中文标题数, 英文标题数)))

    # --- 检查 10：README 必需章节 ---
    if os.path.isfile(readme路径):
        with open(readme路径, "r", encoding="utf-8") as f:
            readme原文 = f.read()
        必需章节 = ["主要作用", "主要应用场景", "实现流程框架",
                    "目录结构", "创建信息", "已否决的方案", "变更记录", "待修改调整",
                    "参考来源"]
        缺失章节 = [节 for 节 in 必需章节 if 节 not in readme原文]
        if not 缺失章节:
            结果.append(("PASS", "README 九个必需章节齐全"))
        else:
            结果.append(("FAIL", "README 缺章节：%s" % "、".join(缺失章节)))

    # --- 检查 11：类型自洽（有校验脚本却无回归用例）---
    有scripts = os.path.isdir(os.path.join(skill目录, "scripts"))
    有evals = os.path.isdir(os.path.join(skill目录, "evals"))
    if 有scripts and not 有evals:
        结果.append(("WARN", "有 scripts/ 无 evals/ —— A 类 skill 应配回归用例"))

    # --- 检查 12：SKILL.md 正文行数（七条标准第 2 条 Token）---
    # Anthropic 官方建议 SKILL.md 控制在 500 行以内，超出应下沉到 references/
    正文行数 = len(正文.splitlines())
    if 正文行数 <= 500:
        结果.append(("PASS", "SKILL.md 正文 %d 行（建议上限 500）" % 正文行数))
    else:
        结果.append(("WARN", "SKILL.md 正文 %d 行，超出建议上限 500 —— 重资料应下沉到 references/"
                     % 正文行数))

    # --- 检查 13：硬编码盘符（七条标准第 5 条 跨平台）---
    # 私人使用可写死本机路径，公开发布前应通用化；此处只告警，不阻断
    # 要求盘符字母前面不是字母，否则 https:// 里的 "s:/" 会被误判为盘符
    盘符正则 = re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]")
    盘符命中 = []
    for 当前目录, 子目录列表, 文件列表 in os.walk(skill目录):
        子目录列表[:] = [d for d in 子目录列表
                        if d not in ("__pycache__", ".git") and not d.endswith("_Result")]
        for 文件名 in 文件列表:
            if not 文件名.endswith((".md", ".py", ".json", ".yaml", ".yml", ".tmpl")):
                continue
            文件路径 = os.path.join(当前目录, 文件名)
            try:
                with open(文件路径, "r", encoding="utf-8") as f:
                    文件内容 = f.read()
            except (UnicodeDecodeError, OSError):
                continue
            if 盘符正则.search(文件内容):
                盘符命中.append(os.path.relpath(文件路径, skill目录))
    if not 盘符命中:
        结果.append(("PASS", "无硬编码盘符，跨平台可用"))
    else:
        结果.append(("WARN", "%d 个文件含硬编码盘符（公开发布前需通用化）：%s"
                     % (len(盘符命中), "、".join(盘符命中[:3])
                        + ("…" if len(盘符命中) > 3 else ""))))

    # --- 检查 14：模糊措辞（七条标准第 4 条 弱模型）---
    # 「合理/适当/按需/视情况」缺少可执行判据，强模型能猜对，弱模型会瞎猜
    模糊词 = ["合理", "适当", "按需", "视情况", "酌情", "尽量"]
    模糊命中 = []
    for 词 in 模糊词:
        次数 = 正文.count(词)
        if 次数:
            模糊命中.append("%s×%d" % (词, 次数))
    if not 模糊命中:
        结果.append(("PASS", "SKILL.md 正文无模糊措辞"))
    else:
        结果.append(("WARN", "SKILL.md 正文含模糊措辞（%s）—— 弱模型会瞎猜，应换成具体判据"
                     % "、".join(模糊命中)))

    # --- 打印本 skill 结果 ---
    失败数 = sum(1 for 级别, _ in 结果 if 级别 == "FAIL")
    警告数 = sum(1 for 级别, _ in 结果 if 级别 == "WARN")
    状态 = "FAIL" if 失败数 else ("WARN" if 警告数 else "PASS")
    print("\n[%s] %s" % (状态, skill名))
    for 级别, 说明 in 结果:
        if 级别 == "PASS":
            print("    ok   %s" % 说明)
        elif 级别 == "WARN":
            print("    !!   %s" % 说明)
        else:
            print("    XX   %s" % 说明)
    汇总.append((skill名, 失败数, 警告数))

# ------------------------------------------------------------
# 2 汇总
# ------------------------------------------------------------
总失败 = sum(f for _, f, _ in 汇总)
总警告 = sum(w for _, _, w in 汇总)
全通过数 = sum(1 for _, f, w in 汇总 if f == 0 and w == 0)

print("\n" + "=" * 60)
print("校验 %d 个 skill：全通过 %d，含 FAIL %d 项，含 WARN %d 项"
      % (len(汇总), 全通过数, 总失败, 总警告))
if 总失败:
    print("不合规 skill：%s"
          % "、".join(名 for 名, f, _ in 汇总 if f > 0))
print("=" * 60)

sys.exit(1 if 总失败 else 0)
