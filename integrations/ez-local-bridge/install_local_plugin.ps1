$ErrorActionPreference = 'Stop'

$BridgeRoot = 'C:\Tools\EZ_Local_Bridge_V1.0'
$Python = Join-Path $BridgeRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $Python)) {
    throw "EZ Local Bridge Python environment not found: $Python"
}
if (-not (Test-Path -LiteralPath (Join-Path $BridgeRoot 'ez_local_bridge\localsend.py'))) {
    throw "EZ Local Bridge package not found under $BridgeRoot"
}

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$RequiredFiles = @(
    'plugins\ez-local-send\plugin_server.py',
    'plugins\ez-local-send\run_plugin_server.bat',
    'plugins\ez-local-send\plugin.json',
    'plugins\ez-local-send\mcp.json',
    'plugins\ez-local-send\.codex-plugin\plugin.json',
    'plugins\ez-local-send\.mcp.json',
    '.agents\plugins\marketplace.json'
)
foreach ($RelativePath in $RequiredFiles) {
    $FullPath = Join-Path $RepoRoot $RelativePath
    if (-not (Test-Path -LiteralPath $FullPath)) {
        throw "Required integration file not found: $FullPath"
    }
}

Push-Location $BridgeRoot
try {
    & $Python -c "import mcp; from ez_local_bridge.localsend import LocalBridge; print('EZ Local Bridge imports OK')"
    if ($LASTEXITCODE -ne 0) {
        throw 'Bridge dependencies are not importable in its existing Python environment.'
    }
}
finally {
    Pop-Location
}

Write-Host 'EZ Local Bridge preflight passed.' -ForegroundColor Green
Write-Host "Repository: $RepoRoot"
Write-Host 'No Bridge files, certificates, device database, or LocalSend installation were modified.'

$Codex = Get-Command codex -ErrorAction SilentlyContinue
if ($Codex) {
    & $Codex.Source plugin marketplace add $RepoRoot
    if ($LASTEXITCODE -ne 0) {
        throw 'Could not register the local EZ Maker plugin marketplace.'
    }
    & $Codex.Source plugin add 'ez-local-send@alex-ez-maker'
    if ($LASTEXITCODE -ne 0) {
        throw 'Marketplace was registered, but EZ LocalSend plugin installation did not complete.'
    }
    & $Codex.Source plugin list --json
    if ($LASTEXITCODE -ne 0) {
        throw 'Plugin installation was attempted, but plugin list verification failed.'
    }
}
else {
    $MarketplaceFile = Join-Path $RepoRoot '.agents\plugins\marketplace.json'
    $EncodedPath = [uri]::EscapeDataString($MarketplaceFile)
    $DeepLink = "codex://plugins/ez-local-send?marketplacePath=$EncodedPath"
    Write-Host 'Codex CLI was not found on PATH. Opening the local plugin page in ChatGPT Desktop.'
    Start-Process $DeepLink
    Write-Host 'Review the plugin details and select Install in ChatGPT Desktop.'
}
Write-Host 'After installation, restart ChatGPT Desktop and test bridge_status, then discover_devices.'
