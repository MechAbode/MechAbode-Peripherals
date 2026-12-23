$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$PythonExe = $env:MECHABODE_PYTHON38
if (-not $PythonExe) {
    $PythonExe = Join-Path $env:LOCALAPPDATA 'MechAbode\BuildCache\Peripherals\python-3.8.10-full\python.exe'
}
if (-not (Test-Path -LiteralPath $PythonExe)) {
    throw 'Python 3.8.10 with Tk support is required. Set MECHABODE_PYTHON38 to its python.exe path.'
}
$VersionText = (& $PythonExe -V 2>&1 | Out-String).Trim()
if ($VersionText -notmatch '^Python 3\.8\.') { throw "Expected Python 3.8, found $VersionText at $PythonExe" }

$BuildRoot = Join-Path $Root 'build\python-gui'
$Venv = Join-Path $BuildRoot 'venv'
$Work = Join-Path $BuildRoot 'work'
$Dist = Join-Path $BuildRoot 'dist'
$ReleaseRoot = Join-Path $Root 'release'
$Stage = Join-Path $ReleaseRoot 'MechAbode-Peripherals-Python-win-x64'
$ZipPath = Join-Path $ReleaseRoot 'MechAbode-Peripherals-1.1.0-python-win-x64-portable.zip'

New-Item -ItemType Directory -Path $BuildRoot, $ReleaseRoot -Force | Out-Null
if (-not (Test-Path (Join-Path $Venv 'Scripts\python.exe'))) {
    & $PythonExe -m venv $Venv
}
$BuildPython = Join-Path $Venv 'Scripts\python.exe'
$Requirements = Join-Path $Root 'python_gui\requirements.txt'
if ($env:MECHABODE_WHEELHOUSE -and (Test-Path -LiteralPath $env:MECHABODE_WHEELHOUSE)) {
    & $BuildPython -m pip install --disable-pip-version-check --no-index --find-links $env:MECHABODE_WHEELHOUSE -r $Requirements
} else {
    & $BuildPython -m pip install --disable-pip-version-check -r $Requirements
}
if ($LASTEXITCODE -ne 0) { throw "Could not install Python GUI build requirements (exit code $LASTEXITCODE)" }
& $BuildPython -m unittest discover -s (Join-Path $Root 'tests') -v
if ($LASTEXITCODE -ne 0) { throw "Python 3.8 regression tests failed with exit code $LASTEXITCODE" }

if (Test-Path -LiteralPath $Dist) {
    $ResolvedDist = (Resolve-Path -LiteralPath $Dist).Path
    if (-not $ResolvedDist.StartsWith($BuildRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Refusing to clean build output outside this project's build directory: $ResolvedDist"
    }
    Remove-Item -LiteralPath $ResolvedDist -Recurse -Force
}
if (Test-Path -LiteralPath $Work) { Remove-Item -LiteralPath $Work -Recurse -Force }
if (Test-Path -LiteralPath $Stage) {
    $ResolvedStage = (Resolve-Path -LiteralPath $Stage).Path
    if (-not $ResolvedStage.StartsWith($ReleaseRoot, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Refusing to clean a path outside this project's release directory: $ResolvedStage"
    }
    Remove-Item -LiteralPath $ResolvedStage -Recurse -Force
}
if (Test-Path -LiteralPath $ZipPath) { Remove-Item -LiteralPath $ZipPath -Force }
New-Item -ItemType Directory -Path $Stage | Out-Null

Push-Location $Root
try {
    & $BuildPython -m PyInstaller --noconfirm --clean --onefile --windowed `
        --name 'MechAbode Peripherals' --icon (Join-Path $Root 'assets\peripherals.ico') `
        --add-data "$(Join-Path $Root 'renderer');renderer" --add-data "$(Join-Path $Root 'assets');assets" `
        --distpath $Dist --workpath $Work --specpath $BuildRoot `
        (Join-Path $Root 'python_gui\app.py')
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed with exit code $LASTEXITCODE" }
} finally {
    Pop-Location
}

Copy-Item -LiteralPath (Join-Path $Dist 'MechAbode Peripherals.exe') -Destination $Stage
foreach ($File in @('LICENSE', 'NOTICE', 'THIRD_PARTY_NOTICES.md', 'README.md', 'README.zh-CN.md', 'CHANGELOG.md')) {
    Copy-Item -LiteralPath (Join-Path $Root $File) -Destination $Stage
}
New-Item -ItemType Directory -Path (Join-Path $Stage 'THIRD_PARTY_LICENSES') | Out-Null
$PythonLicense = Join-Path (Split-Path $PythonExe -Parent) 'LICENSE.txt'
if (Test-Path -LiteralPath $PythonLicense) {
    Copy-Item -LiteralPath $PythonLicense -Destination (Join-Path $Stage 'THIRD_PARTY_LICENSES\CPython-LICENSE.txt')
}
$SitePackages = Join-Path $Venv 'Lib\site-packages'
Get-ChildItem -LiteralPath $SitePackages -Directory -Filter '*.dist-info' | ForEach-Object {
    $DistributionName = $_.Name -replace '\.dist-info$', ''
    Get-ChildItem -LiteralPath $_.FullName -Recurse -File -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -match '^(LICENSE|COPYING|NOTICE)(\..*)?$' } |
        ForEach-Object {
            $DestinationName = ($DistributionName + '-' + $_.Name) -replace '[^A-Za-z0-9._-]', '_'
            Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $Stage "THIRD_PARTY_LICENSES\$DestinationName") -Force
        }
}
Copy-Item -LiteralPath (Join-Path $Root 'assets\vendor\platform-tools\NOTICE.txt') -Destination (Join-Path $Stage 'THIRD_PARTY_LICENSES\Android-Platform-Tools-NOTICE.txt')
New-Item -ItemType Directory -Path (Join-Path $Stage 'docs') | Out-Null
Copy-Item -LiteralPath (Join-Path $Root 'docs\PYTHON_GUI_EDITION.en.md') -Destination (Join-Path $Stage 'docs')
Copy-Item -LiteralPath (Join-Path $Root 'docs\PYTHON_GUI_EDITION.zh-CN.md') -Destination (Join-Path $Stage 'docs')
Compress-Archive -Path (Join-Path $Stage '*') -DestinationPath $ZipPath -CompressionLevel Optimal
Write-Host "Python GUI portable build ready: $ZipPath"
Get-Item -LiteralPath $ZipPath | Select-Object FullName, Length
