# 操作示例

用 Python 3、NumPy、SciPy、FFmpeg 和 ffprobe。字幕需要 FFmpeg drawtext 与可用的简体中文单字体 OTF/TTF。把下方脚本路径换成技能目录中的实际路径。各素材路径相对计划文件，可用绝对路径。执行前准备好已校正、无标题、构图完成的横屏底图。脚本只做居中等比裁切，先处理竖图。

```json
{
  "fps": 30, "size": [1920,1080], "offset": 0,
  "audio": "music.wav", "font": "song.otf",
  "cuts": [0,1.5,2.5,3.4,7.4],
  "shots": [
    {"file":"opening.jpg"},
    {"file":"hill.jpg","title":"朝阳旭日","dark":true},
    {"file":"tile.jpg","title":"柳子庙"},
    {"file":"stand.jpg","end":[0.43,0.02,2.8],"move":[0.12,0.8]}
  ]
}
```

```sh
python3 scripts/montage.py attacks music.wav > attacks.csv
python3 scripts/montage.py render plan.json preview.mp4 > report.txt
python3 scripts/montage.py check plan.json preview.mp4
```

- attacks 输出源音频秒数和相对起音强度。它不判断音高。候选秒数减去 offset 得到片内时间。先听后选，不要按响度取前 N 个。音源时长需覆盖 offset 加总片长。
- cuts 是片内各镜起点和总片长，也可改用整数 frames 代替。两者只写一种。镜数为边界数减一。end 是缩放窗口在可移动余量中的横纵比例与放大倍数，0 贴左或顶，1 贴右或底。move 是开始、结束移动的镜内时长比例。静态字幕在运镜后绘制。检查旧版 FFmpeg 的字体路径兼容性。
- check 核对帧率、时长、帧数，并报出指定边界中变化偏弱的帧。打开帧表与原片对照抽查，不能仅凭变化强度判断节奏。用 ffmpeg -i preview.mp4 -af ebur128=peak=true -vn -f null - 检查真峰值，留约 1 dB 余量。
- 永州定稿 39 镜，1600×900，705 帧。参考帧表可直接用于 check。复剪时先添加 audio、font、shots，按 order 匹配文件。offset 2.84 秒只适用于原录屏，若用已裁切的定稿音轨改为 0。开头灯笼，结尾看台 119 帧，原版在镜内第 8、26、48、83、96 帧的推进进度约为 0、23%、66%、97%、100%。上述示例的平滑推近是通用近似。不要把具体镜数、地名、配乐、活动规则强加给新城市。
