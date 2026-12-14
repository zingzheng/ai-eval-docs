# -*- coding: utf-8 -*-
"""幂等修补 gitbook-cli 内置 npm 5.1.0 的 graceful-fs。

Node 12 的 fs.stat 接受 options 参数，graceful-fs 3.x 的二参数包装函数会把
options 误认为 callback，触发 TypeError: cb.apply is not a function。
处理方式是让 statFix 直接返回原生实现。

路径可用 GITBOOK_CLI_NPM_FS 覆盖，便于测试。
"""
import os
import subprocess
import sys

MARKER = "the legacy 2-arg wrapper breaks on that signature"
ANCHOR = "function statFix (orig) {\n  if (!orig) return orig\n"


def resolve_path():
    explicit = os.environ.get("GITBOOK_CLI_NPM_FS")
    if explicit:
        return os.path.abspath(os.path.expanduser(explicit))
    root = subprocess.check_output(["npm", "root", "-g"], text=True).strip()
    return os.path.abspath(
        os.path.join(
            root,
            "gitbook-cli",
            "node_modules",
            "npm",
            "node_modules",
            "graceful-fs",
            "polyfills.js",
        )
    )


def patch(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    if MARKER in text:
        print("gitbook-cli graceful-fs 已修补，跳过:", path)
        return True

    if ANCHOR not in text:
        print("未找到 statFix 锚点，无法修补:", path, file=sys.stderr)
        return False

    insertion = (
        ANCHOR
        + "  // Node >= 12 fixed uid/gid and added an options argument to fs.stat;\n"
        + "  // " + MARKER + ". Return native impl.\n"
        + "  return orig\n"
    )
    new_text = text.replace(ANCHOR, insertion, 1)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(new_text)
    print("gitbook-cli graceful-fs 修补完成:", path)
    return True


if __name__ == "__main__":
    target = resolve_path()
    if not os.path.isfile(target):
        print("找不到目标文件: {0}".format(target), file=sys.stderr)
        sys.exit(1)
    sys.exit(0 if patch(target) else 1)
