# Concat 视频剪辑 Skill（AI 全自动剪辑）

这是一个**视频剪辑 skill**：让 AI 助手（Muse 等）用本地开源剪辑器
[Concat](https://github.com/jub0t/Concat) 全自动剪短视频——导入素材、上轨、
转场、标题、字幕、配音、封面、导出、验收，一条龙。专为抖音竖屏数码教程类
内容打磨，所有功能结论都来自真实素材实测，不吹牛。

## Pro edition

Invited by the Agensi team, a Pro edition is available on Agensi: environment doctor, automatic rough cut, multi-platform export, export fallback, caption tools, five templates and QA. Launch deal 30% off for 7 days.

https://www.agensi.io/r/CREATOR20777058

## 包含什么功能（已实测）

- **剪辑**：导入、拼接、裁剪、变速（1.5 倍实测）、关键帧推镜动画、局部放大标注
- **转场 28 种**：擦除/溶解/旋转/滑动/光效/故障/缩放等（目录见 `assets/转场目录.md`）；
  溶解、甩镜、闪光已实测导出成功
- **标题与字幕**：中文标题、关键词放大高亮、字幕逐段与配音对齐
- **配音**：分段合成（钩子快、结尾慢，防单调）、字幕时间轴自动生成，
  直接调用使用它的那个 AI 平台自带的配音引擎和用户设定的音色，不绑 Muse
- **封面**：1440x1080（4:3）模板生成，支持实拍截图做底图自动压暗
- **BGM 混音**：压低 + 人声闪避 + 响度拉平到 -16 LUFS
- **成片自动验收**：分辨率/编码/帧率/时长/响度/封面规格探针核实
- **发布前检查清单**：标题、标签、前3秒、封面、配音、字幕安全区逐项过
- **画布默认4:3（1440x1080）**，填不满黑色填充不拉伸
- 特效库盘点：特效 47、滤镜 57、音频 25（含卡点、降噪、绿幕抠色）

## 什么功能不能用（诚实说明）

- **自动字幕（语音识别）**：Concat 接口没有此功能，本 skill 不提供；
  字幕靠配音分段时间轴生成
- **AI 人像抠像**：无此接口，已删除该功能（绿幕抠色可用，非 AI 抠人）
- **重型特效在无显卡机器上会崩**：故障转场、缩放转场原分辨率导出在
  软件渲染（无真 GPU）环境下失败；轻转场或降分辨率可绕，有显卡则无此问题
- **原画质 + 炫酷转场二选一**（无显卡时）：原分辨率无转场导出实测成功；
  带转场需降一档分辨率
- 蒙版、4K 导出、多数特效/滤镜尚未逐个实测，用前先小样验证
- 无自动卡点（节拍检测）、字幕逐字跟读做不到（逐段对齐可以）

## 文件

```
SKILL.md            # skill 本体：规矩、流程、配方、已验证/未验证清单
skill.yaml          # Muse skill 触发配置
scripts/
  voice_segments.py # 分段配音 + 字幕时间轴
  make_cover.py     # 封面生成（--bg 实拍底图）
  mix_bgm.py        # 配音+BGM 混音闪避
  check_video.py    # 成片自动验收
assets/
  转场目录.md       # 28 种转场清单
  封面模板示例.jpg
```

## 使用

把本目录放进你的 AI 助手的 skills 目录（如 Muse 的
`~/workspace/custom-skills/concat_video_editing/`），并安装 Concat 0.2.14
及其 MCP 连接。配音音色通过环境变量 `MUSE_VOICE` 或 `--voice` 指定。

## 版本

- v1.0（2026-12-24）：首发。经真实素材全功能实测后发布，未实测项已标注。
  后续实战磨合会在本仓库持续更新。

## 许可

MIT。Concat 本体为其原作者项目，本仓库只含 skill 文档与脚本。
