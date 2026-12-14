# RimWorld 汉化封面模板

以用户提供的图1为底图，画布 1672 × 941 RGB。assets/master.png 保存原图副本。人物、装饰和场景共同保存在固定底图，避免从扁平图片拆分时损失边缘细节。

## 生成与编辑

在本目录使用 Python 3.10 以上版本、Pillow 和 NumPy。运行 python -m pip install Pillow numpy 安装依赖，再运行 python scripts/build_cover.py。默认读取 config/cover.json，在 output 生成同名 PNG、SVG、OpenRaster 分层文件和 JSON 核验报告。可用 --config 和 --output 指定配置及 PNG 路径。图片路径以模板根目录为基准。

配置中的 title_zh 和 title_en 分别控制中英文名称，image 指向原 MOD 封面。右窗蒙版仅允许图像在指定范围内等比居中显示。副标题统一为「简体中文汉化补丁」。两行英文系列标识保留在固定底图。

SVG 有五个独立实时文字层。title_zh、subtitle、title_en 默认可见。为保留原版署名和 1.7 金牌，author 与 version 默认隐藏。打开相应组的可见性，即可使用组内局部底图和可编辑文字。配置中保留固定署名「风与黄昏 × ChatGPT」。如需修改版本，可修改 version 字符串后重新运行脚本。重新排字使用近似字体，默认原版署名和版本直接使用原图像素。ORA 供 Krita 查看像素分层，实时文字在 SVG 中编辑。

脚本默认从 Windows 字体目录读取 STSONG.TTF 和 georgiab.ttf。可将已有授权的字体置于 fonts 目录或设置 COVER_FONT_DIR。不同 SVG 渲染器的字体效果可能略有差异，以 PNG 为验收预览。

## Prison Expanded 验收

原 MOD 图片来自 Workshop 3827258534，1280 × 720 等比缩放至 912 × 513。脚本按通道对比图1与输出，在允许区域外发现任意变化即报错。默认预览与此前验收的 Prison Expanded PNG 具有相同的 SHA-256。

63b30f0dc7ce69fe69979e79a6614424e6fb22eecf405291c338ce31edc67341


## 右窗背景修复

将补丁内的 assets、scripts 和 README.md 按相同相对路径放入 CoverTemplate。首次运行前安装 NumPy。使用 python scripts/build_cover.py --output output/check.png 可将试跑结果另存。

clean_window_placeholder 从母版中分别选取中央旧字和四角定位符。以周围天空样本拟合二维曲面，并根据不同尺度的有效邻域恢复局部色差。固定种子产生细微颗粒，边缘过渡仅作用于蒙版。PNG、SVG、ORA 共享同一背景。右窗保持完整等比居中，图片以外的区域显示修复后底图。
