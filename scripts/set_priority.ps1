# set_priority.ps1
# Pereklyuchaet prioritet agenta (high / medium / low) cherez heartbeat config.
#
# Usage:
#   .\set_priority.ps1 -Agent Designer -Priority high
#   .\set_priority.ps1 -Agent Analytics -Priority medium
#   .\set_priority.ps1 -Agent PR -Priority low
#   .\set_priority.ps1 -Status                          # show current priority for all site agents
#
# Prioritety:
#   high   - aktivnaya zadacha "zdesj i sejchas":  heartbeat 60s, run 30 min, 80 turns
#   medium - fon "ne spesha":                      heartbeat 900s (15 min), run 15 min, 40 turns
#   low    - po zaprosu:                            heartbeat off, wakeOnDemand=true

param(
  [string]$Agent,
  [ValidateSet('high','medium','low','')][string]$Priority = '',
  [switch]$Status
)

$ErrorActionPreference = 'Stop'
$ApiBase = 'http://127.0.0.1:3100/api'
$CompanyId = '9bdd1254-4b9d-490d-aafa-04e26c81c329'

# Map names to agent IDs (English/transliteration only - PS 5.1 ASCII safe)
$nameMap = @{
  'designer'   = '4ae7cd51-e106-4bc8-b41c-8bedd08b00ed'
  'dizajn'     = '4ae7cd51-e106-4bc8-b41c-8bedd08b00ed'
  'head'       = '786c43fa-2279-4b44-ac3f-38af787fe1aa'
  'glava'      = '786c43fa-2279-4b44-ac3f-38af787fe1aa'
  'visibility' = 'a52b79f1-4e0f-47e1-a0fa-9dc87069c4a8'
  'analytics'  = '093cc4df-356c-4321-a3bb-07bb0c78f579'
  'analitik'   = '093cc4df-356c-4321-a3bb-07bb0c78f579'
  'frontend'   = '0445c417-e642-4a1e-a993-72cc301f4f3b'
  'qa'         = 'f95b1e6a-2b8a-4ab6-a7f2-1aafb6006178'
  'pr'         = '7e316205-3c42-461d-90a1-d57073892f25'
  'content'    = 'bdb1cb01-9940-4f01-aa3b-308e4bced641'
  'devops'     = 'eca71b89-b53e-4738-8f41-5b1be989fecf'
  'sysadmin'   = 'eca71b89-b53e-4738-8f41-5b1be989fecf'
  'conversion' = '96f4aaf0-f44b-44f7-b300-e4286721589b'
}

$presets = @{
  'high'   = @{ hbEnabled=$true;  hbInterval=60;   timeout=1800; turns=80 }
  'medium' = @{ hbEnabled=$true;  hbInterval=900;  timeout=900;  turns=40 }
  'low'    = @{ hbEnabled=$false; hbInterval=300;  timeout=600;  turns=20 }
}

function Get-PriorityLabel($a) {
  $hb = $a.runtimeConfig.heartbeat
  $ac = $a.adapterConfig
  if (-not $hb.enabled) { return 'low' }
  if ($hb.intervalSec -le 120) { return 'high' }
  if ($hb.intervalSec -ge 600) { return 'medium' }
  return 'custom'
}

function Show-Status {
  $agents = Invoke-RestMethod -Uri "$ApiBase/companies/$CompanyId/agents"
  $siteIds = $nameMap.Values | Sort-Object -Unique
  Write-Output "PRIORITY MATRIX (site dept):"
  Write-Output ("{0,-30} {1,-8} {2,-10} hb={3,-6} timeout={4,-6} turns={5}" -f 'Agent','Status','Priority','HB','Timeout','Turns')
  Write-Output ('-' * 90)
  $agents | Where-Object { $siteIds -contains $_.id } | Sort-Object role | ForEach-Object {
    $p = Get-PriorityLabel $_
    "{0,-30} {1,-8} {2,-10} hb={3,-6} timeout={4,-6} turns={5}" -f $_.role, $_.status, $p, $_.runtimeConfig.heartbeat.intervalSec, $_.adapterConfig.timeoutSec, $_.adapterConfig.maxTurnsPerRun
  }
}

if ($Status) { Show-Status; exit 0 }

if (-not $Agent -or -not $Priority) {
  Write-Output "Usage: .\set_priority.ps1 -Agent <name> -Priority <high|medium|low>"
  Write-Output "       .\set_priority.ps1 -Status"
  exit 1
}

$key = $Agent.ToLower()
if (-not $nameMap.ContainsKey($key)) {
  Write-Output "ERROR: unknown agent '$Agent'. Known: $($nameMap.Keys -join ', ')"
  exit 1
}
$id = $nameMap[$key]
$p = $presets[$Priority]

# Patch runtimeConfig
$rt = @{ runtimeConfig = @{ heartbeat = @{ enabled=$p.hbEnabled; cooldownSec=5; intervalSec=$p.hbInterval; wakeOnDemand=$true; maxConcurrentRuns=1 } } } | ConvertTo-Json -Compress -Depth 5
$null = Invoke-RestMethod -Uri "$ApiBase/agents/$id" -Method Patch -Body ([System.Text.Encoding]::UTF8.GetBytes($rt)) -ContentType 'application/json; charset=utf-8'

# Patch adapterConfig (preserve other fields)
$a = (Invoke-RestMethod -Uri "$ApiBase/companies/$CompanyId/agents") | Where-Object { $_.id -eq $id }
$ac = $a.adapterConfig
$ac.timeoutSec = $p.timeout
$ac.maxTurnsPerRun = $p.turns
$body2 = @{ adapterConfig = $ac } | ConvertTo-Json -Compress -Depth 5
$null = Invoke-RestMethod -Uri "$ApiBase/agents/$id" -Method Patch -Body ([System.Text.Encoding]::UTF8.GetBytes($body2)) -ContentType 'application/json; charset=utf-8'

# If was paused (manual) and priority != low — auto-resume
if ($a.status -eq 'paused' -and $Priority -ne 'low') {
  try {
    $null = Invoke-RestMethod -Uri "$ApiBase/agents/$id/resume" -Method Post -TimeoutSec 8
    Write-Output "  auto-resumed from pause"
  } catch { Write-Output "  resume failed (probably not needed): $($_.Exception.Message)" }
}

Write-Output "OK: $($a.name) -> priority=$Priority (hb=$($p.hbInterval)s timeout=$($p.timeout)s turns=$($p.turns))"
