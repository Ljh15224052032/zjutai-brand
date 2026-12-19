#!/usr/bin/env python3
"""ZJUT AI 照片水印 / 卡片工作流

默认「徕卡 15U 式底栏」：照片原幅铺满、不加侧边和顶边白框，
只在照片下方接一条白色留白区，居中放协会官方横版深色 logo 与一行极小活动信息。
不遮挡照片内容，也不改照片颜色、不加时间。

用法:
    python watermark.py <照片或目录> [-o 输出目录]
    python watermark.py <照片目录>                        # 每张图旁生成 *_wm.jpg
    python watermark.py <照片目录> -o out/                # 输出到 out/
    python watermark.py <照片目录> -o out/ --date "2026.11.29 — 12.13" --place "浙江工业大学朝晖校区"
    python watermark.py <照片目录> -o out/ --style frame   # 白框 + 底部标签带
    python watermark.py <照片目录> -o out/ --style overlay # logo 直接叠在照片左下角
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
LOGO_LIGHT = ROOT / "logo" / "zjutai-horizontal-dark-2x.png"   # 白底用深色 logo
LOGO_DARK = ROOT / "logo" / "zjutai-horizontal-white-2x.png"   # 黑底/照片上用白色 logo

EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

F_YAHEI = r"C:\Windows\Fonts\msyh.ttc"
F_ARIAL = r"C:\Windows\Fonts\arial.ttf"

# ---- 底栏模式（默认，徕卡 15U 式）----
STRIP_HEIGHT_RATIO = 0.155   # 底部白色留白区占照片高度的比例
STRIP_BG = (255, 255, 255)
STRIP_LOGO_WIDTH_RATIO = 0.285  # logo 宽占照片宽度的比例
STRIP_TEXT_RATIO = 0.0120    # 副行字号占照片宽度的比例
STRIP_TEXT_COLOR = (138, 138, 138)
STRIP_TEXT_TRACKING_RATIO = 0.0015
DEFAULT_DATE = "2026.11.29 — 12.13"
DEFAULT_PLACE = "浙江工业大学朝晖校区"

# ---- 画框模式（--style frame）----
MAT_RATIO = 0.028
STRIP_GAP_RATIO = 0.030
FRAME_LOGO_HEIGHT_RATIO = 0.042
STRIP_BOTTOM_RATIO = 0.030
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


def paste_logo(canvas: Image.Image, logo: Image.Image, x: int, y: int, width: int) -> int:
    h = round(width * logo.height / logo.width)
    mark = logo.resize((width, h), Image.LANCZOS)
    canvas.paste(mark, (x, y), mark)
    return h


def draw_tracked(d: ImageDraw.ImageDraw, x: float, y: float, text: str, font, fill,
                 tracking: float = 0, anchor: str = "la") -> float:
    widths = [d.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * max(0, len(text) - 1)
    if anchor == "ra":
        x -= total
    elif anchor == "ma":
        x -= total / 2
    for ch, wd in zip(text, widths):
        d.text((x, y), ch, font=font, fill=fill)
        x += wd + tracking
    return total


def load_font(path: str, size: int):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


# ---------------------------------------------------------------- strip mode
def apply_strip(src: Path, dst: Path, *, date: str = DEFAULT_DATE,
                place: str = DEFAULT_PLACE) -> None:
    """照片原幅铺满，仅在照片下方接一条白色留白区（无左右/顶部边框）。"""
    photo = Image.open(src).convert("RGB")
    w, h = photo.size

    strip_h = max(56, round(h * STRIP_HEIGHT_RATIO))
    canvas = Image.new("RGB", (w, h + strip_h), STRIP_BG)
    canvas.paste(photo, (0, 0))
    d = ImageDraw.Draw(canvas)

    logo = load_logo(LOGO_LIGHT)
    logo_w = round(w * STRIP_LOGO_WIDTH_RATIO)
    lh = round(logo_w * logo.height / logo.width)

    text = f"{date}  ·  {place}".strip(" ·")
    f_sub = load_font(F_YAHEI if any(ord(c) > 127 for c in text) else F_ARIAL,
                      round(w * STRIP_TEXT_RATIO))
    bbox = d.textbbox((0, 0), text, font=f_sub)
    sh = bbox[3] - bbox[1]
    gap = round(w * 0.013)
    block = lh + gap + sh
    y_logo = h + max(0, (strip_h - block) // 2)

    paste_logo(canvas, logo, (w - logo_w) // 2, y_logo, logo_w)
    if text:
        draw_tracked(d, w // 2, y_logo + lh + gap - bbox[1], text, f_sub,
                     STRIP_TEXT_COLOR, tracking=round(w * STRIP_TEXT_TRACKING_RATIO), anchor="ma")

    canvas.save(dst, quality=JPEG_QUALITY, subsampling=0, optimize=True)


# ---------------------------------------------------------------- frame mode
def apply_frame(src: Path, dst: Path, *, theme: str = "light",
                mat_ratio: float = MAT_RATIO,
                logo_height_ratio: float = FRAME_LOGO_HEIGHT_RATIO) -> None:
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
    canvas.paste(mark, (pad, pad + h + gap), mark)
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


def apply_overlay(src: Path, dst: Path, *, height_ratio: float = OVERLAY_LOGO_HEIGHT_RATIO,
                  margin_ratio: float = OVERLAY_MARGIN_RATIO) -> None:
    img = Image.open(src).convert("RGB")
    w, h = img.size
    logo = load_logo(LOGO_DARK)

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
    ap = argparse.ArgumentParser(description="给 ZJUT AI 活动照片加协会底栏 / 水印")
    ap.add_argument("input", help="照片文件或目录")
    ap.add_argument("-o", "--output", default=None,
                    help="输出目录（默认在每张图旁生成 *_wm.jpg）")
    ap.add_argument("--style", choices=["strip", "frame", "overlay"], default="strip",
                    help="strip=底栏（默认，徕卡 15U 式），frame=白框+标签带，overlay=左下角叠图")
    ap.add_argument("--theme", choices=["light", "dark"], default="light",
                    help="仅 frame 模式：light 白框 / dark 黑框")
    ap.add_argument("--date", default=DEFAULT_DATE, help="底栏副行日期文字")
    ap.add_argument("--place", default=DEFAULT_PLACE, help="底栏副行地点文字")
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
        if args.style == "strip":
            apply_strip(f, dst, date=args.date, place=args.place)
        elif args.style == "frame":
            apply_frame(f, dst, theme=args.theme)
        else:
            apply_overlay(f, dst)
        print(f"{f} -> {dst}")


if __name__ == "__main__":
    main()