$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$ReleaseRoot = Join-Path $Root 'release'
$Stage = Join-Path $ReleaseRoot 'MechAbode-Peripherals-win-x64'
$ZipPath = Join-Path $ReleaseRoot 'MechAbode-Peripherals-1.1.0-win-x64-portable.zip'
$OfficeRoot = (Resolve-Path (Join-Path $Root '..')).Path
$ElectronDist = Join-Path $OfficeRoot 'node_modules\electron\dist'
$CacheRoot = Join-Path $env:LOCALAPPDATA 'MechAbode\BuildCache\Peripherals'
$PythonFolder = Join-Path $CacheRoot 'python-3.13.12-embed-amd64'
$PythonZip = Join-Path $CacheRoot 'python-3.13.12-embed-amd64.zip'
$PythonUrl = 'https://www.python.org/ftp/python/3.13.12/python-3.13.12-embed-amd64.zip'

if (-not (Test-Path (Join-Path $ElectronDist 'electron.exe'))) {
    throw "Electron 45.3.2 was not found at $ElectronDist. Run npm install from the MechAbode Office root first."
}

New-Item -ItemType Directory -Path $ReleaseRoot, $CacheRoot -Force | Out-Null
if (Test-Path -LiteralPath $Stage) {
    $ResolvedStage = (Resolve-Path -LiteralPath $Stage).Path
    if (-not $ResolvedStage.StartsWith($ReleaseRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Refusing to clean a path outside this project's release directory: $ResolvedStage"
    }
    Remove-Item -LiteralPath $ResolvedStage -Recurse -Force
}
if (Test-Path -LiteralPath $ZipPath) { Remove-Item -LiteralPath $ZipPath -Force }
New-Item -ItemType Directory -Path $Stage | Out-Null

if (-not (Test-Path (Join-Path $PythonFolder 'python.exe'))) {
    if (-not (Test-Path $PythonZip)) {
        Write-Host 'Downloading the official CPython 3.13.12 embeddable runtime...'
        Invoke-WebRequest -Uri $PythonUrl -OutFile $PythonZip
    }
    if (Test-Path $PythonFolder) { Remove-Item -LiteralPath $PythonFolder -Recurse -Force }
    New-Item -ItemType Directory -Path $PythonFolder | Out-Null
    Expand-Archive -LiteralPath $PythonZip -DestinationPath $PythonFolder -Force
}

Write-Host 'Staging Electron...'
Copy-Item -Path (Join-Path $ElectronDist '*') -Destination $Stage -Recurse -Force
$Resources = Join-Path $Stage 'resources'
if (Test-Path (Join-Path $Resources 'default_app.asar')) { Remove-Item -LiteralPath (Join-Path $Resources 'default_app.asar') -Force }
if (Test-Path (Join-Path $Resources 'app.asar')) { Remove-Item -LiteralPath (Join-Path $Resources 'app.asar') -Force }
$AppBundle = Join-Path $Resources 'app'
New-Item -ItemType Directory -Path $AppBundle | Out-Null
foreach ($File in @('main.js','preload.js','package.json','README.md','README.zh-CN.md','LICENSE','NOTICE','THIRD_PARTY_NOTICES.md')) {
    Copy-Item -LiteralPath (Join-Path $Root $File) -Destination $AppBundle -Force
}
foreach ($Directory in @('renderer','peripherals','assets','docs')) {
    Copy-Item -LiteralPath (Join-Path $Root $Directory) -Destination $AppBundle -Recurse -Force
}
Get-ChildItem -LiteralPath $AppBundle -Recurse -Force | Where-Object {
    $_.PSIsContainer -and $_.Name -eq '__pycache__'
} | Sort-Object { $_.FullName.Length } -Descending | Remove-Item -Recurse -Force
Get-ChildItem -LiteralPath $AppBundle -Recurse -Force -File | Where-Object {
    $_.Extension -eq '.pyc'
} | Remove-Item -Force
$PythonDest = Join-Path $Resources 'python'
New-Item -ItemType Directory -Path $PythonDest | Out-Null
Copy-Item -Path (Join-Path $PythonFolder '*') -Destination $PythonDest -Recurse -Force
$Pth = Get-ChildItem -LiteralPath $PythonDest -Filter 'python*_pth' -File | Select-Object -First 1
if (-not $Pth) { throw 'The CPython embeddable runtime is missing its ._pth file.' }
@("python313.zip", "DLLs", ".") | Set-Content -LiteralPath $Pth.FullName -Encoding ascii

$ElectronExe = Join-Path $Stage 'electron.exe'
$NamedExe = Join-Path $Stage 'MechAbode Peripherals.exe'
if (Test-Path $NamedExe) { Remove-Item -LiteralPath $NamedExe -Force }
Move-Item -LiteralPath $ElectronExe -Destination $NamedExe

Write-Host 'Creating portable ZIP...'
Compress-Archive -Path (Join-Path $Stage '*') -DestinationPath $ZipPath -CompressionLevel Optimal
Write-Host "Portable build ready: $ZipPath"
Get-Item -LiteralPath $ZipPath | Select-Object FullName, Length
