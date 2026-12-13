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
$PluginSource = Join-Path $RepoRoot 'plugins\ez-local-send'
if (-not (Test-Path -LiteralPath (Join-Path $PluginSource 'plugin.json'))) {
    throw "Plugin source not found: $PluginSource"
}

Push-Location $BridgeRoot
try {
    & $Python -c "import tkinter; from mcp.server import MCPServer; from ez_local_bridge.localsend import LocalBridge; from ez_local_bridge.utils import safe_outbox_path; required = ['status', 'discover_devices', 'list_staged_files', 'preview_transfer', 'send_files', 'transfer_history']; missing = [name for name in required if not hasattr(LocalBridge, name)]; assert not missing, missing; print('EZ Local Bridge integration dependencies OK')"
    if ($LASTEXITCODE -ne 0) { throw 'Bridge dependencies or required API methods are not available.' }
}
finally { Pop-Location }

$MarketplaceRoot = Join-Path $env:USERPROFILE '.agents\plugins'
$PluginTarget = Join-Path $MarketplaceRoot 'ez-local-send'
$MarketplaceFile = Join-Path $MarketplaceRoot 'marketplace.json'
New-Item -ItemType Directory -Force -Path $MarketplaceRoot | Out-Null

if (Test-Path -LiteralPath $MarketplaceFile) {
    Copy-Item -LiteralPath $MarketplaceFile -Destination ($MarketplaceFile + '.bak_' + (Get-Date -Format 'yyyyMMdd_HHmmss'))
    $Marketplace = Get-Content -LiteralPath $MarketplaceFile -Raw -Encoding UTF8 | ConvertFrom-Json
    $OtherPlugins = @($Marketplace.plugins | Where-Object { $_.name -ne 'ez-local-send' })
}
else {
    $Marketplace = [pscustomobject]@{
        name = 'alex-personal-plugins'
        interface = [pscustomobject]@{ displayName = 'Alex Personal Plugins' }
        plugins = @()
    }
    $OtherPlugins = @()
}

if (Test-Path -LiteralPath $PluginTarget) {
    $PluginBackup = $PluginTarget + '.bak_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
    Move-Item -LiteralPath $PluginTarget -Destination $PluginBackup
}
Copy-Item -LiteralPath $PluginSource -Destination $PluginTarget -Recurse -Force

$Entry = [pscustomobject]@{
    name = 'ez-local-send'
    source = [pscustomobject]@{ source = 'local'; path = './ez-local-send' }
    policy = [pscustomobject]@{ installation = 'AVAILABLE'; authentication = 'ON_INSTALL' }
    category = 'Utilities'
}
$Marketplace.plugins = @($OtherPlugins) + @($Entry)
$Json = $Marketplace | ConvertTo-Json -Depth 20
$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($MarketplaceFile, $Json, $Utf8NoBom)

Write-Host 'EZ LocalSend personal plugin installed.' -ForegroundColor Green
Write-Host "Marketplace: $MarketplaceFile"
Write-Host 'Restart ChatGPT Desktop, open Plugins > Personal, and install EZ LocalSend.'
Write-Host 'Do not run a second EZ Local Bridge MCP process at the same time.'
