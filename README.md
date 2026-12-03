# Woven H3 for AutoDL.Art

两套镜像使用现有 MiniMax H3 工作流。使用 AutoDL.Art 的定制服务入口打开 ComfyUI，再按自己的分镜和参考素材生成视频。

| 应用 | 发布名称 | 原镜像入口 |
| --- | --- | --- |
| Woven H3 · AI 真人剧与动漫生成 | `WovenH3DramaAnime` | 普通容器 `/root/woven-h3/ComfyUI/h3-release/start.sh`，原 AutoDL.Art 实例 `/root/autodl-tmp/zengfan-v101/boot.sh` |
| Woven H3 · 高动态动作视频生成 | `WovenH3HighMotion` | 普通容器 `/root/ComfyUI/h3-release/high-motion-start.sh`，原 AutoDL.Art 实例 `/root/autodl-tmp/woven-h3-dynamic-upload/boot-autodl-woven-h3-dynamic.sh` |

## 部署后的检查

1. 从对应私有镜像创建测试实例，不继承旧实例工作目录。
2. 在 `/root/Woven-H3-AutoDL` 中运行 `python3 launch.py drama-anime` 或 `python3 launch.py high-motion`。旧版 AutoDL.Art 高动态镜像沿用自带的 `autodl-deploy.py serve`。发现 6006 已有服务时，入口会先核对服务身份。
3. 在实例内执行下面对应的命令。检查程序读取启动文件状态、ComfyUI 版本和实际加载的工作流节点。

```sh
python3 verify.py drama-anime
python3 verify.py high-motion
```

动态版原配置还提供内部 8189 端口，可用 `python3 verify.py high-motion --port 8189` 辅助诊断。通过 AutoDL.Art 的 WebUI 服务打开 ComfyUI，以 6006 实际返回的服务作为客户入口的验收依据。

`verify.py` 是只读预检。正式验收还需要从 6006 使用对应工作流提交一个镜头，下载视频并检查画面、时长和音轨。历史部署的出片记录不作为干净实例的验收结果。

## AutoDL.com 普通容器的综合版

ComfyUI 核心、原工作流、节点和启动脚本安装在系统盘的 `/root/woven-h3/ComfyUI`。普通容器的独立数据盘不会保存进镜像。每台新实例首次运行需准备 8 份默认权重，合计约 49.71 GiB。建议先在无卡模式下载和校验，完成后再切换至有卡模式。

```sh
cd /root/Woven-H3-AutoDL
/root/miniconda3/bin/python prepare_models.py --download
```

如果实例无法连接下载源，从 [固定版本下载表](model_sources.json) 获取原文件，并按表里的相对路径上传到 `/root/autodl-tmp/woven-h3`。上传后运行 `/root/miniconda3/bin/python prepare_models.py` 核对 SHA-256 并接入模型目录。默认工作流无需准备处于旁路状态的其他模型。

有卡模式启动命令为 `/root/miniconda3/bin/python /root/Woven-H3-AutoDL/launch.py drama-anime`。启动后打开 6006 的 WebUI。

## 高动态版权重准备

ComfyUI 与运行环境位于系统盘的 `/root/ComfyUI`。准备程序优先校验数据盘上的已有权重，其次检查 AutoDL.Art 实例挂载的公共权重。两种来源均会核对文件大小和 SHA-256。

普通容器如果缺少权重，请为全部 5 份权重预留约 80 GiB 数据盘空间。建议在无卡模式准备完成，再切换到有卡模式。`--download` 会尝试下载仍缺少的文件，优先使用清单中的 ModelScope 地址。

```sh
cd /root/Woven-H3-AutoDL
/root/ComfyUI/.venv/bin/python prepare_models.py high-motion --download
```

如果实例无法连接下载源，可从[高动态版权重清单](high_motion_models.json)取得固定版本，按清单相对路径上传到 `/root/autodl-tmp/woven-h3-high-motion`。去掉 `--download` 再运行准备命令即可核对 SHA-256 并接入模型目录。

有卡模式启动命令为 `/root/ComfyUI/.venv/bin/python /root/Woven-H3-AutoDL/launch.py high-motion`。启动后打开 6006 的 WebUI。
