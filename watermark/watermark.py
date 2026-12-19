#!/usr/bin/env python3
"""ZJUT AI 照片水印工作流

在照片左下角放协会官方横版白 logo（自带品牌字体，无需再打字），
底部加柔和渐变暗角保证清晰，保持照片原色、不加时间。

用法:
    python watermark.py <照片或目录> [-o 输出目录]
    python watermark.py <照片目录>                        # 每张图旁生成 *_wm.jpg
    python watermark.py <照片目录> -o out/                # 输出到 out/
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOGO = ROOT / "logo" / "zjutai-horizontal-white-2x.png"

EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

# 视觉参数
LOGO_HEIGHT_RATIO = 0.050   # logo 高度占画面高度的 5.0%（横版 logo，长宽比约 11.4:1）
MARGIN_RATIO = 0.034        # 左边距 / 下边距占画面短边的比例
SCRIM_BAND = 0.38           # 底部渐变暗角从画面下方 38% 开始
SCRIM_MAX_ALPHA = 180       # 底部暗角最深不透明度（0–255）
LOCAL_ALPHA = 118            # logo 周围柔和补偿暗角的不透明度（0–255）
JPEG_QUALITY = 92


def load_logo(path: Path) -> Image.Image:
    logo = Image.open(path).convert("RGBA")
    bbox = logo.getbbox()
    return logo.crop(bbox) if bbox else logo


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def add_scrim(img: Image.Image, logo_box: tuple[int, int, int, int]) -> None:
    """底部柔和渐变 + logo 周围局部暗角，只压暗、不变色。"""
    w, h = img.size
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)

    # 1) 底部全宽渐变：smoothstep 过渡，无硬边
    band_h = round(h * SCRIM_BAND)
    top = h - band_h
    for y in range(top, h):
        a = int(SCRIM_MAX_ALPHA * smoothstep((y - top) / max(1, band_h - 1)))
        d.line([(0, y), (w, y)], fill=a)

    # 2) logo 周围一层很柔的椭圆暗角（叠在渐变之上，让亮背景上也能看清）
    x0, y0, x1, y1 = logo_box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    rx = int((x1 - x0) * 0.58)
    ry = int((y1 - y0) * 2.1)
    steps = 24
    for i in range(steps, 0, -1):
        t = i / steps
        a = int(LOCAL_ALPHA * (1 - t) ** 1.6)
        if a <= 0:
            continue
        dx, dy = int(rx * t), int(ry * t)
        d.ellipse([cx - dx, cy - dy, cx + dx, cy + dy], fill=a)

    # 将 mask 叠成纯黑透明度（保持最大不透明度，不重复累加）
    black = Image.new("RGB", (w, h), (0, 0, 0))
    img.paste(black, (0, 0), mask)


def apply_watermark(src: Path, dst: Path, logo: Image.Image, *,
                    height_ratio: float = LOGO_HEIGHT_RATIO,
                    margin_ratio: float = MARGIN_RATIO) -> None:
    img = Image.open(src).convert("RGB")
    w, h = img.size

    target_h = max(18, round(h * height_ratio))
    target_w = round(target_h * logo.width / logo.height)
    if target_w > int(w * 0.62):  # 极窄图兜底
        target_w = int(w * 0.62)
        target_h = round(target_w * logo.height / logo.width)
    mark = logo.resize((target_w, target_h), Image.LANCZOS)

    margin = max(8, round(min(w, h) * margin_ratio))
    x = margin
    y = h - margin - target_h

    add_scrim(img, (x, y, x + target_w, y + target_h))
    img.paste(mark, (x, y), mark)

    dst.parent.mkdir(parents=True, exist_ok=True)
    ext = dst.suffix.lower()
    if ext in {".jpg", ".jpeg"}:
        img.save(dst, quality=JPEG_QUALITY, subsampling=0, optimize=True)
    else:
        img.save(dst)


def main() -> None:
    ap = argparse.ArgumentParser(description="给 ZJUT AI 活动照片左下角加协会横版 logo 水印")
    ap.add_argument("input", help="照片文件或目录")
    ap.add_argument("-o", "--output", default=None,
                    help="输出目录（默认在每张图旁生成 *_wm.jpg）")
    ap.add_argument("--logo", default=str(DEFAULT_LOGO), help="水印 logo PNG 路径")
    ap.add_argument("--height-ratio", type=float, default=LOGO_HEIGHT_RATIO,
                    help="logo 高度占画面高度的比例（默认 0.050）")
    ap.add_argument("--margin-ratio", type=float, default=MARGIN_RATIO,
                    help="边距占画面短边的比例（默认 0.034）")
    args = ap.parse_args()

    logo = load_logo(Path(args.logo))
    inp = Path(args.input)
    out_dir = Path(args.output) if args.output else None

    files = [inp] if inp.is_file() else sorted(
        p for p in inp.iterdir() if p.suffix.lower() in EXTS and not p.stem.endswith("_wm"))
    if not files:
        print("没有找到可处理的图片")
        return
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)

    for f in files:
        dst = (out_dir / f"{f.stem}.jpg") if out_dir else f.with_name(f"{f.stem}_wm.jpg")
        apply_watermark(f, dst, logo,
                        height_ratio=args.height_ratio,
                        margin_ratio=args.margin_ratio)
        print(f"{f} -> {dst}")


if __name__ == "__main__":
    main()