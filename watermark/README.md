# ZJUT AI 照片水印 / 底栏工作流

给活动 / 现场照片统一加一条**底部白色留白区**（徕卡 15 Ultra 式水印）：照片原幅铺满、不加侧边和顶边白框，只在照片下方接一块白底；白底居中放协会官方横版深色 logo（自带品牌字体，不用手动打字）+ 一行极小的活动日期与地点。照片本身不被遮挡、不改色。

**只加底栏，不改照片颜色，也不写拍摄时间。**

## 用法

```bash
# 默认：底栏 + 居中深色横版 logo 与日期地点（在每张图旁生成 *_wm.jpg）
python watermark.py <照片目录>

# 指定输出目录
python watermark.py <照片目录> -o out/

# 自定义底栏副行文字
python watermark.py <照片目录> -o out/ --date "2026.11.29 — 12.13" --place "浙江工业大学朝晖校区"

# 其他版式（备用）
python watermark.py <照片目录> -o out/ --style frame          # 白框 + 底部标签带
python watermark.py <照片目录> -o out/ --style frame --theme dark  # 黑框 + 白 logo
python watermark.py <照片目录> -o out/ --style overlay        # logo 直接叠在照片左下角
```

Windows 上 D 盘可直接：

```powershell
python D:/Code-Rebuild/1-projects/zjutai/zjutai-brand/watermark/watermark.py <照片目录> -o <输出目录>
```

依赖：Python + Pillow（`pip install pillow`）。无需系统字体——中英文都由 logo 自带字形呈现；副行小字用微软雅黑。

## 视觉规格（默认底栏 / 徕卡 15U 式）

| 项 | 规格 |
| :--- | :--- |
| 水印素材 | `logo/zjutai-horizontal-dark-2x.png`（白底用深色版）；黑底用 `logo/zjutai-horizontal-white-2x.png` |
| 画面 | 照片原幅铺满、零边框、不裁切，保住内容与分辨率 |
| 底栏高度 | 照片高度的 15.5%，纯白 `#FFFFFF`，全宽通栏 |
| logo | 居中，宽为照片宽度的 28.5%（高约 2.5%），下留间距 |
| 副行文字 | 居中一行 `2026.11.29 — 12.13 · 浙江工业大学朝晖校区`，字号为照片宽度的 1.2%，灰色 `#8A8A8A`，拉开字距 |
| 照片处理 | 不遮挡、不改色、不加滤镜；JPEG 92、4:4:4 |

## 为什么是「底栏 + 居中」

- 参考小米 15 Ultra 百年徕卡限定水印：整张图大字留白、信息极小、居中收束，安静但一眼是大牌影像的仪式感；
- 去掉侧边与顶边白框后，照片面积最大、画面更干净，放进公众号正文里不会像贴了张拍立得；
- 底栏完全在白底上，logo 对比度最高；也不用靠压暗照片换可读性；
- 左右分栏的哈苏式、宽底边拍立得式、杂志图注式作为备用样式保留在 `examples/` 与脚本选项里，可按内容切换。

## 效果示例

- 默认底栏：`examples/strip.jpg`（照片原幅 + 底部白底居中 logo 与日期）。
- 白框 / 黑框：`examples/light.jpg`、`examples/dark.jpg`（`--style frame`）。

## 用在公众号里的注意

- 水印图存到 `assets/wm/`，文章构建脚本会把 `wm/` 优先于原图打包进 preview。
- 不要给已经加过底栏的图再跑一遍，会接两层白底。
- 想微调：`--date` / `--place` 改副行文字；要改高度或 logo 比例改 `watermark.py` 顶部的 `STRIP_HEIGHT_RATIO` / `STRIP_LOGO_WIDTH_RATIO`。