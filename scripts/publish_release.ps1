<#
.SYNOPSIS
    Automates testing, building, tagging, pushing, and publishing a new GitHub Release
    for the Signal Integrity Toolkit.

.EXAMPLE
    .\scripts\publish_release.ps1 -Version "6.0.0" -Notes "Added Asymmetric 2X-Thru module"

.EXAMPLE
    .\scripts\publish_release.ps1 -Version "5.0.1" -Notes "Web UI fix" -SkipBuild
#>

param(
    [Parameter(Mandatory = $true)]
    [string]$Version,

    [Parameter(Mandatory = $false)]
    [string]$Notes = "Release v$Version of Signal Integrity Toolkit. See CHANGELOG.md for full details.",

    [switch]$SkipBuild,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
Set-Location $RepoRoot

$Tag = "v$Version"
$Major = $Version.Split(".")[0]
$DistName = "IEEE_P370_Toolkit_v$Major"
$ZipPath = Join-Path $RepoRoot "dist\${DistName}_Windows.zip"
$PythonExe = Join-Path $RepoRoot "venv\Scripts\python.exe"
$PyInstallerExe = Join-Path $RepoRoot "venv\Scripts\pyinstaller.exe"

Write-Host "=== Publishing Signal Integrity Toolkit $Tag ===" -ForegroundColor Cyan

# 1. Run full test suite
Write-Host "[1/6] Running pytest validation suite..." -ForegroundColor Yellow
& $PythonExe -m pytest tests/ -v
if ($LASTEXITCODE -ne 0) {
    throw "Tests failed! Aborting release."
}

# 2. Update VERSION file and .spec output name
Write-Host "[2/6] Updating VERSION and IEEE_P370_Toolkit.spec..." -ForegroundColor Yellow
if (-not $DryRun) {
    Set-Content -Path (Join-Path $RepoRoot "VERSION") -Value $Version -NoNewline
    $specFile = Join-Path $RepoRoot "IEEE_P370_Toolkit.spec"
    $specText = Get-Content $specFile -Raw
    $specText = [regex]::Replace($specText, "name='IEEE_P370_Toolkit_v\d+'", "name='$DistName'")
    Set-Content -Path $specFile -Value $specText -NoNewline
}

# 3. Build Windows executable (unless -SkipBuild)
if (-not $SkipBuild) {
    Write-Host "[3/6] Building standalone executable ($DistName)..." -ForegroundColor Yellow
    if (-not $DryRun) {
        taskkill /f /im IEEE_P370_Toolkit.exe 2>$null | Out-Null
        & $PyInstallerExe IEEE_P370_Toolkit.spec --noconfirm
        if ($LASTEXITCODE -ne 0) {
            throw "PyInstaller build failed!"
        }
        Write-Host "[4/6] Compressing dist\$DistName -> $ZipPath..." -ForegroundColor Yellow
        if (Test-Path $ZipPath) { Remove-Item $ZipPath -Force }
        Compress-Archive -Path (Join-Path $RepoRoot "dist\$DistName") -DestinationPath $ZipPath -CompressionLevel Optimal
    }
} else {
    Write-Host "[3-4/6] Skipping PyInstaller build (-SkipBuild enabled)." -ForegroundColor DarkGray
}

# 5. Commit, tag, and push to GitHub
Write-Host "[5/6] Committing changes and pushing tag $Tag to GitHub..." -ForegroundColor Yellow
if (-not $DryRun) {
    git add -A
    $pending = git status --porcelain
    if ($pending) {
        git commit -m "release: $Tag - $Notes"
    }
    git tag -a $Tag -m "Signal Integrity Toolkit $Tag"
    git push origin main --tags
}

# 6. Create GitHub Release (and attach zipped Windows executable if built)
Write-Host "[6/6] Creating GitHub Release $Tag..." -ForegroundColor Yellow
if (-not $DryRun) {
    if ((-not $SkipBuild) -and (Test-Path $ZipPath)) {
        gh release create $Tag $ZipPath --title "Signal Integrity Toolkit $Tag" --notes $Notes
    } else {
        gh release create $Tag --title "Signal Integrity Toolkit $Tag" --notes $Notes
    }
}

Write-Host "=== Release $Tag completed successfully! ===" -ForegroundColor Green
