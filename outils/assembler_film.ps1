# Assemble les plans (videos/plans/plan1.mp4, plan2.mp4, plan3.mp4 s'il existe) en videos/film-nivaryx.mp4,
# avec un fondu de 0,5 s entre chaque plan, puis régénère les images du site (images_film.ps1).
# Plan 1 coupé à 8 s : on arrête avant le mur blanc (choix de Yan, 13 déc.).
$ff = "C:\Users\yanbo\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
$racine = Split-Path $PSScriptRoot
$p = Join-Path $racine "videos\plans"
$debuts = @{ 1 = 0.0; 2 = 3.0; 3 = 0.0 }    # début gardé de chaque plan (plan 2 : on saute le couloir et le mur, direct aux vendeurs)
$durees = @{ 1 = 8.0; 2 = 7.0; 3 = 10.0 }   # longueur gardée de chaque plan
$fondu = 0.5
$plans = 1..3 | Where-Object { Test-Path (Join-Path $p "plan$_.mp4") }
$entrees = @(); $filtre = ""; $i = 0
foreach ($n in $plans) {
  $entrees += "-i", (Join-Path $p "plan$n.mp4")
  $filtre += "[$i`:v]trim=$($debuts[$n]):$($debuts[$n] + $durees[$n]),setpts=PTS-STARTPTS,scale=1280:720,setsar=1,fps=24[p$i];"
  $i++
}
$prec = "p0"; $decalage = 0.0
for ($k = 1; $k -lt $plans.Count; $k++) {
  $decalage += $durees[$plans[$k - 1]] - $fondu
  $sortie = if ($k -eq $plans.Count - 1) { "v" } else { "x$k" }
  $filtre += "[$prec][p$k]xfade=transition=fade:duration=$($fondu):offset=$($decalage.ToString([Globalization.CultureInfo]::InvariantCulture))[$sortie];"
  $prec = $sortie
}
if ($plans.Count -eq 1) { $filtre += "[p0]null[v];" }
& $ff -v error -y @entrees -filter_complex $filtre.TrimEnd(";") -map "[v]" -an -c:v libx264 -preset slow -crf 25 -g 4 -keyint_min 4 -pix_fmt yuv420p -movflags +faststart (Join-Path $racine "videos\film-nivaryx.mp4")
"Plans assemblés : $($plans -join ', ')"
& (Join-Path $PSScriptRoot "images_film.ps1")
