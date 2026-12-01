# Crea el zip que se sube a GitHub Releases (el mismo que genera el workflow).
# Uso:  powershell -ExecutionPolicy Bypass -File tools\make_zip.ps1
$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$mod = Join-Path $root 'MADEBYAI-CabinProp'
$verFile = Join-Path $mod 'MADEBYAI-CabinProp.version'

$ver = (Get-Content $verFile -Raw | ConvertFrom-Json).VERSION
$name = 'MADEBYAI-CabinProp-{0}.{1}.{2}' -f $ver.MAJOR, $ver.MINOR, $ver.PATCH
$out = Join-Path $root ($name + '.zip')

if (Test-Path $out) { Remove-Item $out -Force }

# -Path con la carpeta hace que el zip lleve MADEBYAI-CabinProp en la raiz.
Compress-Archive -Path $mod -DestinationPath $out -CompressionLevel Optimal

$files = (Get-ChildItem $mod -Recurse -File).Count
Write-Host "Creado: $out"
Write-Host ("Contenido: {0} archivos, {1:N2} MB" -f $files, ((Get-Item $out).Length / 1MB))
