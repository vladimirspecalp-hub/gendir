# gendir — Skill «Гендир» (Claude Code)

Виртуальный Гендиректор (CEO) AI-компании **МСПро**, построенной по технологии управления Л. Рона Хаббарда (HMT). Скилл перехватывает управление у cron-агента Paperclip, ведёт стратегические диалоги с Board (Бровяковым В.А.), делегирует Head-ам отделов, ведёт `decisions-log` и обучается через `vault/`.

## Структура

```
gendir/
├── SKILL.md              # манифест скилла для Claude Code
├── CLAUDE.md             # системный промпт (обвязка ≤130 строк, поверх главного CEO-промпта)
├── scripts/              # PowerShell + Python автоматизация
│   ├── takeover.ps1            # пауза cron-CEO в Paperclip
│   ├── release.ps1             # снять паузу при выходе
│   ├── msp40_read.ps1          # читать комменты Board↔CEO в MSP-40
│   ├── msp40_post.ps1          # POST коммент от имени CEO
│   ├── wake_agent.ps1          # разбудить агента отдела
│   ├── set_priority.ps1        # high/medium/low (heartbeat presets)
│   ├── deciso_log.ps1          # append в decisions-log.md
│   ├── resume_after_ratelimit.ps1   # авто-recovery после Claude Max 429
│   ├── _p024_create.py         # генератор issues для P-2026-024
│   ├── _p024_ids.json          # umbrella+subtasks IDs
│   ├── _p025_create.py         # генератор для P-2026-025
│   ├── _p025_ids.json
│   └── _p025_migrate_agents.py # PATCH 9 агентов на новые модели (Sonnet/Qwen3)
└── vault/                # knowledge-vault скилла
    ├── KNOWLEDGE_INDEX.md
    ├── priority-matrix.md
    ├── 01-Procedures/    # пошаговые регламенты
    ├── 02-Patterns/      # ✅ что работает
    ├── 03-Bugs/          # ❌ что ломается
    ├── 04-Wins/          # 🏆 победные ходы
    ├── 05-Lessons/       # 📘 уроки
    └── sessions/         # конспекты каждой /gendir сессии
```

## Принцип обучения

3 уровня, см. `CLAUDE.md` раздел 6:

- **L1 пассивно** — при старте читать `decisions-log` + `vault/02-Patterns` + `vault/05-Lessons`.
- **L2 рефлексия** — в конце сессии записать `vault/sessions/<date>.md` + добавить новые паттерны/уроки.
- **L3 self-improvement** — раз в ~10 сессий meta-review, предложение Board апдейтов `SKILL.md` / `CLAUDE.md`.

## Запуск

В Claude Code: `/anthropic-skills:gendir` (после установки Skill через Customize → Skills → Upload). Скилл сам ставит cron-агент на паузу через `takeover.ps1`, читает MSP-40 и decisions-log, и приветствует Board докладом.

## Контекст MSPRO

- **Board:** Бровяков В.А., владелец, ИНН физлица `631895668738`.
- **Юрлица:** ООО «МСПро» (prefix `MSP`, основное) + ООО «ВОЛГА СТРОЙ» (юр-делопроизводство).
- **Активный отдел:** website (Head + 9 постов).
- **CEO-агент в Paperclip:** id `378bdac6-6dd0-414f-8f55-26e628d413ef`.
- **Paperclip API:** `http://127.0.0.1:3100`.
