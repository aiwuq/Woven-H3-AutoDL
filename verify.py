#!/usr/bin/env python3
"""Check the exact Woven ComfyUI service exposed by an AutoDL instance."""

import argparse
import json
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


CORE_VERSION = "0.37.0"
CLASSIC_BOOTS = {
    "drama-anime": "woven-h3/ComfyUI/h3-release/start.sh",
    "high-motion": "ComfyUI/h3-release/high-motion-start.sh",
}
COMMON_NODES = ("MiniMaxH3ReferenceToVideo", "ZengFanH3ResolutionPreset", "VHS_VideoCombine")
VARIANTS = {
    "drama-anime": (
        "autodl-tmp/zengfan-v101/boot.sh",
        (*COMMON_NODES, "SelfLiftH3Sampler", "MiniMaxH3SigmaShift"),
    ),
    "high-motion": (
        "autodl-tmp/woven-h3-dynamic-upload/boot-autodl-woven-h3-dynamic.sh",
        (*COMMON_NODES, "ModelAttentionBackend", "BlockSparseAttention", "ManualSigmas"),
    ),
}


def boot_script(variant, instance_root):
    classic_boot = instance_root / CLASSIC_BOOTS[variant]
    if classic_boot.is_file():
        return classic_boot
    return instance_root / VARIANTS[variant][0]


def read_json(port, path):
    with urlopen(f"http://127.0.0.1:{port}{path}", timeout=10) as response:
        return json.load(response)


def verify(variant, instance_root, port):
    _, required_nodes = VARIANTS[variant]
    boot = boot_script(variant, instance_root)
    if not boot.is_file():
        raise ValueError(f"找不到当前镜像的启动脚本 {boot}")

    system = read_json(port, "/system_stats")
    version = system.get("system", {}).get("comfyui_version")
    if version != CORE_VERSION:
        raise ValueError(f"{port} 端口的 ComfyUI 为 {version or '未知版本'}，镜像要求 {CORE_VERSION}")

    nodes = read_json(port, "/object_info")
    missing = [name for name in required_nodes if name not in nodes]
    if missing:
        raise ValueError("缺少工作流节点 " + "、".join(missing))

    return {"variant": variant, "port": port, "comfyui": version, "requiredNodes": list(required_nodes)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=VARIANTS)
    parser.add_argument("--port", type=int, default=6006)
    parser.add_argument("--instance-root", type=Path, default=Path("/root"))
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("端口须在 1 到 65535 之间")

    try:
        result = verify(args.variant, args.instance_root, args.port)
    except (OSError, URLError, ValueError) as error:
        parser.exit(1, f"预检失败。{error}\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
