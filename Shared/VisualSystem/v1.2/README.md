# RimWorld 汉化工坊视觉体系 · Prison Expanded 终审版

先看 Review/Overview.jpg，再按原尺寸查看 PNG/Cover 和 PNG/Header。PNG 目录是完整的 12 张成品。章节顺序为 01 至 09，Signature 放在描述页末尾。封面用于工坊预览，Header 用于描述页开头。

## 复用流程

在 Template 目录安装 Python 3.10 或以上、Pillow 和 NumPy。字体为华文宋体和 Georgia Bold，详见 Template/README.md。复制 config/cover.json，填写中英文名和原 MOD 封面路径。保留默认署名及版本即可沿用原始铭牌。运行以下命令即可同时生成封面和横幅。

    python scripts/build_pair.py --config config/cover.json --out generated

generated 中 cover.png 和 header.png 对应两张动态成品，另附两份 SVG、封面 ORA 与像素报告。使用新目录可保留上一次输出。其余十张成品跨 MOD 共用。

## 手动编辑

Projects/Cover 中的 PSD 有独立原图层及三个原生文字层。署名和 1.7 保留在母版上，SVG 另有两个默认隐藏的替换文字组。Projects/Header 中的 SVG、PSD 各有中英文标题层。两份 PSD 用于手动编辑，生成脚本输出 PNG 和 SVG。Photoshop 重新排字后需核对字体、描边、渐变与光效，PSD 缓存外观与重新渲染的文字可能有差异。

## 终审核验

- 封面为 1672 × 941 RGB，与已验收样板 SHA-256 一致。右窗底图已修复，四种宽高比检查记录见 Review/Window。
- 横幅为 2172 × 724 RGBA，使用返修后的无字底图。两处标题外与 v1.1 的像素差异为 0，透明通道差异为 0。对比图见 Review/Header。
- 9 张章节图为 2172 × 724 RGB，签名页为同尺寸 RGBA。十张均与 v1.1 原文件逐字节一致。
- 已回读封面和横幅 PSD 的原生文字记录，并检查合成透明通道。尚未在 Photoshop 中实际编辑。全包校验值见 SHA256SUMS.txt。
- 本地终审范围为 Prison Expanded。原 MOD 为 ZIPender 的 3827258534，汉化工坊条目为 3843176639。
