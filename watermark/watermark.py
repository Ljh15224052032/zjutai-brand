#!/usr/bin/env python3
"""ZJUT AI 照片水印 / 卡片工作流

默认把照片放进白框里：四周留白 + 底部一条较宽的白色标签带，
标签带左侧放协会官方横版深色 logo（自带品牌字体，不用手动打字）。
不遮挡照片内容，也不改照片颜色、不加时间。

用法:
    python watermark.py <照片或目录> [-o 输出目录]
    python watermark.py <照片目录>                        # 每张图旁生成 *_wm.jpg
    python watermark.py <照片目录> -o out/                # 输出到 out/
    python watermark.py <照片目录> --theme dark           # 黑框 + 白色 logo（可选）
    python watermark.py <照片目录> --style overlay        # 旧版：logo 直接叠在照片左下角
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
LOGO_LIGHT = ROOT / "logo" / "zjutai-horizontal-dark-2x.png"   # 白底用深色 logo
LOGO_DARK = ROOT / "logo" / "zjutai-horizontal-white-2x.png"   # 黑底/照片上用白色 logo

EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

# ---- 画框模式（默认）----
MAT_RATIO = 0.028            # 左 / 右 / 上留白占照片宽度的比例
STRIP_GAP_RATIO = 0.030      # 照片下沿到 logo 的间距（占照片高度）
LOGO_HEIGHT_RATIO = 0.042    # logo 高度占照片高度的比例
STRIP_BOTTOM_RATIO = 0.030   # logo 下方留白（占照片高度）
THEMES = {
    "light": {"bg": (255, 255, 255), "logo": LOGO_LIGHT},
    "dark": {"bg": (17, 17, 17), "logo": LOGO_DARK},
}

# ---- 叠图模式（--style overlay）----
OVERLAY_LOGO_HEIGHT_RATIO = 0.050
OVERLAY_MARGIN_RATIO = 0.034
SCRIM_BAND = 0.38
SCRIM_MAX_ALPHA = 180
LOCAL_ALPHA = 118

JPEG_QUALITY = 92


def load_logo(path: Path) -> Image.Image:
    logo = Image.open(path).convert("RGBA")
    bbox = logo.getbbox()
    return logo.crop(bbox) if bbox else logo


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- frame mode
def apply_frame(src: Path, dst: Path, *, theme: str = "light",
                mat_ratio: float = MAT_RATIO,
                logo_height_ratio: float = LOGO_HEIGHT_RATIO) -> None:
    photo = Image.open(src).convert("RGB")
    w, h = photo.size
    cfg = THEMES[theme]
    logo = load_logo(cfg["logo"])

    pad = max(10, round(w * mat_ratio))
    gap = max(8, round(h * STRIP_GAP_RATIO))
    bottom = max(8, round(h * STRIP_BOTTOM_RATIO))

    logo_h = max(16, round(h * logo_height_ratio))
    logo_w = round(logo_h * logo.width / logo.height)
    max_logo_w = w - pad * 2
    if logo_w > max_logo_w:
        logo_w = max_logo_w
        logo_h = round(logo_w * logo.height / logo.width)

    strip_h = gap + logo_h + bottom
    canvas = Image.new("RGB", (w + pad * 2, h + pad + strip_h), cfg["bg"])
    canvas.paste(photo, (pad, pad))

    mark = logo.resize((logo_w, logo_h), Image.LANCZOS)
    lx = pad
    ly = pad + h + gap
    canvas.paste(mark, (lx, ly), mark)

    canvas.save(dst, quality=JPEG_QUALITY, subsampling=0, optimize=True)


# -------------------------------------------------------------- overlay mode
def add_scrim(img: Image.Image, logo_box: tuple[int, int, int, int]) -> None:
    w, h = img.size
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)

    band_h = round(h * SCRIM_BAND)
    top = h - band_h
    for y in range(top, h):
        a = int(SCRIM_MAX_ALPHA * smoothstep((y - top) / max(1, band_h - 1)))
        d.line([(0, y), (w, y)], fill=a)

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

    img.paste(Image.new("RGB", (w, h), (0, 0, 0)), (0, 0), mask)


def apply_overlay(src: Path, dst: Path, *, theme: str = "light",
                  height_ratio: float = OVERLAY_LOGO_HEIGHT_RATIO,
                  margin_ratio: float = OVERLAY_MARGIN_RATIO) -> None:
    img = Image.open(src).convert("RGB")
    w, h = img.size
    logo = load_logo(LOGO_DARK)  # 照片上始终用白色 logo

    target_h = max(18, round(h * height_ratio))
    target_w = round(target_h * logo.width / logo.height)
    if target_w > int(w * 0.62):
        target_w = int(w * 0.62)
        target_h = round(target_w * logo.height / logo.width)
    mark = logo.resize((target_w, target_h), Image.LANCZOS)

    margin = max(8, round(min(w, h) * margin_ratio))
    x = margin
    y = h - margin - target_h

    add_scrim(img, (x, y, x + target_w, y + target_h))
    img.paste(mark, (x, y), mark)
    img.save(dst, quality=JPEG_QUALITY, subsampling=0, optimize=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="给 ZJUT AI 活动照片加协会白框 + 横版 logo 标签")
    ap.add_argument("input", help="照片文件或目录")
    ap.add_argument("-o", "--output", default=None,
                    help="输出目录（默认在每张图旁生成 *_wm.jpg）")
    ap.add_argument("--theme", choices=["light", "dark"], default="light",
                    help="light=白框深色 logo（默认），dark=黑框白色 logo")
    ap.add_argument("--style", choices=["frame", "overlay"], default="frame",
                    help="frame=白框 + 底部标签带（默认），overlay=logo 直接叠在照片左下角")
    ap.add_argument("--height-ratio", type=float, default=None,
                    help="logo 高度占照片高度的比例（默认 frame 0.042 / overlay 0.050）")
    args = ap.parse_args()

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
        dst.parent.mkdir(parents=True, exist_ok=True)
        if args.style == "frame":
            apply_frame(f, dst, theme=args.theme,
                        logo_height_ratio=args.height_ratio or LOGO_HEIGHT_RATIO)
        else:
            apply_overlay(f, dst, theme=args.theme,
                          height_ratio=args.height_ratio or OVERLAY_LOGO_HEIGHT_RATIO)
        print(f"{f} -> {dst}")


if __name__ == "__main__":
    main()