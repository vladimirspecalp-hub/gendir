"""One-shot: create both umbrella issues for P-2026-024 + Track 1 release v0.1.4."""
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
    print(f"  {r['identifier']:10s} {title[:65]}")
    return r["id"], r["identifier"]


# ============ TRACK 1 ============
print("\n=== TRACK 1: Release v0.1.4 ===")
u1_desc = (
    "Vladelets ustanovil distributiv, no UI ostalsja staryj. "
    "Kornevaya prichina: tag v0.1.4 nikogda ne pushilsja, v GitHub tolko v0.1.3, latest.json otsutstvuet (404).\n\n"
    "Cel: vypustit v0.1.4 s uzhe sushchestvuyushchim kodom iz main.\n\n"
    "Podzadachi:\n"
    "- T1.1 Bump versions 0.1.3 -> 0.1.4 v 4 fajlah\n"
    "- T1.2 Verify GitHub Secrets TAURI_SIGNING_*\n"
    "- T1.3 Push tag v0.1.4 -> workflow sobiraet MSI + latest.json\n"
    "- T1.4 (QA) latest.json + smoke install\n\n"
    "Acceptance: na mashine Vladelets MSI v0.1.4 podymaet versiyu shell+server do 0.1.4."
)
u1, u1_i = create("[URGENT] Release MSPro-Ltd Corp v0.1.4 (~2h)", u1_desc, HEAD, "critical")

t11, t11_i = create(
    "T1.1 Bump versions 0.1.3 -> 0.1.4 in all configs",
    ("Files: C:/CODE/MSPro-Ltd-Corp/{src-tauri/tauri.conf.json, src-tauri/Cargo.toml, "
     "package.json, apps/desktop/server/package.json}. "
     "Commit 'chore: bump version to 0.1.4' (DO NOT push tag yet -- T1.3 does that). Push branch.\n\n"
     "Acceptance: grep version in all 4 files = 0.1.4, commit visible on github main."),
    SYSADMIN, "critical", parent=u1)

t12, t12_i = create(
    "T1.2 Verify GitHub Secrets TAURI_SIGNING_*",
    ("Run: gh secret list --repo vladimirspecalp-hub/MSPro-Ltd-Corp\n"
     "Expect: TAURI_SIGNING_PRIVATE_KEY + TAURI_SIGNING_PRIVATE_KEY_PASSWORD.\n"
     "If MISSING -- post comment to umbrella escalating to CEO/Vladelets (he must add them).\n"
     "If PRESENT -- mark done.\n\n"
     "Acceptance: both secrets in list OR escalation comment posted."),
    SYSADMIN, "critical", parent=u1)

t13, t13_i = create(
    "T1.3 Push tag v0.1.4 -> tauri-release.yml",
    ("After T1.1 + T1.2 done: git tag v0.1.4 && git push origin v0.1.4. "
     "Wait ~10-15 min for workflow. "
     "Verify: GitHub Release v0.1.4 created with MSPro-Ltd.Corp_0.1.4_x64_en-US.msi AND latest.json. "
     "Post release URL in comment.\n\n"
     "Acceptance: Release v0.1.4 published, contains MSI + latest.json."),
    SYSADMIN, "critical", parent=u1, blocked_by=[t11, t12])

t14, t14_i = create(
    "T1.4 OTK Release v0.1.4 (QA smoke)",
    ("After T1.3: (1) curl -sL https://github.com/vladimirspecalp-hub/MSPro-Ltd-Corp/releases/latest/download/latest.json "
     "-> JSON with version=0.1.4, signature, platforms. "
     "(2) Download MSI, check size 7-8 MB. "
     "(3) Verify NO orphan MSI files like was in v0.1.3 (where _0.1.1_ and _0.1.3_ co-existed). "
     "Report findings in comment.\n\n"
     "Acceptance: latest.json valid, MSI downloads, no junk files."),
    QA, "critical", parent=u1, blocked_by=[t13])

# ============ TRACK 2 ============
print("\n=== TRACK 2: P-2026-024 In-app Updater UI ===")
u2_desc = (
    "Plan: C:/Users/1/.claude/plans/smooth-pondering-mccarthy.md\n\n"
    "Cel: knopki 'Obnovit' i 'Otkatit' v UI Settings + dual version display + sync versij pri sborke. "
    "Zakryvaet D4 iz P-2026-023.\n\n"
    "Podzadachi:\n"
    "- B2 (Frontend) ui/src/api/updater.ts -- Tauri commands wrapper\n"
    "- B1 (Frontend) sektsiya 'Obnovleniya prilozheniya' v InstanceGeneralSettings.tsx (skill design-guide)\n"
    "- B3 (Frontend) Layout.tsx dual version display (shell + server)\n"
    "- C1 (Sysadmin) src-tauri/src/updater.rs backup mechanism\n"
    "- C2 (Sysadmin) rollback command + capabilities (msiexec silent)\n"
    "- E1 (Sysadmin) scripts/sync-version.mjs + tauri-release.yml step\n"
    "- T2.7 (QA) 4 acceptance testy\n\n"
    "Blocker: zapuskat POSLE Treka 1 (chtoby knopka obnovleniya nashla realnyj latest.json v0.1.4)."
)
u2, u2_i = create("P-2026-024: In-app Updater UI + Version Sync (1 day)",
                  u2_desc, HEAD, "high", blocked_by=[u1])

b2, b2_i = create(
    "B2 [Frontend] ui/src/api/updater.ts -- Tauri commands wrapper",
    ("Sozdat C:/CODE/MSPro-Ltd-Corp/ui/src/api/updater.ts. Eksporty:\n"
     "- checkForUpdate() -> {available, currentVersion, newVersion, body}\n"
     "- installUpdate(onProgress) cherez Channel events\n"
     "- rollbackToBackup()\n"
     "- listBackups() -> BackupInfo[]\n\n"
     "Ispolzovat @tauri-apps/api/core invoke. TypeScript tipy. Bez UI -- sloy dannyh.\n\n"
     "Acceptance: kompiliruetsya, tipy eksportirovany, mock-test vyzova invoke."),
    FRONTEND, "high", parent=u2)

b1, b1_i = create(
    "B1 [Frontend] Sektsiya 'Obnovleniya prilozheniya' v InstanceGeneralSettings",
    ("Fajl: C:/CODE/MSPro-Ltd-Corp/ui/src/pages/InstanceGeneralSettings.tsx\n\n"
     "Dobavit novuyu sektsiyu cherez MSProLtd design-system (skill: design-guide). Card + Button + Badge:\n"
     "- Tekushchaya versiya (shell / server)\n"
     "- Dostupnaya versiya (badge NEW esli vyshe)\n"
     "- Knopka [Obnovit v odin klik] -- primary\n"
     "- Knopka [Otkatit] -- secondary, disabled esli bekapov net\n"
     "- Spisok poslednih bekapov (versiya + data)\n"
     "- Progress bar pri ustanovke\n\n"
     "Ispolzovat api/updater.ts iz B2. react-i18next dlya RU+EN.\n\n"
     "Acceptance: renderitsya v dev, knopki klikabelny, mock invoke vozvrashchaet korrektnyj state."),
    FRONTEND, "high", parent=u2, blocked_by=[b2])

b3, b3_i = create(
    "B3 [Frontend] Layout.tsx -- dual version display (shell + server)",
    ("Fajl: C:/CODE/MSPro-Ltd-Corp/ui/src/components/Layout.tsx\n\n"
     "Sejchas: v{health.version}. "
     "Stalo: poluchit shell version cherez import { getVersion } from '@tauri-apps/api/app'. "
     "Esli shell !== server -> pokazat 'v0.1.5 (server 0.1.3)'. Esli sovpadayut -> 'v0.1.5'. "
     "Tooltip: 'shell X . server Y'.\n\n"
     "Eto kritichno -- eto i byl glavnyj simptom 'UI staryj' u Vladelets.\n\n"
     "Acceptance: pri rassinhrone versij shapka yavno pokazyvaet oba chisla."),
    FRONTEND, "high", parent=u2)

c1, c1_i = create(
    "C1 [Sysadmin] src-tauri/src/updater.rs -- backup mechanism",
    ("Sozdat C:/CODE/MSPro-Ltd-Corp/src-tauri/src/updater.rs. Komandy (#[tauri::command]):\n"
     "1. check_for_update(app) -- wrap app.updater().check().await\n"
     "2. install_update_with_backup(app, on_event: Channel):\n"
     "   - %LOCALAPPDATA%/MSPro-Ltd Corp/backups/v{current_version}/\n"
     "   - Skopirovat tekushchij MSI (iz %LOCALAPPDATA%/MSPro-Ltd Corp/installer/) i server/\n"
     "   - Zapisat meta.json {version, installed_at, files}\n"
     "   - FIFO: ostavit tolko 3 poslednih bekapa\n"
     "   - update.download_and_install()\n"
     "   - Channel events: Started/Progress(pct)/Verifying/Installing/Done\n"
     "3. list_backups() -> Vec<BackupInfo>\n\n"
     "Registratsiya v src-tauri/src/lib.rs invoke_handler.\n\n"
     "Acceptance: cargo build OK, dev-sborka vyzyvaet komandy bez panic."),
    SYSADMIN, "high", parent=u2)

c2, c2_i = create(
    "C2 [Sysadmin] Rollback command + capabilities",
    ("V src-tauri/src/updater.rs dobavit komandu rollback(app):\n"
     "- Najti samyj svezhij bekap v backups/\n"
     "- msiexec /i path /quiet /norestart\n"
     "- Posle zaversheniya processa -> app.restart()\n\n"
     "V src-tauri/capabilities/default.json:\n"
     "- shell:allow-execute s allow-list msiexec.exe\n"
     "- process:allow-restart\n"
     "- updater:default (esli net)\n\n"
     "Acceptance: na dev-sborke rollback uspeshno perezapuskaet MSI silent install."),
    SYSADMIN, "high", parent=u2, blocked_by=[c1])

e1_desc = (
    "Sozdat C:/CODE/MSPro-Ltd-Corp/scripts/sync-version.mjs:\n"
    "- Chitaet versiyu iz argumenta (naprimer v0.1.5 -> 0.1.5)\n"
    "- Zapisyvaet v: src-tauri/tauri.conf.json, src-tauri/Cargo.toml, package.json (root), apps/desktop/server/package.json\n\n"
    "V .github/workflows/tauri-release.yml dobavit shag PERED sborkoj:\n"
    "  name: Sync version from tag\n"
    "  run: node scripts/sync-version.mjs $GITHUB_REF_NAME\n\n"
    "Zakryvaet D4 iz P-2026-023 (host version sync). Garantiruet chto shell i server vsegda odnoj versii.\n\n"
    "Acceptance: testovyj zapusk node scripts/sync-version.mjs v0.1.99 podymaet versii vo vseh 4 fajlah. "
    "Workflow na sleduyushchem tege sam podtyagivaet versiyu."
)
e1, e1_i = create("E1 [Sysadmin] sync-version.mjs + step v tauri-release.yml",
                  e1_desc, SYSADMIN, "high", parent=u2)

t27, t27_i = create(
    "T2.7 [QA] OTK P-2026-024 -- 4 acceptance testa",
    ("Posle zakrytiya B1+B2+B3+C1+C2+E1 progonim na dev-sborke:\n"
     "1. Install flow: podlozhit mock latest.json s version 99.9.9 -> klik 'Obnovit' -> dojti do 'Verifying signature'.\n"
     "2. Rollback flow: sozdat fejkovyj bekap v %LOCALAPPDATA% -> klik 'Otkatit' -> proverit chto msiexec vyzvan s pravilnym putem.\n"
     "3. Version display: zapustit s fejkovym health.version != shell.version -> shapka pokazyvaet oba chisla.\n"
     "4. Sync workflow: node scripts/sync-version.mjs v0.2.0 -> grep version vo vseh 4 fajlah = 0.2.0.\n\n"
     "Otchet kommentom -- kazhdyj test pass/fail + screenshots esli UI.\n\n"
     "Acceptance: 4/4 pass."),
    QA, "high", parent=u2, blocked_by=[b1, b3, c2, e1])

print("\n=== READY ===")
print(f"Track 1 umbrella: {u1_i}")
print(f"Track 2 umbrella: {u2_i}")

with open("C:/CODE/gendir/scripts/_p024_ids.json", "w") as f:
    json.dump({
        "u1": u1, "u1_ident": u1_i,
        "u2": u2, "u2_ident": u2_i,
        "agents": {"head": HEAD, "sysadmin": SYSADMIN, "frontend": FRONTEND, "qa": QA},
        "track1": {"t11": t11_i, "t12": t12_i, "t13": t13_i, "t14": t14_i},
        "track2": {"b1": b1_i, "b2": b2_i, "b3": b3_i, "c1": c1_i, "c2": c2_i, "e1": e1_i, "t27": t27_i},
    }, f, indent=2)
print("IDs saved -> _p024_ids.json")
