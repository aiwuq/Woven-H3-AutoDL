# Woven H3 for AutoDL.Art

两套镜像使用现有 MiniMax H3 工作流。使用 AutoDL.Art 的定制服务入口打开 ComfyUI，再按自己的分镜和参考素材生成视频。

| 应用 | 发布名称 | 原镜像入口 |
| --- | --- | --- |
| Woven H3 · AI 真人剧与动漫生成 | `WovenH3DramaAnime` | `/root/autodl-tmp/zengfan-v101/boot.sh` |
| Woven H3 · 高动态动作视频生成 | `WovenH3HighMotion` | `/root/autodl-tmp/woven-h3-dynamic-upload/boot-autodl-woven-h3-dynamic.sh` |

## 部署后的检查

1. 从对应私有镜像创建测试实例，不继承旧实例工作目录。
2. 在 `/root/Woven-H3-AutoDL` 中运行 `python3 launch.py drama-anime` 或 `python3 launch.py high-motion`。动态版沿用镜像现有的 `autodl-deploy.py serve`，把监听端口指定为 6006。发现 6006 已有服务时，入口会先核对服务身份。
3. 在实例内执行下面对应的命令。检查程序读取启动文件状态、ComfyUI 版本和实际加载的工作流节点。

```sh
python3 verify.py drama-anime
python3 verify.py high-motion
```

动态版原配置还提供内部 8189 端口，可用 `python3 verify.py high-motion --port 8189` 辅助诊断。通过 AutoDL.Art 的 WebUI 服务打开 ComfyUI，以 6006 实际返回的服务作为客户入口的验收依据。

`verify.py` 是只读预检。正式验收还需要从 6006 使用对应工作流提交一个镜头，下载视频并检查画面、时长和音轨。历史部署的出片记录不作为干净实例的验收结果。
