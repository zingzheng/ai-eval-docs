# -*- coding: utf-8 -*-
"""
将 ai-eval 的章节稿转换为 GitBook 可发布目录。

默认输入：脚本所在目录下的 15 个 Markdown 文件与 research/ 目录
默认输出：脚本所在目录下的 gitbook/

转换内容：
1. 把原稿按部分分目录写入输出目录
2. 把"第 X 章 / 第 X.Y 节 / 附录 X / research/xxx"等纯文本引用改为站内相对链接
3. 无语言标记的代码块补 text，保留 yaml
4. 统一"本章结论"为加粗块引用
原文件不改动。book.json、SUMMARY.md、README.md 由人工维护，不在此脚本中生成。

可用 --src / --out 覆盖默认路径，便于在任意机器或 CI 中运行。
"""
import argparse
import os
import re
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
_parser = argparse.ArgumentParser(description=__doc__)
_parser.add_argument("--src", default=BASE, help="原稿所在目录，默认脚本所在目录")
_parser.add_argument(
    "--out", default=os.path.join(BASE, "gitbook"), help="GitBook 根目录，默认 ./gitbook"
)
_args = _parser.parse_args()

SRC = os.path.abspath(_args.src)
OUT = os.path.abspath(_args.out)

# 源文件 -> 输出路径
FILES = {
    "01-岗位画像.md": "part1-orientation/01-岗位画像.md",
    "02-被测对象-模型Agent与Harness.md": "part1-orientation/02-被测对象-模型Agent与Harness.md",
    "03-评测形式化与评分器工程.md": "part2-methods/03-评测形式化与评分器工程.md",
    "04-基准有效性.md": "part2-methods/04-基准有效性.md",
    "05-公开基准地图.md": "part2-methods/05-公开基准地图.md",
    "06-统计与实验设计.md": "part2-methods/06-统计与实验设计.md",
    "07-评测集工程.md": "part3-engineering/07-评测集工程.md",
    "08-持续评测与平台工程.md": "part3-engineering/08-持续评测与平台工程.md",
    "09-安全与越权评测.md": "part3-engineering/09-安全与越权评测.md",
    "10-开源框架与工具链.md": "part3-engineering/10-开源框架与工具链.md",
    "11-落地案例拆解.md": "part4-cases/11-落地案例拆解.md",
    "附录A-JD索引.md": "part4-cases/附录A-JD索引.md",
    "附录B-术语表.md": "part4-cases/附录B-术语表.md",
    "附录C-参考来源与核实状态.md": "part4-cases/附录C-参考来源与核实状态.md",
}

CHAPTERS = {
    1: "part1-orientation/01-岗位画像.md",
    2: "part1-orientation/02-被测对象-模型Agent与Harness.md",
    3: "part2-methods/03-评测形式化与评分器工程.md",
    4: "part2-methods/04-基准有效性.md",
    5: "part2-methods/05-公开基准地图.md",
    6: "part2-methods/06-统计与实验设计.md",
    7: "part3-engineering/07-评测集工程.md",
    8: "part3-engineering/08-持续评测与平台工程.md",
    9: "part3-engineering/09-安全与越权评测.md",
    10: "part3-engineering/10-开源框架与工具链.md",
    11: "part4-cases/11-落地案例拆解.md",
}

APPENDIX = {
    "A": "part4-cases/附录A-JD索引.md",
    "B": "part4-cases/附录B-术语表.md",
    "C": "part4-cases/附录C-参考来源与核实状态.md",
}

CORPUS = "research/jd-corpus.md"
TALLY = "research/jd_tally.py"


def slug(title):
    """GitHub/GitBook 风格标题锚点。"""
    s = title.strip().lower()
    s = re.sub(r"[^\w\u4e00-\u9fff\s-]", "", s)
    s = re.sub(r"\s+", "-", s.strip())
    return s


def rel(from_file, to_file, anchor=None):
    p = os.path.relpath(to_file, os.path.dirname(from_file)).replace("\\", "/")
    if not p.startswith("."):
        p = "./" + p
    return p + ("#" + anchor if anchor else "")


# 收集小节锚点：(输出文件, 小节号) -> 锚点
anchors = {}
for src, dst in FILES.items():
    with open(os.path.join(SRC, src), "r", encoding="utf-8") as f:
        text = f.read()
    for m in re.finditer(r"^#{2,4}\s+([0-9]+(?:\.[0-9]+)+|[ABC]\.\d+)\s+(.+)$", text, re.M):
        # 锚点须与 GitBook 依据完整标题（含小节号）生成的 slug 一致
        anchors[(dst, m.group(1))] = slug(m.group(1) + " " + m.group(2))

REF_RE = re.compile(
    r"第\s*\d+(?:\s*[、,]\s*\d+)*\s*章"
    r"|第\s*\d+\.\d+\s*节"
    r"|附录\s*[ABC](?:\.\d+)?"
    r"|见\s*\d+\.\d+"
    r"|`research/jd-corpus\.md`"
    r"|`research/jd_tally\.py`"
)


def replace_ref(m, from_file):
    tok = m.group(0)
    if tok.startswith("第") and tok.endswith("章"):
        nums = re.findall(r"\d+", tok)
        return "、".join(
            "[第 {0} 章]({1})".format(n, rel(from_file, CHAPTERS[int(n)])) for n in nums
        )
    if tok.startswith("第") and tok.endswith("节"):
        num = re.search(r"\d+\.\d+", tok).group(0)
        ch = int(num.split(".")[0])
        return "[第 {0} 节]({1})".format(
            num, rel(from_file, CHAPTERS[ch], anchors.get((CHAPTERS[ch], num)))
        )
    if tok.startswith("附录"):
        key = re.search(r"[ABC](?:\.\d+)?", tok).group(0)
        base = key.split(".")[0]
        a = anchors.get((APPENDIX[base], key)) if "." in key else None
        return "[{0}]({1})".format(tok, rel(from_file, APPENDIX[base], a))
    if tok.startswith("见"):
        num = re.search(r"\d+\.\d+", tok).group(0)
        ch = int(num.split(".")[0])
        return "[见 {0}]({1})".format(
            num, rel(from_file, CHAPTERS[ch], anchors.get((CHAPTERS[ch], num)))
        )
    if "jd-corpus" in tok:
        return "[research/jd-corpus.md]({0})".format(rel(from_file, CORPUS))
    if "jd_tally" in tok:
        return "[research/jd_tally.py]({0})".format(rel(from_file, TALLY))
    return tok


def normalize_fences(text):
    out, in_fence = [], False
    for line in text.split("\n"):
        if line.startswith("```"):
            if not in_fence:
                lang = line[3:].strip()
                out.append("```" + (lang if lang else "text"))
                in_fence = True
            else:
                out.append("```")
                in_fence = False
        else:
            out.append(line)
    return "\n".join(out)


# 生成章节文件
for src, dst in FILES.items():
    with open(os.path.join(SRC, src), "r", encoding="utf-8") as f:
        text = f.read()
    text = normalize_fences(text)
    text = text.replace("> 本章结论\n", "> **本章结论**\n", 1)
    text = REF_RE.sub(lambda m: replace_ref(m, dst), text)
    target = os.path.join(OUT, dst)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

# 复制研究资料
os.makedirs(os.path.join(OUT, "research"), exist_ok=True)
for name in ("jd-corpus.md", "jd_tally.py"):
    shutil.copyfile(os.path.join(SRC, "research", name), os.path.join(OUT, "research", name))

os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
with open(os.path.join(OUT, "assets", ".gitkeep"), "w", encoding="utf-8") as f:
    f.write("")

print("章节文件：", len(FILES))
print("小节锚点：", len(anchors))
print("输出目录：", OUT)
