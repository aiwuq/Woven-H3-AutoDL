#!/usr/bin/env python3
"""Launch the saved Woven workflow runtime on the customer WebUI port."""

import argparse
import os
import socket
import subprocess
import sys
from pathlib import Path

from prepare_models import required_models
from verify import CLASSIC_BOOTS, VARIANTS, boot_script, verify


WEBUI_PORT = 6006


def startup(root, variant):
    boot = boot_script(variant, root)
    if not boot.is_file():
        raise ValueError(f"镜像缺少原启动脚本 {boot}")

    if boot == root / CLASSIC_BOOTS[variant]:
        runtime = boot.parent.parent
        for model in required_models(runtime, variant):
            path = runtime / model["file"]
            if not path.is_file() or path.stat().st_size != model["bytes"]:
                raise ValueError(f"模型未就绪 {path.name}，请先运行 prepare_models.py {variant}")
        env = {**os.environ, "COMFYUI_LISTEN": "0.0.0.0", "COMFYUI_PORT": str(WEBUI_PORT)}
        if variant == "drama-anime":
            python = root / "woven-h3/.venv/bin/python"
            if python.is_file():
                env["PYTHON"] = str(python)
        return ["bash", str(boot)], boot.parent, env

    if variant == "drama-anime":
        return ["bash", str(boot)], boot.parent, None

    deploy = boot.parent / "autodl-deploy.py"
    python = root / "ComfyUI/.venv/bin/python"
    for path in (deploy, python):
        if not path.is_file():
            raise ValueError(f"镜像缺少动态版启动依赖 {path}")

    command = [sys.executable, str(deploy), "serve", "--python", str(python), "--port", str(WEBUI_PORT)]
    return command, boot.parent, None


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

        command, directory, env = startup(root, args.variant)
        subprocess.run(command, cwd=directory, env=env, check=True)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"启动失败。{error}\n")


if __name__ == "__main__":
    main()
