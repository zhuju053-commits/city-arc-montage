# 城市弧线快切 · City Arc Montage

**如果只给你 23.5 秒，你会用哪一张照片介绍家乡？**

永州这条片子用了 39 张照片。开场是写着「永」「州」的两盏灯笼。最后一镜先看见球迷手里的旗，再跟着旋律推向看台上的一句话。

> 永远太远，永州不远。

这套 Skill 把选图、排镜、卡点和收尾的方法整理给想拍家乡的人。试着让桥拱接上碗沿，再让碗沿接上鼓面。每次换图，弧顶都落在相近的位置。

## 从三张照片开始

[下载完整 ZIP](https://github.com/zhuju053-commits/city-arc-montage/archive/refs/heads/main.zip) · [查看剪辑方法](SKILL.md) · [永州 39 镜帧表](references/yongzhou.json)

解压后把文件夹改名为 `city-arc-montage`，保留子目录。在能读取本地文件的 AI 助手中打开这个目录，附上自己的照片，试试这句话。

> 先读 SKILL.md。我要给我的家乡剪一条横屏短片。先从照片里挑出能靠轮廓连起来的三张，告诉我每张怎么裁、哪一处对齐，再选一句适合结尾的当地话。先给我看排镜。

准备好有权使用的音乐后，再让助手按乐句安排时间。实拍照片、原片、音乐和字体需自备。脚本可以找出起音候选、渲染已排好的镜头和检查成片。轮廓选择与音乐取舍需要看图和试听。

## 自己跑一个 4 秒样片

准备 Python 3、FFmpeg（含 libx264、zoompan）和 ffprobe。在仓库根目录放三张 16:9 照片 `01.jpg`、`02.jpg`、`03.jpg`，以及至少 4 秒的 `music.wav`。第三张会缓慢推向画面中上方。

```sh
python -m pip install -r requirements.txt
python scripts/montage.py attacks music.wav > attacks.csv
python scripts/montage.py render plan.json preview.mp4
```

预期输出 120 帧，渲染后自动检查。再次试剪请换输出文件名。要加中文标题、调整推近方向或换音乐，见[参数与示例](references/workflow.md)。永州帧表仅记录节奏与镜序，不能直接渲染。

## 你会把最后一镜留给谁？

欢迎在 [Issues](https://github.com/zhuju053-commits/city-arc-montage/issues/new) 写下想剪的城市、准备用在哪里，以及你最想保留的一张照片是什么。试过以后也欢迎说说哪一步最费劲。文字描述就好，无需上传私人素材。
