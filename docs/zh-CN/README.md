# Tennis Coach · Codex 网球教练

[English](../../README.md) · **简体中文** · [Français](../fr/README.md) · [Español](../es/README.md)

把训练录像整理成按回合检索的视频库，结合画面复盘球技，或在浏览器里挑选精彩片段，剪成个人集锦。

**由你决定哪些球入选。** Codex 可以找出同一回合内的连续击球，给挥拍动作加上慢镜头，再剪出一个初版。打开本地选片页面，就能预览、筛选、添加片段并调整顺序。导出选片清单，或把片段编号粘贴给 Codex。最终的 MP4 会按你选定的顺序划分章节。

| 想做什么 | 你会得到什么 |
| --- | --- |
| 剪辑训练录像 | 带编号和时间戳的回合片段，可搜索的本地播放器，还能选择连续播放 |
| 复盘自己或对手的表现 | 逐帧画面、技术点评、各项击球技术的非正式评级和训练建议 |
| 结合多个机位 | 同步对照画面、回合中途切换视角，或用另一机位原速回放 |
| 制作精彩集锦 | 独立的慢动作 MP4 片段、封面图、初剪版和离线选片页面 |
| 为集锦配乐 | 可只保留球场原声，也可生成节奏与击球同步的原创纯音乐，或混入本地音乐并突出击球声 |

## 安装

将下面的提示词发给 Codex，安装 [tennis-coach 技能](../../skills/tennis-coach)。

> 请用 $skill-installer 从 https://github.com/YongkangLi/tennis-coach/tree/main/skills/tennis-coach 安装 tennis-coach 技能。

如需手动安装，请先克隆本仓库，再把整个 `skills/tennis-coach` 文件夹复制到 Codex 的技能目录，保留所有子目录及其结构。安装后重启 Codex 以加载技能。

请使用 Python 3.11 或更高版本。安装 FFmpeg 和 ffprobe，确保能通过 `PATH` 调用它们。FFmpeg 需支持用 libx264 编码 H.264 视频和用 AAC 编码音频。如果只安装了技能，可以让 Codex 根据技能目录中的 `requirements.txt` 配置 Python 环境。

演示需要完整仓库里的 `examples/` 目录。请先克隆仓库，如果已有完整副本，可跳过这一步。

```sh
git clone https://github.com/YongkangLi/tennis-coach.git
cd tennis-coach
```

在 macOS 或 Linux 终端中，进入克隆好的仓库根目录，运行以下命令创建虚拟环境并安装 Python 依赖。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r skills/tennis-coach/requirements.txt
```

如有需要，告诉 Codex 使用哪个 Python 环境。可选的 MediaPipe 姿态分析需要单独下载模型。默认的画面分析流程无需该模型。

## 提示词示例

> $tennis-coach 请复盘 practice.mp4 里穿蓝衣服的球员。找出一拍重心稳定的正手和一拍仓促出手的正手，对比两个动作。给我两项针对性练习，并剪出能反复观看的片段。

> $tennis-coach 请对比对手接发球和相持时的表现。把热身练习和自由对抗分开分析，指出下次交手时有哪些规律值得进一步验证。

> $tennis-coach 请结合 side.mp4 和 baseline.mp4 两个机位的录像，找出同一回合里我至少击球两次的片段，优先选脚步漂亮或收拍干净利落的。先剪一版 90 秒的集锦，再生成一个交互式选片页面。

> $tennis-coach 请按 04、02、09 的顺序把我选的片段剪成集锦。最后一个回合再用第二个机位回放一次，配上节奏与击球同步的原创音乐。

## 没有录像也能试用选片页面

激活 Python 虚拟环境后，在仓库根目录运行以下命令，将演示文件写入新目录 `demo-output`。

```sh
python examples/demo.py demo-output
```

用浏览器打开 `demo-output/Picker/Pick your clips.html`。演示中的简易球场示意图和模拟击球声都在本地生成。点击 `+` 添加片段，用箭头调整顺序，再点击 **Play picks**（播放已选片段）依次预览。点击 **Save picks**（保存选择）下载 `picks.json`，或点击 **Copy numbers**（复制编号）后把编号粘贴给 Codex。

可以让 Codex 按你的选片清单生成视频，也可以运行以下示例命令，依次剪入 03 和 01 号片段。

```sh
python skills/tennis-coach/scripts/highlights.py reel demo-output/Picker \
  --ids 03,01 --music auto -o demo-output/final.mp4
```

要使用导出的清单，请将 `--ids 03,01` 换成 `--picks /path/to/picks.json`，并填入清单的实际路径。每次剪辑请使用新的输出文件名。预览时会依次播放各片段，只能听到球场原声。渲染成片时才会混入配乐。

## 使用自己的录像

- [录像与多机位同步（英文）](../../skills/tennis-coach/references/timing.md) 介绍运动检测、本地击球记录、多机位同步和裁剪片段的方法。
- [集锦剪辑方案与命令](../../skills/tennis-coach/references/highlights.zh-CN.md) 介绍如何标注触球时刻、调节播放速度、裁剪画面、切换视角、选片和配乐。
- [技术复盘格式（英文）](../../skills/tennis-coach/references/review.md) 介绍复盘报告、视频章节和球员进步记录。

运动检测只能找出可能出现击球的时间段。请先查看实际挥拍画面，再给技术打分或对齐配乐节拍。触球时刻可以从格式兼容的击球记录中读取，也可以对照录像手动标注。根据训练录像估算的水平仅供参考。分析对手的习惯时，还要考虑录像样本、来球情况和训练形式。

处理脚本和 HTML 播放器都在本地运行。请确保你有权使用所选的录像和音乐，并将录像、生成的复盘报告和比赛链接保存在仓库之外。本项目不含录像、登录凭据或模型权重。

## 测试与许可

运行 `python -m unittest discover -s tests -v` 即可使用临时生成的模拟音视频进行测试。

本项目新增的代码采用 [MIT 许可证（英文）](../../LICENSE)。随附的三个社区组件各自保留原有的许可证文件和声明。详情见[致谢与可选模型说明（英文）](../../skills/tennis-coach/references/sources.md)。本技能由社区独立开发。
