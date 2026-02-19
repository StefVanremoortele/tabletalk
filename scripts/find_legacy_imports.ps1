param(
    [string]$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
)

$legacyModules = @(
    'audio_preprocessor',
    'command_router',
    'hum_detector',
    'key_sender',
    'playground',
    'playground_config',
    'voice_engine',
    'window_detector'
)

$group = "(" + ($legacyModules -join "|") + ")"
$pattern = "^\s*(from\s+$group\s+import|import\s+$group(\s|,|$))"
$matches = rg --line-number --glob "*.py" --glob "!specs/**" --glob "!docs/**" --glob "!tests/integration/test_no_legacy_imports.py" --regexp $pattern $Root

if ($LASTEXITCODE -eq 0 -and $matches) {
    Write-Output "Legacy imports found:"
    $matches
    exit 1
}

Write-Output "No legacy imports found."
exit 0
