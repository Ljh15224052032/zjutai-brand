# ZJUT AI 照片水印工作流

给活动 / 现场照片左下角统一打上协会官方**横版白 logo**（自带品牌字体，不需要再手动打「浙江工业大学人工智能协会」），像相机水印一样标归属。
**只加标，不改照片颜色，也不写拍摄时间。**

## 用法

```bash
# 处理整个目录（默认在每张图旁边生成 *_wm.jpg）
python watermark.py <照片目录>

# 指定输出目录
python watermark.py <照片目录> -o out/
```

Windows 上 D 盘可直接：

```powershell
python D:/Code-Rebuild/1-projects/zjutai/zjutai-brand/watermark/watermark.py <照片目录> -o <输出目录>
```

依赖：Python + Pillow（`pip install pillow`）。无需系统字体——中文和英文都由 logo 自带的字形呈现。

## 视觉规格

| 项 | 规格 |
| :--- | :--- |
| 水印素材 | `logo/zjutai-horizontal-white-2x.png`（由 `zjutai-horizontal-white.svg` 2× 渲染的透明底 PNG，附带渐变斜杠点缀） |
| 位置 | 左下角，左边距、下边距各取画面短边的 3.4% |
| logo 高度 | 画面高度的 5.0%，宽度等比（约画面宽度的 42%）；极窄图最大不超过 62% 宽 |
| 暗角 | 底部 38% 高度做 smoothstep 渐变压暗（不透明度最高约 70%），再叠一层 logo 周围很柔的椭圆暗角（约 46%），让白 logo 在亮背景上也能看清；无硬边、无底板、不改 logo 颜色 |
| 时间 | 不加（素材拿不到可靠拍摄时间） |
| 照片色彩 | 保持原色，不做黑白 / 滤镜；JPEG 质量 92、4:4:4 |

## 为什么用横版 logo 而不是文字

- 横版 logo 的中文是协会官方定制字形（更粗、更方正），在照片上辨识度比微软雅黑高很多；
- 英文副标 `AI ASSOCIATION OF ZHEJIANG UNIVERSITY OF TECHNOLOGY` 和渐变斜杠一起出现，一眼是协会出品，更像品牌水印而不是后加的字；
- 不用找字体、不用考虑缺字，跨电脑效果一致。

## 用在公众号里的注意

- 水印图存到 `assets/wm/`，文章构建脚本会把 `wm/` 优先于原图打包进 preview。
- 不要给已经打过水印的图再跑一遍，logo 会叠两层。
- 若觉得 logo 偏大/偏小，可调 `--height-ratio 0.045`；亮背景多时把 `watermark.py` 里的 `LOCAL_ALPHA` 调高一点。