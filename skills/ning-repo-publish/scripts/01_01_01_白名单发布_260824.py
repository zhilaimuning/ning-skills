# -*- coding: utf-8 -*-
# ============================================================
# 【建议命名】：
#   01_01_01_白名单发布_260824.py
#
# 【需求】：
#   把私人 skill 库中「白名单内且校验通过」的 skill 单向同步到公开仓库，
#   过程中强制排除运行产物与媒体文件，并在真正写盘前打印完整清单待人确认。
#   单向：私人库 -> 公开库。公开库永不回写，避免两边打架。
#
# 【算法逻辑】：
#   1. 读 publish-whitelist.txt，忽略空行与 # 注释行
#   2. 对每个白名单 skill 跑 ning-skill-forge 的校验脚本，有 FAIL 即拒绝
#   3. 递归遍历源目录，按排除规则过滤（*_Result/ _work/ *.m4a 等）
#   4. 全文扫描敏感串（黑名单来自外置 publish-config.local.json），命中即拒绝
#   5. 打印将复制的完整文件清单与体积；默认 dry-run，加 --apply 才真正写盘
#
# 【关键路径】：
#   - 输入：
#       <本 skill>/scripts/publish-config.local.json  真实配置，绝不入公开库
#       <本 skill>/scripts/publish-config.example.json  随 skill 公开的占位示例
#       <公开库>/publish-whitelist.txt                     白名单
#       <私人库>/skills/<name>/                            源 skill 目录
#       环境变量 NING_SKILLS_SOURCE / NING_SKILLS_TARGET   可覆盖两端路径
#   - 输出：
#       <公开库>/skills/<name>/                            仅 --apply 时写入
#
# 【结果输出】：
#   标准输出：校验结果 + 敏感串扫描 + 文件清单 + 体积统计
#   退出码：0 全部通过 / 1 存在阻断项
# ============================================================

import json
import os
import re
import shutil
import subprocess
import sys

# ------------------------------------------------------------
# 0 路径与参数
# ------------------------------------------------------------
# 本脚本住在 <私人库>/skills/ning-repo-publish/scripts/，向上三级即私人库根。
# 它含有敏感串黑名单，因此绝不能进公开库 —— 黑名单本身就是敏感信息。
# 这也是 ning-repo-publish 铁律第 3 条「工具不跟着产物走」的由来。
脚本目录 = os.path.dirname(os.path.abspath(__file__))
私人库根 = os.environ.get("NING_SKILLS_SOURCE",
                          os.path.abspath(os.path.join(脚本目录, "..", "..", "..")))

# 公开库位置：默认为私人库的兄弟目录 <私人库父目录>/00_00MN_AI_Agent_Public/ning-skills
默认公开库 = os.path.abspath(os.path.join(
    私人库根, "..", "00_00MN_AI_Agent_Public", "ning-skills"))
公开库根 = os.environ.get("NING_SKILLS_TARGET", 默认公开库)

是否写盘 = "--apply" in sys.argv

白名单路径 = os.path.join(公开库根, "publish-whitelist.txt")
校验脚本 = os.path.join(私人库根, "skills", "ning-skill-forge", "scripts",
                        "01_01_01_技能规范校验_260823.py")

print("私人库：%s" % 私人库根)
print("公开库：%s" % 公开库根)
print("模式  ：%s" % ("APPLY 真正写盘" if 是否写盘 else "DRY-RUN 只打印，不写盘"))
print("-" * 60)

if not os.path.isdir(私人库根):
    print("XX 私人库路径不存在：%s" % 私人库根)
    print("   可用环境变量 NING_SKILLS_SOURCE 指定")
    sys.exit(1)
if not os.path.isdir(公开库根):
    print("XX 公开库路径不存在：%s" % 公开库根)
    print("   可用环境变量 NING_SKILLS_TARGET 指定")
    sys.exit(1)

# ------------------------------------------------------------
# 1 读白名单
# ------------------------------------------------------------
白名单 = []
with open(白名单路径, "r", encoding="utf-8") as f:
    for 行 in f:
        行 = 行.strip()
        if not 行 or 行.startswith("#"):
            continue
        白名单.append(行)

if not 白名单:
    print("XX 白名单为空，没有可发布的 skill")
    sys.exit(1)

print("白名单 %d 个：%s\n" % (len(白名单), "、".join(白名单)))

# ------------------------------------------------------------
# 2 排除规则与敏感串（从外置配置读取，黑名单本身不进代码）
# ------------------------------------------------------------
# 黑名单由敏感信息组成，写死在脚本里会随 skill 一同公开 ——
# 这正是 SKILL.md 铁律第 3 条「工具不跟着产物走」要防的事。
本地配置 = os.path.join(脚本目录, "publish-config.local.json")
示例配置 = os.path.join(脚本目录, "publish-config.example.json")

if os.path.isfile(本地配置):
    配置路径 = 本地配置
elif os.path.isfile(示例配置):
    配置路径 = 示例配置
    print("!! 未找到 publish-config.local.json，正在使用示例配置。")
    print("   示例里的敏感串是占位符，脱敏能力形同虚设 —— 请先复制一份并填入你自己的值：")
    print("   cp %s %s" % (示例配置, 本地配置))
    print()
else:
    print("XX 找不到发布配置。请在 %s 放置 publish-config.local.json" % 脚本目录)
    print("   可从同目录的 publish-config.example.json 复制后修改")
    sys.exit(1)

with open(配置路径, "r", encoding="utf-8") as f:
    配置 = json.load(f)

排除目录 = 配置.get("排除目录", [])
排除目录后缀 = 配置.get("排除目录后缀", [])
排除扩展名 = 配置.get("排除扩展名", [])
排除文件名片段 = 配置.get("排除文件名片段", [".local."])
# 发布替换表：私人库保留作者家规原样，公开库自动通用化。
# 单一源、确定性变换，不产生两份需要人工维护的副本。
发布替换表 = [tuple(项) for 项 in 配置.get("发布替换表", [])]
敏感串 = 配置.get("敏感串", [])       # 命中即阻断（大小写不敏感）
告警串 = 配置.get("告警串", [])       # 仅提示，不阻断

print("配置  ：%s" % os.path.basename(配置路径))
print()

阻断项 = []

# ------------------------------------------------------------
# 3 逐个 skill 校验与扫描
# ------------------------------------------------------------
待复制清单 = []  # 每项为 (源绝对路径, 目标绝对路径, 字节数)

for skill名 in 白名单:
    源目录 = os.path.join(私人库根, "skills", skill名)
    print("[%s]" % skill名)

    if not os.path.isdir(源目录):
        print("    XX 源目录不存在：%s" % 源目录)
        阻断项.append("%s 源目录不存在" % skill名)
        continue

    # --- 3.1 跑校验脚本 ---
    结果 = subprocess.run([sys.executable, 校验脚本, 源目录],
                          capture_output=True, text=True, encoding="utf-8")
    if 结果.returncode != 0:
        print("    XX 校验未通过，拒绝发布：")
        for 行 in (结果.stdout or "").splitlines():
            if "XX" in 行:
                print("       %s" % 行.strip())
        阻断项.append("%s 校验 FAIL" % skill名)
        continue
    print("    ok 校验通过")

    # --- 3.2 遍历文件，套排除规则 ---
    本skill文件数 = 0
    本skill字节 = 0
    for 当前目录, 子目录列表, 文件列表 in os.walk(源目录):
        # 就地裁剪 os.walk 的下行目录，命中即整棵不进
        子目录列表[:] = [
            d for d in 子目录列表
            if d not in 排除目录
            and not any(d.endswith(后缀) for 后缀 in 排除目录后缀)
        ]
        for 文件名 in 文件列表:
            if any(文件名.endswith(扩展) for 扩展 in 排除扩展名):
                continue
            # 含 '.local.' 的配置文件只属于本机，绝不复制出去
            if any(片段 in 文件名 for 片段 in 排除文件名片段):
                continue
            源文件 = os.path.join(当前目录, 文件名)
            相对路径 = os.path.relpath(源文件, 源目录)
            目标文件 = os.path.join(公开库根, "skills", skill名, 相对路径)
            字节数 = os.path.getsize(源文件)
            待复制清单.append((源文件, 目标文件, 字节数))
            本skill文件数 += 1
            本skill字节 += 字节数

    print("    ok %d 个文件，%.1f KB" % (本skill文件数, 本skill字节 / 1024))

    # --- 3.3 敏感串扫描（先套替换表，再扫描替换后的结果）---
    命中记录 = []
    告警记录 = []
    替换记录 = []
    for 源文件, _, _ in 待复制清单:
        if not 源文件.startswith(源目录):
            continue
        try:
            with open(源文件, "r", encoding="utf-8") as f:
                内容 = f.read()
        except (UnicodeDecodeError, OSError):
            continue  # 二进制文件跳过
        # 先做发布替换，扫描的是公开库将要看到的内容
        for 原串, 新串 in 发布替换表:
            if 原串 in 内容:
                替换记录.append((os.path.relpath(源文件, 源目录), 原串, 新串,
                                内容.count(原串)))
                内容 = 内容.replace(原串, 新串)
        for 串 in 敏感串:
            if 串.lower() in 内容.lower():
                命中记录.append((os.path.relpath(源文件, 源目录), 串))
        for 串 in 告警串:
            if 串 in 内容:
                告警记录.append((os.path.relpath(源文件, 源目录), 串))

    if 替换记录:
        总替换数 = sum(次数 for _, _, _, 次数 in 替换记录)
        print("    ok 发布替换 %d 处，涉及 %d 个文件："
              % (总替换数, len(set(路径 for 路径, _, _, _ in 替换记录))))
        已报 = set()
        for 路径, 原串, 新串, 次数 in 替换记录:
            键 = (原串, 新串)
            if 键 not in 已报:
                print("       '%s' -> '%s'" % (原串, 新串))
                已报.add(键)

    if 命中记录:
        print("    XX 敏感串命中 %d 处，拒绝发布：" % len(命中记录))
        for 路径, 串 in 命中记录[:10]:
            print("       %s  <- '%s'" % (路径, 串))
        阻断项.append("%s 含敏感串" % skill名)
    else:
        print("    ok 敏感串扫描通过")

    if 告警记录:
        print("    !! 本机路径出现 %d 处（不阻断，属家规示例）：" % len(告警记录))
        已报 = set()
        for 路径, 串 in 告警记录:
            if 路径 not in 已报:
                print("       %s  <- '%s'" % (路径, 串))
                已报.add(路径)
    print()

# ------------------------------------------------------------
# 4 清单与体积
# ------------------------------------------------------------
总字节 = sum(b for _, _, b in 待复制清单)
print("=" * 60)
print("将发布 %d 个文件，合计 %.1f KB" % (len(待复制清单), 总字节 / 1024))
print("=" * 60)
for 源文件, 目标文件, 字节数 in sorted(待复制清单, key=lambda x: x[1]):
    print("  %8.1f KB  %s" % (字节数 / 1024,
                              os.path.relpath(目标文件, 公开库根).replace("\\", "/")))

if 阻断项:
    print("\nXX 存在阻断项，未写入任何文件：")
    for 项 in 阻断项:
        print("   - %s" % 项)
    sys.exit(1)

# ------------------------------------------------------------
# 5 写盘（仅 --apply）
# ------------------------------------------------------------
if not 是否写盘:
    print("\n以上为 DRY-RUN 结果，未写入任何文件。确认无误后加 --apply 执行。")
    sys.exit(0)

for 源文件, 目标文件, _ in 待复制清单:
    os.makedirs(os.path.dirname(目标文件), exist_ok=True)
    # 文本文件套替换表后写出；二进制文件原样复制
    try:
        with open(源文件, "r", encoding="utf-8") as f:
            内容 = f.read()
    except (UnicodeDecodeError, OSError):
        shutil.copy2(源文件, 目标文件)
        continue
    for 原串, 新串 in 发布替换表:
        内容 = 内容.replace(原串, 新串)
    with open(目标文件, "w", encoding="utf-8", newline="") as f:
        f.write(内容)

print("\nok 已写入 %d 个文件到公开库。" % len(待复制清单))
print("下一步：git add / commit / push，推送前请再次核对 git status。")
