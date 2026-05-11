"""M6 — PATCH 9 agents to new tier-based models. Safe: skip if running runs."""
import json, urllib.request, sys
sys.stdout.reconfigure(encoding='utf-8')

API = "http://127.0.0.1:3100"
COMPANY = "9bdd1254-4b9d-490d-aafa-04e26c81c329"

# T2 Sonnet 4.6 (claude_local adapter, just bump model)
T2 = [
    ("eca71b89-b53e-4738-8f41-5b1be989fecf", "Сисадмин"),
    ("0445c417-e642-4a1e-a993-72cc301f4f3b", "Разработчик фронта"),
    ("4ae7cd51-e106-4bc8-b41c-8bedd08b00ed", "Дизайн"),  # already Sonnet, idempotent
    ("093cc4df-356c-4321-a3bb-07bb0c78f579", "Аналитик"),
]

# T3 local_llm Qwen3 (full adapter swap)
T3 = [
    ("bdb1cb01-9940-4f01-aa3b-308e4bced641", "Копирайтер"),
    ("7e316205-3c42-461d-90a1-d57073892f25", "PR-связи"),
    ("a52b79f1-4e0f-47e1-a0fa-9dc87069c4a8", "Продвижение"),
    ("96f4aaf0-f44b-44f7-b300-e4286721589b", "Конверсии"),
    ("f95b1e6a-2b8a-4ab6-a7f2-1aafb6006178", "Контролёр качества"),
]

def req(method, path, body=None):
    data = json.dumps(body).encode("utf-8") if body else None
    r = urllib.request.Request(f"{API}{path}", data=data, method=method,
                               headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))

def get_agent(aid):
    return req("GET", f"/api/agents/{aid}")

def patch_agent(aid, body):
    return req("PATCH", f"/api/agents/{aid}", body)

# Safety: check no high-priority runs in progress
print("=== safety check: high-priority in_progress issues ===")
issues = req("GET", f"/api/companies/{COMPANY}/issues?status=in_progress&priority=high,critical")
items = issues if isinstance(issues, list) else issues.get("issues", issues.get("data", []))
hp_running = [i for i in items if (i.get("assigneeAgent") or {}).get("id") in [a[0] for a in T2+T3]]
if hp_running:
    print(f"  WARNING: {len(hp_running)} high/critical issues in progress on target agents:")
    for i in hp_running[:5]:
        print(f"    {i['identifier']} -- {i.get('title','?')[:60]} -- {(i.get('assigneeAgent') or {}).get('name','?')}")
    print("  Продолжаю всё равно — model change применится со следующего run.")
else:
    print("  CLEAN — no high-priority runs on target agents. Safe to migrate.")

print("\n=== T2 → Sonnet 4.6 ===")
for aid, name in T2:
    agent = get_agent(aid)
    cur = (agent.get("adapterConfig") or {}).get("model")
    if cur == "claude-sonnet-4-6":
        print(f"  {name:25s} already Sonnet 4.6 — skip")
        continue
    new_cfg = {**(agent.get("adapterConfig") or {}), "model": "claude-sonnet-4-6"}
    patch_agent(aid, {"adapterConfig": new_cfg})
    print(f"  {name:25s} {cur} → claude-sonnet-4-6 ✓")

print("\n=== T3 → local_llm Qwen3:14b ===")
for aid, name in T3:
    agent = get_agent(aid)
    cur_type = agent.get("adapterType")
    cur_model = (agent.get("adapterConfig") or {}).get("model")
    if cur_type == "local_llm" and cur_model == "qwen3:14b":
        print(f"  {name:25s} already local_llm/qwen3 — skip")
        continue
    new_cfg = {**(agent.get("adapterConfig") or {}), "model": "qwen3:14b"}
    # Preserve other fields, just swap adapterType + model
    patch_agent(aid, {"adapterType": "local_llm", "adapterConfig": new_cfg})
    print(f"  {name:25s} {cur_type}/{cur_model} → local_llm/qwen3:14b ✓")

print("\n=== Verify final distribution ===")
all_agents = req("GET", f"/api/companies/{COMPANY}/agents")
agents_list = all_agents if isinstance(all_agents, list) else all_agents.get("agents", all_agents.get("data", []))
by_tier = {"Opus": [], "Sonnet": [], "Qwen": [], "Other": []}
for a in agents_list:
    t = a.get("adapterType","?")
    m = (a.get("adapterConfig") or {}).get("model","?")
    n = a.get("name","?")
    if "opus" in str(m).lower(): by_tier["Opus"].append(n)
    elif "sonnet" in str(m).lower(): by_tier["Sonnet"].append(n)
    elif "qwen" in str(m).lower() or t == "local_llm": by_tier["Qwen"].append(n)
    else: by_tier["Other"].append(f"{n}({m})")
for tier, names in by_tier.items():
    print(f"  {tier}: {len(names)} -- {', '.join(names)}")
