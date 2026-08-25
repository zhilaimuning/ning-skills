# -*- coding: utf-8 -*-
"""
install.py —— 把本仓库的 skill 安装到 Claude Code 的 skills 目录。

用法：
    python scripts/install.py --dry-run          先看会改动什么（默认行为）
    python scripts/install.py                    实际安装全部 skill
    python scripts/install.py ning-skill-forge   只安装指定的 skill
    python scripts/install.py --target <目录>    安装到自定义目录

默认目标：
    Windows / macOS / Linux 均为  ~/.claude/skills/

只依赖 Python 标准库，无需先安装任何东西。安装后无需重启，当前会话即可用。
"""

import os
import shutil
import sys

# ------------------------------------------------------------
# 0 参数
# ------------------------------------------------------------
仓库根 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
源skills目录 = os.path.join(仓库根, "skills")

参数 = sys.argv[1:]
是否试运行 = "--dry-run" in 参数
参数 = [p for p in 参数 if p != "--dry-run"]

目标目录 = os.path.join(os.path.expanduser("~"), ".claude", "skills")
if "--target" in 参数:
    序号 = 参数.index("--target")
    if 序号 + 1 >= len(参数):
        print("--target 后面要跟一个目录路径")
        sys.exit(1)
    目标目录 = os.path.abspath(os.path.expanduser(参数[序号 + 1]))
    参数 = 参数[:序号] + 参数[序号 + 2:]

指定skill = [p for p in 参数 if not p.startswith("-")]

# ------------------------------------------------------------
# 1 决定要装哪些
# ------------------------------------------------------------
if not os.path.isdir(源skills目录):
    print("找不到 skills/ 目录，请在仓库根目录下运行：")
    print("    python scripts/install.py --dry-run")
    sys.exit(1)

可用skill = sorted(
    名字 for 名字 in os.listdir(源skills目录)
    if os.path.isfile(os.path.join(源skills目录, 名字, "SKILL.md"))
)

if 指定skill:
    未知 = [名字 for 名字 in 指定skill if 名字 not in 可用skill]
    if 未知:
        print("未知的 skill：%s" % "、".join(未知))
        print("本仓库可用：%s" % "、".join(可用skill))
        sys.exit(1)
    待装 = 指定skill
else:
    待装 = 可用skill

if not 待装:
    print("本仓库没有可安装的 skill")
    sys.exit(1)

# ------------------------------------------------------------
# 2 打印将要发生什么
# ------------------------------------------------------------
print("源目录：%s" % 源skills目录)
print("目标  ：%s" % 目标目录)
print("模式  ：%s" % ("DRY-RUN 只打印，不改动任何文件" if 是否试运行 else "APPLY 实际写入"))
print("-" * 60)

有覆盖 = False
for 名字 in 待装:
    目标 = os.path.join(目标目录, 名字)
    if os.path.exists(目标):
        print("  [覆盖] %s   已存在，将被替换" % 名字)
        有覆盖 = True
    else:
        print("  [新增] %s" % 名字)

if 有覆盖 and not 是否试运行:
    print("\n注意：上面标记 [覆盖] 的目录会被整个替换。")
    print("若你改过其中的文件，请先自行备份，然后重新运行本脚本。")

if 是否试运行:
    print("\n以上为 DRY-RUN 结果，未改动任何文件。")
    print("确认无误后去掉 --dry-run 重新运行即可安装。")
    sys.exit(0)

# ------------------------------------------------------------
# 3 安装
# ------------------------------------------------------------
os.makedirs(目标目录, exist_ok=True)
for 名字 in 待装:
    源 = os.path.join(源skills目录, 名字)
    目标 = os.path.join(目标目录, 名字)
    if os.path.exists(目标):
        shutil.rmtree(目标)
    shutil.copytree(源, 目标)
    print("  ok %s" % 名字)

print("\n已安装 %d 个 skill 到 %s" % (len(待装), 目标目录))
print("无需重启，当前会话即可用。")
print("\n验证安装：")
print("    python %s"
      % os.path.join(目标目录, 待装[0], "scripts",
                     "01_01_01_技能规范校验_260823.py").replace("\\", "/"))
print("\n卸载：直接删除 %s 下对应的 skill 目录即可。" % 目标目录)
