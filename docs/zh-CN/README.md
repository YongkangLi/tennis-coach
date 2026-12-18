# Tennis Coach｜用 Codex 复盘比赛、剪网球集锦

[English](../../README.md) · **简体中文** · [Français](../fr/README.md) · [Español](../es/README.md)

打完球，想再看一眼那记反手直线。打开录像一看，一个多小时，哪还记得那球是第几局打的？装好 [Tennis Coach](../../skills/tennis-coach)，就能这么问 Codex。

> $tennis-coach 帮我把 practice.mp4 按回合剪开，捡球、换边的空当都去掉。我穿蓝衣服，跟对面拉了几拍反手斜线，突然变了个直线。帮我找找是哪一分，前面那几拍也留着。

剪出来的每个回合都有编号，也标明了在原片里从几分几秒开始。打开本地回放页，可以按编号或时间找，也可以把所有回合连起来看。

## 球友们常聊的几个问题

把文件名换成自己的，再告诉 Codex 场上哪个人是你，就可以照着问了。

**正手老被球顶住，问题出在哪儿？**

> $tennis-coach 我是 practice.mp4 里穿蓝衣服的。帮我找两段打正手的录像，来球落点差不多，一次我站稳了打得很舒服，另一次却被球挤住了。把这两段剪出来，逐帧比比我最后几步是怎么调的。这个毛病怎么改？教我两个下次打球就能练的动作。

**下次再碰上这个对手，发球往哪儿发？**

> $tennis-coach practice.mp4 里我穿蓝衣服。我发到对手反手位的时候，他爱回斜线还是直线？换成正手位呢？再帮我看看相持时他怎么选线路。热身对拉的那段单算。挑几分给我看，下次交手我想试试换个发球落点。

也可以让 Codex 把关键动作拆成连续几帧，给正手、反手、发球分项打分。光看训练录像，评分和水平估计都只能作参考。想摸清对手的套路，还得多看几次他碰到类似的来球会怎么打。

**想剪个集锦发给球友？**

> $tennis-coach 我是穿蓝衣服的，side.mp4 是从场边拍的，baseline.mp4 是同一场球从底线后面拍的。帮我挑几分，每分至少有两拍是我打的。多留点跑动救球、回位再进攻的镜头，挥拍顺的地方放慢一点。先剪个一分半钟的版本，再给我个页面自己挑。

每段都有封面和单独的 MP4。打开选片页，按类别筛一遍，边看边挑，排好顺序后把编号发给 Codex 就行。

> $tennis-coach 就留 04、02、09，按这个顺序剪。最后那分打完，再从底线机位原速放一遍。配一段原创音乐，重拍尽量卡在击球声上，球场原声也留着。

两个角度的画面可以并排同步播放，也可以在回合中途切换。成片里每段都有章节，想回看哪一分就跳到哪一分。要自己调慢动作、切机位、换配乐，可以跟着[中文集锦教程](../../skills/tennis-coach/references/highlights.zh-CN.md)试一遍。

## 装到 Codex 里

把这句话发给 Codex，装好后重启 Codex。

> 请用 $skill-installer 安装这个技能 https://github.com/YongkangLi/tennis-coach/tree/main/skills/tennis-coach

也可以手动安装。下载完整仓库，把 `skills/tennis-coach` 整个文件夹连同子目录一起复制到 Codex 的技能目录，然后重启 Codex。

处理录像需要 Python 3.11 或更高版本。把 FFmpeg 和 ffprobe 加到 `PATH`，确保 FFmpeg 支持 H.264 视频编码（libx264）和 AAC 音频编码。告诉 Codex 用哪个 Python 环境，让它按技能目录里的 `requirements.txt` 安装依赖就行。只有用到 MediaPipe 做姿态分析时，才需要另外下载模型。

## 手头没录像？先试试选片

演示里有三个模拟回合，球场画面和击球声都在本地生成。单独安装技能时不带 `examples/`，所以要先下载完整仓库。如果已经下载过，直接进入仓库根目录就行。

```sh
git clone https://github.com/YongkangLi/tennis-coach.git
cd tennis-coach
```

在 macOS 或 Linux 终端里，先建个虚拟环境，装好依赖。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r skills/tennis-coach/requirements.txt
```

用下面这条命令生成演示文件。`demo-output` 要用一个还不存在的目录名。

```sh
python examples/demo.py demo-output
```

用浏览器打开 `demo-output/Picker/Pick your clips.html`，试着剪一版看看。

1. 点片段旁边的 `+`，先选 03，再选 01。想换个开头，就用箭头调一下顺序。
2. 在 **Export style** 里选平台。点 **Play picks** 可以连着看原来的片段，听球场原声。画面样式和配乐要等导出时才加上。
3. 用默认横版，点 **Copy numbers** 复制编号。选了平台，就点 **Copy request** 把剪辑要求复制给 Codex。点 **Save picks** 可以下载选片清单 `picks.json`，里面按顺序存着编号，选了平台也会一起保存。

也可以自己跑下面的命令，把 03 和 01 剪在一起，自动配乐，导出到 `demo-output/final.mp4`。

```sh
python skills/tennis-coach/scripts/highlights.py reel demo-output/Picker \
  --ids 03,01 --music auto -o demo-output/final.mp4
```

想按刚才选的顺序剪，就把 `--ids 03,01` 换成 `--picks /path/to/picks.json`，填上清单的实际路径。再导出一版时，记得换个文件名。

## 同样这两分，怎么剪成小红书练球日记？

> $tennis-coach 帮我把 demo-output/Picker 里的 03 和 01 剪成一篇小红书练球日记，先放 03。第一段打上“今天练变线”，配乐的重拍尽量卡在击球那一下。

```sh
python skills/tennis-coach/scripts/highlights.py reel demo-output/Picker \
  --ids 03,01 --platform rednote --headline "今天练变线" \
  --music auto -o demo-output/rednote.mp4
```

| `--platform` | 画幅 | 剪出来什么样 |
| --- | --- | --- |
| `rednote` | 3:4 | 小红书练球日记 |
| `instagram` | 9:16 | 标题简洁，节奏紧凑 |
| `facebook` | 9:16 | 适合 Reels，每分从头放到尾，配上标题 |
| `facebook-feed` | 4:5 | 同样保留完整回合和标题，适合信息流 |
| `tiktok` | 9:16 | 切得快，突出击球瞬间 |

默认导出 16:9 横版。上面的例子里，不想加字就把 `--headline "今天练变线"` 换成 `--no-text`。每段都想从头留到尾，加 `--keep-timing`。只想听球场原声，去掉 `--music auto`。成片只存本机，不会自动发布。

如果电脑上找不到中文字体，可以用 `--font` 指定本机的中文字体文件。

## 用自己的录像时

原片不用挪。哪天打的球，就去哪个日期的文件夹里找，比如 `20250412/`。自己的复盘在 `reports/player/`，对手的在 `reports/opponent/`。重新选片去 `highlights/`，看成片去 `videos/`。各平台的视频和封面在 `social/platform-edits/`，小红书图文在 `social/rednote/`。

- **怎么把慢动作卡在击球那一下？** 靠运动检测只能大致找到打球的片段。要给动作打分或让配乐卡准节奏，还得对照画面，确认球拍碰到球的那一刻。可以导入格式兼容的击球记录，也可以手动标记。详见[录像剪辑和多机位同步（英文）](../../skills/tennis-coach/references/timing.md)。
- **想看看这段时间练得怎么样？** 把几次条件相近的训练放在一起比。怎么整理复盘报告、设置视频章节和记录进步，见[训练复盘指南（英文）](../../skills/tennis-coach/references/review.md)。

剪辑脚本和回放页面都在本地运行。只用你有权使用的录像和音乐。自己的录像、复盘报告和比赛链接请放在仓库之外。仓库里不含录像、账号凭据或模型权重。

## 测试与许可

在仓库根目录运行 `python -m unittest discover -s tests -v` 即可测试。测试用的音视频会临时生成。

Tennis Coach 是社区独立开发的 Codex 技能。新增代码采用 [MIT 许可证](../../LICENSE)，随附的三个社区项目各自保留原有的许可证和声明。详见[项目来源和可选模型说明（英文）](../../skills/tennis-coach/references/sources.md)。
