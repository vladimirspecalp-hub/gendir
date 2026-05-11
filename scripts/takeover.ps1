# takeover.ps1 — pause cron-CEO and prepare claude-code session.
# Usage: .\takeover.ps1 [-Reason "<text>"]
param([string]$Reason = "claude-code session active")

$ErrorActionPreference = 'Stop'
$ApiBase = 'http://127.0.0.1:3100'
$CeoId   = '378bdac6-6dd0-414f-8f55-26e628d413ef'
$Msp40   = 'c68cdcf7-4c1a-4f09-8898-56615fa2edd9'
$DecLog  = 'C:\CODE\Paperclip-MSPRO-org\ceo\vault\decisions-log.md'

Write-Output "=== /гендир TAKEOVER ==="

# 1. Pause real CEO agent
$body  = @{ pauseReason = $Reason } | ConvertTo-Json -Compress
$bytes = [System.Text.Encoding]::UTF8.GetBytes($body)
try {
  $r = Invoke-RestMethod -Uri "$ApiBase/api/agents/$CeoId/pause" `
                         -Method Post -Body $bytes `
                         -ContentType 'application/json; charset=utf-8' `
                         -TimeoutSec 5
  Write-Output "[1/4] cron-CEO paused (status=$($r.status), reason=$($r.pauseReason))"
} catch {
  Write-Output "[1/4] WARN: pause failed: $($_.Exception.Message)"
}

# 2. Read MSP-40 last 5 comments
Write-Output ""
Write-Output "[2/4] MSP-40 latest 5 comments:"
try {
  $c = Invoke-RestMethod "$ApiBase/api/issues/$Msp40/comments?order=desc&limit=5" -TimeoutSec 5
  foreach ($x in $c) {
    $author = if ($x.authorUserId) { "BOARD" } elseif ($x.authorAgentId) { "CEO-cron($($x.authorAgentId.Substring(0,8)))" } else { "?" }
    $body   = if ($x.body) { $x.body } else { '' }
    $snip   = $body.Substring(0, [Math]::Min(120, $body.Length))
    Write-Output "  $($x.createdAt) $author"
    Write-Output "    $snip"
  }
} catch {
  Write-Output "  FAIL: $($_.Exception.Message)"
}

# 3. Tail decisions-log
Write-Output ""
Write-Output "[3/4] decisions-log tail (last ~30 lines):"
if (Test-Path $DecLog) {
  Get-Content $DecLog -Tail 30 | ForEach-Object { Write-Output "  $_" }
} else {
  Write-Output "  (not found, will create on first write)"
}

# 4. Append takeover marker
$ts = Get-Date -Format "yyyy-MM-dd HH:mm"
$marker = "`n## $ts [claude-code session] TAKEOVER`nReason: $Reason`n"
if (-not (Test-Path $DecLog)) {
  New-Item -ItemType File -Path $DecLog -Force | Out-Null
  Add-Content -Path $DecLog -Value "# CEO Decisions Log`n" -Encoding UTF8
}
Add-Content -Path $DecLog -Value $marker -Encoding UTF8
Write-Output ""
Write-Output "[4/4] takeover logged → $DecLog"
Write-Output ""
Write-Output "=== READY ==="
