# wake_agent.ps1 — wake any agent in Paperclip via wakeup API.
# Usage: .\wake_agent.ps1 -AgentId <uuid> [-Reason "<text>"]
param(
  [Parameter(Mandatory)][string]$AgentId,
  [string]$Reason = "claude-code session: Гендир делегирует"
)

$ErrorActionPreference = 'Stop'
$ApiBase = 'http://127.0.0.1:3100'

$payload = @{
  source        = 'on_demand'
  triggerDetail = 'callback'
  reason        = $Reason
} | ConvertTo-Json -Compress

$bytes = [System.Text.Encoding]::UTF8.GetBytes($payload)

try {
  $r = Invoke-RestMethod -Uri "$ApiBase/api/agents/$AgentId/wakeup" `
                         -Method Post -Body $bytes `
                         -ContentType 'application/json; charset=utf-8' `
                         -TimeoutSec 8
  Write-Output "wake queued: run id=$($r.id), status=$($r.status)"
} catch {
  Write-Output "FAIL: $($_.Exception.Message)"
  exit 1
}
