param (
    [string]$TargetTest = "test/qa_web_automation_test.dart",
    [string]$ProjectDir = "",
    [switch]$Verbose
)

$ErrorActionPreference = "Stop"

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  Flutter Web QA Automation Test Runner                  " -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# 1. Pre-flight dependency check for Flutter CLI
$flutterCmd = Get-Command "flutter" -ErrorAction SilentlyContinue
if (-not $flutterCmd) {
    Write-Host "`n[ERROR] Flutter CLI was not found in PATH." -ForegroundColor Red
    Write-Host "Please install Flutter (https://flutter.dev) or ensure 'flutter' is added to your environment PATH." -ForegroundColor Yellow
    exit 1
}

# 2. Resolve target project directory
$resolvedDir = ""
if ($ProjectDir -and (Test-Path $ProjectDir)) {
    $resolvedDir = (Resolve-Path $ProjectDir).Path
} else {
    # Auto-detect candidates
    $candidates = @(
        ".",
        "frontend",
        "apps",
        (Join-Path $PSScriptRoot "..\..\..\..\frontend"),
        (Join-Path $PSScriptRoot "..\..\..\..\apps")
    )
    foreach ($cand in $candidates) {
        if ((Test-Path $cand) -and (Test-Path (Join-Path $cand "pubspec.yaml"))) {
            $resolvedDir = (Resolve-Path $cand).Path
            break
        }
    }
}

if (-not $resolvedDir) {
    $resolvedDir = (Get-Location).Path
}

Write-Host "Target: $TargetTest" -ForegroundColor Yellow
Write-Host "Project Directory: $resolvedDir" -ForegroundColor Gray

Push-Location $resolvedDir
try {
    # Pre-flight package check
    if (Test-Path "pubspec.yaml") {
        Write-Host "Ensuring Flutter dependencies are up-to-date..." -ForegroundColor Gray
        flutter pub get | Out-Null
    }

    $cmd = "flutter test $TargetTest"
    if ($Verbose) {
        $cmd += " -v"
    }
    Write-Host "Executing: $cmd" -ForegroundColor Green
    Invoke-Expression $cmd
    if ($LASTEXITCODE -eq 0) {
        Write-Host "`n[QA PASSED] All automated Flutter Web tests succeeded with 0 errors!" -ForegroundColor Green
    } else {
        Write-Host "`n[QA FAILED] Test suite failed with exit code $LASTEXITCODE" -ForegroundColor Red
        exit $LASTEXITCODE
    }
} finally {
    Pop-Location
}
