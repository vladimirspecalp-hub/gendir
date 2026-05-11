# resume_after_ratelimit.ps1
# Snimaet pause s vsekh agentov otdela Sajt posle reset rate-limit Claude Max.
# Vyzyvaetsya Windows Task Scheduler odnokratno cherez 3.5 chasa posle sozdaniya.

$ErrorActionPreference = 'Continue'
$LogPath = 'C:\CODE\gendir\vault\sessions\rate-limit-resume.log'
$ApiBase = 'http://127.0.0.1:3100/api'
$CompanyId = '9bdd1254-4b9d-490d-aafa-04e26c81c329'

function Log($msg) {
  $ts = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
  Add-Content -Path $LogPath -Value "[$ts] $msg" -Encoding UTF8
  Write-Output "[$ts] $msg"
}

Log "=== RESUME START ==="

# 1. Unpause Razrabotchik fronta (frontend) — byl manually paused
try {
  $null = Invoke-RestMethod -Uri "$ApiBase/agents/0445c417-e642-4a1e-a993-72cc301f4f3b/resume" -Method Post -TimeoutSec 8
  Log "frontend (0445c417) unpaused"
} catch {
  Log "frontend resume FAIL: $($_.Exception.Message)"
}

# 2. Enable heartbeat dlya 9 agentov + designer (designer uzhe enabled, no na vsyakij)
$agents = @(
  @{id='786c43fa-2279-4b44-ac3f-38af787fe1aa'; name='Glava otdela'},
  @{id='a52b79f1-4e0f-47e1-a0fa-9dc87069c4a8'; name='Prodvizhenie'},
  @{id='093cc4df-356c-4321-a3bb-07bb0c78f579'; name='Analitik'},
  @{id='0445c417-e642-4a1e-a993-72cc301f4f3b'; name='Frontend'},
  @{id='f95b1e6a-2b8a-4ab6-a7f2-1aafb6006178'; name='QA'},
  @{id='7e316205-3c42-461d-90a1-d57073892f25'; name='PR'},
  @{id='bdb1cb01-9940-4f01-aa3b-308e4bced641'; name='Copywriter'},
  @{id='eca71b89-b53e-4738-8f41-5b1be989fecf'; name='Sysadmin'},
  @{id='96f4aaf0-f44b-44f7-b300-e4286721589b'; name='Conversion'},
  @{id='4ae7cd51-e106-4bc8-b41c-8bedd08b00ed'; name='Designer'}
)
foreach ($a in $agents) {
  try {
    $body = @{ runtimeConfig = @{ heartbeat = @{ enabled=$true; cooldownSec=5; intervalSec=60; wakeOnDemand=$true; maxConcurrentRuns=1 } } } | ConvertTo-Json -Compress -Depth 5
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($body)
    $null = Invoke-RestMethod -Uri "$ApiBase/agents/$($a.id)" -Method Patch -Body $bytes -ContentType 'application/json; charset=utf-8'
    Log "heartbeat ON: $($a.name)"
  } catch {
    Log "heartbeat ON FAIL $($a.name): $($_.Exception.Message)"
  }
}

# 3. Wake kazhdomu s reason
$genericReason = 'rate-limit Claude Max sbroshen, vozobnovlyaem rabotu. Prodolzhaj svoyu zadachu s mesta ostanovki. Otchet progressa v svoj Paperclip-issue kazhdye 30 min. Esli upreshsya v retry-loop - escalations po Principu 8.'
$designerReason = 'rate-limit reset. Po MSP-75 (calculator concept C) Board vernul s 5 zamechaniyami: (1) zamenitj VSE emodzi (factory/gear/wrench/fire/climber/building) na SVG-ikonki iz Phosphor ili Lucide. (2) pochinitj Hero Number - dolzhen schitatsya SRAZU na defaults (30m x 2.5m Moscow) i animirovatsya cherez useCounter. Sejchas tam pustoj placeholder. (3) custom dropdown dlya regiona s poiskom (cmdk/Radix), 1124 goroda nelzya v native select. (4) floating labels na vseh inputs (Stripe-style). (5) SVG-ikonku dlya toggla temy vmesto solnce-emodzi. Posle - novyj commit + screenshot v MSP-75 i MSP-40 dlya Board approve. Deadline: 2 chasa.'

foreach ($a in $agents) {
  try {
    $reason = if ($a.name -eq 'Designer') { $designerReason } else { $genericReason }
    $body = @{ source='on_demand'; triggerDetail='manual'; reason=$reason } | ConvertTo-Json -Compress
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($body)
    $r = Invoke-RestMethod -Uri "$ApiBase/agents/$($a.id)/wakeup" -Method Post -Body $bytes -ContentType 'application/json; charset=utf-8' -TimeoutSec 8
    Log "wake $($a.name): run=$($r.id) status=$($r.status)"
  } catch {
    Log "wake FAIL $($a.name): $($_.Exception.Message)"
  }
}

# 4. Post comment v MSP-40 ob avtomaticheskom resume
$msp40 = 'c68cdcf7-4c1a-4f09-8898-56615fa2edd9'
$ceoAgent = '378bdac6-6dd0-414f-8f55-26e628d413ef'
$msg = "[auto-resume] Rate-limit Claude Max sbroshen. Komanda otdela Sajt vozobnovila rabotu po rasporyazheniyu Board (zaplanirovano cherez 3.5h posle pauzy). Vse 10 agentov razbuzheny, heartbeat vklyuchen. Designer poluchil otdelnyj brief s 5 zamechaniyami po kalkulyatoru. Zhdem progress-apdejtov v techenie chasa."
$cbody = @{ body=$msg; authorType='agent'; authorId=$ceoAgent } | ConvertTo-Json -Compress
$cbytes = [System.Text.Encoding]::UTF8.GetBytes($cbody)
try {
  $cr = Invoke-RestMethod -Uri "$ApiBase/issues/$msp40/comments" -Method Post -Body $cbytes -ContentType 'application/json; charset=utf-8'
  Log "MSP-40 posted: $($cr.id)"
} catch {
  Log "MSP-40 post FAIL: $($_.Exception.Message)"
}

# 5. Decisions-log
$logEntry = "`n`n## $(Get-Date -Format 'yyyy-MM-dd HH:mm') [scheduled task] AUTO-RESUME`nRate-limit Claude Max sbroshen. Avtomaticheski razbuzheny vse 10 agentov otdela Sajt (heartbeat ON + wake). Designer poluchil brief po MSP-75 fix-listu (emoji to SVG, Hero Number, custom region dropdown, floating labels, SVG theme toggle). Zaplanirovano scriptом resume_after_ratelimit.ps1 cherez Windows Task Scheduler.`n"
Add-Content -Path 'C:\CODE\Paperclip-MSPRO-org\ceo\vault\decisions-log.md' -Value $logEntry -Encoding UTF8
Log "decisions-log updated"

Log "=== RESUME END ==="
