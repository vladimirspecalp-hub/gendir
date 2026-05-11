# Bug: Anthropic Usage Policy false-positive валит агента в `status=error`

**Дата:** 2026-04-27 (обнаружено)
**Случилось у:** Глава отдела сайта (`786c43fa-2279-4b44-ac3f-38af787fe1aa`)

## Симптом

Агент уходит в `status=error`. В `runtime-state.lastError`:

```
Claude run failed: subtype=success: API Error: Claude Code is unable to respond
to this request, which appears to violate our Usage Policy
(https://www.anthropic.com/legal/aup). Try rephrasing the request or attempting
a different approach. If you are seeing this refusal repeatedly, try running
/model claude-sonnet-4-20250514 to switch models.
```

`task-sessions` пустые (нет `startedAt`/`finishedAt`/`error` — состояние не записалось).

## Причина

False-positive фильтра Anthropic Trust&Safety. Срабатывает на:
- Юридический контент при определённых формулировках (контрагент / арбитраж / штраф)
- Цитирование чужих юр-документов целиком
- Иногда — на длинные системные промпты с многими ролями

В случае Главы отдела сайта — точная причина неизвестна, но контекст содержал координацию по разным отделам + ссылки на legal-issue MSP-58.

## Решение

Двухступенчатое:

**1. Reset session (быстрый фикс):**
```powershell
Invoke-WebRequest "http://127.0.0.1:3100/api/agents/<id>/runtime-state/reset-session" `
  -Method Post -ContentType 'application/json' -Body '{}'
```
Сбрасывает `sessionId`. На следующем wakeup агент стартует с чистого листа.

**2. Wakeup с переформулированным reason:**
Вместо «продолжай свою работу» — конкретная узкая задача без триггерных слов. После reset session 27-04 при wake-reason про «концепцию C дизайна и dashboard» агент стартанул нормально.

## Если повторяется

- Сменить модель: в `adapterConfig.model` поставить `claude-sonnet-4-20250514` вместо `claude-opus-4-7`. Sonnet менее склонен к false-positive Trust&Safety.
- Если опять — урезать системный промпт CLAUDE.md, убрать упоминания юр-тематики из неюр-агентов.

## Профилактика

- НЕ помещать full-text юр-документов прямо в контекст агента. Лучше: ссылка на файл + узкая выжимка («согласно ст. 333 ГК…»).
- В CLAUDE.md специалистов **не** включать описания дисциплинарных мер / контрагентских конфликтов / претензионную лексику.
- При появлении legal-агента (Юрист) — изолировать его от остальных, чтобы его контекст не пересекался с website-командой.

## Связанное

- `04-Wins/2026-04-27-design-concept-pick-flow.md` — после reset+wake Глава отдела вошёл в run и обработал dispatch.
