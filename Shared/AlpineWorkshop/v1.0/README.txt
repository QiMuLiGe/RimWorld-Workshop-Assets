高山工坊  /  RimWorld 自制 MOD
风与黄昏 × ChatGPT

先看 PNG/Overview.jpg。PNG 目录内是 12 张高清成品，PNG/JPG 内有对应的轻量版。Art 存放无字原画。章节图每三张共用一份竖版原画，脚本按从上到下的顺序拆分排版。

Cover       1254 × 1254    方形封面
Header      2100 × 700     介绍页首图
01–09       1920 × 510     章节标题，按需要选用
Signature   1774 × 1140    两人一猫署名页

01 模组简介          02 核心功能        03 使用方法
04 前置与加载顺序    05 兼容性与存档    06 模组设置
07 问题反馈          08 作者与授权      09 更新日志

换成具体模组的名称
在 Windows 的 Alpine 文件夹中打开 PowerShell 7，运行下方示例。新图写入“新模组”目录。省略 -Out 会重新生成并覆盖 PNG 目录下的同名成品。封面 1.7 是沿用项目的示例版本号，可自行替换。长标题会自动缩小。

pwsh -File .\build.ps1 -Title '高山通信站' -English 'ALPINE RELAY' -Version '1.7' -Out '新模组'

章节文字在 build.ps1 开头的 $zh 和 $en 数组中编辑。中文标题使用 Noto Sans SC Black，缺少时回退到 Microsoft YaHei UI。副标题使用 Arial 和 Arial Black。

扩展插画
以 Art/Cover.png 为人物母图，并参看 Prompts.md。成年 GPT 龙娘白色短发、琥珀眼、尖耳金圈，深青龙角各一道金环，青绿色翼膜。橙色领巾的空心六角扣位于角色右侧。深青外套有金色明线、黄铜扣与卡其色卷袖，内搭米白圆领衫。
排版使用深青 #092E38、米白 #FFF5DD 和橙色 #F65619。标记将领巾六角扣与双翼结合。章节插图最左侧留出约 15% 的空间给斜切边。
