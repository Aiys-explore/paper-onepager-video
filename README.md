# Paper One-Pager Video

把论文、研报或公开技术文章做成一张A4比例图解，再导出15秒固定镜头视频。先用摘要和分节文字讲清论点，再用图表展示证据。镜头和数据值保持固定；重点句、图表连线和强调标记可做循环动效。

## 快速试跑

依赖Python 3.10+、Pillow。导出MP4另需NumPy和FFmpeg（含ffprobe、libx264、AAC）。默认配乐需要libfluidsynth和可用的General MIDI SoundFont，也可用 `--audio` 提供一条已经剪成15秒的自有或获准使用的音轨。中文页面需要支持中文的字体；在Linux上可用Noto Serif CJK，也支持通过命令参数指定字体。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/render.py examples/diagram-render.json --out out --still
# 检查静态图后，去掉 --still 即可渲染视频
python scripts/render.py examples/diagram-render.json --out out
```

输出：`out/onepager.png`（1440×2036）和`out/onepager.mp4`（15秒，24fps）。示例包含可核验的公开材料和明确标注的模拟数据，不附原始研报、私人素材、字体或古典录音。

## 做自己的图解

- [叙事框架](references/frameworks.md)：按实证、方法、论证或情景预测等类型组织内容。
- [如何选图](references/visual-aids.md)：比较、趋势、关系、流向各有适用的图。桑基图需要真实、同口径且可核对的数值。
- [配置和渲染](references/rendering.md)：支持表格、柱状图、流程图、简单关系图、两阶段桑基图。可选1.5倍行距，或让重点短句由浅变深再淡回；高亮上限为摘要和正文的20%。

在支持 `SKILL.md` 的助手中按对应安装方式放入完整目录。公开发布成片前，核对原始材料和所用录音的传播权限。
