# -*- coding: utf-8 -*-
"""安装可选的 X-AnyLabeling 环境（独立 conda 环境 xanylabel）。

用法：
    python scripts/install_xanylabel.py            # 安装/确认
    python scripts/install_xanylabel.py --check    # 只检查
    python scripts/install_xanylabel.py --force    # 已安装也重新 pip install
    python scripts/install_xanylabel.py --dry-run  # 只打印命令

不装进 GeYolo 的 yolo 环境：X-AnyLabeling 0.4.43 需要 PyQt6/Python 3.11，
与工作台的 PyQt5/Python 3.10 冲突。
"""

import argparse
import json
import os
import shutil
import subprocess
import sys

ENV_NAME = "xanylabel"
PY_VERSION = "3.11"
PACKAGE = "anylabeling==0.4.43"
MIRROR = "https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple"


def _windows():
    return os.name == "nt"


def find_conda():
    found = shutil.which("conda")
    candidates = [found] if found else []
    home = os.path.expanduser("~")
    if _windows():
        candidates += [
            r"D:\Anaconda\Scripts\conda.exe",
            r"D:\Anaconda\condabin\conda.bat",
            r"D:\Miniconda3\Scripts\conda.exe",
            os.path.join(home, "anaconda3", "Scripts", "conda.exe"),
            os.path.join(home, "miniconda3", "Scripts", "conda.exe"),
            r"C:\ProgramData\Anaconda3\Scripts\conda.exe",
            r"C:\ProgramData\Miniconda3\Scripts\conda.exe",
        ]
    else:
        candidates += [
            os.path.join(home, "anaconda3", "bin", "conda"),
            os.path.join(home, "miniconda3", "bin", "conda"),
            "/opt/conda/bin/conda",
        ]
    for path in _prefer_exe(candidates):
        if os.path.isfile(path):
            return path
    return None


def _prefer_exe(candidates):
    return sorted([path for path in candidates if path],
                  key=lambda path: 0 if path.lower().endswith(".exe") else 1)


def run(cmd, dry_run=False):
    if _windows() and cmd and str(cmd[0]).lower().endswith((".bat", ".cmd")):
        cmd = ["cmd", "/c"] + cmd
    print("$ " + subprocess.list2cmdline(cmd))
    if dry_run:
        return 0
    try:
        return subprocess.call(cmd)
    except OSError as exc:
        print(f"[错误] 执行失败: {exc}")
        return 1


def conda_info(conda):
    cmd = [conda, "info", "--json"]
    if conda.lower().endswith(".bat"):
        cmd = ["cmd", "/c"] + cmd
    try:
        output = subprocess.check_output(cmd, stderr=subprocess.STDOUT)
    except (OSError, subprocess.CalledProcessError):
        return {}
    try:
        data = json.loads(output.decode("utf-8", errors="replace"))
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def find_env(conda):
    data = conda_info(conda)
    for env in data.get("envs", []):
        if os.path.basename(os.path.normpath(env)) == ENV_NAME:
            return env
    roots = data.get("envs_dirs") or []
    if roots:
        guess = os.path.join(roots[0], ENV_NAME)
        if os.path.isdir(guess):
            return guess
    return None


def env_python(env_dir):
    return os.path.join(env_dir, "python.exe" if _windows() else "bin/python")


def anylabeling_exe(env_dir):
    if _windows():
        return os.path.join(env_dir, "Scripts", "anylabeling.exe")
    return os.path.join(env_dir, "bin", "anylabeling")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只检查，不安装")
    parser.add_argument("--dry-run", action="store_true", help="只打印命令")
    parser.add_argument("--force", action="store_true",
                        help="已安装也重新 pip install")
    args = parser.parse_args(argv)

    conda = find_conda()
    if not conda:
        print("[错误] 找不到 conda。请先安装 Anaconda/Miniconda，"
              "或把 conda 加入 PATH。")
        return 1
    print(f"conda: {conda}")

    env_dir = find_env(conda)
    if env_dir:
        print(f"环境: {env_dir}")
    else:
        print(f"环境: 未找到 {ENV_NAME}")
        if args.check:
            return 1
        rc = run([conda, "create", "-y", "-n", ENV_NAME,
                  f"python={PY_VERSION}"], args.dry_run)
        if rc != 0:
            return rc
        env_dir = find_env(conda)
        if not env_dir:
            if args.dry_run:
                print("[dry-run] 不创建环境，命令如上。")
                return 0
            print("[错误] 环境创建后仍找不到路径，请在 conda 中检查。")
            return 1
        print(f"环境: {env_dir}")

    python = env_python(env_dir)
    exe = anylabeling_exe(env_dir)
    if os.path.isfile(exe) and not args.force:
        print(f"已安装: {exe}")
        if args.check:
            return 0
        print("如需重装，请加 --force")
        return 0

    if args.check:
        print("未安装 anylabeling 入口。")
        return 1
    if not args.dry_run and not os.path.isfile(python):
        print(f"[错误] 找不到环境 Python: {python}")
        return 1

    rc = run([python, "-m", "pip", "install", "-U", "pip",
              "-i", MIRROR], args.dry_run)
    if rc != 0:
        return rc
    rc = run([python, "-m", "pip", "install", PACKAGE, "-i", MIRROR],
             args.dry_run)
    if rc != 0:
        return rc

    if not args.dry_run and not os.path.isfile(exe):
        print(f"[错误] 安装完成但未找到入口: {exe}")
        return 1
    print(f"完成: {exe}")
    print("在工作台「AI 标注」页选择该程序，"
          "或设置环境变量 XANYLABELING_EXE。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
