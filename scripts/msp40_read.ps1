# msp40_read.ps1 — read latest comments of MSP-40 (Board ↔ CEO chat issue).
# Usage: .\msp40_read.ps1 [-Limit 5]
param([int]$Limit = 5)

$ErrorActionPreference = 'Stop'
$ApiBase = 'http://127.0.0.1:3100'
$Msp40   = 'c68cdcf7-4c1a-4f09-8898-56615fa2edd9'

try {
  $c = Invoke-RestMethod "$ApiBase/api/issues/$Msp40/comments?order=desc&limit=$Limit" -TimeoutSec 5
  foreach ($x in $c) {
    $author = if ($x.authorUserId) { "BOARD" } elseif ($x.authorAgentId) { "CEO($($x.authorAgentId.Substring(0,8)))" } else { "?" }
    Write-Output "[$($x.createdAt)] $author"
    Write-Output ($x.body)
    Write-Output ""
  }
} catch {
  Write-Output "FAIL: $($_.Exception.Message)"
  exit 1
}
