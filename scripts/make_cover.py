#!/usr/bin/env python3
"""「六月」抖音封面模板定版 v1（2026-12-24）。

规格：1440x1080（4:3，用户指定）。
版式：深色底 + 顶部机型/题材小标签 + 中部大标题（最多3行）+ 底部收益小字。
安全区：四边留 72px，标题不贴边；大字不与视频标题整句重复，只留钩子。
配色：底 #101418，标题白字，关键词高亮 #FFD23F，标签底 #FFD23F 黑字。

用法：
  python3 make_cover.py --title "三角洲参数\n照抄就行" --tag "iPhone 14 Pro" \
      --sub "30秒学会 · 收藏慢慢调" --highlight "照抄" --out cover.jpg
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

W, H, MARGIN = 1440, 1080, 72
BG, FG, ACCENT = (16, 20, 24), (255, 255, 255), (255, 210, 63)
FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
]


def font(size: int) -> ImageFont.FreeTypeFont:
    for p in FONT_CANDIDATES:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def fit_font(draw, lines, max_width, start=170):
    size = start
    while size > 60:
        f = font(size)
        if all(draw.textlength(line, font=f) <= max_width for line in lines):
            return f, size
        size -= 10
    return font(60), 60


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--title", required=True, help="大标题，\\n 换行，最多3行")
    ap.add_argument("--tag", default="", help="顶部小标签，如机型")
    ap.add_argument("--sub", default="", help="底部收益小字")
    ap.add_argument("--highlight", default="", help="标题中要高亮的词")
    ap.add_argument("--out", default="cover.jpg")
    ap.add_argument("--bg", default="", help="实拍/截图底图路径，自动裁满并压暗")
    args = ap.parse_args()

    if args.bg:
        bg = Image.open(args.bg).convert("RGB")
        scale = max(W / bg.width, H / bg.height)
        bg = bg.resize((int(bg.width * scale), int(bg.height * scale)))
        x, y0 = (bg.width - W) // 2, (bg.height - H) // 2
        img = bg.crop((x, y0, x + W, y0 + H))
        img = ImageEnhance.Brightness(img).enhance(0.45)  # 压暗保大字可读
    else:
        img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # 左侧强调竖条
    d.rectangle([0, 0, 18, H], fill=ACCENT)

    y = 150
    if args.tag:
        tf = font(54)
        tw = d.textlength(args.tag, font=tf)
        d.rounded_rectangle([MARGIN, y, MARGIN + tw + 56, y + 96], 48, fill=ACCENT)
        d.text((MARGIN + 28, y + 18), args.tag, font=tf, fill=(0, 0, 0))
        y += 190

    lines = args.title.replace("\\n", "\n").split("\n")[:3]
    tf, size = fit_font(d, lines, W - MARGIN * 2)
    line_h = int(size * 1.22)
    # 标题块垂直居中偏上，避免下半张空掉
    y = max(y, (H - line_h * len(lines)) // 2 - 80)
    for line in lines:
        if args.highlight and args.highlight in line:
            before, _, after = line.partition(args.highlight)
            x = MARGIN
            d.text((x, y), before, font=tf, fill=FG)
            x += d.textlength(before, font=tf)
            d.text((x, y), args.highlight, font=tf, fill=ACCENT)
            x += d.textlength(args.highlight, font=tf)
            d.text((x, y), after, font=tf, fill=FG)
        else:
            d.text((MARGIN, y), line, font=tf, fill=FG)
        y += line_h

    if args.sub:
        sf = font(58)
        d.text((MARGIN, H - 210), args.sub, font=sf, fill=(200, 208, 216))
    d.rectangle([MARGIN, H - 130, MARGIN + 180, H - 118], fill=ACCENT)

    img.save(args.out, quality=92)
    print(f"封面已生成：{args.out} {W}x{H}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
