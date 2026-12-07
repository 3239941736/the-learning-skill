# -*- coding: utf-8 -*-
"""检查「第一性原理底座」补丁是否仍在（上游更新可能覆盖）。

用法：
  python scripts/check_first_principles.py [--file ../SKILL.md] [--selftest]
退出码：0 = 补丁在；1 = 丢失或异常。
"""
import argparse
import io
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ANCHOR = "## 0. 第一性原理底座"
MARKERS = ["F1", "F8", "推导规则", "目标函数"]


def check(path):
    if not os.path.exists(path):
        return False, "找不到 %s" % path
    s = io.open(path, encoding="utf-8").read()
    if ANCHOR not in s:
        return False, "缺少锚点「%s」——补丁已丢失（上游覆盖？）" % ANCHOR
    miss = [m for m in MARKERS if m not in s]
    if miss:
        return False, "补丁章节存在但缺内容：%s" % "、".join(miss)
    return True, "补丁完整（锚点 + F1–F8 + 推导规则 + 目标函数）"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default=os.path.join(HERE, "..", "SKILL.md"))
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        ok = True
        with tempfile.TemporaryDirectory() as d:
            bad = os.path.join(d, "SKILL.md")
            io.open(bad, "w", encoding="utf-8").write("# x\n## Why this skill exists\n")
            r, _ = check(bad)
            print("坏样本[补丁被覆盖] ->", "已拦截" if not r else "未拦截")
            ok = ok and not r
            good = os.path.join(d, "good.md")
            io.open(good, "w", encoding="utf-8").write("# x\n" + ANCHOR + "\nF1 F8 推导规则 目标函数\n")
            r2, _ = check(good)
            print("好样本[补丁在] ->", "通过" if r2 else "误报")
            ok = ok and r2
        print("SELFTEST", "PASS" if ok else "FAIL")
        return 0 if ok else 1
    ok, msg = check(a.file)
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        print("修复：把 `## 0. 第一性原理底座` 一节插回 `## Why this skill exists` 之前。")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
