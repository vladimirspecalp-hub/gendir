# msp40_post.ps1 — post a comment in MSP-40 from CEO agent identity.
# Usage: .\msp40_post.ps1 -Body "<text>"
param([Parameter(Mandatory)][string]$Body)

$ErrorActionPreference = 'Stop'
$ApiBase = 'http://127.0.0.1:3100'
$CeoId   = '378bdac6-6dd0-414f-8f55-26e628d413ef'
$Msp40   = 'c68cdcf7-4c1a-4f09-8898-56615fa2edd9'

$payload = @{
  body         = $Body
  authorType   = 'agent'
  authorId     = $CeoId
} | ConvertTo-Json -Compress

$bytes = [System.Text.Encoding]::UTF8.GetBytes($payload)

try {
  $r = Invoke-RestMethod -Uri "$ApiBase/api/issues/$Msp40/comments" `
                         -Method Post -Body $bytes `
                         -ContentType 'application/json; charset=utf-8' `
                         -TimeoutSec 8
  Write-Output "OK posted: id=$($r.id) at $($r.createdAt)"
} catch {
  Write-Output "FAIL: $($_.Exception.Message)"
  exit 1
}
