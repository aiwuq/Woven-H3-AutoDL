#!/usr/bin/env bash
set -eu

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
exec .venv/bin/python -u main.py --listen "${COMFYUI_LISTEN:-0.0.0.0}" --port "${COMFYUI_PORT:-6006}" \
  --disable-auto-launch --disable-all-custom-nodes --whitelist-custom-nodes \
  ComfyUI-KJNodes ComfyUI-VideoHelperSuite goohai_group_controls_pinned websocket_image_save.py zengfan_optional_audio zengfan_pod_compat
