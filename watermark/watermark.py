# -*- coding: utf-8 -*-
"""ZJUT AI 照片水印工作流：给活动照片左下角打上协会 logo + 协会名。

用法：
    python watermark.py <图片或目录> [-o 输出目录] [--suffix _wm]
                       [--text "浙江工业大学人工智能协会"] [--no-text]

规则（与 logo/guidelines.md 一致）：
- 照片本身保持原色，不做黑白/滤镜处理。
- 深色/照片背景用白字版 logo（logo/zjutai-logo-white.png），保持比例，不改色、不加描边。
- 左下角放置；宽度默认取画面宽度的 10.5%，且不小于 80px（guidelines 最小宽度）。
- logo 下方垫一层柔和的底部暗角 + 径向暗角，保证白 logo 在任何照片上都看得清。
- 不写拍摄时间（素材里通常拿不到可靠时间）。
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOGO = ROOT / "logo" / "zjutai-logo-white.png"
DEFAULT_TEXT = "浙江工业大学人工智能协会"
EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\Deng.ttf",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
]


def load_font(size: int):
    for f in FONT_CANDIDATES:
        if Path(f).exists():
            try:
                return ImageFont.truetype(f, size)
            except Exception:
                continue
    return None


def add_watermark(im: Image.Image, logo_path: Path, text: str,
                  width_ratio: float = 0.105, margin_ratio: float = 0.03) -> Image.Image:
    im = ImageOps.exif_transpose(im).convert("RGB")
    w, h = im.size

    logo = Image.open(logo_path).convert("RGBA")
    logo_w = max(80, round(w * width_ratio))
    logo_h = round(logo.height * logo_w / logo.width)
    logo = logo.resize((logo_w, logo_h), Image.LANCZOS)

    mx = round(w * margin_ratio)
    my = round(h * margin_ratio)
    lx, ly = mx, h - my - logo_h
    center = (lx + logo_w // 2, ly + logo_h // 2)

    # 1) 暗角：底部渐变 + logo 周围的柔和径向暗角（对应 guidelines §6）
    shade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    band = round(h * 0.32)
    for i in range(band):
        y = h - band + i
        a = int(125 * (i / max(1, band - 1)) ** 1.5)
        sd.line([(0, y), (w, y)], fill=(0, 0, 0, a))
    radius = int(logo_w * 3.0)
    for step in range(14, 0, -1):
        r = int(radius * step / 14)
        alpha = int(105 * (1 - step / 14) ** 1.2)
        if alpha <= 0:
            continue
        sd.ellipse([center[0] - r, center[1] - r, center[0] + r, center[1] + r], fill=(0, 0, 0, alpha))
    im = Image.alpha_composite(im.convert("RGBA"), shade)

    # 2) 白 logo
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer.paste(logo, (lx, ly), logo)

    # 3) 协会中文名（与 logo 垂直居中）
    if text:
        size = max(12, round(w * 0.0165))
        font = load_font(size)
        if font is not None:
            td = ImageDraw.Draw(layer)
            tx = lx + logo_w + round(w * 0.016)
            ty = ly + logo_h // 2
            td.text((tx, ty), text, font=font, fill=(255, 255, 255, 235), anchor="lm")

    out = Image.alpha_composite(im, layer).convert("RGB")
    return out


def iter_files(inputs):
    for raw in inputs:
        p = Path(raw)
        if p.is_dir():
            for f in sorted(p.iterdir()):
                if f.suffix.lower() in EXTS:
                    yield f
        elif p.is_file() and p.suffix.lower() in EXTS:
            yield p
        else:
            print(f"skip: {raw}")


def main():
    ap = argparse.ArgumentParser(description="ZJUT AI 照片水印（左下角 logo + 协会名）")
    ap.add_argument("inputs", nargs="+", help="图片文件或目录")
    ap.add_argument("-o", "--out", default=None, help="输出目录（默认同目录加后缀）")
    ap.add_argument("--suffix", default="_wm", help="不改输出目录时的文件名后缀")
    ap.add_argument("--logo", default=str(DEFAULT_LOGO), help="logo 文件（默认白字版）")
    ap.add_argument("--text", default=DEFAULT_TEXT, help="logo 右侧文字；传空字符串则只放 logo")
    ap.add_argument("--width-ratio", type=float, default=0.105, help="logo 宽度占画面比例")
    ap.add_argument("--margin-ratio", type=float, default=0.03, help="边距占画面比例")
    ap.add_argument("--quality", type=int, default=90, help="JPEG 输出质量")
    args = ap.parse_args()

    out_dir = Path(args.out) if args.out else None
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)

    files = list(iter_files(args.inputs))
    if not files:
        raise SystemExit("没有找到可处理的图片")
    for f in files:
        im = Image.open(f)
        out_im = add_watermark(im, Path(args.logo), args.text, args.width_ratio, args.margin_ratio)
        if out_dir:
            dst = out_dir / (f.stem + ".jpg")
        else:
            dst = f.with_name(f.stem + args.suffix + ".jpg")
        out_im.save(dst, "JPEG", quality=args.quality, optimize=True)
        print(f"{f} -> {dst}")


if __name__ == "__main__":
    main()