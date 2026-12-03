#!/usr/bin/env python3
"""Verify and attach the selected Woven runtime's default weights."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def required_models(runtime, variant="drama-anime"):
    if variant == "high-motion":
        return json.loads(Path(__file__).with_name("high_motion_models.json").read_text(encoding="utf-8"))
    manifest = json.loads((runtime / "h3-release/models.json").read_text(encoding="utf-8"))
    return [model for model in manifest["models"] if model["activeByDefault"]]


def prepare(runtime, weights, sources, download, variant="drama-anime"):
    models = required_models(runtime, variant)
    if variant == "high-motion":
        sources = {model["file"]: model["url"] for model in models}
    paths = [weights / model["file"] for model in models]

    mounts = {}
    for model, path in zip(models, paths):
        if "art_mount" not in model or path.is_file():
            continue
        mount = Path(model["art_mount"])
        try:
            if mount.is_file():
                check_file(mount, model)
                mounts[path] = mount
        except (OSError, ValueError):
            if not download:
                raise

    missing = [(model, path) for model, path in zip(models, paths) if not path.is_file() and path not in mounts]
    if download and missing:
        weights.mkdir(parents=True, exist_ok=True)
        pending_bytes = sum(
            max(0, model["bytes"] - partial.stat().st_size) if partial.is_file() else model["bytes"]
            for model, path in missing
            for partial in (path.with_suffix(".safetensors.part"),)
        )
        if shutil.disk_usage(weights).free < pending_bytes:
            raise ValueError(f"模型目录还需要 {pending_bytes / 2**30:.2f} GiB 可用空间")

    for model, path in zip(models, paths):
        source = mounts.get(path, path)
        if path not in mounts and not path.is_file() and download:
            path.parent.mkdir(parents=True, exist_ok=True)
            partial = path.with_suffix(".safetensors.part")
            if not partial.is_file() or partial.stat().st_size < model["bytes"]:
                command = [
                    "curl", "--fail", "--location", "--proto", "=https", "--proto-redir", "=https",
                    "--connect-timeout", "15", "--retry", "2", "--continue-at", "-", "--output", str(partial),
                ]
                urls = [url for url in (model.get("mirror"), sources[model["file"]], model.get("fallback")) if url]
                for url in urls[:-1]:
                    try:
                        subprocess.run([*command, url], check=True)
                    except subprocess.CalledProcessError:
                        continue
                    break
                else:
                    subprocess.run([*command, urls[-1]], check=True)
            check_file(partial, model)
            partial.rename(path)
        elif path not in mounts:
            check_file(path, model)

        target = runtime / model["file"]
        attach_model(target, source, path, model.get("art_mount"))
        print(f"已校验 {path.name}", flush=True)


def attach_model(target, source, private, art_mount):
    source = source.resolve()
    if not target.is_symlink() and not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        target.symlink_to(source)
        return

    current = target.resolve()
    if current == source:
        return
    if not target.is_symlink() or not art_mount or current not in (private.resolve(), Path(art_mount).resolve()):
        raise ValueError(f"模型链接已指向其他文件 {target}")

    temporary_link = target.with_name(f".{target.name}.{os.getpid()}.link")
    temporary_link.symlink_to(source)
    try:
        temporary_link.replace(target)
    finally:
        temporary_link.unlink(missing_ok=True)


def check_file(path, model):
    if not path.is_file():
        raise ValueError(f"缺少模型 {path}")
    if path.stat().st_size != model["bytes"]:
        raise ValueError(f"模型文件大小不符 {path}")
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != model["sha256"]:
            raise ValueError(f"模型 SHA-256 不符 {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", nargs="?", default="drama-anime", choices=("drama-anime", "high-motion"))
    parser.add_argument("--download", action="store_true", help="下载缺少的固定版本权重")
    args = parser.parse_args()
    try:
        if args.variant == "high-motion":
            prepare(Path("/root/ComfyUI"), Path("/root/autodl-tmp/woven-h3-high-motion"), {}, args.download, args.variant)
        else:
            sources = json.loads(Path(__file__).with_name("model_sources.json").read_text(encoding="utf-8"))
            prepare(Path("/root/woven-h3/ComfyUI"), Path("/root/autodl-tmp/woven-h3"), sources, args.download)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"模型准备失败。{error}\n")
    print(f"{'高动态版' if args.variant == 'high-motion' else '综合版'}默认权重已就绪")


if __name__ == "__main__":
    main()
