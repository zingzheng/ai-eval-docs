# -*- coding: utf-8 -*-
"""幂等修补 GitBook 3.2.3 依赖的 cpr@1.1.1。

问题：cpr 的 confirm() 在复制完成后立即 stat 目标文件；Windows 上刚写入的文件
可能短暂不可见，瞬时 ENOENT 会被当作致命错误，导致资源复制阶段中断。

处理：在 confirm() 内把 ENOENT 视为有效目标，其余错误仍然上报。
脚本可重复执行；已经修补时不做改动。
"""
import os
import re
import sys

MARKER = "Ignore transient ENOENT on Windows"
VERSION = "3.2.3"
DEFAULT_REL = os.path.join("versions", VERSION, "node_modules", "cpr", "lib", "index.js")


def resolve_path():
    explicit = os.environ.get("GITBOOK_CPR_PATH")
    if explicit:
        return os.path.abspath(os.path.expanduser(explicit))
    root = os.environ.get("GITBOOK_DIR") or os.path.join(os.path.expanduser("~"), ".gitbook")
    return os.path.abspath(os.path.join(root, DEFAULT_REL))


def patch(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    if MARKER in text:
        print("cpr 已修补，跳过:", path)
        return True

    start = text.find("var confirm = function")
    end = text.find("var cpr = function", start)
    if start < 0 or end < 0:
        print("未在 cpr 中找到 confirm 函数，无法修补:", path, file=sys.stderr)
        return False

    block = text[start:end]
    pattern = re.compile(
        r"(?m)^(?P<indent>[ \t]*)if \(err\) \{\n"
        r"(?P=indent)[ \t]+errors\.push\(err\);\n"
        r"(?P=indent)\} else \{"
    )
    matches = list(pattern.finditer(block))
    if len(matches) != 1:
        print(
            "confirm 中匹配的 if (err) 块数量异常: {0}，未做修改".format(len(matches)),
            file=sys.stderr,
        )
        return False

    m = matches[0]
    i = m.group("indent")
    replacement = "\n".join(
        [
            i + "if (err) {",
            i + "    // " + MARKER + " where a just-copied file",
            i + "    // may not be visible to stat yet; treat it as a valid target.",
            i + "    if (err.code === 'ENOENT') {",
            i + "        f.push(file);",
            i + "    } else {",
            i + "        errors.push(err);",
            i + "    }",
            i + "} else {",
        ]
    )
    new_block = block[: m.start()] + replacement + block[m.end() :]
    new_text = text[:start] + new_block + text[end:]

    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(new_text)
    print("cpr 修补完成:", path)
    return True


if __name__ == "__main__":
    target = resolve_path()
    if not os.path.isfile(target):
        print("找不到 cpr 文件: {0}".format(target), file=sys.stderr)
        print("请先执行 npm run fetch:gitbook，或设置 GITBOOK_CPR_PATH。", file=sys.stderr)
        sys.exit(1)
    sys.exit(0 if patch(target) else 1)
