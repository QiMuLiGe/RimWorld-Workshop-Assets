# 高山工坊 · RimWorld 自制 MOD 视觉体系

**风与黄昏 × ChatGPT** 联合制作

![方形封面、页首、两人一猫的署名页和九个章节](PNG/Overview.jpg)

[高清 PNG](PNG/) · [轻量 JPG](PNG/JPG/) · [无字插画](Art/) · [插画提示词](Prompts.md) · [排版脚本](build.ps1)

## 选择图片

| 文件 | 用途 |
| --- | --- |
| [Cover](PNG/Cover.png) | 系列方形封面，适合展示。游戏内上传请另行导出小于 1 MB 的横向 Preview.png |
| [Header](PNG/Header.png) | 工坊简介页首 |
| [01](PNG/01.png) · [02](PNG/02.png) · [03](PNG/03.png) | 模组简介、核心功能、使用方法 |
| [04](PNG/04.png) · [05](PNG/05.png) · [06](PNG/06.png) | 前置与加载顺序、兼容性与存档、模组设置 |
| [07](PNG/07.png) · [08](PNG/08.png) · [09](PNG/09.png) | 问题反馈、作者与授权、更新日志 |
| [Signature](PNG/Signature.png) | 两人一猫的联合署名页 |

## 为新模组排版

将本目录和子目录保存在一起。在 Windows 上用 PowerShell 7 进入本目录，运行以下命令。新图会写入单独的目录。

```powershell
pwsh -File .\build.ps1 -Title '高山通信站' -English 'ALPINE RELAY' -Version '1.7' -Out '高山通信站'
```

章节标题和字体见[使用说明](README.txt)。原画由内置图像生成工具绘制，后续换标题只需重新排版。
