# -*- coding: utf-8 -*-
"""校验 GitBook 目录：链接目标存在、锚点存在、引用已转为链接、代码块有语言标记。"""
import argparse
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
_parser = argparse.ArgumentParser(description=__doc__)
_parser.add_argument(
    "--root",
    default=os.path.join(BASE, "gitbook"),
    help="GitBook 根目录，默认脚本所在目录下的 gitbook",
)
_args = _parser.parse_args()

ROOT = os.path.abspath(_args.root)
errors = []
warnings = []

md_files = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    # 构建产物与依赖不属于校验范围
    dirnames[:] = [d for d in dirnames if d not in ("_book", "node_modules")]
    for fn in filenames:
        if fn.endswith(".md"):
            md_files.append(os.path.relpath(os.path.join(dirpath, fn), ROOT).replace("\\", "/"))

def slug(title):
    s = title.strip().lower()
    s = re.sub(r"[^\w\u4e00-\u9fff\s-]", "", s)
    return re.sub(r"\s+", "-", s.strip())

anchors_by_file = {}
for rel in md_files:
    with open(os.path.join(ROOT, rel), "r", encoding="utf-8") as f:
        text = f.read()
    anchors_by_file[rel] = set()
    for m in re.finditer(r"^#{1,6}\s+(.+)$", text, re.M):
        anchors_by_file[rel].add(slug(m.group(1)))
    # 显式 HTML 锚点
    for m in re.finditer(r'<a\s+(?:name|id)="([^"]+)"', text):
        anchors_by_file[rel].add(m.group(1))

link_re = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
for rel in md_files:
    with open(os.path.join(ROOT, rel), "r", encoding="utf-8") as f:
        text = f.read()
    for m in link_re.finditer(text):
        target = m.group(2)
        if re.match(r"^(https?:|mailto:)", target):
            continue
        path, _, anchor = target.partition("#")
        if not path:
            warnings.append("{0}: 空链接目标 [{1}]".format(rel, m.group(1)))
            continue
        full = os.path.normpath(os.path.join(os.path.dirname(rel), path)).replace("\\", "/")
        if not os.path.exists(os.path.join(ROOT, full)):
            errors.append("{0}: 目标文件不存在 -> {1}".format(rel, target))
        elif anchor and anchor not in anchors_by_file.get(full, set()):
            errors.append("{0}: 锚点不存在 -> {1}".format(rel, target))

    left = re.findall(
        r"第\s*\d+(?:\s*[、,]\s*\d+)*\s*章|第\s*\d+\.\d+\s*节|附录\s*[ABC](?:\.\d+)?|见\s*\d+\.\d+",
        re.sub(r"\[[^\]]*\]\([^)]*\)", "", text),
    )
    if left:
        warnings.append("{0}: 未转链的引用 {1}".format(rel, left[:5]))

    lines = text.split("\n")
    in_fence = False
    for i, line in enumerate(lines, 1):
        if line.startswith("```"):
            if not in_fence and not line[3:].strip():
                errors.append("{0}:{1}: 代码块缺少语言标记".format(rel, i))
            in_fence = not in_fence

print("校验目录:", ROOT)
print("Markdown 文件数:", len(md_files))
print("错误:", len(errors))
for e in errors:
    print("  [ERR]", e)
print("警告:", len(warnings))
for w in warnings:
    print("  [WARN]", w)
