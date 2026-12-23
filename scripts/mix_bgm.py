#!/usr/bin/env python3
"""配音 + BGM 混音：BGM 压低 + 人声闪避（ducking）+ 响度拉平。

用法：python3 mix_bgm.py voiceover.mp3 bgm.mp3 --out mixed.mp3 [--bgm-db -16]
默认 BGM 先压 -16dB，再 sidechain 闪避；整条 loudnorm 到 -16 LUFS。
注意版权：抖音发布时优先在音乐库选原版，本脚本只做本地预览/无版权素材。
"""
import argparse
import subprocess
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("voice")
    ap.add_argument("bgm")
    ap.add_argument("--out", default="mixed.mp3")
    ap.add_argument("--bgm-db", type=float, default=-16)
    args = ap.parse_args()
    fc = (
        "[0:a]aresample=44100,asplit=2[voice][sc];"
        f"[1:a]aresample=44100,volume={args.bgm_db}dB[bgm];"
        "[bgm][sc]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=300[ducked];"
        "[voice][ducked]amix=inputs=2:duration=first:dropout_transition=0,"
        "loudnorm=I=-16:TP=-1.5:LRA=11[out]"
    )
    res = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", args.voice,
         "-stream_loop", "-1", "-i", args.bgm,
         "-filter_complex", fc, "-map", "[out]",
         "-codec:a", "libmp3lame", "-q:a", "2", args.out],
        capture_output=True, text=True)
    if res.returncode != 0:
        print(f"混音失败：{res.stderr[-400:]}", file=sys.stderr)
        return 1
    print(f"混音完成：{args.out}（BGM {args.bgm_db}dB + 闪避 + -16 LUFS）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
