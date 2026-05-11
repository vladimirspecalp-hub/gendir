# KNOWLEDGE_INDEX — индекс выученных паттернов скилла /гендир

Этот индекс — **точка входа** в накопленные знания. Перед сессией читать **этот файл**, а оттуда уже точечно идти в нужный topic-файл.

## Структура

```
vault/
├─ 01-Procedures/   # как делать частые операции (шаги, команды)
├─ 02-Patterns/     # успешные подходы к типовым задачам
├─ 03-Bugs/         # что не сработало и почему (антипаттерны)
├─ 04-Wins/         # выигрышные ходы для повторения
├─ 05-Lessons/      # уроки из неудач (что бы сделал иначе)
├─ sessions/        # конспект каждой claude-code session
└─ KNOWLEDGE_INDEX.md  # этот файл
```

## Принцип ведения (3 уровня обучения — см. CLAUDE.md раздел 6)

1. **L1 пассивно:** при старте читать `decisions-log.md` хвост + ключевые файлы из 02-Patterns/, 05-Lessons/.
2. **L2 рефлексия:** в конце сессии — обновить sessions/, при новых insights — добавить файл в 02..05.
3. **L3 self-improvement:** раз в ~10 сессий — meta-review, предложение Board апдейтов SKILL.md / CLAUDE.md.

## Каталог файлов

### 01-Procedures (как делать)

*(пусто — первая сессия)*

Сюда писать пошаговые регламенты типа:
- `01-takeover-checklist.md` — что проверить при перехвате управления.
- `02-msp40-response-template.md` — структура ответа Board в MSP-40.
- `03-program-creation.md` — как оформить новую программу (P-2026-NNN).
- `04-agent-hire.md` — как нанять нового агента через API.

### 02-Patterns (что работает)

- ✅ **`wakeOnDemand-required-for-team-dispatch.md`** (2026-04-27) — при найме нового агента **обязательно** ставить `runtimeConfig.heartbeat.wakeOnDemand: true`, иначе POST `/wakeup` молча queued без запуска. Default false! Включается через PATCH `/api/agents/<id>`.

### 03-Bugs (что не работает)

- ✅ **`anthropic-usage-policy-false-positive.md`** (2026-04-27) — Anthropic Trust&Safety валит агента в `status=error` на юр-контенте / претензионной лексике / длинных промптах. Лечится reset session + переформулировка reason. Если повторяется — модель `claude-sonnet-4` менее склонна к false-positive чем opus.

### 04-Wins (победные ходы)

- ✅ **`2026-04-27-design-concept-pick-flow.md`** — шаблон: «Board pick из N вариантов» закрывается за ≤10 мин: topic-driven чтение → сравнительная таблица → решение Board → 4 параллельных действия (coordination / decisions-log / msp-комм / wake команды). Defaults на пропущенные вопросы вместо паузы.

### 05-Lessons (уроки)

- ✅ **`01-no-hubbard-deadlines-for-ai.md`** (2026-04-27) — **критический урок**. Не применять Хаббардовские sequential этапы и недельные дедлайны к AI-агентам. Время задачи = ёмкость вычислений Claude, не человеческая неделя. Правильные масштабы: компонент UI 30-60 мин, экран с бизнес-логикой 4-8 ч, программа целиком ≤24ч если без внешних зависимостей. Также: разделение труда designer↔frontend для AI-агента бессмысленно — один Claude умеет всё.

### sessions/

- ✅ **`2026-04-27.md`** — первая `/gendir` сессия после установки. Pick концепции C, исправление wakeOnDemand для 9 агентов, fix `status=error` Главы отдела. Длительность ~50 мин, 6 артефактов, 2 бага вскрыто.

---

## Cross-references (сторонние источники, читать при необходимости)

- **Главный промпт CEO:** `Paperclip-MSPRO-org/ceo/CLAUDE.md`
- **Замысел компании:** `Paperclip-MSPRO-org/board/strategic-intent.md`
- **Идеальная картина 12 мес:** `Paperclip-MSPRO-org/board/ideal-picture.md`
- **HMT-доктрина:** `Paperclip-MSPRO-org/_HMT/principles/01-07-*.md`
- **Принцип эскалации (наш):** `Paperclip-MSPRO-org/_HMT/principles/08-эскалация-по-повтору.md`
- **Командная цепочка website-отдела:** `Paperclip-MSPRO-org/departments/website/orgchart.md`
- **Реестр статистик постов:** `Paperclip-MSPRO-org/shared/icos/stats-registry.md`

---

**Заполняется по мере накопления опыта. Не пытаться написать всё сразу.**
