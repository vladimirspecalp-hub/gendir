"""P-2026-025 — Tiered Models + Qwen3 fallback. Create umbrella + 7 subtasks."""
import json, urllib.request

API = "http://127.0.0.1:3100"
COMPANY = "9bdd1254-4b9d-490d-aafa-04e26c81c329"
CEO = "378bdac6-6dd0-414f-8f55-26e628d413ef"
HEAD = "786c43fa-2279-4b44-ac3f-38af787fe1aa"
SYSADMIN = "eca71b89-b53e-4738-8f41-5b1be989fecf"
FRONTEND = "0445c417-e642-4a1e-a993-72cc301f4f3b"
QA = "f95b1e6a-2b8a-4ab6-a7f2-1aafb6006178"

def req(method, path, body=None):
    data = json.dumps(body).encode("utf-8") if body else None
    r = urllib.request.Request(f"{API}{path}", data=data, method=method,
                               headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))

def create(title, desc, assignee, priority="high", parent=None, blocked_by=None):
    body = {"title": title, "description": desc, "status": "todo",
            "priority": priority, "assigneeAgentId": assignee,
            "createdByAgentId": CEO}
    if parent:
        body["parentId"] = parent
    if blocked_by:
        body["blockedByIssueIds"] = blocked_by
        body["status"] = "blocked"
    r = req("POST", f"/api/companies/{COMPANY}/issues", body)
    print(f"  {r['identifier']:10s} {title[:70]}")
    return r["id"], r["identifier"]


umbrella_desc = (
    "Plan: C:/Users/1/.claude/plans/smooth-pondering-mccarthy.md (utverzhden Vladelets).\n\n"
    "Cel: snizit raskhod Anthropic-tokenov ~60% i sdelat sistemu otkazoustojchivoj k rate-limit.\n\n"
    "Tier-raspredelenie:\n"
    "- T1 Opus 4.7 (3): Gendir, Glava otdela, Yurist\n"
    "- T2 Sonnet 4.6 (4): Sysadmin, Frontend, Design, Analytic\n"
    "- T3 Qwen3:14b local (5): Copywriter, PR, Promotion, Conversion, QA Controller\n"
    "- Fallback Qwen3 dlya T1+T2 pri 429/quota/oauth_revoked\n\n"
    "7 podzadach:\n"
    "- M1 (Sysadmin) novyj adapter local_llm\n"
    "- M2 (Sysadmin) env OLLAMA_URL/OLLAMA_MODEL\n"
    "- M3 (Sysadmin) fallback wrapper v claude_local\n"
    "- M4 (Frontend) UI badge Local Qwen3\n"
    "- M5 (Sysadmin) notification hook v MSP-40 pri fallback\n"
    "- M6 (Gendir) PATCH 9 agentov na novye modeli\n"
    "- M7 (QA) OTK 4 acceptance test-keysov\n\n"
    "ETA: 1 den AI-tempom parallelno.\n"
    "Acceptance: T3 agenty rabotayut na Qwen3, T1/T2 na Claude, pri force-429 fallback rabotaet, badge + komment v MSP-40 viden."
)
print("\n=== UMBRELLA ===")
u, u_i = create("P-2026-025: Tiered Models + Qwen3 Fallback (1 day)",
                umbrella_desc, HEAD, "critical")

print("\n=== M1-M7 ===")
m1, m1_i = create(
    "M1 [Sysadmin] novyj adapter local_llm (OpenAI-compat -> Ollama)",
    ("Sozdat C:/CODE/paperclip-mspro/server/src/adapters/local_llm/ (novaya papka):\n"
     "- index.ts -- adapter entry\n"
     "- client.ts -- HTTP klient k Ollama OpenAI-compat endpoint /v1/chat/completions\n"
     "- tool-calling.ts -- translation Anthropic tool-format <-> OpenAI tool-format (Qwen3:14b v Ollama oficialjno podderzhivaet tool-calling)\n\n"
     "Endpoint: process.env.OLLAMA_URL || 'http://127.0.0.1:11434/v1'\n"
     "Model: process.env.OLLAMA_MODEL || 'qwen3:14b'\n\n"
     "Zaregistrirovat v server/src/adapters/registry.ts kak adapterType='local_llm'.\n\n"
     "Acceptance: GET /api/adapters vozvrashchaet local_llm v spiske, mock-test invoke vozvrashchaet otvet ot Ollama."),
    SYSADMIN, "critical", parent=u)

m2, m2_i = create(
    "M2 [Sysadmin] env OLLAMA_URL + OLLAMA_MODEL + OLLAMA_FALLBACK_MODEL",
    ("Dobavit v .env.example i C:/Users/1/OneDrive/Рабочий стол/Paperclip-MSPRO.bat:\n\n"
     "set OLLAMA_URL=http://127.0.0.1:11434/v1\n"
     "set OLLAMA_MODEL=qwen3:14b\n"
     "set OLLAMA_FALLBACK_MODEL=qwen3:14b\n\n"
     "Bez etogo M1 ne razgonitsya v dev-rezhime.\n\n"
     "Acceptance: posle restarta bat -- env-peremennye vidny v dev-runner logah pri starte."),
    SYSADMIN, "critical", parent=u)

m3, m3_i = create(
    "M3 [Sysadmin] fallback wrapper v claude_local",
    ("Obernutj osnovnoj call v claude_local adapter v try/catch:\n"
     "- Pri 429 / insufficient_quota / oauth_token_expired / oauth_revoked / network timeout >30s\n"
     "  -> retry cherez localLlmAdapter (M1) s qwen3:14b\n"
     "- Sokhranitj v result.metadata = { fallback: 'qwen3:14b', reason: err.code }\n"
     "- Whitelist kodov v isRateLimitOrQuotaOrOAuthError() -- ne triggeritj na sluchajnye 500-e\n"
     "- Logger.warn s agentId+runId+errCode dlya audit\n\n"
     "Acceptance: unit-test -- mock 429 ot Claude vyzyvaet fallback, drugie oshibki probrosajutsya. Run zavershaetsya s metadata.fallback='qwen3:14b'."),
    SYSADMIN, "critical", parent=u, blocked_by=[m1, m2])

m4, m4_i = create(
    "M4 [Frontend] UI badge Local Qwen3 na karte run",
    ("V karte run (UI komponent kotoryj otobrazhaet run): esli run.metadata.fallback prisutstvuet -> pokazatj zhyoltyj badge:\n"
     "  Local Qwen3\n"
     "Tooltip: 'Run zavershen na rezervnoj modeli Qwen3:14b. Prichina: {metadata.reason}. Kachestvo mozhet byt nizhe.'\n\n"
     "Stilji v sootvetstvii s design-guide skill (jelltyj akcent dlya warning-state).\n\n"
     "Acceptance: v dev-rezhime mock run s metadata.fallback -> badge renderitsya, tooltip rabotaet."),
    FRONTEND, "high", parent=u)

m5, m5_i = create(
    "M5 [Sysadmin] notification hook v MSP-40 pri fallback",
    ("V claude_local fallback wrapper (M3) posle uspeshnogo fallback-call:\n"
     "1. POST komment v MSP-40 (issue id c68cdcf7-4c1a-4f09-8898-56615fa2edd9) ot CEO-agenta:\n"
     "   ⚠️ Fallback na Qwen3: agent={name}, run={id}, prichina={errCode}. Kachestvo mozhet byt nizhe -- proverj rezultat.\n"
     "2. Append entry v ceo/vault/decisions-log.md s [FALLBACK-EVENT].\n"
     "3. Debounce: ne bolshe 1 kommenta v chas. Posle -- inkrement schyotchika v run.metadata.fallback_count_hour.\n\n"
     "Acceptance: M7.b prokhodit -- pri force-429 komment v MSP-40 prisutstvuet (esli proshlo bolshe chasa s poslednego)."),
    SYSADMIN, "high", parent=u, blocked_by=[m3])

m6, m6_i = create(
    "M6 [Gendir] PATCH 9 agentov na novye modeli",
    ("Posle M1+M2 done -- Gendir vypolnjaet PATCH /api/agents/{id} dlya 9 agentov:\n\n"
     "T2 Sonnet 4.6 (4 agenta) -- adapterConfig.model = 'claude-sonnet-4-6':\n"
     "- Sysadmin (eca71b89-b53e-4738-8f41-5b1be989fecf) -- byl Opus 4.7\n"
     "- Frontend (0445c417-e642-4a1e-a993-72cc301f4f3b) -- byl Opus 4.7\n"
     "- Design (4ae7cd51-e106-4bc8-b41c-8bedd08b00ed) -- uzhe Sonnet, no proverit\n"
     "- Analytic (093cc4df-356c-4321-a3bb-07bb0c78f579) -- byl Opus 4.7\n\n"
     "T3 Qwen3 local (5 agentov) -- adapterType = 'local_llm', adapterConfig.model = 'qwen3:14b':\n"
     "- Copywriter (bdb1cb01-9940-4f01-aa3b-308e4bced641)\n"
     "- PR-svjazi (7e316205-3c42-461d-90a1-d57073892f25)\n"
     "- Prodvizhenie (a52b79f1-4e0f-47e1-a0fa-9dc87069c4a8)\n"
     "- Konversii (96f4aaf0-f44b-44f7-b300-e4286721589b)\n"
     "- QA Controller (f95b1e6a-2b8a-4ab6-a7f2-1aafb6006178)\n\n"
     "T1 Opus 4.7 (3 agenta) -- ostayutsya bez izmenenij:\n"
     "- Gendir, Glava otdela, Yurist\n\n"
     "Vypolnit kogda ni odin high-priority run ne idyot (proverit /api/companies/.../issues?status=in_progress).\n\n"
     "Acceptance: GET /api/companies/.../agents -- 3 Opus / 4 Sonnet / 5 local_llm."),
    CEO, "high", parent=u, blocked_by=[m1, m2])

m7, m7_i = create(
    "M7 [QA] OTK P-2026-025 -- 4 acceptance test-keysa",
    ("Posle zakrytiya M1-M6 progonim na dev-sborke:\n\n"
     "(a) T3 normal: wake Copywriter ili QA Controller -> v server logah vyzov k Ollama (a NE k Claude API), run zavershyen done.\n\n"
     "(b) Forced 429 fallback: vremenno ustanovit CLAUDE_CODE_OAUTH_TOKEN=invalid_xxx v bat -> wake Gendira -> log 'falling back to qwen3' -> run done -> badge Local Qwen3 viden v UI -> komment v MSP-40 'Fallback na Qwen3' prishyol (M5).\n\n"
     "(c) Recovery: vernut validnyj token -> sled. run Gendira na Claude bez fallback, badge net.\n\n"
     "(d) Continuity check: vo vremja fallback-run Gendira na Qwen3 -- obsidian:search MCP rabotaet, Qwen3 cititruet vault korrektno (provesti zapros 'najdi reshenija po P-2026-024').\n\n"
     "Otchet kommentom -- kazhdyj test pass/fail + screenshots/logi.\n\n"
     "Acceptance: 4/4 pass."),
    QA, "high", parent=u, blocked_by=[m3, m4, m5, m6])

print("\n=== READY ===")
print(f"Umbrella: {u_i}")

with open("C:/CODE/gendir/scripts/_p025_ids.json", "w") as f:
    json.dump({
        "umbrella": u, "umbrella_ident": u_i,
        "agents": {"head": HEAD, "sysadmin": SYSADMIN, "frontend": FRONTEND, "qa": QA, "ceo": CEO},
        "tasks": {"m1": m1_i, "m2": m2_i, "m3": m3_i, "m4": m4_i, "m5": m5_i, "m6": m6_i, "m7": m7_i},
        "task_ids": {"m1": m1, "m2": m2, "m3": m3, "m4": m4, "m5": m5, "m6": m6, "m7": m7},
    }, f, indent=2)
print("IDs saved -> _p025_ids.json")
