# ZJUT AI 照片水印 / 卡片工作流

给活动 / 现场照片统一加一个**白框 + 底部标签带**：照片本身不被遮挡、不改色，底部白带左侧放协会官方横版 logo（自带品牌字体，不用手动打字），像印刷品 / 相纸的署名条，干净、显眼、也更读得清。

**只加框，不改照片颜色，也不写拍摄时间。**

## 用法

```bash
# 默认：白框 + 深色横版 logo（在每张图旁生成 *_wm.jpg）
python watermark.py <照片目录>

# 指定输出目录
python watermark.py <照片目录> -o out/

# 想要黑框 + 白色 logo（更撞色）
python watermark.py <照片目录> -o out/ --theme dark

# 旧版：logo 直接叠在照片左下角
python watermark.py <照片目录> -o out/ --style overlay
```

Windows 上 D 盘可直接：

```powershell
python D:/Code-Rebuild/1-projects/zjutai/zjutai-brand/watermark/watermark.py <照片目录> -o <输出目录>
```

依赖：Python + Pillow（`pip install pillow`）。无需系统字体——中英文都由 logo 自带字形呈现。

## 视觉规格（默认白框）

| 项 | 规格 |
| :--- | :--- |
| 水印素材 | `logo/zjutai-horizontal-dark-2x.png`（白底用深色版，由 `zjutai-horizontal-dark.svg` 2× 渲染）；黑框用 `logo/zjutai-horizontal-white-2x.png` |
| 留白 | 左 / 右 / 上各为照片宽度的 2.8%，纯白 `#FFFFFF`（黑框为 `#111111`） |
| 底部标签带 | 照片下沿留 3.0% 高的间距，放 logo，logo 下方再留 3.0% |
| logo 尺寸 | 高为照片高度的 4.2%，宽等比（约照片宽度的 43%），左对齐到左边距 |
| 照片处理 | 不裁剪、不遮挡、不改色、不加滤镜；JPEG 92、4:4:4 |

## 为什么用「白框 + 横版 logo」

- logo 在纯白底上永远是最高对比，不用再靠压暗照片来换可读性（叠图会显得画面脏、挡内容）；
- 横版 logo 的中文是协会官方定制字形，英文副标 + 渐变斜杠一起出现，一眼是协会出品；
- 白框像报纸 / 相纸的卡片，和协会公众号的黑白报版同一种气质；黑框则是相机黑边感，更醒目，可一键切换。

## 用在公众号里的注意

- 水印图存到 `assets/wm/`，文章构建脚本会把 `wm/` 优先于原图打包进 preview。
- 不要给已经加过框的图再跑一遍，会套两层框。
- 想微调：`--height-ratio 0.036` 改 logo 大小；要改留白比例改 `watermark.py` 顶部的 `MAT_RATIO` / `STRIP_GAP_RATIO`。
## 效果示例

- 白框（默认）：xamples/light.jpg（白框 + 深色 logo）
- 黑框（--theme dark）：xamples/dark.jpg（黑框 + 白色 logo）

