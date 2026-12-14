# -*- coding: utf-8 -*-
"""把 GitBook 3.2.3 安装到 gitbook-cli 的运行时缓存目录。

不调用 `gitbook fetch`：该命令走 gitbook-cli 内置的 npm 5.1.0，
在 Node 12 下会因 graceful-fs 兼容问题中断。这里用环境里的 npm 6
下载 tarball、解包到版本目录根部，再安装依赖，得到与 fetch 相同的结构。

缓存根目录可用 GITBOOK_DIR 覆盖，默认 ~/.gitbook。
"""
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile

VERSION = "3.2.3"
NPM = "npm"
ROOT = os.environ.get("GITBOOK_DIR") or os.path.join(os.path.expanduser("~"), ".gitbook")
TARGET = os.path.abspath(os.path.join(ROOT, "versions", VERSION))
PKG = os.path.join(TARGET, "package.json")


def already_installed():
    if not os.path.isfile(PKG):
        return False
    try:
        with open(PKG, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get("name") == "gitbook" and data.get("version") == VERSION
    except (OSError, ValueError):
        return False


def run(cmd, cwd=None, capture=False):
    print("+", cmd)
    return subprocess.run(
        cmd, cwd=cwd, shell=True, capture_output=capture, text=capture
    )


def main():
    if already_installed():
        print("GitBook 运行时已安装，跳过:", TARGET)
        return 0

    if os.path.exists(TARGET) and os.listdir(TARGET):
        print(
            "目标目录存在但不是有效的 GitBook {0} 运行时: {1}\n"
            "请把 GITBOOK_DIR 指向一个空目录后重试。".format(VERSION, TARGET),
            file=sys.stderr,
        )
        return 1

    staging = tempfile.mkdtemp(prefix="gitbook-pack-")
    try:
        packed = run(
            "{0} pack gitbook@{1}".format(NPM, VERSION), cwd=staging, capture=True
        )
        if packed.returncode:
            print(packed.stdout, file=sys.stderr)
            print(packed.stderr, file=sys.stderr)
            return packed.returncode

        lines = [line.strip() for line in packed.stdout.splitlines() if line.strip()]
        tarball = os.path.join(staging, lines[-1])
        if not os.path.isfile(tarball):
            print("npm pack 未生成 tarball: {0}".format(lines[-1:]), file=sys.stderr)
            return 1

        os.makedirs(TARGET, exist_ok=True)
        with tarfile.open(tarball, "r:gz") as tf:
            members = []
            for member in tf.getmembers():
                parts = member.name.split("/")
                if len(parts) < 2:
                    continue
                member.name = "/".join(parts[1:])
                members.append(member)
            tf.extractall(TARGET, members=members)

        installed = run("{0} install --no-audit --no-fund".format(NPM), cwd=TARGET)
        return installed.returncode
    finally:
        shutil.rmtree(staging, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
