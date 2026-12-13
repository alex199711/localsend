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
$PluginRoot = Join-Path $RepoRoot 'plugins\ez-local-send'
$RequiredFiles = @(
    'plugin.json',
    'mcp.json',
    'plugin_server.py',
    'stage_utils.py',
    'run_plugin_server.bat',
    'skills\transfer\SKILL.md'
)
foreach ($RelativePath in $RequiredFiles) {
    $FullPath = Join-Path $PluginRoot $RelativePath
    if (-not (Test-Path -LiteralPath $FullPath)) {
        throw "Required plugin file not found: $FullPath"
    }
}

Push-Location $BridgeRoot
try {
    & $Python -c "import mcp; from mcp.server import MCPServer; from ez_local_bridge.localsend import LocalBridge; print('MCP SDK and EZ Local Bridge imports OK')"
    if ($LASTEXITCODE -ne 0) {
        throw 'MCP SDK or EZ Local Bridge imports failed in the existing Python environment.'
    }
}
finally {
    Pop-Location
}

Push-Location $PluginRoot
try {
    & $Python -m py_compile .\plugin_server.py .\stage_utils.py
    if ($LASTEXITCODE -ne 0) { throw 'Plugin Python syntax check failed.' }
}
finally {
    Pop-Location
}

Write-Host ''
Write-Host 'EZ LocalSend preflight passed.' -ForegroundColor Green
Write-Host "Repository: $RepoRoot"
Write-Host "Bridge Python: $Python"
Write-Host 'The preflight did not start another Bridge process, change firewall rules, or send files.'

$Codex = Get-Command codex -ErrorAction SilentlyContinue
if ($Codex) {
    & $Codex.Source plugin marketplace add $RepoRoot
    if ($LASTEXITCODE -ne 0) {
        throw 'Could not register the local EZ Maker plugin marketplace.'
    }
    & $Codex.Source plugin marketplace list
    if ($LASTEXITCODE -ne 0) {
        throw 'Marketplace registration was attempted, but listing verification failed.'
    }
}
else {
    Write-Host 'Codex CLI not found. The repo marketplace is available from this repository in ChatGPT Desktop.'
}

Write-Host ''
Write-Host 'Next: restart ChatGPT Desktop, open Plugins > Personal / local marketplace, and install EZ LocalSend.'
Write-Host 'Then open a new local desktop thread and call bridge_status followed by discover_devices.'
