# deciso_log.ps1 — append a decision entry to ceo/vault/decisions-log.md.
# Usage: .\deciso_log.ps1 -Entry "<text>"
param([Parameter(Mandatory)][string]$Entry)

$ErrorActionPreference = 'Stop'
$DecLog = 'C:\CODE\Paperclip-MSPRO-org\ceo\vault\decisions-log.md'
$ts     = Get-Date -Format "yyyy-MM-dd HH:mm"
$block  = "`n## $ts [claude-code session]`n$Entry`n"

if (-not (Test-Path $DecLog)) {
  New-Item -ItemType File -Path $DecLog -Force | Out-Null
  Add-Content -Path $DecLog -Value "# CEO Decisions Log`n" -Encoding UTF8
}
Add-Content -Path $DecLog -Value $block -Encoding UTF8

Write-Output "logged → $DecLog"
