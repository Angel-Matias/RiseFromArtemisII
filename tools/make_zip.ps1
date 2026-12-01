# Crea el zip que se sube a GitHub Releases (el mismo que genera el workflow).
# El zip lleva GameData/RiseFromArtemisII, asi que el usuario solo tiene que
# extraerlo en la carpeta de KSP.
# Uso:  powershell -ExecutionPolicy Bypass -File tools\make_zip.ps1
$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$mod = Join-Path $root 'RiseFromArtemisII'
$verFile = Join-Path $mod 'RiseFromArtemisII.version'

$ver = (Get-Content $verFile -Raw | ConvertFrom-Json).VERSION
$name = 'RiseFromArtemisII-{0}.{1}.{2}' -f $ver.MAJOR, $ver.MINOR, $ver.PATCH
$out = Join-Path $root ($name + '.zip')

if (Test-Path $out) { Remove-Item $out -Force }

# Staging: GameData/RiseFromArtemisII
$stage = Join-Path $root 'GameData'
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory $stage | Out-Null
Copy-Item $mod (Join-Path $stage 'RiseFromArtemisII') -Recurse

Compress-Archive -Path $stage -DestinationPath $out -CompressionLevel Optimal

Remove-Item $stage -Recurse -Force

$files = (Get-ChildItem $mod -Recurse -File).Count
Write-Host "Creado: $out"
Write-Host ("Contenido: {0} archivos dentro de GameData/RiseFromArtemisII, {1:N2} MB" -f $files, ((Get-Item $out).Length / 1MB))
