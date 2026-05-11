# Pattern: `wakeOnDemand=True` обязателен для делегирования через комменты/wakeup

**Дата фиксации:** 2026-04-27
**Источник:** обнаружено при запуске F2 редизайна калькулятора (P-2026-010).

## Проблема

Делегирование задач от CEO (`/gendir`) специалистам через коммент в issue + `POST /api/agents/<id>/wakeup` **не сработает**, если у целевого агента в `runtimeConfig.heartbeat.wakeOnDemand` стоит `false` или отсутствует.

Симптом: API вернёт 202 (run queued), но run **никогда не стартует**. В UI агент остаётся `idle`, в `task-sessions` накапливаются queued записи без `startedAt`.

В сессии 27-04: 9 из 11 агентов имели `wakeOnDemand` пустой/false. Только Гендиректор имел `True` (потому что задавался намеренно при создании). Хайр через стандартный POST `/api/companies/.../agents` дефолтит этот флаг в `false`.

## Решение (одноразовое)

```powershell
# Включить wakeOnDemand для всех агентов компании
$cid = "9bdd1254-4b9d-490d-aafa-04e26c81c329"
$agents = Invoke-RestMethod "http://127.0.0.1:3100/api/companies/$cid/agents"
foreach ($a in $agents) {
  if ($a.runtimeConfig.heartbeat.wakeOnDemand -ne $true) {
    $body = @{
      runtimeConfig = @{
        heartbeat = @{
          enabled            = $a.runtimeConfig.heartbeat.enabled
          cooldownSec        = ($a.runtimeConfig.heartbeat.cooldownSec ?? 10)
          intervalSec        = ($a.runtimeConfig.heartbeat.intervalSec ?? 300)
          wakeOnDemand       = $true
          maxConcurrentRuns  = ($a.runtimeConfig.heartbeat.maxConcurrentRuns ?? 1)
        }
      }
    } | ConvertTo-Json -Depth 4 -Compress
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($body)
    Invoke-RestMethod "http://127.0.0.1:3100/api/agents/$($a.id)" -Method Patch -Body $bytes -ContentType 'application/json; charset=utf-8'
  }
}
```

## Решение (системное)

При найме нового агента через `paperclip-create-agent` skill / API — **всегда явно** указывать в `runtimeConfig`:

```json
"runtimeConfig": {
  "heartbeat": {
    "enabled": false,
    "wakeOnDemand": true,
    "intervalSec": 300,
    "cooldownSec": 10,
    "maxConcurrentRuns": 1
  }
}
```

Без `wakeOnDemand: true` агент мёртвый кирпич — стоит в UI, но не отвечает на запросы.

## Связанное

- `04-Wins/2026-04-27-design-concept-pick-flow.md` — после фикса wakeOnDemand designer/аналитик/head заработали по wake.
- При создании скрипта найма — добавлять `wakeOnDemand: true` в default payload.
