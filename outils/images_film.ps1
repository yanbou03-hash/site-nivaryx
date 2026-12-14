# Découpe videos/film-nivaryx.mp4 en images WebP (images/film/f0001.webp…) pour un défilement fluide.
# À relancer chaque fois que le film change. Écrit aussi le nombre d'images dans images/film/compte.txt.
$ff = "C:\Users\yanbo\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
$racine = Split-Path $PSScriptRoot
$dest = Join-Path $racine "images\film"
if (Test-Path $dest) { Get-ChildItem $dest -Filter *.webp | Remove-Item }
New-Item -ItemType Directory -Force $dest | Out-Null
& $ff -v error -y -i (Join-Path $racine "videos\film-nivaryx.mp4") -vf "fps=15,scale=1280:-2" -c:v libwebp -quality 70 -compression_level 6 (Join-Path $dest "f%04d.webp")
# Version cellulaire : images plus petites (960 px de large, environ deux fois plus légères)
$destM = Join-Path $racine "images\film-m"
if (Test-Path $destM) { Get-ChildItem $destM -Filter *.webp | Remove-Item }
New-Item -ItemType Directory -Force $destM | Out-Null
& $ff -v error -y -i (Join-Path $racine "videos\film-nivaryx.mp4") -vf "fps=15,scale=960:-2" -c:v libwebp -quality 62 -compression_level 6 (Join-Path $destM "f%04d.webp")
"cellulaire : $([math]::Round(((Get-ChildItem $destM -Filter *.webp | Measure-Object Length -Sum).Sum)/1MB,1)) Mo"
# Version grands écrans : 1920 px, débruitage léger + netteté (la source est en 720p)
$destH = Join-Path $racine "images\film-hd"
if (Test-Path $destH) { Get-ChildItem $destH -Filter *.webp | Remove-Item }
New-Item -ItemType Directory -Force $destH | Out-Null
& $ff -v error -y -i (Join-Path $racine "videos\film-nivaryx.mp4") -vf "fps=15,hqdn3d=1.5:1.5:3:3,scale=1920:-2:flags=lanczos,unsharp=5:5:0.7:5:5:0.0" -c:v libwebp -quality 68 -compression_level 6 (Join-Path $destH "f%04d.webp")
$n = (Get-ChildItem $dest -Filter *.webp).Count
Set-Content (Join-Path $dest "compte.txt") $n -NoNewline -Encoding ascii
"$n images, $([math]::Round(((Get-ChildItem $dest -Filter *.webp | Measure-Object Length -Sum).Sum)/1MB,1)) Mo"
