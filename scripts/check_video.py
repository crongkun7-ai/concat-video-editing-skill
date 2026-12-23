#!/usr/bin/env python3
"""成片自动验收：探针核实 + 响度 + 封面存在性。

用法：python3 check_video.py 成片.mp4 [--cover 封面.jpg] [--expect 1080x1920]
退出码 0=可交付，1=有返工项。查不了的（字幕对齐、配音听感）仍按清单手动过。
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams",
         "-of", "json", str(path)], capture_output=True, text=True)
    return json.loads(out.stdout) if out.returncode == 0 else None


def loudness(path):
    out = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "loudnorm=print_format=json",
         "-f", "null", "-"], capture_output=True, text=True)
    try:
        tail = out.stderr[out.stderr.rindex("{"):]
        return float(json.loads(tail)["input_i"])
    except (ValueError, KeyError):
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--cover")
    ap.add_argument("--expect", default="1080x1440")
    args = ap.parse_args()
    issues, notes = [], []
    p = Path(args.video)
    if not p.exists():
        print(f"✗ 文件不存在：{p}")
        return 1
    info = probe(p)
    if not info:
        print("✗ ffprobe 读不了，文件可能损坏")
        return 1
    fmt = info["format"]
    dur = float(fmt["duration"])
    size_mb = int(fmt["size"]) / 1e6
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        issues.append("没有视频流")
    else:
        res = f"{v['width']}x{v['height']}"
        fps = eval(v.get("avg_frame_rate", "0/1")) if "/" in v.get("avg_frame_rate", "") else 0
        print(f"视频 {res} {v['codec_name']} {fps:.0f}fps｜时长 {dur:.1f}s｜{size_mb:.1f}MB")
        if res != args.expect:
            notes.append(f"分辨率 {res}，与预期 {args.expect} 不同（确认是有意的）")
        if v["codec_name"] != "h264":
            notes.append(f"编码 {v['codec_name']}，抖音兼容性以 h264 最稳")
    if not a:
        issues.append("没有音频流（配音/BGM 没混进去？）")
    else:
        lufs = loudness(p)
        print(f"音频 {a['codec_name']}｜响度 {lufs if lufs is not None else '测不出'} LUFS")
        if lufs is not None and not (-20 <= lufs <= -12):
            notes.append(f"响度 {lufs} LUFS 偏离 -16±4，考虑 loudnorm 拉平")
    if dur < 3:
        issues.append(f"时长只有 {dur:.1f}s，像是导出截断")
    if args.cover:
        c = Path(args.cover)
        if not c.exists():
            issues.append(f"封面不存在：{c}")
        else:
            ci = probe(c)
            s = ci["streams"][0] if ci and ci["streams"] else {}
            print(f"封面 {s.get('width')}x{s.get('height')}")
            if (s.get("width"), s.get("height")) != (1080, 1440):
                notes.append("封面不是模板规格 1080x1440")
    for n in notes:
        print(f"△ {n}")
    for i in issues:
        print(f"✗ {i}")
    print("自动验收：" + ("通过（手动清单仍要过）" if not issues else f"{len(issues)} 项返工"))
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
