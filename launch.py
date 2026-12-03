#!/usr/bin/env python3
"""Launch the saved Woven workflow runtime on the customer WebUI port."""

import argparse
import socket
import subprocess
import sys
from pathlib import Path

from verify import VARIANTS, verify


WEBUI_PORT = 6006


def startup(root, variant):
    boot = root / VARIANTS[variant][0]
    if not boot.is_file():
        raise ValueError(f"镜像缺少原启动脚本 {boot}")

    if variant == "drama-anime":
        return ["bash", str(boot)], boot.parent

    deploy = boot.parent / "autodl-deploy.py"
    python = root / "ComfyUI/.venv/bin/python"
    for path in (deploy, python):
        if not path.is_file():
            raise ValueError(f"镜像缺少动态版启动依赖 {path}")

    return [sys.executable, str(deploy), "serve", "--python", str(python), "--port", str(WEBUI_PORT)], boot.parent


def port_is_open(port):
    try:
        connection = socket.create_connection(("127.0.0.1", port), timeout=2)
    except ConnectionRefusedError:
        return False
    with connection:
        return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=VARIANTS)
    args = parser.parse_args()
    root = Path("/root")
    try:
        if port_is_open(WEBUI_PORT):
            verify(args.variant, root, WEBUI_PORT)
            print(f"Woven 已在 {WEBUI_PORT} 运行")
            return

        command, directory = startup(root, args.variant)
        subprocess.run(command, cwd=directory, check=True)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"启动失败。{error}\n")


if __name__ == "__main__":
    main()
