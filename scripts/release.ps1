# release.ps1 — finalize claude-code session and resume cron-CEO.
# Usage: .\release.ps1 [-Summary "<one-line summary>"]
param([string]$Summary = "session ended")

$ErrorActionPreference = 'Stop'
$ApiBase = 'http://127.0.0.1:3100'
$CeoId   = '378bdac6-6dd0-414f-8f55-26e628d413ef'
$DecLog  = 'C:\CODE\Paperclip-MSPRO-org\ceo\vault\decisions-log.md'

Write-Output "=== /гендир RELEASE ==="

# 1. Append release marker to decisions-log
$ts = Get-Date -Format "yyyy-MM-dd HH:mm"
$marker = "`n## $ts [claude-code session] RELEASE`nSummary: $Summary`n"
Add-Content -Path $DecLog -Value $marker -Encoding UTF8
Write-Output "[1/2] release logged"

# 2. Resume cron CEO
try {
  $r = Invoke-RestMethod -Uri "$ApiBase/api/agents/$CeoId/resume" `
                         -Method Post -TimeoutSec 5
  Write-Output "[2/2] cron-CEO resumed (status=$($r.status))"
} catch {
  Write-Output "[2/2] WARN: resume failed: $($_.Exception.Message)"
}

Write-Output ""
Write-Output "=== DONE ==="
