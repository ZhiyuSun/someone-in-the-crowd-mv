# Someone in the Crowd · 用代码画的 MV

![最后一个和弦：所有人抬头](docs/cover.jpg)

《爱乐之城》（La La Land）插曲 *Someone in the Crowd* 的自制动画 MV，4 分 19 秒，1080p，30 帧。

每一帧都由这个仓库里的 Python 代码画出来：没有实拍，没有素材图，也没有用图像或视频生成模型。全片只有一个机位，镜头始终从正上方往下看。

> **English**: An unofficial animated music video for *Someone in the Crowd* from La La Land. All 7,788 frames are drawn in Python with cairo, NumPy and OpenCV, always from straight overhead. The song and its lyrics are not included; bring your own copy.

## 画面

![十二张剧照](docs/stills.jpg)

从正上方看，人只剩头顶和裙摆，谁都认不出谁。片子讲的就是在这样的人群里，怎样才算被看见。

| 时间 | 内容 | 代码 |
| --- | --- | --- |
| 0:00–0:15 | 公寓的平面图，派对邀请函从每扇门底下滑进来 | `mv/act1a.py` |
| 0:15–1:02 | 街道、大道、玻璃穹顶的舞厅 | `mv/act1b.py` |
| 1:02–2:28 | 她走进舞池，被每个人的颜色染上，最后消失在人群里 | `mv/act2.py` |
| 2:28–3:40 | 雪地。颜色从脚印里流走，全片第一次出现一张脸 | `mv/act3.py` |
| 3:40–4:19 | 重拍落下，颜色从她脚下铺满全城，所有人抬头 | `mv/act4.py` |

## 运行

需要 Python 3.13 或更新版本、[ffmpeg](https://ffmpeg.org/) 和 cairo 图形库。

```bash
# macOS:  brew install ffmpeg cairo
# Ubuntu: sudo apt install ffmpeg libcairo2
git clone https://github.com/ZhiyuSun/someone-in-the-crowd-mv.git
cd someone-in-the-crowd-mv
pip install -r requirements.txt
```

**歌曲要自己准备。** 把歌曲文件放进 `assets/`；想要字幕，再放一份 `.lrc`。仓库里没有音频，也没有歌词。

```bash
python render.py prep                  # 分析歌曲、生成雪地，只需一次
python render.py still 24 88 229.2     # 看几个时间点的单帧（秒）
python render.py clip 224 232          # 渲染一小段，带声音
python render.py film                  # 渲染全片，输出到 out/
python covers.py                       # 生成 B 站、视频号、小红书、抖音的封面
```

不需要显卡。在两核的云主机上，全片从零渲染实测约 31 分钟；默认有几个核就同时画几段（用 `-j` 调整），每段约占 600 MB 内存。

中途停下没关系，再次运行会跳过已完成的段落；改过代码后，用 `film --fresh` 从头渲染。

### 歌曲版本

镜头是按电影原声带版本逐拍对齐的：全长 4:19.6，3:47.3 处有一记最强的重拍。`prep` 会检查这两点，对不上时会提醒你。

剪辑点直接写在代码里，所以换一首歌不能自动适配，需要重新分镜。

### 可选设置

| 环境变量 | 作用 |
| --- | --- |
| `MV_SONG` | 指定歌曲文件，不用放进 `assets/` |
| `MV_LRC` | 指定歌词文件；设为空（`MV_LRC=`）则不加字幕 |
| `MV_WORK` | 缓存目录，默认 `work/` |
| `MV_CJK_FONT` | 封面用的中文字体文件，默认找系统里的 Noto Sans CJK |

## 代码结构

```
render.py          统一入口：准备、单帧、片段、全片
covers.py          封面
mv/
  figures.py       颜色、裙摆、头发、汽车
  engine.py        雪地广场和城市：人物贴图、女主角、等待的人群、光
  core.py          各幕共用：节拍、镜头、调色、字幕、舞者、编码
  act1a.py …       五段分镜，每段提供一个 frame(n)，返回第 n 帧
  prep.py          从歌曲里提取人群的步速，生成雪地纹理
  paths.py         路径和环境变量
tools/
  beats.py         拟合节拍网格，代码里的时间常数就是这样得来的
  check_cuts.py    找出画面突变的位置，确认只有该切的地方在切
  check_jitter.py  检查人群有没有抖动或互相重叠
```

## 几个做法

- **俯视的景深**：每样东西都有高度 `z`，按 `H / (H − z)` 放大，`H` 是镜头高度。楼顶、伞、头和裙摆因此以不同速度移动，平面画也有了纵深。
- **人群跟着歌走**：3:38 之后，人群聚拢的速度由歌曲的起音强度决定，音乐推一下，人就快一步。
- **人群不抖**：每帧单独把重叠的人推开会让人发颤。这里先算完整个镜头里每个人要让开多少，再沿时间平滑，最后才画。
- **颜色分段**：派对清晰，雪地柔和，重拍之后最通透，见 `core.py` 里的 `mood(t)`。

## 说明

- **闪烁提示**：1:26 和 4:02 前后画面变化较密，对光敏感的观众请留意。本片没有做过专业的光敏性癫痫测试。
- 这是非官方的爱好者作品，与影片及音乐的权利方无关。歌曲由 Justin Hurwitz 作曲，Benj Pasek 与 Justin Paul 作词，权利归原权利人所有。公开发布成片前，请自行确认音乐授权。
- 分镜和代码由 Claude（Anthropic）在与 [ZhiyuSun](https://github.com/ZhiyuSun) 的对话中完成。

## 许可证

代码采用 [MIT](LICENSE) 许可证。`fonts/` 中的 Josefin Sans 采用 [SIL Open Font License 1.1](fonts/OFL.txt)。两者都不涉及歌曲本身。
