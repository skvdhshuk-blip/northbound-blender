# 一路向北 · Northbound

一辆白色 AE86，一辆黑色奔驰。夏天两个人走过同一座栈桥，雨夜两辆车在山路上分开。天亮时，莲把副驾的出风口拨回了原位。

**[下载可编辑的 Blender 工程 · 410 MiB](https://github.com/skvdhshuk-blip/northbound-blender/releases/download/v2.0.0/Northbound-v2.blend)**　·　[发布页与校验文件](https://github.com/skvdhshuk-blip/northbound-blender/releases/tag/v2.0.0)　·　[分镜表](shots/Edit.csv)　·　[素材署名](CREDITS.md)

![从雨夜的山路、夏日栈桥到清晨湖面，按叙事顺序排列的二十帧预览](preview/storyboard.jpg)

## 打开工程

1. 用 **Blender 5.2 LTS** 打开下载的 `Northbound-v2.blend`。场景、材质、62 张贴图、骨骼、动画和环境声都在文件里。可离线打开，无需 API 密钥或额外插件。
2. 在时间线输入下表中的帧号。按小键盘 `0` 进出相机视角，按 `F12` 渲染当前帧。道路、湖面、码头、两辆车的内饰和角色均可在三维视图中检查。
3. 序列编辑器第 2 轨是自制的雨声、轮胎、发动机与车内音效。第 1 轨留空。如有获授权的配乐，可从第 1 帧对齐添加。

全片采用 Cycles，分辨率为 3840 × 2160，每秒 24 帧。时间线从第 1 帧到第 7,062 帧，共 88 个镜头，时长 4 分 54.25 秒。

| 帧号 | 镜头 | 可以查看的细节 |
| ---: | ---: | --- |
| 25 | 01 | 雨雾中的 AE86 和路面反光 |
| 1124 | 14 | 驾驶员手腕、方向盘和前轮的联动 |
| 1362 | 18 | 栈桥步行，澪握着汽水罐走在莲前面 |
| 2025 | 25 | 伞下拉开奔驰车门时的手指和把手 |
| 2099 | 26 | 司机转头，澪系上安全带 |
| 3454 | 45 | 低机位的步行、裤脚和鞋底接触 |
| 5430 | 69 | 两辆车驶向不同岔路 |
| 6541 | 84 | 副驾驶一侧的出风口 |

## 取得源文件

仓库主分支包含场景生成脚本、原始模型、纹理、环境光、动作数据、环境声和镜头表。**预先搭好的 `.blend` 在 Releases 中**，单独下载就能编辑。若想把两者放在一起，在装有 Git 和 curl 的终端运行以下命令。

```sh
git clone https://github.com/skvdhshuk-blip/northbound-blender.git
cd northbound-blender
curl -fL --retry 3 -o Northbound-v2.blend https://github.com/skvdhshuk-blip/northbound-blender/releases/download/v2.0.0/Northbound-v2.blend
shasum -a 256 -c SHA256SUMS
```

| 目录或文件 | 内容 |
| --- | --- |
| [assets/](assets/) | 两辆车的 GLB、路面与建筑贴图、天空光照，以及相纸上的合照 |
| [assets/cast/](assets/cast/) | 莲、澪、圭三个角色的模型和骨骼，另有两套 Meshy 步行动作 |
| [src/](src/) | Blender 场景生成、灯光、镜头、人物、车辆、环境声和制作工具 |
| [src/motion_v2/](src/motion_v2/) | 第 14、18、45 镜的动作修订脚本及三个镜头的关键帧数据 |
| [shots/](shots/) | [剪辑时间表](shots/Edit.csv) 与 [摄影机参数](shots/Camera.csv) |
| [music/Road.flac](music/Road.flac) | 与场景同步的立体声环境音，由 [foley.py](src/foley.py) 在本地合成 |

## 从素材重建场景

重建脚本沿用制作时的 Apple 芯片 Mac、Metal 与 macOS 日文字体。发布版已把路牌和文字转成网格，在其他平台可直接打开打包工程。以下命令需要 Blender 5.2，且终端中能运行 `blender`。

1. 在一个**没有同名工程文件的新克隆目录**中执行以下两条命令。第一条创建基础场景，第二条写入动作修订。两条命令都会保留已有同名工程并停止，避免覆盖手工编辑。

```sh
blender -b --factory-startup --python-exit-code 1 -P src/build.py
blender -b --factory-startup Northbound.blend --python-exit-code 1 -P src/motion_v2/finish_scene.py
```

2. 打开新生成的 `Northbound-v2.blend`。转到第 14 镜可检查 `Wheel turn`，第 18、45 镜使用 `Ren • walk` 和 `Mio • walk`。这三个镜头共 220 帧。

3. 要在 Mac 上快速检查这三段动作，可以只渲染每段的首帧、中间帧和尾帧。预览写入 `work/check/`，不修改工程。

```sh
SHOTS="14 18 45" REVIEW=check python3 src/render.py
```

完整批量渲染使用 `python3 src/render.py`，默认读取修订版并跳过已完成的 JPEG。修改镜头后，请先移走 `frames/` 中对应的旧帧。声音分析和成片合成脚本使用创作者本地提供的曲目文件，打开和重建三维场景不依赖这些文件。

## 创作与署名

这是以《一路向北》为灵感的非官方三维短片。人物由 Meshy 生成基础网格、绑定和步行动作，手部造型、角色表演、车辆动画、场景与摄影在 Blender 中完成。制作过程中使用了 Codex 与 GPT-6.3 Astra。

原唱录音、歌曲混音、歌词、专辑封面和带歌曲的成片未随工程发布。两辆车的原模型均按 CC BY 4.0 提供，原作者、来源和改动详见 [CREDITS.md](CREDITS.md)。单独的 Blender 工程也内置了这份署名。仓库未为其余内容另行指定统一的开源许可。
