# Generate placeholder shop images with Windows Khmer text shaping.
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing

$Root = Split-Path -Parent $PSScriptRoot
$Media = Join-Path $Root "media"
$Products = Join-Path $Media "products"
New-Item -ItemType Directory -Force -Path $Products | Out-Null

function New-Card {
    param(
        [string]$Path,
        [string]$Title,
        [string]$Subtitle,
        [int]$Width,
        [int]$Height,
        [int]$R,
        [int]$G,
        [int]$B
    )
    $bmp = New-Object System.Drawing.Bitmap $Width, $Height
    $gfx = [System.Drawing.Graphics]::FromImage($bmp)
    $gfx.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $gfx.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    $gfx.Clear([System.Drawing.Color]::FromArgb(255, $R, $G, $B))

    $pen = New-Object System.Drawing.Pen ([System.Drawing.Color]::White, 6)
    $gfx.DrawRectangle($pen, 40, 40, $Width - 80, $Height - 80)

    $titleFont = New-Object System.Drawing.Font "Nirmala UI", 36, ([System.Drawing.FontStyle]::Bold)
    $subFont = New-Object System.Drawing.Font "Nirmala UI", 24, ([System.Drawing.FontStyle]::Regular)
    $brush = [System.Drawing.Brushes]::White
    $gfx.DrawString($Title, $titleFont, $brush, 70, [int]($Height / 2 - 70))
    $gfx.DrawString($Subtitle, $subFont, $brush, 70, [int]($Height / 2 + 10))

    $bmp.Save($Path, [System.Drawing.Imaging.ImageFormat]::Jpeg)
    $gfx.Dispose()
    $bmp.Dispose()
    $pen.Dispose()
    $titleFont.Dispose()
    $subFont.Dispose()
}

New-Card -Path (Join-Path $Media "promo.jpg") -Title "ហាងលក់រាយ" -Subtitle "ប្រូម៉ូសិនប្រចាំសប្តាហ៍" -Width 1280 -Height 720 -R 16 -G 92 -B 72
New-Card -Path (Join-Path $Products "polo.jpg") -Title "អាវយឺតកប៉ូឡូ" -Subtitle "`$12.00" -Width 800 -Height 800 -R 37 -G 99 -B 135
New-Card -Path (Join-Path $Products "jeans.jpg") -Title "ខោខូវប៊យ" -Subtitle "`$18.50" -Width 800 -Height 800 -R 55 -G 65 -B 81
New-Card -Path (Join-Path $Products "sunscreen.jpg") -Title "ក្រែមការពារកម្តៅថ្ងៃ" -Subtitle "`$8.00" -Width 800 -Height 800 -R 180 -G 83 -B 9
New-Card -Path (Join-Path $Products "moisturizer.jpg") -Title "ក្រែមផ្តល់សំណើម" -Subtitle "`$6.50" -Width 800 -Height 800 -R 190 -G 24 -B 93
New-Card -Path (Join-Path $Products "cable.jpg") -Title "ខ្សែសាក Type-C" -Subtitle "`$3.50" -Width 800 -Height 800 -R 21 -G 128 -B 61
New-Card -Path (Join-Path $Products "earbuds.jpg") -Title "កាសឥតខ្សែ" -Subtitle "`$15.00" -Width 800 -Height 800 -R 67 -G 56 -B 202

$frame = Join-Path $Media "welcome_frame.jpg"
New-Card -Path $frame -Title "សូមស្វាគមន៍" -Subtitle "ហាងលក់រាយ" -Width 1280 -Height 720 -R 15 -G 61 -B 46

$video = Join-Path $Media "welcome.mp4"
& ffmpeg -y -loop 1 -i $frame -t 4 -r 24 -c:v libx264 -pix_fmt yuv420p $video
if ($LASTEXITCODE -ne 0) { throw "ffmpeg failed" }
Remove-Item $frame -Force
Write-Output "Sample media written to $Media"
