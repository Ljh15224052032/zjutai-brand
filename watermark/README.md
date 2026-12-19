# ZJUT AI 照片水印工作流

给活动 / 现场照片左下角统一打上协会 logo + 「浙江工业大学人工智能协会」字样，像相机水印那样标归属。
**只加 tag，不改照片颜色，也不写拍摄时间。**

## 用法

```bash
# 处理整个目录（默认在每张图旁边生成 *_wm.jpg）
python watermark.py <照片目录>

# 指定输出目录
python watermark.py <照片目录> -o out/

# 只放 logo，不要中文名
python watermark.py <照片目录> -o out/ --text ""
```

Windows 上 D 盘可直接：

```powershell
python D:/Code-Rebuild/1-projects/zjutai/zjutai-brand/watermark/watermark.py <照片目录> -o <输出目录>
```

依赖：Python + Pillow（`pip install pillow`）。字体自动找系统的微软雅黑 / 苹方 / 思源黑体。

## 视觉规格

| 项 | 规格 |
| :--- | :--- |
| 位置 | 左下角，左边距、下边距各取画面短边的 3% |
| logo | 白字版 `logo/zjutai-logo-white.png`（照片背景统一用白版），等比缩放 |
| logo 宽度 | 画面宽度的 10.5%，最小 80px（遵循 `guidelines.md` 最小宽度 80px） |
| 协会名 | 白色 `浙江工业大学人工智能协会`，字号为画面宽度的 1.65%，与 logo 垂直居中，位于 logo 右侧 |
| 暗角 | 底部一层柔和黑色渐变 + logo 周围径向暗角（不透明度约 40–50%），保证白 logo 在亮背景上也看得清；不加边框、不改 logo 颜色 |
| 时间 | 不加（素材拿不到可靠拍摄时间） |
| 照片色彩 | 保持原色，不做黑白/滤镜 |

## 用在公众号里的注意

- 水印图存到 `assets/wm/`，文章构建脚本会把 `wm/` 优先于原图打包进 preview。
- 公众号编辑器上传后图片会被压缩，但 logo 在 420px 版面里仍清晰；原图高度建议 ≥ 1200px，水印更稳。
- 不要给已经打过水印的图再跑一遍，logo 会叠两层。