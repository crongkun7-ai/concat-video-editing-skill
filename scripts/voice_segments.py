#!/usr/bin/env python3
"""分段配音 + 字幕时间轴生成。

配音引擎：优先让 AI 用自带配音逐段合成，--merge-only 只合并；本机 Muse 环境也可直接合成（--voice 指定音色）。

用法：
  python3 voice_segments.py segments.json --out-dir voice_out

segments.json 格式：
  {"segments": [
     {"id": "01_hook", "text": "还在为看不清人而烦恼吗？", "speed": 104, "gap_after": 0.35},
     {"id": "02_step", "text": "打开设置。找到色彩滤镜。", "speed": 96, "gap_after": 0.3}
  ]}

产出：每段一个 mp3、voiceover.mp3（合并，含段间气口）、captions.json
（Concat captions_add 可直接用的 start/end/text 列表）、manifest.json。
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

TTS = "/opt/hatch/bin/tts"
DEFAULT_VOICE = __import__("os").environ.get("MUSE_VOICE", "default")  # 设为你自己的音色
DEFAULT_GAP = 0.3


def duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("script", help="segments.json 路径")
    ap.add_argument("--out-dir", default="voice_out")
    ap.add_argument("--voice", default=DEFAULT_VOICE,
                    help="你的音色（或设环境变量 MUSE_VOICE）")
    ap.add_argument("--language", default="zh")
    ap.add_argument("--merge-only", action="store_true",
                    help="不合成：AI 已用自带配音引擎逐段生成音频（segments 里给 audio 路径），只合并+字幕时间轴")
    args = ap.parse_args()

    data = json.loads(Path(args.script).read_text(encoding="utf-8"))
    segments = data["segments"]
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    captions, manifest, parts = [], [], []
    offset = 0.0
    for i, seg in enumerate(segments):
        seg_id = seg.get("id") or f"{i+1:02d}"
        text = seg["text"].strip()
        speed = int(seg.get("speed", 100))
        gap = float(seg.get("gap_after", DEFAULT_GAP if i < len(segments) - 1 else 0))
        mp3 = out_dir / f"{seg_id}.mp3"
        if args.merge_only:
            import shutil
            shutil.copy(seg["audio"], mp3)
            res = None
        else:
            res = subprocess.run(
                [TTS, "speak", "--voice", args.voice, "--language", args.language,
                 "--speed", str(speed), "--output", str(mp3), "--text-stdin"],
                input=text, capture_output=True, text=True)
        if (res is not None and res.returncode != 0) or not mp3.exists():
            print(f"段 {seg_id} 合成失败：{res.stderr[-300:]}", file=sys.stderr)
            return 1
        dur = duration(mp3)
        captions.append({"start": round(offset, 3), "end": round(offset + dur, 3),
                         "text": text})
        manifest.append({"id": seg_id, "file": str(mp3), "text": text,
                         "speed": speed, "start": round(offset, 3),
                         "duration": round(dur, 3), "gap_after": gap})
        parts.append((mp3, gap))
        offset += dur + gap
        print(f"{seg_id}: {dur:.2f}s speed={speed}")

    # 合并：每段后加气口静音，ffmpeg concat
    inputs, filters = [], []
    for idx, (mp3, gap) in enumerate(parts):
        inputs += ["-i", str(mp3)]
        filters.append(f"[{idx}:a]aresample=44100[a{idx}]")
        if gap > 0:
            filters.append(
                f"anullsrc=r=44100:cl=mono,atrim=0:{gap}[g{idx}]")
    order = []
    for idx, (_, gap) in enumerate(parts):
        order.append(f"[a{idx}]")
        if gap > 0:
            order.append(f"[g{idx}]")
    filters.append("".join(order) + f"concat=n={len(order)}:v=0:a=1[out]")
    merged = out_dir / "voiceover.mp3"
    res = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", *inputs,
         "-filter_complex", ";".join(filters), "-map", "[out]",
         "-codec:a", "libmp3lame", "-q:a", "2", str(merged)],
        capture_output=True, text=True)
    if res.returncode != 0:
        print(f"合并失败：{res.stderr[-300:]}", file=sys.stderr)
        return 1

    (out_dir / "captions.json").write_text(
        json.dumps(captions, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "manifest.json").write_text(
        json.dumps({"voice": args.voice, "total_duration": round(offset, 3),
                    "segments": manifest}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(f"完成：{merged} 总时长约 {offset:.1f}s，字幕 {out_dir/'captions.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
