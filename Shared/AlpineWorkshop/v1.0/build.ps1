param([string]$Title='自制 MOD',[string]$English='ORIGINAL MOD',[string]$Version='1.7',[string]$Author='风与黄昏 × ChatGPT',[string]$Out='PNG')
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$path=Join-Path $PSScriptRoot $Out
$null=New-Item -ItemType Directory -Force -Path $path
$zh=@('模组简介','核心功能','使用方法','前置与加载顺序','兼容性与存档','模组设置','问题反馈','作者与授权','更新日志')
$en=@('OVERVIEW','CORE FEATURES','HOW TO USE','DEPENDENCIES & LOAD ORDER','COMPATIBILITY & SAVES','MOD SETTINGS','FEEDBACK','CREDITS & LICENSE','CHANGELOG')
$ink='#092E38'
$paper='#FFF5DD'
$orange='#F65619'
$light='#FFD095'
$sans='Microsoft YaHei UI'
$heavy='Noto Sans SC Black'
if([Drawing.FontFamily]::Families.Name -notcontains $heavy){$heavy=$sans}
function Get-Color($c){[Drawing.ColorTranslator]::FromHtml($c)}
function Set-Canvas($w,$h,$c){
 $script:bitmap=[Drawing.Bitmap]::new($w,$h,[Drawing.Imaging.PixelFormat]::Format24bppRgb)
 $script:g=[Drawing.Graphics]::FromImage($bitmap)
 $g.SmoothingMode='AntiAlias'
 $g.InterpolationMode='HighQualityBicubic'
 $g.PixelOffsetMode='HighQuality'
 $g.Clear((Get-Color $c))
}
function Save-Canvas($file){
 $bitmap.Save((Join-Path $path "$file.png"),[Drawing.Imaging.ImageFormat]::Png)
 $g.Dispose()
 $bitmap.Dispose()
}
function Add-Shape($c,$coords){
 $brush=[Drawing.SolidBrush]::new((Get-Color $c))
 $pts=for($k=0;$k -lt $coords.Count;$k+=2){[Drawing.PointF]::new($coords[$k],$coords[$k+1])}
 $g.FillPolygon($brush,[Drawing.PointF[]]$pts)
 $brush.Dispose()
}
function Add-Line($c,$x,$y,$a,$b,$weight=2){
 $pen=[Drawing.Pen]::new((Get-Color $c),$weight)
 $g.DrawLine($pen,[float]$x,[float]$y,[float]$a,[float]$b)
 $pen.Dispose()
}
function Add-Label($str,$x,$y,$size,$max,$color,$family=$heavy,$align='left',$spacing=0){
 if(!$str){return}
 $style=if($family -eq 'Noto Sans SC Black' -or $family -eq 'Arial Black'){'Regular'}else{'Bold'}
 $font=[Drawing.FontFamily]::new($family)
 $format=[Drawing.StringFormat]::GenericTypographic
 $p=[Drawing.Drawing2D.GraphicsPath]::new()
 if($spacing -gt 0){
  $at=0
  foreach($ch in $str.ToCharArray()){
   if($ch -eq ' '){$at+=$size*.38;continue}
   $q=[Drawing.Drawing2D.GraphicsPath]::new()
   $q.AddString([string]$ch,$font,[int][Drawing.FontStyle]$style,[float]$size,[Drawing.PointF]::new(0,0),$format)
   $bounds=$q.GetBounds()
   $m=[Drawing.Drawing2D.Matrix]::new()
   $m.Translate(($at-$bounds.X),0)
   $q.Transform($m)
   $p.AddPath($q,$false)
   $at+=$bounds.Width+$spacing
   $m.Dispose()
   $q.Dispose()
  }
 }else{
  $p.AddString($str,$font,[int][Drawing.FontStyle]$style,[float]$size,[Drawing.PointF]::new(0,0),$format)
 }
 $p.FillMode="Winding"
 $r=$p.GetBounds()
 $scale=[Math]::Min(1.0,($max/$r.Width))
 if($align -eq 'center'){$x-=$r.Width*$scale/2}
 if($align -eq 'right'){$x-=$r.Width*$scale}
 $m=[Drawing.Drawing2D.Matrix]::new($scale,0,0,$scale,($x-$r.X*$scale),($y-($r.Y+$r.Height/2)*$scale))
 $p.Transform($m)
 $brush=[Drawing.SolidBrush]::new((Get-Color $color))
 $g.FillPath($brush,$p)
 $m.Dispose()
 $brush.Dispose()
 $font.Dispose()
 $format.Dispose()
 $p.Dispose()
}
function Add-Mark($x,$y,$scale,$fill,$cut){
 $state=$g.Save()
 $g.TranslateTransform($x,$y)
 $g.ScaleTransform($scale,$scale)
 Add-Shape $fill @(-30,0,-15,-26,15,-26,30,0,15,26,-15,26)
 Add-Shape $cut @(-17,0,-8.5,-15,8.5,-15,17,0,8.5,15,-8.5,15)
 foreach($side in 1,-1){
  $g.ScaleTransform($side,1)
  Add-Shape $fill @(26,-21,80,-21,68,-9,33,-9)
  Add-Shape $fill @(36,-3,62,-3,50,9,32,9)
  Add-Shape $fill @(29,15,44,15,33,26,23,26)
 }
 $g.Restore($state)
}
function Add-Art($name,$x,$y,$w,$h,$row=-1){
 $im=[Drawing.Image]::FromFile((Join-Path $PSScriptRoot "Art/$name.png"))
 $top=0
 $height=$im.Height
 if($row -ge 0){
  $height=[int]($im.Height/3)
  $top=$row*$height+2
  $height-=4
 }
 $attr=[Drawing.Imaging.ImageAttributes]::new()
 $attr.SetWrapMode([Drawing.Drawing2D.WrapMode]::TileFlipXY)
 $g.DrawImage($im,[Drawing.Rectangle]::new($x,$y,$w,$h),0,$top,$im.Width,$height,[Drawing.GraphicsUnit]::Pixel,$attr)
 $attr.Dispose()
 $im.Dispose()
}
function Add-Relief($c,$x,$y){
 $pen=[Drawing.Pen]::new((Get-Color $c),1.55)
 for($j=1;$j -le 36;$j++){
  $points=for($i=0;$i -lt 90;$i++){
   $t=$i*0.06981317
   $radius=$j*17*(1+.125*[Math]::Cos(3*$t+$j*.07)+.08*[Math]::Sin(5*$t-.04*$j))
   [Drawing.PointF]::new(($x+$radius*[Math]::Cos($t)),($y+.8*$radius*[Math]::Sin($t)))
  }
  $g.DrawClosedCurve($pen,[Drawing.PointF[]]$points)
 }
 $pen.Dispose()
}
Set-Canvas 1254 1254 $ink
Add-Relief '#123D44' 1200 1230
$g.SetClip([Drawing.Rectangle]::new(0,0,1254,905))
Add-Art Cover 0 0 1254 1254
$g.ResetClip()
Add-Shape $ink @(0,899,1254,824,1254,910,0,910)
Add-Shape $orange @(0,884,1254,809,1254,826,0,901)
Add-Mark 145 959 1.05 $orange $ink
Add-Label 'RIMWORLD' 260 959 47 610 $paper 'Arial Black' left 9
if($Version){Add-Label $Version 1182 950 65 226 $light 'Arial Black' right}
Add-Label $Title 60 1083 171 1130 $paper
Add-Label $Author 67 1206 43 648 $paper $sans
Add-Label $English 1185 1206 35 448 $light 'Arial' right 5
Save-Canvas Cover

Set-Canvas 2100 700 $ink
Add-Relief '#123E46' 743 680
Add-Art Header 700 0 1400 700
Add-Shape $orange @(700,0,885,0,708,700,700,700)
Add-Shape $ink @(700,0,864,0,687,700,662,700)
Add-Mark 150 110 .96 $orange $ink
Add-Label 'RIMWORLD' 259 110 44 475 $paper 'Arial Black' left 8
Add-Label $Title 75 302 137 636 $paper
Add-Label $English 83 443 43 584 $light 'Arial' left 6
Add-Line '#618086' 82 526 618 526
Add-Label $Author 81 606 45 562 $paper $sans
Save-Canvas Header

Set-Canvas 1774 1140 $ink
Add-Relief '#123E46' 20 1120
Add-Relief '#123E46' 1748 896
Add-Art Signature 0 0 1774 887
Add-Line $orange 0 889 1774 889 7
Add-Mark 886 893 1.15 $orange $ink
Add-Label $Author 887 986 86 1600 $paper $sans center
Add-Line '#DCA26E' 379 1081 576 1081
Add-Line '#DCA26E' 1198 1081 1395 1081
Add-Label '感谢你的订阅与支持' 887 1081 45 565 $light $sans center 12
Save-Canvas Signature

foreach($index in 0..8){
 $n=($index+1).ToString('00')
 $source=@('01-03','04-06','07-09')[[math]::Floor($index/3)]
 Set-Canvas 1920 510 $paper
 Add-Relief '#F0E7D0' 877 500
 Add-Art $source 896 0 1024 510 ($index%3)
 Add-Shape $orange @(896,0,1044,0,916,510,896,510)
 Add-Shape $paper @(894,0,1030,0,902,510,871,510)
 Add-Shape $ink @(0,0,227,0,193,126,0,126)
 Add-Label $n 102 63 88 149 $paper 'Arial Black' center
 Add-Mark 316 64 .72 $orange $paper
 Add-Label 'RIMWORLD' 402 64 36 413 $ink 'Arial Black' left 8
 Add-Label $zh[$index] 65 254 143 788 $ink
 Add-Line $orange 69 374 165 374 9
 Add-Line '#C7BDA5' 165 374 828 374
 Add-Label $en[$index] 70 437 44 773 '#22525C' 'Arial' left 5
 Save-Canvas $n
}

function Add-Preview($name,$x,$y,$w){
 $im=[Drawing.Image]::FromFile((Join-Path $path "$name.png"))
 $h=[int][Math]::Round($w*$im.Height/$im.Width)
 $g.DrawImage($im,[Drawing.Rectangle]::new($x,$y,$w,$h))
 $im.Dispose()
}
Set-Canvas 1812 1454 '#06212B'
Add-Preview Cover 24 24 873
Add-Preview Header 915 24 873
Add-Preview Signature 915 336 873
foreach($i in 0..8){
 Add-Preview ($i+1).ToString('00') (24+594*($i%3)) (920+176*[math]::Floor($i/3)) 576
}
$bitmap.Save((Join-Path $path 'Overview.jpg'),[Drawing.Imaging.ImageFormat]::Jpeg)
$g.Dispose()
$bitmap.Dispose()


$jpg=Join-Path $path 'JPG'
$null=New-Item -ItemType Directory -Force -Path $jpg
$codec=[Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
$params=[Drawing.Imaging.EncoderParameters]::new(1)
$params.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]93)
foreach($file in @('Cover','Header','Signature','01','02','03','04','05','06','07','08','09')){
 $im=[Drawing.Image]::FromFile((Join-Path $path "$file.png"))
 $w=if($file -eq 'Cover'){1024}else{1280}
 $h=[int][math]::Round($w*$im.Height/$im.Width)
 Set-Canvas $w $h $ink
 $g.DrawImage($im,[Drawing.Rectangle]::new(0,0,$w,$h))
 $bitmap.Save((Join-Path $jpg "$file.jpg"),$codec,$params)
 $im.Dispose()
 $g.Dispose()
 $bitmap.Dispose()
}
$params.Dispose()
