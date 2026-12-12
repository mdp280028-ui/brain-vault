# AITEAM — Deferred items

Engineering decisions we've consciously kicked down the road. Each item names a trigger ("when to revisit") so they don't rot quietly.

**Last refresh:** 2026-05-16. Consolidates D-items previously scattered across HANDOFF.md and per-session context-saves; adds new items from this session; cross-references the 23 cross-agent failure modes documented in `~/brain/projects/aiteam/docs/cross_agent_failure_modes_2026-05-16.md` (F-prefix IDs).

---

## Priority view

Items in roughly the order they should be picked up next.

| ID | Item | Trigger | Notes |
|---|---|---|---|
| **F2** | Drafter pre-flight: refuse to fire `run-batch.sh` for slugs with no `keyword-configs/<slug>.json` | Before the next time operator enqueues a slug without first running config-synthesizer | One-line bash test in `~/agents/assignment-drafter/lib/fire_pipeline.sh`. Highest-dollar cross-agent failure (~$1-5 wasted per missing-config slug). Cross-agent audit Top-5 #1. |
| **D044** | `log_to_audit.sh` SQL-escape on apostrophes | Next infra-touching session | **UPGRADED to live bug per cross-agent audit (Top-5 #4 = F23).** Already hit in config-synth, defensively patched at caller with `tr "'" '_'`. Underlying lib still vulnerable; every agent's audit_log writes silently drop when payload contains `'`. Fix: parameterize via `python3 -c` or use sqlite3 `.parameter set`. |
| **F17/F18** ✅ CLOSED 2026-05-17 | Daily API spend hard cap enforced at `log_token_usage.sh` | ✅ — daily cost-cap enforcement shipped (commit `54a69bd`). | Three caps currently in play: orchestrator's $10 (observability-only), drafter's $15 (pipeline-fire only, fixed $2.50 estimate), no system-wide. Fix: after every `INSERT` into `token_usage`, query today's sum; if > cap, touch a sentinel that `check_kill_switches.sh` treats as `SYSTEM_PAUSED=true`. Cross-agent audit Top-5 #2. **CLOSED 2026-05-17 — daily cost-cap enforcement shipped (commit 54a69bd: lib/check_cost_caps.sh + log_token_usage.sh:89 sentinel + ~/store/flags/SYSTEM_PAUSED). POLICY Q2 answered $25/$50. Audit-verified by cost_cap_soft_tripped + cost_cap_hard_tripped rows.** |
| **F14** | Pre-ship operator approval gate (first N slugs after any config change) | Before next net-new SSG slug ships OR after a bad page lands on live | Auditor false positives have a clear path to live site. Editor agent (sonnet, idle) could slot in as the pre-ship score gate. Operator policy decision needed first (cross-agent audit §7.1 and §7.4). |
| **D051** | `~/agents/` working-tree hygiene | When operator has bandwidth for a cross-cutting cleanup commit | Substantial work uncommitted: full `assignment-drafter/` agent, `editor/failure_modes.md`, `librarian/failure_modes.md`, `orchestrator/{commands/,failure_modes.md}`, `telegram/`, `tg-monitor/`, modifications to `lib/{ai-*.sh, notify.sh, log_to_audit.sh, run_agent.sh}`, `dashboard/server.js`, `market/{analyst,briefer,curator}/`, `scripts/brain-autocommit.sh`. NOT a single-feature commit — needs grouping into multiple coherent commits. |
| **D061** ✅ CLOSED 2026-05-17 | Route `run-batch.sh` writer/auditor through `ai-do.sh` for kill-switch enforcement + per-call token attribution | ✅ — ai-do.sh `5d68876` (AI_DO_SKIP_PERMISSIONS env hook), asbestos `4ea5242`, ssg `1864971`. Audit row id=1154 (`0381734F-2D7F-4267-A72F-4ADBD146C4B1`). | Sub-decision A: option (a) — added `AI_DO_SKIP_PERMISSIONS=1` env-hook in ai-do.sh (opt-in --dangerously-skip-permissions pass-through). Sub-decision B: no override needed — default `AGENT_MAX_TURNS=30` covers expected 10-20-turn writer/auditor calls; escape hatch via `AGENT_MAX_TURNS_OVERRIDE` already present in ai-do.sh. 16 callsites replaced (8 per repo). Smoke-tested: SYSTEM_PAUSED env-flip causes ai-do.sh to exit 1 before claude invocation, no token_usage row landed. |
| **D062** ✅ CLOSED 2026-05-17 | Remove vestigial `--sonnet` / `--sonnet-audit` CLI flags + `WRITER_MODEL`/`AUDITOR_MODEL` indirection in `run-batch.sh` | ✅ — asbestos `7166c7b`, ssg `c71a54c`. Audit row id=1155 (`0F97332C-5E93-4821-B61E-006C3160CEF1`). Note: CLI flag parsing already removed by cluster #9 (`082e957` asbestos, `56a86e0` ssg); this commit removed only the leftover variable indirection. | Lines 105-106 (var assignments) replaced with doc comment. Lines 383 + 1330 (asbestos) / 386 + 1347 (ssg) banner echoes hardcoded to `"Writer: Sonnet (via ai-do.sh) \| Auditor: Sonnet (via ai-do.sh)"`. |
| **D033** ✅ CLOSED 2026-05-23 | Cron activation for Market Scribe poll.sh + analyst/curator/briefer chain | ✅ — agents `23ccd52` (cron + watchdog), `3631871` (process_queue.sh wrapper via auto-commit). Audit row `AB6F026B-5C0C-4E20-B848-918969BCAF31` (`cron_activated target=market-pipeline`). Unblocking dep: OAuth-from-cron fix `da88d09` (CLAUDE_CODE_OAUTH_TOKEN). | 4 cron entries installed (07:00 / 07:15 / 08:15 / 08:45 PT). Missing analyst batch wrapper written as `market/scribe/process_queue.sh` (~120 lines, .job retry/abandon semantics). 4 watchdog entries added (audit_log signal, 26h window). End-to-end smoke test in cron-equiv env: all 4 stages rc=0, telegram_message_sent=true on briefer. Curator's first run cost $4.62 (one-time backlog: 15 cowen + 13 casper videos); steady-state will be 0-3 new videos/day. |
| **D092** ✅ CLOSED 2026-05-24 | Issues Queue v1.1: nested-agent log-path resolution in `capture.sh` + Telegram pager for `new_issues.log` | ✅ — agents `20611fd` (capture.sh nested resolution), `24b7cd7` (notify_telegram.sh + cron line staged), `eaa4fe9` (dashboard `cd` fix). Audit row id=3049 (`B4FA1B54-C6C2-4616-9EDD-BBDAB40047C8`). | **Recon flipped the brief's assumption:** nested agents log under `audit_log` with their **bare child name** (`scribe`, not `market/scribe`) and write `*.log` **directly in their dir**, not a `log/` subdir. Fix = `resolve_agent_dir` (top-level → glob one level deep `~/agents/*/<id>` → explicit `a/b`) + `find_log_in_dir` (prefer `log/*.log`, then `*.log`); unknown → NULL so the prompt reads "no log found" not a wrong path. Same root cause also fixed in dashboard generate-prompt `cd` (now derives dir from the resolved log path). **Telegram pager** (`notify_telegram.sh`): high-water mark on `audit_log_id` in `state/notify_last_audit_id`, one TG msg per issue via `lib/notify.sh` (agent_id + action + ~200-char excerpt), **no dashboard link** (operator's call — avoids token-in-Telegram; opens `/issues` manually), rate-limited 10/tick, best-effort delivery. `*/5` cron staged in `lib/cron.txt` (NOT installed — operator pastes). E2E verified: synthetic `scribe` failure → agent_issues log path `~/agents/market/scribe/poll.log` → real TG msg landed (notify_sent HTTP 200) → re-run idempotent (0 sent) → `/issues` + prompt show correct path/`cd`; test row deleted. Supersedes the "issues-capture v1.1" note + the `/issues` known-limitation row in HANDOFF. |

---

## Live bugs (fix order matters)

### F2 — Drafter fires `run-batch.sh` without a keyword-config

**Status:** Open (Phase 1, cross-agent audit 2026-05-16)

**Problem:** `assignment-drafter`'s `maybe_fire_pipeline` doesn't check whether `<pipeline_repo>/content/asbestos/keyword-configs/<slug>.json` exists before launching `nohup run-batch.sh`. If config is missing, pipeline either pre-flights MISSING_CONFIG (cheap fail) or — worse — runs writer/auditor against a wrong/stale config and burns ~$1-5 in Opus across 3 rounds before landing in `needs-review/` with no actionable diagnosis. Drafter has already exited (`nohup` decouples), so the failure is invisible to drafter logs.

**Fix:** In `~/agents/assignment-drafter/lib/fire_pipeline.sh`, before `nohup run-batch.sh`:
```
[ -f "${pipeline_repo}/content/asbestos/keyword-configs/${slug}.json" ] || {
  echo "FATAL: no keyword-config for ${slug}" >&2
  exit 1
}
```
Drafter already buckets fire failures into `FIRE_FAILED_SLUGS` and surfaces them in Telegram; this just teaches the gate to fire earlier.

**Trigger to revisit:** Before the next time operator enqueues a net-new slug. Operator must currently remember to run config-synth before enqueueing.

**Reference:** `cross_agent_failure_modes_2026-05-16.md` F2 + Top-5 #1.

### D044 — `log_to_audit.sh` breaks on apostrophes in payload

**Status:** Open, **UPGRADED to live bug** (Phase 1, 2026-05-15 → 2026-05-16)

**Problem:** `~/agents/lib/log_to_audit.sh` builds SQL via shell heredoc with `${PAYLOAD}` expanded inline. A single `'` anywhere in the payload terminates the SQL string and the INSERT aborts. Most callers wrap the call with `|| true` so the failure is silent — the audit row simply never appears.

**Discovered:** Config-synthesizer build (2026-05-16). Python validate.py's `f"{cfg['primary']!r}"` produced messages like `primary 'foo' must not appear` which broke the audit_log write. Defensive scrub `tr "'" '_'` added at config-synth's `handle_failure` call site, but other callers (drafter, ship-to-site, librarian) are still vulnerable to any payload containing user-controlled strings with quotes.

**Fix:** Rewrite `log_to_audit.sh` to use sqlite3 parameterized inserts. Cleanest: pipe payload through `python3 -c` which uses `sqlite3.connect(...).execute(sql, params)`. ~20 lines, no API change for callers, every agent benefits.

**Trigger to revisit:** Next infra-touching session. Pairs naturally with any other lib/ work.

**Workaround in the meantime:** Caller-side `sed "s/'/''/g"` or `tr "'" '_'` before passing payload.

**Reference:** `cross_agent_failure_modes_2026-05-16.md` F23 + Top-5 #4.

---

## Infrastructure

### D025 — Orchestrator permission policy for Telegram-spawned sessions

**Status:** Deferred (Phase 2, 2026-05-15)

**Problem:** Non-interactive `claude -p` sessions (Telegram bot routes) fall back to default permission policy. Default denies `Read` on scripts in `~/agents/lib/` and on `~/store/aiteam.db`, so orchestrator can't answer operational queries ("token spend today?", "any unauthorized access?").

**Two candidate fixes:**
- (a) Allowlist via `~/agents/.claude/settings.json` — fast but fragile.
- (b) Deterministic slash commands (`/spend`, `/audit_recent`, `/tasks_open`, `/kill_switches`) — cleaner, no LLM cost, no permission walls.

**Recommendation:** (b).

**Trigger to revisit:** After Phase 2 closes all 4 sub-phases, OR sooner if the next routed Telegram operational query dead-ends.

### D026 — launchd auto-restart for always-on processes — ✅ CLOSED 2026-05-24

**Status:** ✅ CLOSED 2026-05-24 — both always-on AITEAM processes now run as launchd user agents (`KeepAlive{SuccessfulExit=false}` + `RunAtLoad` + `ThrottleInterval=30`), so they survive crash / sleep / reboot. The Telegram bot (the original scope) was already covered by **`com.aiteam.grammy-bot`** (label differs from the planned `com.aiteam.telegram`). The **dashboard** — the only other always-on process, previously nohup + `/tmp` pidfile only — was migrated this session as **`com.aiteam.dashboard`** (agents commit `fb33435`; audit row id=3058, `3228AC90-0C6C-4377-B654-5B3A5F88FB17`). `lib/dashboard.sh` rewritten to wrap `launchctl bootstrap/bootout/print`; logs moved to `dashboard/log/dashboard.{out,err}.log`. Verified on macOS 26.3: bootstrap → `:3141` 200; `kill -9` → respawn ~1s with new pid + 200; bootout → process gone + port unbound; re-bootstrapped to leave running. Scope was dashboard-only — no crontab changes (it was never in cron), no other agent touched. **Periodic/batch agents stay on cron** (launchd adds nothing for run-once jobs); their hang/double-spawn risk is a separate concern tracked in **D094**.

**Original status (preserved for history):** Deferred (Phase 2, 2026-05-15). Problem: bot ran foreground; dies on Mac sleep/reboot/crash. Planned `com.aiteam.telegram.plist` with `RunAtLoad`/`KeepAlive`.

### D094 — Hybrid agent lockfile + timeout hardening — ✅ CLOSED 2026-05-24

**Status:** ✅ CLOSED 2026-05-24 (agents commit `633f6dc`; audit row id=3122, `72C8D0EC-6E04-45D5-9411-DCAE83B877B1`). Shipped with **zero new dependencies** — recon found `gtimeout`/`flock`/coreutils all absent on this Mac, so used `shlock` (macOS built-in, PID-aware) for locks + `perl alarm+exec` for the wall-clock timeout (`claude -p` has no timeout flag; `--max-turns`/`--max-budget-usd` don't bound a stalled call).

- **Timeout** centralized in the 3 AI wrappers (`lib/ai-do.sh`, `ai-think.sh`, `ai-cheap.sh`) — one change covers every agent + future ones and fixes the infinite-hang mode globally. `AI_TIMEOUT_SEC` default **1200s** (raised from the brief's 600s after recon showed `idea-agent-synth` legitimately hits ~680s on a 34K-token call — 600 would have killed it; `curator_cowen` ~450s; pipeline writer/auditor route through `ai-do.sh` and are unmeasured-but-long). Override per-call. On timeout → SIGALRM kill, exit 142, `timeout_kill` audit row carrying an `"error"` field so issues-capture surfaces it on `/issues`, attributed to `AI_CALLER`.
- **Lock** per entry-point via `shlock` on `~/agents/<agent>/state/<agent>.lock`: `lock_contention` audit (audit-only — expected, not a failure) + `exit 0` on contention (cron-friendly), trap-release on EXIT/INT/TERM. Applied to **assignment-drafter** (the only tight-interval agent, `*/30`) + **market chain** (`process_queue`, `curate`, `brief`) + **idea-agent** for defense-in-depth.
- **Verified real (not stub):** drafter lock held by a live PID → `drafter.sh` exits 0 + `lock_contention` row + zero run-batch/pipeline_fired; `ai-cheap.sh` claude line swapped for `sleep 99999` @ `AI_TIMEOUT_SEC=10` → SIGALRM kill at exactly 10s + rc 142 + `timeout_kill` row; `capture.sh` surfaced it to `/issues`; happy-path smoke on all 3 wrappers rc 0; test artifacts deleted.

**Recon corrections to the original scope:** `ship-to-site` is **pure batch** (zero AI calls) → dropped, not hybrid. Light daily/weekly hybrids (`domain-hunter`, `backlink-prospector`, `research-opportunity`) left unlocked — their cadence makes overrun-overlap effectively impossible.

**Original status (preserved for history):** OPEN (logged 2026-05-24, D026 spin-off). No batch agent self-serialized; cron HYBRIDs could double-spawn on a hung run. Planned `flock`+`timeout` — superseded by `shlock`+`perl` since `flock`/`gtimeout` are absent on macOS.

**Note:** intended as D093 in the original D026 brief, but D093 was already taken by "Domain hunter v0.2" in a parallel session — assigned **D094** per the next-free-number rule.

### D027 — Add `*.bak` to `~/brain/.gitignore`

**Status:** Deferred (Phase 2, 2026-05-15)

**Problem:** `/ctx` pipeline writes `<save_path>.bak` skeleton backups that get committed by nightly auto-commit, bloating brain repo with stale content.

**Fix:** Single line in `~/brain/.gitignore`. `git rm --cached` existing `.bak` files.

**Trigger to revisit:** Next time `.gitignore` is edited for any reason; fold this in.

### F17/F18 — Daily API spend hard cap — ✅ CLOSED 2026-05-17

**Status:** ✅ CLOSED 2026-05-17 — daily cost-cap enforcement shipped (commit `54a69bd`: `lib/check_cost_caps.sh` + `log_token_usage.sh:89` sentinel + `~/store/flags/SYSTEM_PAUSED`). POLICY Q2 answered $25/$50. Audit-verified by `cost_cap_soft_tripped` + `cost_cap_hard_tripped` rows.

**Original status (preserved for history):** Open (cross-agent audit 2026-05-16)

**Problem:** Three caps disagree:
- `orchestrator/failure_modes.md`: `DAILY_API_BUDGET_USD=10` observability-only, no enforcement.
- `assignment-drafter/config/asbestos.yaml`: `daily_pipeline_budget_usd=15.00` enforced for pipeline fires only, fixed $2.50/fire estimate (not real-cost reconciled).
- No system-wide hard stop.

**Fix:** Enforce at `~/agents/lib/log_token_usage.sh` — after every insert, query today's sum, touch `/tmp/aiteam_budget_exceeded` if > cap, which `check_kill_switches.sh` treats as `SYSTEM_PAUSED=true`. Mtime-refresh picks it up within ~2s in every wrapper.

**Trigger to revisit:** After operator answers cross-agent audit §7.2 (what's the right number, and is a hard stop the right shape?).

**Reference:** `cross_agent_failure_modes_2026-05-16.md` F17, F18, Top-5 #2.

### D045 — `ai-do.sh` rewire (operator-named, context-incomplete) — ✅ CLOSED-OBSOLETE (2026-05-18)

**Closure note (2026-05-18):** Premise stale per pre-flight 2026-05-18 — writer/auditor already on Sonnet (`run-batch.sh` lines 107-108 hardcode `--model sonnet` as the default for both `WRITER_MODEL` and `AUDITOR_MODEL`). The "~75% cost reduction via Opus → Sonnet" framing no longer applies. Real remaining value (kill-switch enforcement + per-call token attribution) moved to **D061**. Vestigial `--sonnet` / `--sonnet-audit` CLI flag cleanup moved to **D062**.

**Status:** ~~Open~~ Closed-obsolete

**Problem (historical):** Operator named this as an open decision from this session, but context for the specific rewire isn't captured in any of the build reports or context-saves I read. Likely related to either: (a) the `AGENT_MAX_TURNS_OVERRIDE=1` pattern's edge cases, (b) the model-pinning verification routine (orchestrator/failure_modes.md mentions historical Opus-routing bug that invalidated step 17), or (c) something I haven't surfaced yet.

**Action:** ~~Operator to clarify the specific change envisioned.~~ Superseded by D061 + D062.

**Trigger to revisit:** N/A — closed.

### D046 — `notify.sh` env-override bug

**Status:** Open (Phase 1, 2026-05-16 assignment-drafter patch)

**Problem:** Inline `TELEGRAM_OUTBOUND_ENABLED=false` env override doesn't stub the send, because `~/agents/lib/notify.sh` re-sources `~/agents/config/.env` and overwrites the override. The intended testing pattern (`TELEGRAM_OUTBOUND_ENABLED=false bash notify.sh "..."`) doesn't work.

**Worked-around at the caller:** `~/agents/assignment-drafter/lib/notify_operator.sh` uses `NOTIFY_DEBUG=1` env var to print-instead-of-send, bypassing `notify.sh` entirely.

**Fix:** Make `notify.sh` respect inline env overrides. Either: (a) source `.env` only if `TELEGRAM_OUTBOUND_ENABLED` is unset (`: ${TELEGRAM_OUTBOUND_ENABLED:=...}` pattern), or (b) drop the inline source and require callers to source it themselves.

**Trigger to revisit:** Next time anyone needs to test a new notify-using agent without spamming the operator.

---

## Pipeline hardening

### D040 — Curator idempotency duplicate-row guard

**Status:** Deferred (Phase 2, 2026-05-15)

**Problem:** Curator writes to `~/brain/expertise/cowen/<group>/<slug>/{synthesis.md, evidence-log.md, predictions-log.md}` without a "already-processed-this-video" guard. A re-run on the same video appends duplicate rows.

**Trigger to revisit:** Next curator touch.

### D041 — Curator topic fan-out for analyst-untagged topics

**Status:** Deferred (Phase 2, 2026-05-15)

**Problem:** Analyst sometimes produces brief content that touches a topic not in the curator's seed taxonomy. Currently the curator either misses it or files into `_misc/`. Better routing rule would map untagged content to the closest existing seed (similarity > threshold) or auto-create a new seed if the topic recurs.

**Trigger to revisit:** After 30 days of curator runs accumulate data on miss patterns.

### D042 — `seed_taxonomy.sh` Casper preserve guard

**Status:** Deferred (Phase 2, 2026-05-15)

**Problem:** `~/agents/market/curator/seed_taxonomy.sh` clobbers accreted Casper outlook-history rows on re-run. 5-min fix: skip writes when target row_count > 0.

**Trigger to revisit:** Next curator touch.

### D050 (Cowen, prior session — formerly the second D045) — (Renumbered from D045 to resolve collision flagged in authoring note line 1112)

**Status:** Tracked in archived context save `MarketAgents_S2_Closeout`, not currently active.

**Problem:** Opus prompt-template constraint to use existing seed slugs (vs producing non-canonical slugs that don't map to curator seeds).

**Trigger to revisit:** When `/important` invocation frequency exceeds ~2-3/week.

*(Collision resolved 2026-05-24: this Cowen prompt-template item was renumbered from D045 to D050. The D045 in §Infrastructure refers to the separate "ai-do.sh rewire" item, which keeps the D045 number.)*

### F4 / F19 — Per-slug `flock` around long-running operations

**Status:** Open (cross-agent audit 2026-05-16)

**Problem:** Two concurrent `run-batch.sh` invocations for the same slug (drafter cron fires while operator manually retries) race on `drafts/`, `feedback/`, `.cache/`. Same hazard for ship-to-site stage.sh and config-synthesizer overwrites.

**Fix:** `flock -n /tmp/aiteam-pipeline-<slug>.lock` wrapper. macOS flock via homebrew. 3-5 lines per call site.

**Trigger to revisit:** First time a race actually corrupts state, OR cross-agent audit §7.5 operator-policy answer.

**Reference:** `cross_agent_failure_modes_2026-05-16.md` F4, F19, Top-5 #5.

### F14 — Pre-ship operator approval gate

**Status:** Open (cross-agent audit 2026-05-16)

**Problem:** Auditor false positives (per editor-tier-test findings — Haiku is systematically generous; Sonnet less so but similar on subtle semantic checks) reach live site unattended. Recovery (F15) is 9 manual steps per bad slug.

**Fix:** Telegram-driven approval gate for first 5-10 slugs after any config change. After burn-in, auto-ship for unanimous-PASS slugs (no feedback in any of the 3 rounds). Editor agent (idle, scored r=0.933) could slot in as the score-based gate.

**Trigger to revisit:** After operator answers cross-agent audit §7.1 + §7.4. Or first time bad content lands live.

**Reference:** `cross_agent_failure_modes_2026-05-16.md` F14, F15, Top-5 #3.

### D052 — drafter.sh exit-2 vs exit-1 routing — ✅ CLOSED 2026-05-17

**Status:** ✅ CLOSED 2026-05-17. `maybe_fire_pipeline()` now case-routes `fire_pipeline.sh`'s rc: 0=FIRED, 2=SKIPPED_NO_CONFIG (soft skip, no double-audit, no ❌ Telegram), other=FIRE_FAILED. Caller bucket + notify_operator.sh footer added for the new state. Commit `4d45b95`. Canonical audit row id=1153 (`E3A78F6C-CD03-4EA8-99BC-7912902B484B`); supersedes intermediate rows 1151 (placeholder SHA bug) and 1152 (wrong supersedes-target).

**Original status:** Open (surfaced 2026-05-16 during F2 fix sign-off review)

**Problem:** `~/agents/assignment-drafter/drafter.sh` `maybe_fire_pipeline` (lines 184-193) treats any non-zero exit from `fire_pipeline.sh` as a hard fire-failure: captures stderr, logs `pipeline_fire_failed` to audit, buckets into `FIRE_FAILED_SLUGS`, Telegram says "❌ Fire FAILED." With F2 (commit `0df8cf6`) a missing-config slug now exits 2 from `fire_pipeline.sh` — which is a soft skip, not a failure. Result: two audit rows (`pipeline_skip_no_config` from `fire_pipeline.sh` + `pipeline_fire_failed` from `drafter.sh`) and a ❌ Telegram for what's really a benign skip.

**Fix:** `case` block around `fire_rc` in `drafter.sh:184-193`:
- exit 0 → existing fired-OK path (unchanged)
- exit 2 → new `SKIPPED_NO_CONFIG_SLUGS` bucket, ⚠ Telegram footer
- exit 1 / anything else → existing `FIRE_FAILED` path (unchanged)

**Trigger to revisit:** Next drafter.sh-touching session.

**Reference:** F2 fix at commit `0df8cf6`; `cross_agent_failure_modes_2026-05-16.md` F2 + Top-5 #1.

---

## Content / operational

### D028 — Diary's `hive_mind` data source incomplete

**Status:** Deferred (Phase 2, 2026-05-15)

**Problem:** `write_diary.sh`'s `AGENT_RUNS` query reads from `hive_mind`, but briefer/scribe/analyst/curator don't write there. Diary undercounts daily agent activity.

**Three candidate fixes:** (a) instrument the agents, (b) expand the diary's source to `token_usage` + `audit_log`, (c) scope the diary to "AITEAM-fleet" and accept non-fleet agents are invisible.

**Trigger to revisit:** SSG Agent 1 build. The decision made there carries forward.

### D033 — Cron activation for Market Scribe poll.sh + briefer

**Status:** ✅ CLOSED 2026-05-23 (agents `23ccd52`)

**Problem (historical):** Manual-only Market Scribe runs require operator memory. Cron activation was gated on 1-3 days of clean manual runs to validate the full chain on fresh data, then drifted unactivated for 8 days. Reactivation also surfaced a missing batch wrapper for the scribe → analyst link (analyze.sh takes per-video args; no queue-drainer existed) and required the OAuth-from-cron fix (`da88d09`) to land first.

**Resolution:** 4-stage chain wired (poll → process_queue → curator → briefer) at 07:00 / 07:15 / 08:15 / 08:45 PT. New `~/agents/market/scribe/process_queue.sh` wrapper drains the .job queue with 3-attempt retry + workspace/failed/ abandon. 4 audit_log watchdog entries (26h window). Verified end-to-end in cron-equivalent env (`env -i HOME PATH ...`) — all stages rc=0, brief delivered to Telegram. First production fire: 2026-05-24 07:00 PT, brief expected on phone ~08:46 PT.

### D039 — outlook-history TL;DR repetition on rows 2+ from same video

**Status:** Deferred (Phase 2, 2026-05-15)

**Problem:** When multiple per-asset rows derive from the same source video, the TL;DR field repeats verbatim on rows 2+ instead of being abbreviated or distinguished.

**Trigger to revisit:** Re-evaluate after 7+ days of real outlook-history data.

### D043 — `mentioned_assets` multi-asset convergence

**Status:** Built; only 1-asset case exercised

**Problem:** Convergence logic (analyst → briefer) supports multiple assets in a single brief but only the 1-asset code path has been exercised on real data.

**Trigger to revisit:** When a real Cowen/Casper video discusses multiple assets (ETH/SOL/etc.).

### D047 — Pre-patch chrysotile draft rejected by new validator

**Status:** Open (Phase 1, 2026-05-16 assignment-drafter patch)

**Problem:** The `chrysotile-attic-insulation-removal` draft from the pre-patch session contains legacy `<!-- OPERATOR EDIT -->` HTML comments + `TBD` / `Customize` strings. The new autonomous-mode validator (patch 2) correctly rejects it; the draft sits in `state/failed-...md`.

**Operator decision needed:** either (a) re-author the draft cleanly via the new autonomous flow, (b) hand-edit the rejected draft to strip the legacy markers and move it to the pipeline output path, or (c) discard and skip the slug.

**Trigger to revisit:** Next time operator wants the chrysotile-attic-insulation-removal page live.

---

## Hygiene

### D048 — Strip page.tsx template provenance comment before stage

**Status:** ✅ SHIPPED 2026-05-16 (commit `3b43c11`)

**Resolution:** `ship-to-site/lib/stage.sh` now does `tail -n +25` before the awk substitution, stripping the 24-line provenance comment block from `templates/page-tsx-template.tsx` before write. Verified: stripped output is byte-identical to a real shipped wrapper (slug-swapped).

### D051 — `~/agents/` working-tree hygiene

**Status:** Open (Phase 1, 2026-05-16)

**Problem:** Substantial work uncommitted in `~/agents/`:
- **Untracked dirs/files:** `assignment-drafter/` (full agent + patch 2), `editor/failure_modes.md`, `librarian/failure_modes.md`, `lib/{log_to_conversation.sh, log_token_usage.sh}`, `market/analyst/CLAUDE.md`, `market/briefer/`, `market/curator/`, `orchestrator/{commands/,failure_modes.md}`, `scripts/brain-autocommit.sh`, `telegram/`, `tg-monitor/`
- **Modified files:** `dashboard/server.js`, `lib/{ai-cheap.sh, ai-do.sh, ai-think.sh, log_to_audit.sh, notify.sh, run_agent.sh}`, `market/analyst/{analyze.sh, brief_casper.template.md, brief_cowen.template.md, prompt_template.md}`

**Why deferred:** Not a single-feature commit — needs grouping into multiple coherent commits (one per agent or per concern). Last session's commits (`69dd30f`, `3b43c11`) explicitly staged only specific paths to avoid sweeping unrelated work in.

**Fix:** A cross-cutting session focused on committing each agent + each lib modification with descriptive messages. Probably ~5-8 commits depending on grouping.

**Trigger to revisit:** Operator bandwidth for hygiene work, OR before any major refactor that would touch `~/agents/` broadly.

### D053 — assignment-drafter state files not gitignored

**Status:** Open (surfaced 2026-05-16 during F2 fix sign-off)

**Problem:** `assignment-drafter/state/daily_pipeline_spend.txt` got tracked in commit `0df8cf6`. Other state files likely also missing from `.gitignore`: `state/completed.log`, `state/failed.log`, `state/last_run.txt`, `state/pipeline_runs.log`. Will dirty git status on every cron tick and risk sweeping runtime artifacts into future commits.

**Fix:** Add `state/` blanket entry (or per-file entries) to `assignment-drafter/.gitignore`. `git rm --cached` for any already-tracked.

**Trigger to revisit:** Bundle with D051 (`~/agents/` repo hygiene session).

**Reference:** Surfaced during F2 fix sign-off (commit `0df8cf6`).

### D054 — Audit all cron-invoked scripts for PATH dependencies — ✅ CLOSED (2026-05-17)

**Closure note (2026-05-17):** Resolved via Path (c) — crontab-level PATH header prepended: `PATH=/opt/homebrew/bin:/opt/homebrew/sbin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin`. Hybrid: crontab header covers all 8 direct cron-invoked scripts + all transitive children (`ai-do.sh`, `run-batch.sh`). `build_verify.sh` per-script guard (0be9d1f) preserved as belt-and-suspenders for non-cron callers. Crontab snapshot pre-change at `/tmp/crontab-snapshot-pre-D054-1779000335.txt`. Audit_log closure row: `D79474F2-B88F-4B97-9510-BF93EA37ED65` (positional fields landed malformed — see D064; row content is correct, queryable by substring on target).

**Status:** ~~Open~~ Closed

**Problem (historical):** Ship-to-site's `build_verify.sh` failed silently under cron because `/opt/homebrew/bin` was not in cron's PATH (`npm: command not found`, audit row 536). Same risk existed for any cron-invoked script that calls a Homebrew-installed binary (`npm`, `node`, `python3`, `jq`, `sqlite3`, `gh`, etc.). No project-wide convention for ensuring cron's PATH matches interactive shell.

**Fix options considered:**
- (a) one-time audit of every cron-invoked script for missing PATH preludes
- (b) standardize a "cron PATH harden" snippet in a shared lib that every cron entry point sources
- (c) set PATH explicitly in crontab itself — **selected**

**Reference:** Ship-to-site `build_verify.sh` fix at commit `0be9d1f`; audit_log row 536. Closure commit: no code change required (crontab edit only).

### D057 — Remove deploy throttle when quality is consistent

**Status:** Open (introduced 2026-05-17 alongside the throttle itself)

**Problem:** Ship-to-site was throttled from `*/15` cadence to a single 23:00 PT batch deploy with a 20:00 preview ping (commit `3ed57dc` in `~/agents/`). This is temporary scaffolding — designed to be reversible — but reversibility means nothing if nobody remembers to flip it back. Without removal, time-to-indexed permanently sits at +12h median for every guide.

**Fix:** Reversal procedure documented in `~/brain/projects/aiteam/docs/deploy_throttle_build_2026-05-17.md` §"Reversal procedure". Three-line crontab edit: comment out the new 20:00 + 23:00 lines, uncomment the original `*/15` line. The two new scripts can stay in the repo (idempotent on empty queue) or be deleted. No agent code change needed.

**Trigger to revisit:** After 2-3 weeks of clean preview pings with no manual skips needed (i.e. operator never deletes a slug from `approved/guides/` between 20:00 and 23:00). Signal that audit_guide.py + drafter quality is reliable enough that the human gate is overhead rather than value.

**Reference:** Build report at `~/brain/projects/aiteam/docs/deploy_throttle_build_2026-05-17.md`; crontab snapshot pre-change at `/tmp/crontab-snapshot-pre-throttle-1778996892.txt`.

---

### D058 — Vercel preview URLs in the 20:00 preview ping

**Status:** Open (surfaced 2026-05-17 during throttle build)

**Problem:** The 20:00 preview ping ships without per-slug preview URLs because none exist today — Vercel auto-deploys `main` to production, and nothing in `ship-to-site/` constructs per-commit Vercel preview URLs. Operator currently triages on slug + word count + score + audit-reasoning excerpt only. For tonight's review pattern this is fine; if score-based triage proves insufficient, click-to-preview would be the natural escalation.

**Fix options:**
- (a) **Branch-based preview deploys** — push each ready slug to a `preview` branch first, let Vercel auto-deploy it, capture the per-commit `*.vercel.app` URL, include in the ping. Forwards `main` only at 23:00 after operator approval. Adds branch hygiene + race-with-main concerns.
- (b) **Vercel CLI per-deploy** — install `vercel` CLI, use `vercel deploy --prebuilt` per slug to mint a preview URL without touching git. Captures URL in stdout. Self-contained but requires Vercel auth keys in env + a separate build per preview.
- (c) **Local screenshot to Telegram** — preview_ping.sh stages each slug locally, runs `npm run build`, takes a screenshot (e.g. headless Chrome), attaches to Telegram. Phone-friendly, heavy, fragile, local build may not match prod exactly.

**Trigger to revisit:** After 2-3 weeks of throttle in production, if score-based triage proves insufficient AND operator wants click-to-preview before the 23:00 fire. Otherwise this stays deferred indefinitely (the throttle window itself is the safety mechanism; preview URLs are a UX upgrade, not a safety mechanism).

**Reference:** Build report `~/brain/projects/aiteam/docs/deploy_throttle_build_2026-05-17.md` §"Spec correction — Vercel, not Cloudflare".

---

### D056 — Editor verdict persistence — ✅ CLOSED 2026-05-17

**Status:** ✅ CLOSED 2026-05-17. Agents commits `6895dcc` (score.sh production runner + CLAUDE.md wording), `dc05c51` (threshold tune 3.8 → 3.6 per burn-in distribution), `1323040` (ship.sh editor verdict gate in ship_one_slug step 2.5).

**Closure note:** Shipped the production single-slug editor runner (`~/agents/editor/score.sh`), persisted verdicts to `auditor_verdicts` with `scorer='editor-v1'`, and wired the gate into `ship_one_slug` between validate.sh and the dry-run short-circuit per POLICY Q7 (editor runs AFTER audit_guide.py, both must pass). 4-slug burn-in distribution produced a tight composite range (3.20-3.80) with structural ceilings on 3 of 5 axes driven by audit_guide.py pre-filtering; threshold lowered from 3.8 to 3.6 to bisect the empirical format-quality ordering. Integration test: SQL-trace proof for both PASS and FAIL branches (live dry-run blocked because all 32 approved JSONs are already in the asbestoshq-site whitelist, so validate.sh always short-circuits at slug_already_shipped before reaching the editor gate). Live-gate first execution is deferred to the next genuinely-new pipeline slug — tracked as **D074**. Truncation follow-up tracked as **D072**; rubric-redundancy review as **D073**.

**Commit-message correction:** `dc05c51` body contained a parenthetical asserting "only shingles + dispose-of remain queued" — actually all 3 fail-at-3.8 slugs (shingles, how-to-dispose-of, ceiling-tile) remain queued per the operator's explicit "leave verdicts as-is" instruction. Captured here for the record (per no-amend rule, the commit stands).

**Original problem (preserved for history):** The `auditor_verdicts` table shipped 2026-05-17 (`4e2fe0a` in `~/agents/`) is populated by `audit_guide.py` (commit `0e8089b` in asbestos-contractors) but the editor agent is NOT yet writing to it. Triage-agent coverage is therefore half: only mechanical-check verdicts are queryable, not editor-rubric scorecards. The original build prompt asked for both halves; editor half hit two HALT conditions and was deferred.

**Two blockers:**
1. **No production editor runner exists.** `~/agents/editor/` only has `run_tier_test.sh` (calibration). No script today takes one real draft, scores it, and would be the natural place to hook persistence.
2. **No pass threshold documented.** The 1–5 composite is defined, but no `passed = 1 vs 0` cutoff exists in CLAUDE.md, rubric.md, agent.yaml, or the runner.

**Fix:** Three pre-reqs before persistence can ship:
- A production editor runner (e.g. `~/agents/editor/score_one.sh`) shaped like `audit_guide.py`'s pattern (one invocation = one row).
- An operator-stated pass threshold (constant in the runner or a field in `agent.yaml`).
- A decision about where editor is wired into the pipeline (ship-to-site pre-ship gate? Inside `fire_pipeline.sh`? Standalone cron?). This is the answer to Q7.

Once those exist, the persistence pattern is the same shape shipped today — add ~40 LOC mirroring `audit_guide.py`'s `persist_verdict()` helper.

**Trigger to revisit:** After operator answers Q7 (editor as pre-ship gate) in `cross_agent_failure_modes_2026-05-16.md` §7, AND a production editor runner exists.

**Reference:** Build report `~/brain/projects/aiteam/docs/verdict_persistence_build_2026-05-17.md` §"Editor persistence — deferred"; Q7 in `cross_agent_failure_modes_2026-05-16.md` §7. Note: build prompt asked for this to be tracked as "D053" but that number was already taken; D056 chosen per the file's "next free D-number" rule.

### D072 — Editor `score.sh` chunk-and-aggregate for full-article scoring — ✅ CLOSED 2026-05-24

**Status:** ✅ CLOSED 2026-05-24. Agents commit `deea54d`.

**Closure note:** Closed via the simpler path: raised the `head -c` cap from 8000 → 60000 bytes (~2k → ~15k words) rather than building chunk-and-aggregate. Rationale: Sonnet's 200K context window handles full guide bodies in a single call, so the original chunking premise (working around context limits) no longer applies. The `TRUNCATED` audit flag stays in place as a canary for any future guide that exceeds 60KB. Cap is env-overridable via `EDITOR_MAX_BODY_BYTES`. Threshold (3.6) left unchanged — re-calibration deferred until a fresh burn-in shows the new distribution. Smoke test on `asbestos-popcorn-ceiling-vs-non-asbestos` (11688B body): old cap → `truncated=true`, scored on first 8KB only; new cap → `truncated=false`, scored on full body. Same guide, same rubric: composite 3.40 → 3.60 (hook 2→3), consistent with the hypothesis that the model was missing tail signal. Sample-of-one; not a re-calibration. Aggregation-strategy choice (min vs mean) is now moot. If a future guide >60KB lands and `truncated=true` re-appears in audit_log, revisit chunking then. Related: D073 (rubric redundancy) and D074 (live-gate verification) remain open.

**Problem (original):** Current `score.sh` truncates articles to 8KB (head only) to match the calibration contract from `run_tier_test.sh`. Production asbestos guides run 1800-2800 words (~12-18KB raw), so the tail 30-50% of every article is invisible to the editor. **All 4 burn-in slugs hit the 8KB cap** (`truncated: true` on every scored row). The editor is structurally blind to article endings — exactly where weak guides tend to wander.

**Fix:** Chunk article into 8KB segments, score each segment independently, aggregate. Two aggregation candidates:
- Mean per axis across chunks (smooths noise; favors consistent quality)
- Min per axis across chunks (catches the worst section; supports POLICY Q1 FP-tolerance)

Recommendation lean: min-per-axis matches the "false positives are much worse" policy. Re-calibrate threshold after fix lands — current 3.6 was tuned against head-only scores.

**Trigger:** After 10+ slug burn-in distribution data accumulates AND truncation pattern is confirmed to be hiding real quality signal in the tail. Cheap pre-fix experiment: re-score one slug on its tail 8KB only, compare to head 8KB score. If sub-scores diverge >0.5 on any axis, the head-only score is missing real signal.

**Reference:** D056 closure note + audit_log row `<d056_closed correlation_id>`. Per-row `truncated` flag in `editor_scored` payload lets future re-calibration sessions filter on it.

### D073 — Review editor rubric axes for redundancy vs `audit_guide.py` mechanical gate

**Status:** Open (surfaced 2026-05-17 during D056 burn-in)

**Problem:** 4-slug burn-in showed 3 of 5 editor axes have structural ceilings driven by `audit_guide.py` pre-filtering:
- **Originality** (mean 2.75, range 2-3): SEO conformance (keyword density, required entities) caps creative framing
- **Hook** (mean 3.0, zero variation): S5/S6 audit-guide opener rules (first sentence ≤15 words, first para ≤3 sentences) produce uniformly competent openers
- **Evidence** (mean 3.75, range 3-4): mechanically propped by SPEC1 (≥3 specifics) + L4 (.gov authority link)

Only **clarity** (mean 3.5, range 3-4) showed real discriminating variation. **Evergreen** (4.5, 4-5) floors at "high" for the asbestos topic regardless of article quality. Net: editor is measuring partially redundant signals on a pre-filtered corpus.

**Fix options:**
- (a) Refine editor rubric to test what `audit_guide.py` CAN'T enforce (voice consistency, narrative arc, depth of analysis, internal contradiction detection)
- (b) Reduce editor to a clarity-axis-only discriminator
- (c) Re-position editor as advisory (verdict logged but not gating)
- (d) Some hybrid: keep all 5 axes but weight them so clarity dominates

**Trigger:** After burn-in N>=10 confirms the corpus-distribution pattern, OR after first editor false-positive (a clearly-bad slug passes at composite ≥3.6).

**Reference:** D056 closure note + 4-slug distribution table in `dc05c51` commit body.

### D074 — Verify editor gate executes live on first new pipeline slug

**Status:** Open (surfaced 2026-05-17 at D056 close-out)

**Problem:** D056 closed with SQL-trace proof for both PASS and FAIL branches of the editor gate in `ship.sh:ship_one_slug step 2.5`. Live integration test could not exercise the gate because **every approved JSON at close time was already in the asbestoshq-site whitelist** (validate.sh short-circuits at `slug_already_shipped` before reaching step 2.5). The gate is implemented and statically reachable, but has never executed end-to-end against ship.sh.

**Verification plan (run on next new pipeline slug):**
The gate will first execute live when a genuinely-new approved slug enters via `drafter_queue.txt` → `run-batch.sh` and lands in `content/asbestos/approved/guides/` not-yet-whitelisted. When that happens, verify in order:

1. `ship.sh` log line: `[editor] <slug>: no verdict; running score.sh...`
2. `score.sh` fires inline, writes raw response to `~/agents/editor/workspace/responses/<slug>_<ts>.txt` BEFORE parse
3. `auditor_verdicts` row landed with `scorer='editor-v1'`, `scorer_version='v1'`, `composite_score` populated, `rubric_json` valid 5-axis dict
4. `ship.sh` re-queries verdict and branches correctly: PASS → falls through to dry-run/stage; FAIL → `[skip] ... failed editor gate (routed to needs_review by score.sh)`
5. `audit_log` captures the full sequence: one `editor_scored` row from score.sh + one `ship_to_site_skipped` (with `reason="editor_failed"`) or `ship_to_site` row from ship.sh

**Where to look:** `~/agents/ship-to-site/ship.log`, `~/agents/watchdog/watchdog.log` (cron tick will show it), the next 20:00 preview ping, and `audit_log` queries by date.

**Trigger:** First new approved slug from the asbestos pipeline post-D056 close (or the next manual operator-initiated test).

**Reference:** D056 closure note. SQL-trace proof was the close-out test surrogate; this item upgrades it to a live observation requirement.

**GEO Optimizer scope extension (added 2026-05-17):** D074 now also tracks live-gate verification for all three GEO Optimizer phases:

- **Phase 1** (`~/agents/geo-optimizer/score.sh`, commit `0335838`): production single-slug scorer. Smoke-verified at Phase 1 ship; nothing further to verify here.
- **Phase 2** (ship.sh gate, commit `32b3ea3`): runs `score.sh` inline at deploy time when no fresh verdict exists. Verification: on first new approved slug post-Phase 2, ship.log should show a `geo-v1` score.sh invocation and PASS routes to deploy / FAIL routes to `needs_review_queue.txt`. Same shape as the editor-gate verification above.
- **Phase 3** (run-batch.sh writer-revision loop, commit `624d334`): GEO gate fires inside the `if [ "$audit_passed" = true ]` block after AuditKit passes. PASS → fall through to APPROVED + AUDITED. FAIL → write feedback at `${FEEDBACK}/${page}-r${round}.md`, mv back to drafts/, increment round. MAX_ROUNDS → audit_log `geo_escalated` + `notify.sh` Telegram alert. Hard error (exit 1) → log + fall through (do NOT block APPROVED). Verification: first organic FAIL on a real new pipeline slug should produce one `geo_fail` audit row per round, one feedback file per round, and (if all 3 rounds fail) one `geo_escalated` audit row + one Telegram message in operator's chat.

Phase 3 PASS path smoked at audit_log id=1252, auditor_verdicts id=8. FAIL path code-reviewed, mirrors AuditKit L1099-1140; awaits first organic fail on a real new pipeline slug.

---

### D055 — Site repo node_modules disappeared

**Status:** Open (deps reinstalled this session as part of build_verify fix)

**Problem:** `~/projects/asbestoshq-site/node_modules/` was present when the 31 guides were manually shipped earlier, but absent when ship-to-site tried autonomously (surfaced as `sh: next: command not found` after the PATH fix landed). Unknown what removed it — could have been a fresh clone, `git clean`, manual `rm`, or something else. Risk: if it disappears again, every cron ship fails until rediscovered.

**Fix options:**
- (a) accept and watch (deps reinstalled, move on)
- (b) add a one-time `[ -d node_modules ] || npm ci` self-heal check in `ship.sh` or `stage.sh` (NOT `build_verify.sh` — keep build_verify scoped)
- (c) treat `node_modules` as a known-precondition documented in ship-to-site README + check at agent startup

**Trigger to revisit:** If it disappears again, OR next ship-to-site polish session.

**Reference:** audit_log row 833 (`sh: next: command not found`); paired with D054 (same incident).

### D060 — 3 untracked production scripts (zero git history) — ✅ CLOSED 2026-05-17

**Status:** ✅ CLOSED 2026-05-17. Auto-closed by D066 hygiene audit. brain-autocommit.sh committed in `b76832d`; reader.py + analyzer.py committed in `6a547ce`. Audit row id=1145 (`9A3A7ABD-D427-40C1-9C94-074769567CA2`).

**Original status:** Open (surfaced 2026-05-16 during D054 recon)

**Problem:** Three production scripts run on cron but have never been `git add`-ed in `~/agents/`. All three return zero rows from `git log -- <path>` and `git status` shows `??`:
- `scripts/brain-autocommit.sh` (cron 23:55 daily)
- `tg-monitor/reader.py` (cron */5)
- `tg-monitor/analyzer.py` (cron 07:00 daily)

Pattern caught 4th time (prior: ship-to-site, assignment-drafter, config-synthesizer). Production scripts running silently with no version history is a recurring hygiene gap, making rollback and change-attribution impossible.

**Fix:** Commit each script in `~/agents/` with a descriptive message, verify presence in git log. Standalone hygiene pass, not bundled with feature work. Could fold into D051 if that session happens first.

**Trigger to revisit:** Next agent-hygiene session.

**Reference:** Surfaced during D054 cron-script PATH audit (this session). D054 audit_log closure row: `D79474F2-B88F-4B97-9510-BF93EA37ED65`.

### D063 — Asbestos run-batch.sh SITE_MAP grep latent bug (mirrors D-SSG-05)

**Status:** Open (surfaced 2026-05-17 during D-SSG-05 fix)

**Problem:** `~/projects/asbestos-contractors/content/run-batch.sh` at line ~269 uses the same `grep -E '^\/' "$SITE_MAP" | sed 's/ \[PLANNED\]//' | tr -d ' ' > "$VALID_LINKS"` pattern that was just fixed in SSG. Today `ASBESTOS_SITE_MAP.md` is a 2-line stub, so the grep correctly returns empty — bug doesn't manifest. The instant the asbestos SITE_MAP is filled in beyond stub state (especially if it adopts the same markdown-table format as SSG's), `VALID_LINKS` will silently come out empty and writers lose the valid-internal-links allowlist.

**Fix:** Pattern-copy the D-SSG-05 fix (commit `1096584` in `ssg-content`). Replace the line with the section-bounded, table-row-filtered, backtick-stripped pipeline:
```
sed -n '/^## Slug catalog/,/^## Forbidden link targets/p' "$SITE_MAP" \
  | grep -E '^\|' \
  | grep -oE '`/[a-z0-9/-]+/`' \
  | tr -d '`' > "$VALID_LINKS"
```
Adjust section-header names if asbestos's SITE_MAP picks different ones.

**Trigger to revisit:** When `ASBESTOS_SITE_MAP.md` is filled in beyond stub state.

**Reference:** D-SSG-05 fix at commit `1096584` (ssg-content). D-SSG-05 audit_log closure row: `41E6B47B-3199-433F-8F90-ADBE52826344`.

### D064 — `log_to_audit.sh` invocation hygiene — wrapper or schema check

**Status:** Open (surfaced 2026-05-17 during T2 closure-status audit)

**Problem:** `log_to_audit.sh` accepts six positional args (`ACTOR_TYPE ACTOR_ID ACTION TARGET PAYLOAD CORRELATION_ID`). Easy to malform by passing `key=value` strings positionally — the whole `key=value` literal lands in the wrong column with no error. Happened 3× in the 2026-05-17 session. The affected closure rows exist but are unfindable by standard queries like `WHERE action='deferred_closed'` because the `action` column literally contains `target=D054` etc. Substring search on `target` still finds them, but no caller writes queries that way.

Affected audit_log correlation IDs from 2026-05-17:
- `42098527-9BE9-4CCA-86B7-9001CE656A98` (intended: D045 closure)
- `D79474F2-B88F-4B97-9510-BF93EA37ED65` (intended: D054 closure)
- `41E6B47B-3199-433F-8F90-ADBE52826344` (intended: D-SSG-05 closure)

**Fix options:**
- (a) **Add arg-shape validation inside `log_to_audit.sh`** — reject `ACTOR_TYPE` containing `=`, or any positional arg containing `=` before the PAYLOAD slot. Cheap, prevents silent corruption fleet-wide. **Recommended minimum.**
- (b) **Provide a named-arg wrapper helper** (e.g., `log_to_audit_kv.sh actor=operator action=deferred_closed target=D054 payload='{...}'`) that parses `key=value` and forwards positionally. Most ergonomic but adds a second tool to keep in sync.
- (c) **Accept and rely on operator discipline.** Status quo. Will keep happening.

Do NOT retroactively edit the 3 malformed rows from this session — substring-findable is acceptable; retroactive edits risk worse drift.

**Trigger to revisit:** Next audit-log-touching session, OR when the first `WHERE action='deferred_closed'` query returns wrong results.

**Reference:** Surfaced during 2026-05-17 cleanup session. T2.5 commit. D044-redundancy audit_log row (correctly formed): `DFD1AF8B-7C6F-42CC-8DDD-4EE148C37F0F`.

### Provenance comment block on generated `page.tsx` — operator decision

**Status:** Decided 2026-05-16 — strip via stage.sh (D048).

**Background:** The page.tsx template carries a 24-line documentation comment block. Initially shipped with substitution; this session added the strip step so generated wrappers stay byte-identical to existing shipped pages. No further action needed unless operator wants to revisit.

### D066 — Systemic untracked-production-code pattern (4th instance) — ✅ CLOSED 2026-05-17

**Status:** ✅ CLOSED 2026-05-17. Audit row `F9D65187-374C-430C-95F3-D26886D26E8D` (audit_log id=1143).

**Closure note:** Executed 2026-05-17. 16 commits across 3 repos (~/agents/=12, asbestos=4, ssg-content=2). 50 untracked production files committed in 12 logical groups (A–L). 8 gitignore patterns landed. 6 scratch files deleted. 3 operator UNCLEAR items decided + executed (drafter_queue.txt gitignored, tg-monitor tests deleted, ssg .bak files deleted). One mid-flight HALT handled cleanly via Option 1 (2 follow-up commits for surfaced sub-gitignores + telegram/.env.example template + telegram/.venv ignore). Audit row 1142 malformed (D064 bit on closure call — 4 positional args instead of 5, JSON blob landed in target slot); corrected sibling row inserted at id=1143 with supersedes_malformed_row=1142 in payload. D064 priority bumped — wrapper fix lands in next hygiene cluster.

**Follow-up recon — ~/agents/ half (2026-05-19):** Read-only recon confirmed working tree clean (0 uncommitted files); HEAD at `1323040` (sister's D056 editor verdict gate); 2 unpushed commits both sister-chat editor work, handled by 23:50 `agents-autocommit` cron. 2026-05-17 audit headline ("15+ uncommitted files") swept by intervening commit discipline (D068 watchdog, D056 editor, D070 agents-vault backup). No dedicated audit session needed. Closure audit row: `E5C322E4-2D48-40EB-AC92-5FC6622EEED4`. Prior projects-half audit: `02E772CB-7FE7-4C39-A129-A460A4493D80`.

**Follow-up recon — ~/agents/ half (2026-05-24):** Re-audit confirms clean tree. `git ls-files --others --exclude-standard` → 0 files; `git diff --name-only` → 0; `git diff --cached --name-only` → 0. All 45,864 untracked files are properly covered by `.gitignore` (notably the D070 hardening block: `**/.env`, `**/state/`, `**/*.lock`, `**/state.json`, `**/workspace/`, `**/node_modules/`). HEAD at `23ccd52` (D033 market cron activation). Prior drift absorbed by `3631871 agents: auto-commit 2026-05-23`. No leakage of secrets/state through gitignore. ~/projects/ half left as-is (other chat owns that lane this session).

**Trigger:** Next hygiene-pass session.

**What:** Four distinct sessions this month have encountered production code in `~/agents/` that was running on the host but never `git add`ed. Each instance was surfaced incidentally during unrelated feature work; each required a surgical extraction or "commit pre-existing work first" detour before the actual task could proceed cleanly.

**Instances observed:**
1. Ship-to-site (pre-c1aa9c0 era) — scripts running in cron without git history (resolved organically).
2. **D060** — three untracked production scripts in `~/agents/` (still open, queued).
3. `dashboard/server.js` slash-commands + multi-round discuss + token-spend chart (uncommitted across two sessions; surfaced in c56209f and 60b2486; finally committed in `a7c2c71` 2026-05-17).
4. `lib/log_token_usage.sh` — the actual token_usage writer that every `ai-*.sh` wrapper depends on, untracked. Surfaced during F17/F18 cost-cap pre-flight 2026-05-17; committed as `7446717` in the same session.

**Suggested action:** One-time audit pass over `~/agents/`:
```bash
# Files on disk but not tracked
comm -23 \
  <(cd ~/agents && find . -type f \! -path './.git/*' \! -path '*/node_modules/*' \! -name '*.log' | sort) \
  <(cd ~/agents && git ls-files | sed 's|^|./|' | sort)
```
Triage each match: commit, gitignore, or delete. Then institute a process check (pre-cron-add lint? weekly cron of the above audit posting to Telegram?).

**Process gap hypothesis:** Operator + sister-chat CC sessions write production scripts directly into `~/agents/` (often via Telegram-driven session) without ever returning to `git add`. The next session inherits the file as background state, doesn't notice it's untracked, and ships features on top of it.

**Reference:** D060 (predecessor; consolidate or supersede if D066 audit takes the same scope).

### D067 — Recover SSG data-driven rewrite plan from chat history — ✅ CLOSED 2026-05-17

**Status:** ✅ CLOSED 2026-05-17. Brain commit `b1c4214`. Audit row `0C9C5E2D-E5FD-4EF1-9353-C475C42473C5`.

**Closure note:** Plan was authored in chat `5c03da96-ae1c-4431-851e-41a618741049` on 2026-05-16 (as `AITEAM_SSG_DataDriven_Rewrite_Plan_2026-05-16.md`) but never saved to disk — original lost. Reconstructed verbatim via `conversation_search` 2026-05-17 and landed as `~/brain/projects/aiteam/docs/AITEAM_SSG_DataDriven_Rewrite_Plan_2026-05-17.md` (375 lines, 16245 bytes). Spec-on-disk before SSG Lane B execution. Brain repo had pre-existing dirty state at close time (modified HANDOFF/LESSONS, 11 untracked context saves, 15 unpushed commits); D067 commit isolated to the recovered plan only by staging the exact path.

**Reference:** Plan file at `~/brain/projects/aiteam/docs/AITEAM_SSG_DataDriven_Rewrite_Plan_2026-05-17.md`. Recovery pattern (spec-recovered-from-chat) candidate for `LESSONS.md` next pass.

### D068 — Watchdog hygiene pass (3 fixes) — ✅ CLOSED 2026-05-17

**Status:** ✅ CLOSED 2026-05-17. Agents commits `5c7d85c` (FIX A), `19f44aa` (FIX B), `84808e2` (FIX C). Audit row `591EE19F-E8B2-4421-9660-C5AAFDE039C5`.

**Closure note:** Three hygiene nits surfaced during yesterday's watchdog tuning session (38ed525, 1053913, 26d3311) but were intentionally out of scope at the time. Closed in one session:

- **FIX A — `compute_threshold()` helper**: collapsed 4 inline `NOW - window_hours*3600 - grace_minutes*60` sites (3 probes + main loop) into one helper. Same arithmetic, byte-identical dry-run output. e1/e2 grace flip (grace=0+window=0 → drafter [missing]; grace=35+window=0 → drafter [healthy]) still passes.
- **FIX B — drop `_stale` qualifier from probe returns (option B2)**: `probe_logfile_mtime` and `probe_sqlite_row` previously echoed `mtime`/`mtime_stale` and `sqlite_row`/`sqlite_row_stale`; the main loop discarded the qualifier and re-evaluated freshness via threshold anyway. Probes now always echo `mtime` / `sqlite_row` (qualifier dropped). Per-probe `compute_threshold` call removed as vestigial — main loop owns the freshness decision. Probe signatures simplified (window_hours + grace_minutes args dropped). Output diff under healthy state: byte-identical. Stale-path test confirms action column now shows `mtime`/`sqlite_row` instead of `mtime_stale`/`sqlite_row_stale`; status decision unchanged. `probe_audit_log` untouched (always returned real action name).
- **FIX C — single-load state.json at tick start**: 7 actors × 2 fields × per-call `jq` = 14 jq subprocesses per tick → 1 jq invocation in `load_state_cache()` that populates `STATE_<actor>_<field>` shell vars via `@sh`-quoted eval. `state_get` public interface preserved; body rewritten to read from cache. Bash 3.2-safe (no assoc arrays). 3-run avg timing: pre-C 117ms → post-C 105ms (~10% / ~12ms saved; modest because state.json is only 1KB, but structural 14-forks → 1-fork win is real and will pay off on any future state.json growth). Corrupted-state.json gate test confirms FIX C is downstream of the gate (untouched).

Live tick id=1171 (2026-05-17 15:03:05) clean: healthy=6, missing=1, no transitions. All 3 commits independently revertable.

**Phantom SHA note:** Yesterday's context save named `1e90165` as the LESSONS.md doc commit. That SHA was not in `~/agents` — pre-flight grep was wrong-repo. Confirmed `1e90165 docs(lessons): audit_log column name + heartbeat-before-killswitch validation` exists in `~/brain`. Real SHA, real commit, wrong repo expectation in the prompt.

**Reference:** Build context yesterday's session (commits `88f8d7a`, `1053913`, `38ed525`, `26d3311` in `~/agents`).

### D065 — Add `gsc_submission_queue` INSERT hook to SSG `deploy_batch.sh`

**Status:** Deferred (Phase 2, 2026-05-17)

**Trigger:** When SSG ships its first batch — i.e. `~/agents/ship-to-site/config/ssg.yaml` flips to `enabled: true` AND `content/ssg/approved/guides/` becomes non-empty.

**What to do:** Pattern-copy the asbestos hook (commit `c56209f` introduced it, this commit added the `site` column). After the shipped-success branch in SSG's deploy_batch.sh, insert:

```bash
if [ "${site}" = "ssg" ]; then
  slug_esc="${slug//\'/\'\'}"
  sqlite3 "${STORE_ROOT}/aiteam.db" \
    "INSERT OR IGNORE INTO gsc_submission_queue (slug, url, site, published_at) VALUES ('${slug_esc}', '<ssg-live-base-url>${slug_esc}/', 'ssg', strftime('%Y-%m-%dT%H:%M:%fZ','now'));" \
    >/dev/null 2>&1 || true
fi
```

`site='ssg'` must be passed explicitly — the `DEFAULT 'asbestos'` on the column is a one-time safety net, not a fallback. Verify the SSG live base URL convention against `ssg.yaml` before hardcoding (asbestos got this wrong in spec literal; confirmed from yaml at build time).

**Reference:** This commit (multi-site upgrade) + commit `c56209f` (original asbestos hook + dashboard panel).

### D069 — friend-bot untracked production code (D066 pattern, 5th instance)

**Status:** Open

**Trigger:** Next `~/projects/` hygiene session, OR when friend-bot needs modification.

**Problem:** `~/projects/friend-bot/` is not a git repo. Contains live production code + runtime data with no version control — same pattern D066 closed for asbestos-contractors / asbestoshq-site / ssg-content. Surfaced by 2026-05-17 D066-projects-half recon (audit row `02E772CB-FE71-4C3D-A129-A460A4493D80`).

**Inventory at discovery (2026-05-17):**
- `bot.py` — 15K source
- `bot.db` — 57K runtime (modified 2026-05-17 00:27)
- `bot.log` — 22K runtime (modified 2026-05-17 00:27)
- `.env` — secrets
- `memory_prompt.txt`, `system_prompt.txt` — agent config
- `requirements.txt`

**Fix:** Two-step
- (a) `git init` + commit source/configs (`bot.py`, `*.txt`, `requirements.txt`)
- (b) `.gitignore` for `bot.db`, `bot.log`, `.env` BEFORE first commit

**Risk:** Bot is actively running (db + log modified within hours of discovery). Initialize git carefully — don't commit secrets or runtime data.

**Reference:** D066 (untracked-code hygiene audit, 2026-05-17, brain commit `61647e5`). 5th confirmed instance of the same systemic pattern.

### D070 — `~/agents/` git remote upstream not configured — ✅ CLOSED 2026-05-17

**Status:** ✅ CLOSED 2026-05-17. Audit row `FC8F68E8-7082-4648-8ACF-2501F88611FC`.

**Closure note:** Private GitHub backup landed for `~/agents/`. Mirror of brain-vault pattern.

**What landed:**
- Private repo: `github.com/mdp280028-ui/agents-vault` (created manually via web UI — `gh` CLI not installed)
- SSH auth via existing `id_ed25519` (brain-vault key)
- Full history pushed; HEAD SHA `2ee93487e2ecdaa72b1f10104e7749ef4944a305`
- Upstream: `branch.main.remote=origin`, `branch.main.merge=refs/heads/main`
- Local↔remote SHA match verified post-push
- `.gitignore` hardened pre-push (commit `7b8c0d5`): added `.env`, `.env.*`, `**/.env`, `**/*.lock`, `**/state.json`, `**/state/`, `/tmp/`; exceptions for `**/.env.example` + `**/.gitkeep`
- Daily 23:50 cron installed: `agents-autocommit.sh` — staggered 5 min before `brain-autocommit` at 23:55

**Secrets audit (full history, 64 commits):**
- 205 token/key/password/bearer matches → all false positives (`token_usage` table refs, `BOT_TOKEN` env-var reads, never values)
- 133 high-entropy strings → all false positives (paths, comment dividers)
- 0 cloud-provider key patterns
- Only `telegram/.env.example` committed (intentional template, "NEVER commit" comment)

**Verification gap:** Repo visibility verified by operator browser eyeball, not via API. See D071.

**Sister-chat coexistence:** During D070 execution, sister landed `6895dcc feat(editor): score.sh production runner` at 15:25. Autocommit test fire at 15:26 pushed both separately, no bundling.

**Reference:** D066 `~/agents/` half recon, 2026-05-17 (audit row `58839FBF-6ADB-436B-95B8-B0CEEAB8A4B7`).

### D071 — Install `gh` CLI for GitHub API operations

**Status:** Open

**Trigger:** Next time repo creation or visibility verification is needed, OR opportunistically during a low-priority hygiene session.

**Problem:** `gh` CLI is not installed on the Mac Mini. D070 hit this — repo had to be created via web UI and visibility verified by browser eyeball instead of API call. Workable for one repo, but adds operator-touch and verification gap to any future repo work.

**Concrete consequences seen 2026-05-17 during D070:**
- `gh repo create` not available → operator manually created `agents-vault` via web UI
- `gh repo view --json visibility,isPrivate` not available → no API confirmation that visibility was actually private
- Verification fell back to operator browser eyeball

**Fix:**
```bash
brew install gh
gh auth login
```
(Interactive flow — operator drives.)

**Cost:** ~30 sec install + ~2 min auth flow. One time.

**Use cases unlocked:**
- Programmatic private-status verification (close D070's verification gap retroactively)
- D069 friend-bot fix can create its own private repo via `gh repo create`
- Any future repo (third project, archive snapshots, agent fleet split, etc.) skips web UI

**Risk:** Adds one more tool to the system. Mitigation: `gh` is widely used, well-maintained, and brew-installable. Same risk profile as having git itself.

**Reference:** D070 closure note (verification gap).

---

### D075 — Opportunity Scout Agent (business-idea discovery, separate from Agent A) — ✅ BUILT 2026-12-11 (OPP-SCOUT-1)

**Status:** Built and scheduled 2026-12-11 on Mark's instruction (OPP-SCOUT-1 plus the "agent operators" amendment). `~/agents` commit `83ce53c`. Runs Mon/Wed/Fri 03:10. Build report: `docs/AITEAM_Opportunity_Scout_Build_Report.md`.

**What was built differs from the design below** (the rulings in OPP-SCOUT-1 replaced it):
- Three separate Opus sessions per run: FIND (web research) → CHECK+SCORE (reopens every link) → LOAD+RENDER (Python). No Reddit/HN pollers, no Sonnet rubric.
- Ledger is `opp_ideas` / `opp_evidence` / `opp_runs` / `opp_seed_imports` in `~/store/aiteam.db`, not a separate `opportunities.db`.
- Nothing is filtered for scoring low and there is no fit bonus or coverage check against existing sites: the research step is told nothing about the operator.
- Output is one ranked file, `opportunities/AITEAM_Opportunity_Ideas_Ranked.md`, plus one Telegram message per run. Pick with `~/agents/opportunity-scout/pick.sh ID`.
- First numbers: 35 ideas imported from three old docs, 25 new ideas from the first Monday run (13 min, Max-sub value $3.19).

**Left open** (see the report, "Left open"): timeout-killed sessions report no tokens; `workspace/runs/` is never pruned; Indie Hackers and Acquire block fetches.

**Original entry (kept for the record; status was "Deferred. Trigger: Agent A ships and burns ~1 week clean."):**

**Distinct from Agent A:**
- Agent A makes asbestoshq.com better → output is *slugs* fed weekly into drafter_queue.txt.
- D075 finds the *next business* → output is *opportunity briefs* fed monthly into operator portfolio decisions.
- Different reviewers in operator's head, different files, different mission-bar relationship. Cramming both into one agent produces a worse version of each.

**Scope:**
- Discovers business opportunities, low-competition niches, and market gaps the AITEAM fleet could profitably run.
- Sources (v1):
  - Reddit business subs: r/Entrepreneur, r/SideProject, r/smallbusiness, r/SaaS, r/passive_income
  - Hacker News (clean Firebase API)
  - Rotating Google searches against operator-curated seed prompts ("low competition affiliate niches 2026", "boring SaaS ideas making money", "AI agent business opportunities", etc.)
- Sources (v1.1, deferred): IndieHackers, ProductHunt — scrapable but fragile, defer until v1 stabilises.

**Output:**
- Written opportunity briefs to ~/brain/projects/aiteam/opportunities/ (NOT drafter_queue.txt — these are business ideas, not slugs).
- Weekly or bi-weekly Telegram digest with top 3-5 opportunities scored against AITEAM's mission bar: $200/mo passive · agent-runnable · low operator-touch.

**Approval pattern:**
- Different cadence than Agent A's per-slug approval.
- Operator reviews briefs and decides "build a site/agent around this?" Monthly-ish, portfolio-level.
- No drafter_queue.txt integration. Approval = operator manually spawns a new agent-build session.

**Architectural notes for the future build:**
- Google search rotation: seed-prompt YAML the operator edits without touching code (mirror tg-monitor/config.yaml pattern).
- Opportunity scoring rubric:
  ```
  revenue_potential × agent_runnability × low_competition × low_launch_time
  ```
  Sonnet emits the four factors + a weighted total per opportunity. `agent_runnability` is the hard constraint — heavily penalize opportunities requiring human sales, onboarding, or ongoing service delivery. AITEAM is fleet-runnable or it's not on the list.
- Coverage check: integrate with `internal_link_inventory` (and any future site inventories) to avoid proposing niches the fleet already covers.
- Hacker News API: Firebase, no key required, simple — start here.
- IndieHackers + ProductHunt: HTML scraping, fragile selectors — defer.
- `softwareengineering.stackexchange.com` and `workplace.stackexchange.com` have business-pain language — flag as v1.1 source candidates alongside IndieHackers/ProductHunt.
- Random-Google-search piece: fire seed prompts against Google search results (via scrape or paid API), Sonnet-extract opportunity signals from titles + snippets. Cheap and interesting.
- Storage: own SQLite DB (`~/agents/opportunity-scout/opportunities.db`), not `aiteam.db` (matches Agent A's "chatty raw data stays local" pattern).

**Estimated build:** 6-8h CC.

**Dependencies:** Agent A pattern (poll.sh fan-out, polymorphic `source_posts` table, Haiku triage → Sonnet extract → weekly Telegram digest, `/approve` Telegram handler) — D075 reuses that template, just swapping the sources and the output format (briefs vs slugs).

---

### D076 — GEO score variance threshold review

**Status:** Open (surfaced 2026-05-17 at GEO Phase 3 close-out)

**Problem:** GEO Optimizer composite scores show meaningful LLM nondeterminism on the same input. Two PASS smokes on `white-asbestos-vs-blue-asbestos.json` (verdict ids 7 and 8, ~52 hours apart) produced composites 3.88 and 3.62 respectively. Threshold is 3.0, so both passed, but the gap to the threshold (0.62) is thinner than the inter-run variance (0.26). Axis-level variance was also material: tables 1 → 3, capsule 5 → 4, citations 5 → 4. A borderline-quality slug with a true composite near 3.0 could swing from PASS to FAIL across runs purely from LLM noise, with no underlying content change.

**Risk surface:** Phase 3 writer-revision loop (commit `624d334`) bounces drafts back to drafts/ on FAIL. A noise-induced FAIL on a 3.0-borderline slug would burn an extra writer round (~$0.50 of Sonnet) and produce churn-feedback that does not reflect real content gaps. Worst case: 3 noisy rounds escalate the slug to needs-review when content was actually fine.

**Fix options (not yet decided):**
- (a) Lower threshold from 3.0 to a value that puts current burn-in composites comfortably above noise floor (e.g., 2.8). Cheap, blunt.
- (b) Score each slug N=3 times and use the median composite. Costs 3x but eliminates single-call noise. Pairs with prompt caching to keep cost reasonable.
- (c) Raise per-axis floors instead of the composite (e.g., require no axis below 2). Better aligns with the "tables=1 means real structural gap" intuition.
- (d) Calibrate empirically: run all ~30 currently-approved guides through score.sh twice, compute per-slug variance distribution, set threshold at the 5th percentile of composites minus 2-sigma of variance.

**Trigger to revisit:** After 4-slug burn-in distribution data exists (same trigger as the existing editor-gate threshold-tune item bundled in D074). Bundle the burn-in for both gates so we get the variance distributions in one pass.

**Reference:** Phase 3 close-out commit `624d334`. Verdict rows id=7 (composite 3.88) and id=8 (composite 3.62) in `auditor_verdicts`.

---

### D077 — CLAUDE.md em-dash rule vs repo precedent

**Status:** Open (surfaced 2026-05-17 at GEO Phase 3 close-out sign-off)

**Problem:** `CLAUDE.md` rule #5 reads "Never use em dashes (—) anywhere. Not in content, metadata, comments, or alt text. Operator flags em dashes as AI-generated. Use periods, commas, or restructure." Recent commit bodies in the asbestos repo contain em dashes:
- `7166c7b` (chore: D062 vestigial WRITER_MODEL/AUDITOR_MODEL indirection)
- `4ea5242` (fix: D061 ai-do.sh routing)
- `624d334` (feat: GEO Optimizer Phase 3, this session)

CC has been generating commit messages with em dashes despite the rule. The rule reads as absolute ("anywhere") but the framing ("flags em dashes as AI-generated") suggests the intent is content-facing copy where AI-detection matters, not git plumbing the operator authors privately.

**Two-way decision:**
- (a) Tighten the rule to be literal: scrub em dashes from all commit messages going forward, optionally amend recent commits to match. CC's default behavior would change accordingly.
- (b) Soften the rule scope: explicitly exempt commit messages, code comments, and other non-public artifacts. Rewrite rule #5 in CLAUDE.md to scope it to content (guide JSONs, site copy, metadata in shipped pages, alt text).

Operator decision needed; either is defensible. Recommend (b) for ergonomics (em dashes in commit prose are useful and never reach the AI-detection surface), but (a) is the safer interpretation of the current literal text.

**Trigger to revisit:** Next CLAUDE.md-touching hygiene session, or first time an external reader (rather than the operator) sees a repo commit message.

**Reference:** CLAUDE.md `DO NOT (Read This First)` rule #5. Commits `7166c7b`, `4ea5242`, `624d334`.

---

### D078 — Sonnet cost in research-opportunity digest archive header

**Status:** Deferred from research-opportunity v1 markdown-log build (2026-05-17).

**Problem:** The brain-tracked digest archive header (`~/brain/projects/aiteam/research-opportunity/digests/<date>.md`) renders all v1 fields cleanly except `Sonnet cost`, which displays `—` as a placeholder. The token + cost data exists in `~/store/aiteam.db.token_usage` but requires a per-week join filtered by `agent_id LIKE 'research-opportunity%'`. Build deferred to avoid scope creep on v1.

**Fix:** In `digest.sh`, after computing `posts_scanned`, add a parallel query against `aiteam.db.token_usage` to sum `sonnet_tokens` + `estimated_cost_usd` for the last 7 days filtered to the agent. Populate the `digest_log.sonnet_tokens` and `digest_log.estimated_cost_usd` columns (currently NULL). Header reads from `digest_log`, not from re-query at archive-write time.

**Trigger:** Bundle with the next task that touches `digest.sh` or that needs token_usage join logic elsewhere (likely a dashboard week-summary view). Cheap to add — ~30 min of CC work.

**Reference:** Pre-flight §5 Gap-2 in the markdown-log build session.

---

### D079 — Haiku CLI overhead ($0.025/call) propagation to fleet cost projections

**Status:** Deferred from research-opportunity Session 2 build (2026-05-17).

**Problem:** Session 2 cost $3.83 across ~149 Haiku triage calls = $0.026/call. Raw-token arithmetic (~700-token prompt × $0.80/M input + ~50-token output × $4.00/M = ~$0.001/call) predicts 30x lower. The gap is the `claude -p --model haiku` agent-loop wrapper: system prompt, CLAUDE.md context, tools loaded per invocation. Every Haiku-using agent in the fleet (research-opportunity, tg-monitor analyzer, librarian if/when) is mis-budgeted if planning from raw token rates alone.

**Fix:** Either (a) re-budget projections for all Haiku-using agents using $0.025/call as the floor, or (b) bypass `claude -p` for triage workloads and call the anthropic SDK directly (~30x cost reduction at the price of losing CLAUDE.md context + tool access per call — fine for stateless triage). Option (b) is the bigger ROI but is also a fleet-wide refactor.

**Trigger:** Next budget-planning session or first agent that scales triage past ~300 rows/day (where the cost differential becomes the dominant operational expense).

**Reference:** Session 2 ctx save 2026-05-17_1921, LESSONS.md "Haiku CLI overhead" entry.

---

### D080 — YouTube triage threshold tune-up (raise to 0.85 if false-positive volume becomes annoying)

**Status:** Deferred from research-opportunity Session 2 build (2026-05-17).

**Problem:** Haiku-4.5 has a persistent topic-context-leakage bias for YouTube comments. Praise comments ("Great video!", "Brilliant work") consistently score 0.70-0.80 when the parent video happens to be asbestos-related. Tightening the triage prompt (CRITICAL RULE + worked examples + stricter scoring guide) reduced but did NOT eliminate the bias — appears to be a deep-model preference Haiku-4.5 will not override via prompt-only fixes. Mitigation in v1: Sonnet extract acts as a reliable second gate and correctly downscores praise to `asbestos_relevance_score=0.10`. Digest ranking by `score × coverage_weight` buries the false positives at the bottom.

**Fix (one-line):** In `~/agents/research-opportunity/extract.sh`, add a per-source threshold lookup. For `source='youtube'`, use `youtube_relevance_threshold` from `config.yaml` (default 0.85). For other sources, keep the existing 0.5. The 0.85 band cuts virtually all praise hallucinations while preserving the 6-8 genuine pain comments per 50 that scored 0.85+ during smoke. Add the config key with a default in `config.yaml` and have extract.sh fall back to `triage.haiku_relevance_threshold` if the new key is absent (backwards-compatible).

**Trigger:** After 2-3 weekly digests (2026-05-25, 2026-06-01, 2026-06-08), if operator notices >2 obviously-praise items in any single digest. Until then, the system self-corrects via Sonnet extract; no urgent fix needed.

**Reference:** Session 2 ctx save 2026-05-17_1921, LESSONS.md "Haiku-4.5 topic-context-leakage" entry. Smoke-test data showing the 0.70-0.80 false-positive cluster: `sqlite3 ~/agents/research-opportunity/pain_points.db "SELECT printf('%.2f', haiku_relevance_score), substr(body_truncated,1,80) FROM source_posts WHERE source='youtube' AND haiku_relevance_score >= 0.65 ORDER BY haiku_relevance_score DESC LIMIT 15;"`

---

### D081 — `deploy_batch.log` 0-byte canary check after first SSG ship

**Status:** Deferred from SSG Lane C Pass 1 recon (2026-05-23).

**Problem:** `~/agents/ship-to-site/deploy_batch.log` is 0 bytes and last-modified `2026-05-16 23:00` — the moment the cron's `>>` redirect first created it. No `audit_log` rows for `actor_id='deploy_batch'` exist either. Either the `0 23 * * *` cron is not actually invoking the script, or the script exits silently on empty queues without writing any output (stdout, stderr, or audit row). Asbestos hasn't had a non-empty queue since the throttle landed, so the question hasn't surfaced.

**Fix:** After SSG Pass 2 ships its first slug via `deploy_batch.sh`, verify `~/agents/ship-to-site/deploy_batch.log` receives output. If the log is still empty post-deploy, investigate cron invocation:
- `crontab -l | grep deploy_batch` — confirm the line is present and uncommented
- Wrap the cron in `(set -x; bash deploy_batch.sh; echo exit=$?) >> deploy_batch.log 2>&1` temporarily to capture invocation evidence
- Audit `deploy_batch.sh` early-exit paths — should at minimum write an `audit_log` row for "deploy_batch_started" before any conditional exit

**Trigger:** After SSG Pass 2 ships its first slug.

**Reference:** SSG Lane C Pass 1 session 2026-05-23. Hook itself verified structurally correct (deploy_batch.sh:73-97); concern is whether the wrapping cron + log redirect chain works at all.

---

### D082 — `ship.sh` pushes commit to remote before detecting build failure

**Status:** Deferred from SSG Lane C Pass 1 recon (2026-05-23). Out of scope for Lane C.

**Problem:** 2026-05-17 incident: ship of asbestos slug `white-asbestos-vs-blue-asbestos`. Commit `3e608a5` was pushed to `mdp280028-ui/asbestoshq-site` `main`, then the local build failed (`[ship] white-asbestos-vs-blue-asbestos: build failed; rolling back`), then local rollback fired and removed the staged files. The local working tree was clean. **But the remote commit stayed.** The slug landed in `needs_review_queue.txt` and ship.sh kept skipping it on subsequent ticks (10× `[skip] ... in needs_review_queue` in ship.log), but the bad commit on `main` was never reverted.

**Fix:** Either of:
- (a) Reorder `ship.sh` to validate the local build BEFORE pushing — fail fast without touching the remote.
- (b) Extend the rollback path: if the local rollback fires after a push has happened, also push a revert commit to undo the bad commit on the remote.

(a) is simpler and matches what a careful operator would do manually. (b) is more robust against build-passes-then-CI-fails scenarios.

**Trigger:** Future `ship.sh` hardening session. Not blocking Lane C (the SSG gsc-INSERT hook fires only on successful ship; failed/rolled-back ships don't reach the INSERT).

**Reference:** SSG Lane C Pass 1 session 2026-05-23. Incident evidence in `~/agents/ship-to-site/state/shipped.log` line 1 (CI status `timeout`) and `~/agents/ship-to-site/ship.log` (build failure + rollback messages, then 10× needs_review_queue skips).

---

### D083 — SSG-fy `propose_backlinks.sh` + `keyword-registry update_registry.py` — 🟡 PARTIAL

**Status:** 🟡 PARTIAL (2026-05-24). Internal-link SSG-fy v2 landed the `propose_backlinks.sh` half; the other two sub-parts remain open.
- ✅ `propose_backlinks.sh` SSG-fy DONE (commit `934dc76` — `--site` arg, site-filtered candidate set; build_inventory.sh + audit_links.sh + new site_lib.sh also made site-aware in the same pass).
- 🟡 `keyword-registry/lib/update_registry.py` SSG `category/slug` handling — OPEN, out of scope this session.
- 🟡 `deploy_batch.sh` SSG-branch wiring of both follow-ons — OPEN, gated on SSG first batch (= deferred "item 7 / SSG re-ship path", see 2026-05-24 context save). Wiring it before SSG ships is solving an imaginary problem.

**Original status:** Deferred from SSG Lane C Pass 1 wire-up (2026-05-23).

**Problem:** The asbestos-new branch in `~/agents/ship-to-site/deploy_batch.sh` (lines 89–97) fires two follow-ons after the gsc INSERT:
- `~/agents/internal-link/propose_backlinks.sh ${slug}` — Sonnet proposes 3-5 backlinks pointing AT the newly-shipped slug. Asbestos-only; no SSG slug-aware version exists.
- `~/agents/keyword-registry/lib/update_registry.py shipped ${slug}` — hybrid source-of-truth write-through. May not handle SSG's `category/slug` slug shape correctly (was built when only asbestos's flat slugs existed).

The SSG branch added in commit `d3025ae` (Pass 1) deliberately omits both. The gsc INSERT alone is sufficient to make the first SSG slug visible to GSC; the internal-link and keyword-registry write-throughs are nice-to-haves that build coverage over time.

**Fix:** Either of:
- (a) Make `propose_backlinks.sh` and `update_registry.py` site-aware so they accept `--site ssg` (or detect site from the slug shape) and behave correctly. Then add the same two calls to the SSG branch in `deploy_batch.sh`.
- (b) Build SSG-flavored equivalents (`propose_backlinks_ssg.sh`, `update_registry_ssg.py`) if the asbestos versions are too entangled with asbestos-specific data/conventions to retrofit.

(a) is preferable — single source of truth, less drift.

**Trigger:** When SSG has shipped 5+ slugs via `deploy_batch.sh` and the internal-link / keyword-registry coverage debt starts mattering. Symptoms: SSG articles lack inbound internal links (hurts SEO crawl depth), keyword_registry_ssg.md's "live" matches don't reflect new shipped slugs.

**Reference:** SSG Lane C Pass 1 session 2026-05-23, commit `d3025ae`. Until then, SSG ships without internal-link suggestions and without registry write-through. Acceptable for the first batch — they can be backfilled by running the agents manually against shipped slugs once both are SSG-aware.

---

### D084 — `keyword_research.md` top-30-by-SV cutoff misses high-CPC vendor-review opportunities

**Status:** Deferred from SSG Lane C Pass 2 file authoring (2026-05-23).

**Problem:** `~/projects/ssg-content/content/ssg/keyword_research.md` (commit `ef32bc3` in ssg-content) ranks keywords per cluster by search volume and cuts at the top 30 per cluster. The SV-only cutoff systematically excludes high-CPC/low-SV vendor-review keywords like `moneypenny reviews` (SV=150, **CPC=$95** — the highest-CPC SSG-direct keyword surfaced across 6 Ahrefs rounds per `SMART_Master_Research_Report_2026-05-17_consolidated.md`). The drafter for `assignment-batch-001.md` (moneypenny-review page) had to source the primary keyword from the SMART report directly because `keyword_research.md` didn't carry it.

The same gap applies to other promising vendor-review keywords below the SV=200 cutoff: `answerconnect pricing` ($25 CPC, SV=200 — just at the threshold), `voicenation reviews` ($30 CPC, SV=150), `patlive reviews` ($12 CPC, SV=100), `abby connect reviews` ($10 CPC, SV=100), and likely 10–15 more across the 3 SSG clusters.

**Fix:** Add a second per-cluster section to `keyword_research.md`:

```markdown
## Cluster N — [name] sub-threshold high-CPC keywords

| Keyword | SV | KD | CPC | Intent | Status | Live slug |
```

Filter rule: include any keyword where CPC ≥ $30 OR (CPC ≥ $10 AND keyword maps to a known affiliate-enrolled vendor). Cap at 15 per cluster to avoid noise. Pull from `keyword_registry_ssg.md` (full file, not just top-30). Sub-threshold table goes after the main top-30 table per cluster, with a header note explaining the filter rationale.

**Trigger:** After first batch of vendor-review articles ships (assignment-batch-001 + 002) and operator wants visibility into what other high-CPC/low-SV opportunities exist for batch 003+. Or sooner if a research-opportunity scan surfaces a sub-threshold keyword that should have been on the drafter's radar.

**Reference:** SSG Lane C Pass 2 session 2026-05-23. File 4 (`assignment-batch-001.md`) flagged the gap when the moneypenny primary keyword had to be sourced from outside `keyword_research.md`. `SMART_Master_Research_Report` §7 (SSG-Direct Fit table) lists 24 sub-threshold keywords that map to existing or proposed SSG pages — that's the upstream source for the next rebuild.

---

### D085 — Cross-link backfill after first vendor-review batch ships

**Status:** Deferred from SSG Lane C Pass 2 file authoring (2026-05-23).

**Problem:** The 4 vendor-review pages drafted in `assignment-batch-001.md` + `assignment-batch-002.md` (moneypenny-review, answerconnect-review, smith-ai-review, voicenation-vs-patlive) will link OUTBOUND to the 5 existing answering-services framework pages, but the 5 existing pages do NOT yet link INBOUND to the new vendor reviews. Vendor-review pages benefit most from inbound internal links from category framework pages — that's how the framework's authority gets distributed to the vendor pages, and how a reader on the framework page discovers the vendor-specific deep dives.

**Fix:** After batch 001+002 ship and the 4 vendor pages are live, edit the 5 existing answering-services JSONs at `~/projects/smartsourceguide/data/guides/answering-services/` to add inbound links:

| Existing slug | Add inbound link to |
|---|---|
| `best-answering-services` | All 4 new vendor pages (this is the framework page; should link to every vendor review under it) |
| `best-ai-answering-service` | `smith-ai-review` (Smith.ai is the leading AI hybrid vendor) |
| `best-answering-service-law-firm` | `moneypenny-review` (premium dedicated-team for high-touch firms) + `answerconnect-review` if legal coverage is strong |
| `answering-service-pricing` | `moneypenny-review` + `answerconnect-review` + `smith-ai-review` (each as concrete pricing-tier example) |
| `best-bilingual-answering-service` | `answerconnect-review` (AnswerConnect's bilingual-as-standard differentiation) |

Mechanics: each addition is a 1-line `body` block edit in the JSON (markdown link inserted into an existing paragraph). Total: ~12–15 link insertions across 5 JSONs. Estimate ~30 min sed-driven backfill + visual diff per article + per-article commit per the Phase 2 zero-visual-diff convention.

**Trigger:** After batch 001+002 articles ship to production (i.e., after `~/agents/ship-to-site/config/ssg.yaml` flips to `enabled: true`, Pass 2 vendor JSONs land in `content/ssg/approved/guides/`, and `ship.sh` propagates them to the site repo).

**Reference:** SSG Lane C Pass 2 session 2026-05-23, flagged in `content/ssg/assignment-batch-002.md` drafter checklist (last bullet).

---

### D086 — ssg-content git remote needs manual creation (gh CLI unavailable)

**Status:** Open. Surfaced during SSG Lane C Pass 2 close-out (2026-05-23).

**Problem:** `~/projects/ssg-content/` has 768 lines of new Pass 2 content (5 commits: `ef32bc3`, `3b0ac75`, `1a89e11`, `2d3c2da`, `8742be1`) committed locally with no git remote configured. Attempted `gh repo create mdp280028-ui/ssg-content --private --source=. --remote=origin --push` failed because `gh` CLI is not installed (see open D071 — install gh CLI). The 768 lines are single-disk-loss-away from being unrecoverable.

This was partially in scope for closed D066 (untracked-production-code pattern) but the D066 closure session only committed files locally — remote configuration for ssg-content was not in scope at that time. Operator suggested in 2026-05-23 Pass 2 close-out instructions that D066's status be mutated, but D066 is closed; new D-item created to keep concerns separate and avoid reopening a closed-and-documented item.

**Fix (operator path, since gh unavailable):**
1. Operator creates `mdp280028-ui/ssg-content` (private) on github.com manually via web UI.
2. Then locally:
   ```bash
   cd ~/projects/ssg-content
   git remote add origin git@github.com:mdp280028-ui/ssg-content.git
   git push -u origin main
   ```
3. Verify with `git remote -v` + `git log origin/main..HEAD` (should be 0).

**Fix (gh-CLI path, once D071 closes):**
```bash
cd ~/projects/ssg-content
gh repo create mdp280028-ui/ssg-content --private --source=. --remote=origin --push
```

**Trigger:** Before any Pass 3 drafter activation. Currently the Pass 2 content (keyword_research, approved-index, authority-links, 2 batch files) is the drafter's only source of operating instructions; losing it would invalidate the entire pipeline.

**Reference:** Predecessor D066 (closed 2026-05-17, ssg-content local commits only; remote not in scope). Related open D071 (install gh CLI). SSG Lane C Pass 2 close-out session 2026-05-23.

---

### D087 — idea-agent v1 build follow-ups (umbrella)

**Status:** Open (initial build 2026-05-23). Umbrella tracking item for `~/agents/idea-agent/` post-v1 work.

**Why not D084:** Pre-flight on 2026-05-23 read DEFERRED.md and reserved D084. Between pre-flight and commit time, a sister-chat SSG Lane C session added D084, D085, D086 to DEFERRED.md. D087 is the next free number; no functional collision.

**What landed in v1 (idea-agent build, 2026-05-23, audit row TBD on commit):**
- 7-phase weekly chain: `diagnose → zombie_check → scan → google_search → synthesize → publish → calibrate`
- 3 new tables in `~/store/aiteam.db`: `idea_proposals`, `idea_calibration`, `zombie_resurface_log`
- Cron: `10 7 * * *` Daily 07:10 PT (switched from weekly 2026-05-24, commit 6192499)
- Smoke: 5 ideas inserted (first-run cap), Track B dominant, all forbidden-phrase / 5-test gates passing per re-smoke `E172FE3D-9F61-49A9-838F-38982D5AEA4D`

**v1.1 — burn-in follow-ups (revisit after 4+ weekly runs):**

- **Monthly Opus self-critique pass.** Opus reviews 4 weeks of `idea_proposals` (built vs deferred vs rejected vs ignored), spots gate calibration drift (too strict / too loose), surfaces patterns in operator_notes if populated. Output: a one-page calibration report to `~/brain/projects/aiteam/ideas/calibration_<YYYY-MM>.md`. Defer until 4+ weekly runs exist so there's signal to critique.
- **Operator-action feedback mechanism.** Today operator marks `idea_proposals.operator_action` by direct SQLite update. Minimum-viable v1.1: `/idea_mark <id> <built|deferred|rejected|ignored> [notes]` Telegram handler that wraps the UPDATE. Bigger build: a dashboard panel showing pending ideas with one-click action buttons.
- **Expand scan.sh to more sources.** Current 4 sources (HN, r/LocalLLaMA, Ahrefs blog, Anthropic news). After 4-week burn-in, evaluate hit rate per source — drop dead sources, add IndieHackers / Stack Overflow blog / others operator suggests.
- **5th scan source choice (placeholder).** Phase 4 prompt said "one feed of operator's choice — placeholder." Operator picks the 5th source when v1.1 begins.

**v1.2 — features deferred from Addendum 2 (revisit when revenue ≥ $0 or 4+ weeks of data):**

- **Prediction + 30-day check-in.** Synthesize records a predicted outcome per idea; calibrate or a new agent re-checks 30 days later: did the operator build it? did the predicted impact land? Calibrates the agent's lift estimates against reality.
- **Competitor failure mining.** Periodic scan of competitor sites (asbestos, smartsourceguide vertical, etc.) for things their pipelines miss — proposed as ideas to fill the gap. Defer until v1 has run; otherwise risks padding output.
- **AITEAM-chat-only Telegram mining.** Scan operator-CC Telegram conversations for recurring frustrations or "I wish the agent did X" statements, surface as ideas. Privacy-sensitive — operator opt-in.
- **Revenue plumbing.** Diagnose query (k) currently hardcodes `revenue_usd: 0`. When revenue exists, add a `revenue` table or query an external source (Stripe, Adsense API) and have diagnose.sh read real numbers. Mission-bar leverage scoring becomes much sharper.
- **Case study research.** Read indie-hacker / Anthropic case studies, distill applicable patterns into idea form. Different from `research-opportunity` (which is pain-point → slugs) — this is "what did someone else build that we could copy."
- **$100/mo gap analysis monthly pass.** Once revenue ≠ 0, monthly Opus pass: "we are at $X/mo, what's the cheapest path to $100 more." Distinct from weekly system-improvement ideas.
- **Commitment audit.** Quarterly pass over `idea_proposals` where `operator_action='built'` — was it actually built? Did the audit_log show the work landing? Catches "I marked it built but never started" drift.

**v1 known issues to track (or close when fixed):**

- First end-to-end smoke (correlation `CF319E5E-…`, audit rows 2564-2583) recorded `idea_scan_complete` with `proposed_count=0` due to two bugs caught + fixed mid-build: (1) `synthesize.sh` Python parser printed to stdout instead of `sys.argv[2]` file path; (2) `google_search.sh` jq filter had `\"\"` escape that broke parsing, defaulting all relevance scores to 3. Re-smoke (correlation `E172FE3D-…`, audit rows 2590-2598) confirmed both fixes work end-to-end. Historical artifact; no rollback needed.
- Telegram message_id not captured in `weekly_published` payload (notify.sh doesn't return it). Minor v1.1 nicety if operator wants to thread digests.
- Anthropic news source uses HTML scraping (no public RSS). Selector may break if Anthropic restructures the news page; mitigation is the per-source error handling that wraps `__fetch_error__` items as non-fatal.

**Trigger to revisit:** After 2 weeks of daily runs (~2026-06-07), gated on operator marking `operator_action` so build_rate stops being 0, OR when the agent's output stops being useful, whichever comes first.

**Calibration semantics under daily cadence (added 2026-05-24):** `week_of` accumulates 7x faster; `calibrate.sh` now runs daily against same-week data. Duplicate per-week rows observed in `idea_calibration` (2x `2026-W21`). Revisit row-uniqueness if it confuses analysis.

**Reference:** Initial build 2026-05-23 in this session. Commits: `~/agents/idea-agent/` (one atomic) + `~/agents/lib/migrations/2026-05-23_idea_*.sql` (separate). Smoke audit rows 2559-2598. Cadence switch: commit `6192499`.

---

### D088 — `/model` slash-command grid follow-ups

**Status:** Open (initial build 2026-05-23). Tracking item for the Telegram `/model` per-agent override.

**What landed in v1:**
- `model_overrides` table + `~/agents/lib/resolve_model.sh`
- `AI_DO_MODEL_OVERRIDE` env hook in `~/agents/lib/ai-do.sh` (matches existing `AI_DO_SKIP_PERMISSIONS` / `AGENT_MAX_TURNS_OVERRIDE` pattern; backward-compatible default sonnet)
- `/model` slash-command grid + 15 setter commands (5 agents × 3 actions) in `~/agents/telegram/bot.js`
- 5 picker-eligible agents wired: `orchestrator_morning_brief`, `orchestrator_weekly_review`, `editor`, `briefer`, `idea-agent-synth`
- Cost warning on `_opus` selections (references POLICY Q2 daily cap)
- Audit row `model_override_set` per state change

**Deferred to v1.1+:**

- **Wire remaining ai-do.sh callers.** Today only 5 agents respect the override. Other Sonnet-by-default callers that would benefit (one per row):
  - `assignment-drafter/drafter.sh` + `lib/generate_draft.sh`
  - `geo-optimizer/score.sh`
  - `config-synthesizer/lib/synthesize.sh`
  - `market/analyst/analyze.sh`
  - `market/curator/curate_cowen.sh`
  - `internal-link/propose_backlinks.sh`
  - `backlink-prospector/rank.sh`
  - `editor/run_tier_test.sh` (calibration runner, distinct from production `score.sh`)
  - `research-opportunity/extract.sh` + `digest.sh`
  - `orchestrator/write_diary.sh` (currently passes no agent_id; should be `orchestrator_write_diary` and added to the picker)
  - `tg-monitor/analyzer.py` (if it actually calls ai-do.sh — pre-flight noted but should confirm before wiring)

  Each wire-up is the same 1-line edit (prefix `AI_DO_MODEL_OVERRIDE=$(...)` before `bash ai-do.sh ...`). Per-agent picker grows by 4 lines in bot.js plus a slug entry in `MODEL_AGENTS`. Bundle when operator decides the v1 5-agent set isn't enough.

- **Per-task one-shot override.** Today the override persists until `_off`. A `/model_<slug>_opus_once` variant would set enabled=1, fire one downstream call, then auto-reset. Useful for one-off "run this slug on Opus, then back to Sonnet" without a manual off step. Requires a small `_once_pending` flag column or a TTL field. Defer until operator hits the friction.

- **Haiku in the picker.** Currently CHECK constraint is `('sonnet','opus')`. If operator wants to downshift any of the 5 picker agents to Haiku (e.g. for cost experiments), extend the CHECK + add `_haiku` setter commands. Migration is one-line.

- **Inline keyboard upgrade.** Once bot.js has callback infrastructure (currently none — escalation flagged pre-flight), upgrade `/model` from the 15-slash-command grid to an inline keyboard with tap-to-set. Reduces visual clutter from 25 lines to 5 buttons. Lower priority than wiring more agents.

- **`/model` discoverability.** Currently `/help` doesn't list `/model` or `/model_help`. Add one line to `/help` (and `/start` welcome) on next bot.js hygiene pass. Skipped from this build to keep scope tight.

- **Bot restart on settings change.** Bot must be restarted to pick up the new commands. Today this is a manual op. D026 (launchd auto-restart) is open and would let any bot crash + restart automatically pick up new commands without operator action.

**Trigger to revisit:** When operator wants Opus for an agent not in the current 5, OR when `/model` clutter becomes painful (suggesting the inline keyboard upgrade), OR when D026 closes (enables auto-restart on settings changes).

**Reference:** Initial build 2026-05-23 in this session. Commit + audit row TBD on close-out.

---

### D089 — notes-agent v1 build follow-ups (umbrella)

**Status:** Open (initial build 2026-05-23). Umbrella tracking item for `~/agents/notes-agent/` post-v1 work.

**Phase 2.6 landed 2026-05-24 (forward capture):**
- `~/agents/lib/migrations/2026-05-24_pending_forwards.sql` — table + unresolved-by-user index
- `capture.sh forward` mode — Haiku auto-categorize or manual override via `FW_MANUAL_CATEGORY` env, writes `[forward]` entry with sender/source/original-time metadata
- bot.js: `handleForwardedMessage`, `extractForwardMetadata` (Bot API 7 `forward_origin` + legacy `forward_from`/`forward_from_chat`), `resolveLatestPendingForward`, `/yes`, `/no`, `/forward_help`, dynamic `/yes_<category>` dispatch in message:text PRIORITY 0, forward detection at top of message:text + message:photo handlers (precedes note-trigger check)
- 5-min auto-expiry via `setInterval` in bot.js; resolution column tracks `yes` / `no` / `expired` / `yes_<category>`
- Unsupported media (video/document/audio/voice/animation/sticker) logged via `forward_media_unsupported` audit and capture text/caption only — image-attached forwards still capture the image
- Smoke (this session): `capture.sh forward` manual-category and Haiku paths both clean (audit rows 2738-2739, categories `crypto` + `reminders`). Live Telegram smoke (operator sends actual forwards) pending bot restart already done — PID 7796.

**What landed in v1 (text + image, 2026-05-23):**
- `~/agents/notes-agent/` with `capture.sh` (text + image dispatch) and `sort.sh` (weekly Sunday Sonnet sort)
- `~/brain/projects/aiteam/notes/` with README, `archive/`, `images/`
- Telegram triggers in `bot.js`: `/note <text>`, prefix-matched `note <text>` / `note: <text>` / `n: <text>`, `bot.on("message:photo")` with caption-rule dispatch (empty / note-trigger → capture; non-trigger → vision-chat via orchestrator with `@<image-path>` prefix)
- Haiku categorization at capture time (~$0.025/call per D079) into 7 seed categories + improvisation when none fit
- Image vision via `claude -p` `@path` attachment, `AGENT_MAX_TURNS_OVERRIDE=2` as the safe ceiling
- Cron: `0 10 * * 0` (staggered 1h after idea-agent)
- Audit rows: `text_note_captured`, `image_note_captured`, `note_text_received`, `note_photo_received`, `vision_chat_received`, `notes_weekly_sort_complete`, `notes_weekly_sort_failed`, `voice_superseded_by_note`, `photo_download_failed`

**v1.1 — operational follow-ups (revisit after 2 weeks of real captures):**

- **`max-turns=1` test for image captures.** Built with `max-turns=2` as conservative ceiling per pre-flight uncertainty about whether `claude -p` `@path` attachments require a Read tool turn. If smoke shows the @path inlines as native multimodal (no tool call), drop to `max-turns=1` to save ~50% of vision-call latency. Cheap experiment: capture 5 images, query `token_usage` for the `notes-capture` rows, check `input_tokens` shape and elapsed seconds.
- **Album media_group_id grouping refinement.** Today each photo in an album becomes a separate inbox entry; the `media_group_id` is logged in audit but not surfaced in the inbox markdown. v1.1 could add a `**Album:** <id>` line to each entry so the operator can visually group them. Defer until operator hits the friction.
- **File size cap enforcement.** Currently relies on Telegram's 20MB photo limit. If grammy fails on a borderline file, fall back to file_id storage + deferred download per the escalation rule. Not seen yet in smoke.
- **Image archive policy.** Images retained indefinitely in `notes/images/<date>/`. At ~1-5 MB/image × 5/day × 365 = 2-9 GB/year. Mac Mini has 4TB SSD — plenty of headroom. Revisit only if disk pressure surfaces.
- **Caption-only text notes.** Operator could send a photo with caption "n: nothing important about the image, but this caption is the actual note." Today the caption flows in as caption metadata on the image entry. v1.1 could detect a caption that explicitly says "ignore image" and store as a text-only entry. Niche; defer until used.
- **Reply-to-note for follow-up additions.** Telegram supports replying to a prior message. v1.1: if operator replies to a previous note message, append to the same inbox entry rather than create a new one. Requires reply-id tracking. Defer.
- **`/help` discoverability.** Currently `/help` doesn't list `/note`. Add one line on next bot.js hygiene pass.
- **Vision-chat prompt engineering.** Today the vision-chat path sends `@<image-path> <caption>` raw to the orchestrator. Operator may want a richer system-prompt context for vision questions (e.g., "you are answering a question about an image the operator just sent"). Defer until first usage reveals the gap.
- **Sort.sh re-categorization audit trail.** Sonnet may re-categorize entries during sort (Haiku's capture-time guess overridden). Currently the re-categorization is silent — only the final category file shows the result. v1.1: log per-entry category changes so operator can spot Haiku miscalibration patterns.
- **Pure-text screenshot OCR quality.** Haiku 4.5 vision is decent on screenshot text but may miss small fonts or low-contrast text. Worth re-evaluating after 2 weeks if Telegram-message screenshots accumulate poorly-transcribed `key_data`.
- **Notes-sort cost reconciliation.** Sonnet sort.sh budget is ~$0.20/week. If real inbox volume drives the prompt past 50k tokens (~250 entries/week), reconcile against the actual rate and tune if needed.

**v1.2 — features deferred from the addendum:**

- **Question-detection on caption** is currently a simple "no note-trigger prefix → vision-chat" heuristic. If operator finds it routes ambiguous captions wrong, add a Haiku pre-classifier (cheap) that decides note-vs-chat with more nuance.
- **Photo-only chat without download.** Today every vision-chat saves the image to `notes/images/` regardless. If the operator wants to ask transient one-shot questions without storing the image, add a "scratch" mode (e.g., caption starts with `?:`).

**Trigger to revisit:** After 2 weeks of real captures produce category-distribution data, OR when the operator hits a specific friction point above.

**Reference:** Initial build 2026-05-23 in this session. Crontab snapshot pre-change at `/tmp/crontab-snapshot-pre-notes-agent-*.txt`. Commit + audit row TBD on close-out.

---

### D090 — Investigate approved-index-asbestos.md drift on escalated slugs

**Status:** Open

**Symptom:** On 2026-05-24, working tree showed `approved-index-asbestos.md` modified to add a row for `asbestos-encapsulation-vs-removal` claiming guide shipped 2026-05-24. Actual state: slug failed `audit_guide.py` rounds 2+3 and was escalated to `needs-review/`. Index claimed approved status for a slug that never shipped.

**Possible causes:**
- (a) Manual hand-edit slipped in during operator session
- (b) `run-batch.sh` updates `approved-index.md` before final gate result, then escalation moves JSON to `needs-review/` but index entry stays — pipeline bug

**Investigation steps when triggered:**
- `grep -n "approved-index" ~/projects/asbestos-contractors/content/run-batch.sh`
- Trace whether index write happens before or after the round-loop's MAX_ROUNDS escalation branch
- Cross-reference with GEO Phase 3 commit `624d334` — did the escalation path get the index-revert it needed?

**Trigger:** Before next batch of slugs ships, OR if another index/needs-review mismatch surfaces.

**Reverted:** Bad line removed from working tree on 2026-05-24 (commit not needed; was working-tree only).

---

## Authoring notes

- New D-items should pick the next free D-number. D049 is unused; D095+ are free (D050, D092, D093, D094 now assigned). The D045 collision was resolved 2026-05-24: the archived Cowen prompt-template item was renumbered to D050; the operator's "ai-do.sh rewire" keeps D045.
- F-items (F1-F23) live in `~/brain/projects/aiteam/docs/cross_agent_failure_modes_2026-05-16.md`. Cross-reference rather than duplicate full context here.
- When an item ships, **mark with ✅ SHIPPED + commit SHA + date** and leave in place for one DEFERRED-touch cycle (operator sees the resolution), then prune on the next.

---

## Late additions (synced 2026-05-18)

Items discussed in sister chats during the SSG pipeline migration and asbestos deploy throttle sessions (2026-05-16 / 2026-05-17) but not written to DEFERRED.md at the time. Synced here for single-source-of-truth.

| ID | Item | Trigger | Notes |
|---|---|---|---|
| D059 | SSG deploy throttle (pattern-copy of asbestos throttle at commit 3ed57dc) | When `ssg.yaml` flips to `enabled: true` AND SSG ships its first batch | Reference: `~/brain/projects/aiteam/docs/deploy_throttle_build_2026-05-17.md`. Est. 30-45 min CC session. Building throttle before SSG ships is solving an imaginary problem. |
| D-SSG-01 | 11 remaining asbestos path references in `run-batch.sh` (all in COMMENT lines) | Bundle with D051 hygiene cleanup | Zero functional impact. Left untouched per "leave comments alone" rule to preserve line-number stability for future sessions. |
| D-SSG-02 | Operator review of `SSG_TEMPLATES.md` Cosmetic Tolerance List + Verdict Rules | Before first SSG audit run | CC authored from first principles (asbestos source files were stubs). Needs operator verification before live audit logic depends on it. |
| D-SSG-03 | Confirm `relatedLinks` slug shape in SSG content | Before first SSG batch run | CC chose category-prefixed format with no slashes: `"it-support/managed-it-services-pricing"`. 1-line edit if convention differs. |
| D-SSG-04 | Reconcile AS1-AS5 anti-sameness checks between `SSG_TEMPLATES.md` and `audit_guide.py` | When `audit_guide.py` is migrated to SSG | Two sources of truth right now; need to consolidate before SSG audit goes live. |
| D-SSG-05 ✅ SHIPPED 2026-05-17 (`1096584`) | `SSG_SITE_MAP.md` grep regex fix in `run-batch.sh` line 269 | ~~Before first SSG batch run~~ Shipped | Markdown table format uses `\|` cells; original `grep -E '^\/'` returned empty. Fixed with `sed -n` range (catalog→forbidden) + `grep '^\|'` row filter + `grep -oE '`/[a-z0-9/-]+/`'` backticked-URL extract + `tr -d '`'`. Empirical test: extracts 14 URLs (matches SITE_MAP's own canonical count). Audit_log closure row: `41E6B47B-3199-433F-8F90-ADBE52826344` (positional fields landed malformed — see D064). Latent same-bug in asbestos tracked as D063. |
| D-SSG-06 | `AUDIT_SPEC.md` SPC-1..14 (~160 lines) still has UST/asbestos vocabulary | When SSG service mode activates | Currently gated as inactive code path. Migrate vocabulary when service mode is needed. |
| D-SSG-07 | Stale "2,000-2,500 words" echo on `run-batch.sh` line ~357 | Cosmetic, no urgency | Console output only; no functional impact. |
| D-SSG-08 | `ctx.sh` has 22 asbestos references | Cosmetic cleanup, no urgency | Session-save tool. Convenience cleanup. |
| D-SSG-09 | `audit_guide.py` has 5 asbestos references in docstring/comments | Cosmetic cleanup, no urgency | No functional impact. |

### D091 — internal-link agent v1 audit_links.sh is blind to body-paragraph links + render-path mismatch — ✅ CLOSED 2026-05-24

**Status:** ✅ CLOSED 2026-05-24 — agents commit `ff63975` (D091 audit upgrade) on top of `934dc76` (multi-site schema + site_lib.sh). `audit_links.sh` now parses body-paragraph markdown links (asbestos `paragraphs[]`, ssg `body[].text`) and resolves each through the SITE's render-time logic, mirrored from `APPROVED_GUIDE_SLUGS` parsed out of the render component (GuideArticle.tsx / lib/site-config.ts) — NOT raw-URL existence. Per-site verdicts: asbestos non-approved → `stripped` (advisory), ssg non-approved → `broken` (404, gates). New audit_log events `link_audit_broken|stripped|self`. **Regression verified:** `how-to-test-popcorn-ceiling-for-asbestos` → `asbestos-testing` classified `stripped` not `broken`, guide PASSes (exit 0) — the exact 2026-05-24 false-positive incident. SSG broken path proven via a synthetic guide (ok=1/self=1/broken=1, exit 1) then cleaned up. DB migration `2026-05-24_multisite.sql` (+ revert) tested on a `.backup` before live apply.

**Original status:** Logged 2026-05-24, after the 99-link false-positive incident. (Renumbered from D087 in the source prompt — D087 was already taken by idea-agent follow-ups; D090 was the prior highest.)

**Problem:** v1 audit_links.sh only checks the `relatedLinks[]` structured field in guide JSON. The bulk of internal links live in body `paragraphs[]` markdown.
Worse, the asbestos site's `parseInlineLinks` in `src/components/GuideArticle.tsx` does runtime path rewriting (bare `/<slug>/` → `/guides/<slug>/` if slug is
in `APPROVED_GUIDE_SLUGS`). A naive audit that checks "does the URL inside the markdown resolve" returns 404 for every working internal link.

**Fix scope:**
- Audit must parse markdown links from `paragraphs[]` (asbestos) and `body[].text` (SSG)
- Audit must mirror the site's render-time path logic per-site (or be aware that the JSON form is intentionally bare)
- Audit "broken" definition: link's resolved slug not in APPROVED_GUIDE_SLUGS, OR slug exists but is a self-link, OR markdown is malformed

**Trigger:** During the SSG-fy v1 pass (D083) — extend audit_links.sh to handle both site renderers correctly while we're already in the file.

**Reference:** 2026-05-24 internal-link incident. See LESSONS.md "Verify render path, not raw URLs" (brain commit 80469d4). Asbestos fix commits: revert 711748b + 81ab725, corrected repoint c0b6471.

---

### D093 — Domain hunter v0.2: ExpiredDomains.net Pro membership — 🟡 OPEN

**Status:** Open (logged 2026-05-24, reframed from the CLAUDE.md "Future v0.2" note).

**Real v0.2 scope (single item):** $10/mo ExpiredDomains.net Pro membership — unlocks TF/CF/RDs, auction prices, direct auction URLs, and backlink-weighted scoring.

**Gated on:** (a) 2-4 weeks of v0.1.5 digest signal AND (b) operator acquires ≥1 domain via the current flow.

**Note:** `~/agents/domain-hunter/CLAUDE.md` currently mislabels three v0.1.5 items (Wayback gate, UST topical-fit threshold, calibration backfill) as "v0.2" — all three are already shipped in v0.1.5 (commits `5a31df0`, `8c4ec29`, `4f554d9`, `c2d5a49`). CLAUDE.md cleanup to happen at the next domain-hunter-touching session (out of scope for this DEFERRED-only pass).

**Trigger:** 2-4 weeks of digest data + first domain acquisition.

### D095 — audit_guide.py SAT1/SEO possessive normalization divergence — 🟡 OPEN

**Logged:** 2026-06-11 (G1 fix follow-on).

audit_guide.py SAT1 strips possessives at tokenization (G1 fix, ssg-content
commit `04ce9dc`) but SEO1-5 kw_norm does not — the two normalizations,
which v4.2 deliberately kept identical, have diverged. No verdict flips
today (primaries don't appear possessive in any current guide), but a
possessive-form primary keyword would re-create the F1 split-check fight
(SAT1 counting occurrences SEO1-5 can't see). Re-unify normalizations if
that occurs.

**Trigger:** any primary/secondary keyword config lands whose surface form
appears possessive in drafts, or any SEO-vs-SAT count mismatch in a gate run.

### D096 — Zero-flip harness gates with bare slug configs, diverges from official gate — 🟡 OPEN

**Logged:** 2026-06-11 (4-guide compliance recon).

Zero-flip harness gates with bare keyword-configs/<slug>.json; the official
gate (run-batch.sh guide mode) merges audit-configs/guide.json — a deliberate
65-token domain-stopword ngram_ignore — into both passes. The harness
therefore produces false SAT1 fails on live guides (fsm-quickbooks 'fsm
tool', linxup 'vehicle month', hipaa 'on call', answerconnect 'per month'
were all merge-whitelisted artifacts, not real failures). Any future
harness/regression run must replicate the official merge (guide.json
ngram_ignore union, struct + slug passes) or its results are unreliable.

**Trigger:** next time anyone builds a gate-regression harness or batch
re-audit over live guides.

### D097 — helpdesk-support category: site-side section required before queueing — ✅ CLOSED 2026-06-11

**Logged:** 2026-06-11 (SSG article master list build).

helpdesk-support approved as SSG's 4th content category (strongest revenue
case in the 2026-06-08 Ahrefs study: zendesk pricing 9,100 SV / KD 9 / $17,
zendesk alternatives 1,200 / 4 / $55, freshdesk alternatives 1,200 / 3 /
$50 — Freshworks affiliate live). 14 vetted candidates sit in the HELD
block of content/ssg/AITEAM_SSG_Article_Master_List.md. The site has no
helpdesk-support nav section / category route yet — queueing any of them
would ship guides into a category the renderer doesn't serve.

**Unblock:** add the helpdesk-support category to smartsourceguide
(site-config whitelist section, nav, category landing), then move the HELD
block lines into drafter_queue.txt.

**Trigger:** operator green-lights the site-side category build, or the
existing-category queue (30 lines) runs low.

**Closure (2026-06-11):** category shipped end-to-end. Site: CATEGORIES
registry + new app/[category]/page.tsx landing route (all 4 categories —
previously /it-support/ etc. 404'd), nav repointed to category landings,
sitemap +4 URLs, data/guides/helpdesk-support/ created (smartsourceguide
`4a0fa76`, live-verified: 4 landings + 2 guide pages curl 200, helpdesk
empty state renders, 26 guide cards on existing landings). Pipeline:
run-batch enums + OUTPUT_FORMAT (`1d18012`), drafter prompt (`e0ffb56`).
The 14 HELD master-list slugs are now queue-eligible once configs exist.

### D098 — sitemap.xml is hand-maintained and stale — ✅ CLOSED 2026-10-26

**Closed 2026-10-26 (FLEET-AUDIT-55):** outdated. Both sitemaps are now generated from the approved list (`smartsourceguide/app/sitemap.ts`, `asbestoshq-site/src/app/sitemap.ts`). The overnight live check (OVERNIGHT-AUDIT-1 §1K) found SSG 39 URLs and asbestos 48, all 200, canonicals ok.

**Logged:** 2026-06-11 (helpdesk-support category build).

public/sitemap.xml is a static hand-edited file. Before this pass it held
16 URLs vs 26 live guide pages; now 20 (added the 4 category landings) vs
30 live pages — still missing ~10 pipeline-shipped guide URLs. Needs
generation from the CATEGORIES registry + APPROVED_GUIDE_SLUGS whitelist
(build step or ship-to-site hook), then a GSC sitemap resubmit.

**Trigger:** next ship-to-site touching session, or before the next GSC
indexing push.

**D097 addendum — Expansion 2 (2026-06-11, same day):** the registry-driven
category path was reused for 4 more categories: soc2-compliance,
spend-management, voip-phone, sales-engagement (site a461bd7, enums
d2bcbd0, drafter 2abe15c, configs f51703b, master list db63331, queue
50e2f83). Nav uses shortened labels (Compliance/Spend/VoIP/Sales) — 9 full
labels overflow the no-wrap header. All 8 landing URLs live-verified 200.
Queue: 82 pending, seed-then-merit order. **This is the LAST category
expansion until revenue or GSC data justifies more** (recorded in the
master list). Kustomer-alternatives at 70 SV is the hard floor edge —
nothing below without operator sign-off.

### D099 — keyword_registry shows status=killed on live asbestos slugs — 🟡 OPEN

**Logged:** 2026-06-11 (asbestos queue expansion pass).

The registry rebuild reports `killed` status on slugs that are live in the
site's APPROVED_GUIDE_SLUGS: `how-long-does-asbestos-stay-in-the-air`,
`mesothelioma-vs-asbestosis`, `asbestos-one-time-exposure` (and
`asbestos-encapsulation-vs-removal`, live + ✓ in the drafter queue, also
shows killed). Likely the researched/killed import is overriding ship-time
live status at rebuild. Needs registry-agent reconciliation: live should
outrank killed, or a distinct `shipped-despite-kill` state so kill history
isn't lost. Until fixed, any pass that reads registry status for dedupe
must cross-check against APPROVED_GUIDE_SLUGS (the 2026-06-11 expansion
pass did).

**Trigger:** next keyword-registry agent session, or the next queue
expansion pass that relies on registry statuses.

### D100 — live-page secondary folds from 2026-06-11 expansion recon — 🟡 OPEN

**Logged:** 2026-06-11 (asbestos queue expansion pass).

Verified floor-pass keywords that collapse into LIVE guides; no live edits
during the expansion pass (pipeline rule: never hand-edit approved JSON, so
these need a proper refresh run). Full table mirrored in the master list
FOLD section (content/asbestos/AITEAM_Asbestos_Article_Master_List.md):

- asbestos on pipes (200 SV / KD 0 / $7.00) + what does asbestos pipe
  insulation look like (150 / 0 / $25 CPC) → asbestos-pipe-guide H2
- asbestos in plaster walls (200/0) + lath and plaster asbestos (150/0)
  → does-plaster-have-asbestos
- does sheetrock have asbestos (100/1) → asbestos-drywall-guide
- what year was asbestos banned in homes (150/5)
  → when-was-asbestos-used-in-homes
- asbestos survey cost (150/0) → asbestos-inspection-cost
- vermiculite asbestos (700/9) → vermiculite-insulation-guide (confirm
  coverage; likely already owned)

**Trigger:** first live-guide refresh pass, or whenever any of these guides
goes back through the pipeline for another reason.

### D101 — fix-runner agent (serial mechanical-fix executor) — ✅ CLOSED 2026-06-11

**Logged:** 2026-06-11 (built same day; this entry is the registry record).

`~/agents/fix-runner/` — script-tier agent (no LLM, no cron, operator-triggered
only). Global FIXES.md queue, items tagged by repo via repos.yaml
(asbestoshq-site, smartsourceguide, asbestos-contractors, ssg-content live;
ust + payrolldetective stubbed until paths/deploy verified). Per item:
clean-tree gate → scripted EDIT → VERIFY → implicit build_cmd →
single-purpose commit; first failure reverts + halts run. End of run: one
push per fully-green repo (PUBLISHER_DEPLOY_ENABLED honored), clean-tree
sweep, Telegram summary, audit rows on one correlation_id. D094 shlock at
state/fix-runner.lock; refuses to start 22:30-23:30 PT (deploy_batch window —
no shared git lock exists with ship-to-site).

**v2 candidates (still deferred):** LLM-assisted EDIT blocks for non-scriptable
fixes; shared repo-level git lock honored by both fix-runner and
ship-to-site/git_ops.sh; post-deploy content-aware live checks (beyond HTTP
200 on base URL).

### D102 — Nightly agents-vault auto-commit sweeps unknown runtime files blindly — 🟡 OPEN

**Logged:** 2026-06-11 (working-tree triage; source of the c885d33 strays).

Nightly agents-vault auto-commit sweeps unknown runtime files blindly
(watchdog/*_alerted.date, logs/cron-vol-check.txt, market/shared/*.bak all
got committed this way before being gitignored in c885d33). Fix: selective
pathspec or porcelain-unknown → Telegram flag instead of auto-commit.

**Trigger:** next time a stray gets swept.

### D105 — auditor_verdicts.scorer_version records repo HEAD, not script version — 🟡 OPEN

**Logged:** 2026-07-31 (audit_guide 74%-failure diagnosis).

`audit_guide.py` writes the *repository* HEAD SHA into
`auditor_verdicts.scorer_version`, not its own `__version__`. The nightly
`content-autocommit.sh` bumps that SHA every day, so the column changes daily
regardless of whether the auditor changed.

Concrete harm: querying scorer_version for July 2026 shows 22 distinct values
(`d8796b2`, `592fe0a`, `b4762e8`, …), which reads as 22 auditor revisions. The
actual number of changes to `scripts/audit_guide.py` in that window is **zero** —
the file has been frozen since `0e8089b` (2026-05-16), and its last
threshold-affecting change was v3.4 on 2026-04-24. The audit trail actively
misleads anyone asking "did a gate get stricter?", which is exactly the question
the column exists to answer.

Fix: persist `__version__` (e.g. `"3.4"`), or a composite `"3.4+<sha>"` so both
signals survive. Historical rows cannot be recovered — they only ever held HEAD.

**Trigger:** before the next gate-tuning session that needs to correlate pass
rate against auditor version.

### D106 — SSG audit_guide v4.4 has no verdict-persistence block; SSG has never written a verdict row — 🟡 OPEN

**Logged:** 2026-07-31 (audit_guide 74%-failure diagnosis).

`asbestos-contractors/scripts/audit_guide.py` (v3.4) carries the verdict
persistence added 2026-05-17 — `DB_PATH`, the `sqlite3`/`subprocess` imports,
and the `auditor_verdicts` insert. `ssg-content/scripts/audit_guide.py` (v4.4)
does not: SSG forked to its own rich-schema line on 2026-05-28 (`8aba0f4`) and
the persistence block never came across.

Consequence: **every** `scorer='audit_guide'` row in `auditor_verdicts` is
asbestos. SSG has zero. That is backwards from where the value is — SSG is the
healthy lane (queue 54 pending vs asbestos 0; 11 briefs in the last 14 days vs
~1) and it is the one flying blind. Any future "which gate is blocking SSG?"
question currently has no data to answer it, and the 74% figure that triggered
this whole investigation describes only the starved site.

Fix: port the persistence block to the SSG copy. Note the two files have
genuinely diverged (v3.4 flat schema vs v4.4 rich Zod schema, different check
sets) — this is a port, not a merge, and should not be attempted by copying the
file wholesale.

**Trigger:** before tuning any SSG gate, or as part of D105.

### D103 — run_agent.sh ignores agent.yaml `tools:` and `max_turns:` — 🟡 OPEN

**Logged:** 2026-07-31 (majordomo + scout build, Phase 0 recon).

`lib/run_agent.sh:21` parses **only** `tier:` from `<agent>/agent.yaml`. Nothing
anywhere in the codebase reads `tools:` or `max_turns:` — verified by grep. Both
keys are decorative in every agent.yaml in the fleet. Actual turn limits come
from the global `AGENT_MAX_TURNS=30` in `config/.env`; actual tool access comes
from the claude CLI's defaults.

This is dangerous mainly because it *looks* enforced. An agent.yaml listing
`tools: [Read, Grep]` reads as a restriction and is not one.

Fix: have run_agent.sh parse `max_turns:` and pass it, and either parse `tools:`
into a `--tools` flag or delete the key fleet-wide so it stops implying a
guarantee. Note `--tools` is the only fail-closed tool restriction available
(see D107).

Workaround in use: majordomo and scout bypass run_agent.sh entirely with their
own runners that pass `--tools` and `--max-turns` explicitly.

**Trigger:** next agent that needs a non-default turn limit or tool set.

### D104 — true session resume for conversational agents — 🟡 OPEN

**Logged:** 2026-07-31 (majordomo build, Phase 4 design).

Conversation continuity today is *replay*, not resumption: `run_agent.sh` calls
`build_conversation_context.sh` and prepends a recent transcript to the prompt
for agents opted in via `lib/agents_with_memory.txt`. Every call is a fresh
session. That re-pays the context cost each turn and loses anything not captured
in `conversation_log`.

**The upgrade path is already open:** `token_usage.session_id` is populated on
every row (4988/4988 as of this logging, real UUIDs e.g.
`ca593252-785a-40fa-8aea-b7782936b3cf`). The exact session-ID string that
`claude -p --resume` requires is therefore already persisted per run — no new
capture plumbing is needed, only a resume-capable invocation path and a
per-chat_id lookup.

Deferred deliberately: replay is proven in production for orchestrator, and
adding a second continuity mechanism next to a live grammy bot is risk without
v1 benefit.

**Trigger:** when replay demonstrably fails — long multi-turn diagnoses losing
earlier context, or context-cost complaints.

### D107 — audit every `<agent>/.claude/settings.json` for phantom allow-list enforcement — 🟡 OPEN

**Logged:** 2026-07-31 (majordomo build; escalated from the fail-closed probe).
**Numbering note:** originally scoped as D105, which was taken by a parallel
session before this was written. D105/D106 belong to the audit_guide lane.

`permissions.allow` in `.claude/settings.json` is an **additive auto-approve
list, not a deny-by-default allow-list**. Tools omitted from it still run. Any
agent whose sandbox is assumed to come from an allow-list has no sandbox.

Known instance: `orchestrator/.claude/settings.json` carries a 4-entry allow
list (`write_to_dropzone.sh` variants) and enforces nothing — proven by live
probe, an arbitrary `echo` ran from that trusted directory with
`permission_denials: []`.

Scope of this item: inventory **every** `<agent>/.claude/settings.json` in the
fleet, and report which ones were written on the assumption that allow-lists
restrict. Report only — do not change shared agents until the inventory exists.

Secondary finding to check for in the same pass: absolute-path rules need a
**doubled** leading slash — `Read(//Users/...)`. A single leading slash is
treated as project-root-relative and silently never matches. This produced a
real hole during the majordomo build: with `Read(/Users/mmm2/agents/config/.env)`
the agent read `.env` successfully; with `//` the same read returns *"File is in
a directory that is denied by your permission settings."* A malformed path rule
looks identical to a working one.

**Trigger:** before granting any agent broader tools, or before relying on any
existing agent's settings.json as a security boundary.

### D110 — GEO scorer: single-shot parse, and "scorer broke" folded into a benign skip — 🟠 SPLIT 2026-08-09: half A ✅ CLOSED, half B 🟡 OPEN

**Logged:** 2026-07-31 (found while verifying the D072-mirror cap fix, 431eb33).

**RENUMBERED D107 -> D110 on 2026-07-31.** A sister chat claimed D107 for the
`<agent>/.claude/settings.json` phantom allow-list audit while this entry was
being written — the recurring D-number race noted in LESSONS.md. Commits
`431eb33`, `f466673` and `bbdad17`, plus the comment block in
`geo-optimizer/score.sh`, all say "D107" and predate the renumber; read those
references as pointing here.

`geo-optimizer/score.sh` asks Sonnet for one tab-separated line of eight
integers 1-5 and validates with an awk guard requiring `NF==8` and every field
`^[1-5]$`. A single out-of-range value rejects the whole line; the script then
writes one audit row and `exit 1`. **There is no retry** — one bad sample and
that slug gets no verdict.

Observed 2026-07-31: the model returned `9 5 1 3 4 4 5 1` and `9 7 4 4 3 4 4 2`
against a 1-5 rubric. Plausible mechanism: the rubric embedded in the prompt is
written in *counts* ("Count of authorityLinks[]", "≥10 stats per 1000 words"),
and the single "integers 1-5" instruction sits at the top of the prompt, before
a 68-line rubric and up to 60KB of article — far from the point of output.

**Scope correction — this has never fired in production.** All 15 historical raw
responses on disk validate cleanly; the only 2 rejects are from this session's
testing. Earlier in the session I asserted this was "the likely reason geo-v1
has written no verdict since 2026-07-19" (repeated in the 431eb33 commit
message). **That was wrong.** geo-v1 went quiet because `ship.sh` only invokes
it for slugs reaching `approved/guides/`, and nothing new arrived after 07-19.
This is latent fragility, not the active outage.

**Second, separable defect (the one that matches the error-folding class):**
`ship.sh` discards score.sh's exit code (`bash score.sh … || true`), re-queries
for a verdict, and on finding none writes `ship_to_site_skipped` with
`reason:"geo_no_verdict"`. That action does not end in `_failed` and its payload
carries no `error`/`failed`/`fatal` key, so `issues-capture` does not surface it
— and it lands in the same bucket as the 1389 benign `slug_already_shipped`
skips. score.sh's own `geo_parse_failed` row *does* surface on /issues; the blind
spot is one layer down, at the ship boundary.

**Proposed fix (not applied):** retry once on a rejected line (the evidence
supports this — the identical prompt succeeded on re-run), restate the 1-5
constraint immediately after the rubric, and reclassify the ship.sh
no-verdict path as an error rather than a skip. **Explicitly rejected:**
clamping out-of-range values to 1-5. If the model emitted a measurement rather
than a score, clamping fabricates a plausible verdict and ships on it —
precisely the false-positive POLICY Q1 says is much worse than a false negative.

**UPDATE 2026-07-31 (post-implementation):** retry + error-key landed in
f466673; the ship.sh no-verdict reclassification landed in bbdad17. **The retry
does not fix every case, and the failure is narrower and more systematic than
first thought.** On asbestos-roof-tiles the model returns an out-of-range value
in axis 1 (CAPSULE) across resamples — observed 0, 0, then 8, 8 — with
byte-perfect formatting otherwise (verified with od: eight single digits, seven
tabs). All four rejected samples on record put the bad value in axis 1
(9, 9, 0, 0); the one accepted sample had CAPSULE=1.

A targeted prompt restatement (an OUTPUT FLOOR block naming the 1-5 range, the
no-zero rule, and score-not-measurement) was written, tested against
asbestos-roof-tiles, **failed to fix it**, and was reverted. So the remaining
defect is not a parse-layer or instruction-clarity problem — it points at the
CAPSULE rubric anchors themselves (rubric.md axis 1, 'Answer capsule (first 30%
of body)', whose anchors are phrased in word counts: <=120 words, <=80 words).
Next step is to rewrite that axis's anchors, not to tune the caller.

**SPLIT 2026-08-09 (audit F24 / F15, fix-lane).** This entry was always two
defects sharing a heading, and they now have different statuses. Split rather
than closed or left open wholesale, because closing it would have buried a live
fail-open and leaving it open would have kept re-litigating a fix that landed.

---

**HALF A — single-shot parse — ✅ CLOSED 2026-08-09.**
`geo-optimizer/score.sh:100` is now `for ATTEMPT in 1 2` with a retry prompt,
landed in `f466673` (2026-07-31). Verified present in the working tree today.
The half as written — "there is no retry" — is no longer true.

Carried forward, NOT as part of this item: the 2026-07-31 post-implementation
update above establishes that the retry does not rescue `asbestos-roof-tiles`,
because axis 1 (CAPSULE) returns out-of-range values across resamples and the
cause is the rubric anchors themselves (`editor/rubric.md`-style word-count
anchors on a 1-5 axis), not the parse layer. That is a rubric-authoring task,
not a retry task, and it needs its own item when GEO volume resumes. Recording
it here so closing half A does not lose it.

**HALF B — cannot-check folded into a benign outcome — 🟡 OPEN.**
The `ship.sh` instance is closed: `bbdad17` reclassified the no-verdict path and
its payload now carries an `error` key, so `issues-capture` surfaces it. Verified
in `ship-to-site/ship.sh` today.

The instance that remains open is one layer up, in the pipeline, at
`~/projects/asbestos-contractors/content/run-batch.sh:1552`:

```bash
if [ "$geo_exit" -eq 1 ]; then
    # Hard error — operator policy: error ≠ fail, do NOT block APPROVED path
    geo_pass_through=true
```

`exit 1` from `score.sh` means the scorer could not produce a verdict. The
FAIL path and the CANNOT-CHECK path converge on `geo_pass_through=true`. It is
deliberate, documented at `:1545`, and audit-logged as `geo_error` — so it is a
knowing trade, not an oversight — but it is still the shape where a broken
detector reads as permission to proceed. It stays open on that basis.

Not fixed in this lane: `run-batch.sh` is in `~/projects/asbestos-contractors/`,
which was read-only for the 2026-08-09 fix lane.

---

**Trigger:** before GEO volume resumes (i.e. once guides start reaching
`approved/guides/` again), or immediately if a `geo_no_verdict` skip appears.
Half B specifically: whenever the asbestos pipeline repo is next writable.

### D108 — majordomo is exempt from SYSTEM_PAUSED (knowing kill-switch weakening) — 🟡 OPEN

**Logged:** 2026-07-31 (majordomo build, Phase 4). **Operator-approved, on the record.**

`majordomo/run.sh` does NOT check `SYSTEM_PAUSED`. Every other agent does.

Reasoning: `SYSTEM_PAUSED` stops the fleet from spending and ACTING. Majordomo
has no shell (`--tools Read Grep Glob`) and cannot act — it reads and reports.
A hard cost-cap trip sets `SYSTEM_PAUSED` automatically, so honoring it would
disable the diagnostic instrument at exactly the moment the operator needs it,
which is the failure this agent exists to prevent.

Compensating controls:
- `MAJORDOMO_PAUSED` — its own daily cap (`MAJORDOMO_COST_CAP_USD`, default $10),
  set by `check_cost_caps.sh`, honored by `run.sh`, cleared by the 00:00 cron.
- `LLM_SPAWN_ENABLED=false` is STILL honored — the deliberate manual "no LLM
  calls at all" switch keeps working.
- `MAJORDOMO_ENABLED=false` disables the agent outright.
- The agent cannot execute anything regardless of flags.

**Revisit if:** majordomo ever gains a tool that mutates state. The exemption is
only defensible while it is strictly read-only. If Bash is ever added, this
exemption must be removed in the same change.

### D109 — conversation_log replay is chat-scoped, not agent-scoped — ✅ CLOSED 2026-07-31

**Logged:** 2026-07-31 (majordomo build; found while verifying memory wiring).

`lib/build_conversation_context.sh` selects from `conversation_log` by
`chat_id` only, and hardcodes the assistant label as `You (orchestrator)`:

```python
label = "Operator" if r["role"] == "user" else "You (orchestrator)"
```

Now that a second agent (majordomo) reads the same chat's history, replayed
turns spoken by the orchestrator are presented to majordomo as its own prior
statements. An agent can be led to defend a position it never took.

`conversation_log` already has an `agent_id` column, so the fix is small — either
filter by agent, or label each turn with its actual `agent_id`. Labelling is
probably better than filtering: cross-agent context in one chat is useful, it
just has to be attributed honestly.

Not fixed now: `build_conversation_context.sh` is shared infrastructure and a
parallel session was working in the repo. Mitigated in the meantime by an
explicit warning in `majordomo/CLAUDE.md` telling it not to trust the
attribution.

**Trigger:** before a third agent opts into `lib/agents_with_memory.txt`, or as
soon as the shared-lib lane is free.

### D111 — conversation_log metadata corrupted by unquoted brace default — ✅ CLOSED 2026-07-31

**Logged + closed:** 2026-07-31 (majordomo migration).

`lib/log_to_conversation.sh:18` read `METADATA="${LOG_CONV_METADATA:-{}}"`. Bash
takes the FIRST `}` as the end of the expansion, so the default became `{` and
the trailing `}` was emitted literally, appended to the caller's value:

```
LOG_CONV_METADATA='{"route":"x"}'   ->   {"route":"x"}}
```

Every row written through the script carried a stray brace. **94 of 129
`conversation_log` rows were malformed JSON**, and `json_extract()` failed
against the whole table — which is how it was found (a routing-usage query
errored with "malformed JSON").

**Fix:** quote the default — `"${LOG_CONV_METADATA:-"{}"}"`. Handles both the
set and unset cases.

**Data repair:** all 94 rows were uniformly fixable by trimming one trailing
character (verified none needed anything else first). Repaired in place; DB
backed up to `~/store/aiteam.db.bak-d111-1785537481` beforehand;
`integrity_check` ok after; 0 malformed rows remain.

**Blocked D109** — that fix needs `agent_id` read from rows whose JSON parses.

### D112 — notify.sh had no PATH hardening (D054 scope gap) — ✅ CLOSED 2026-07-31

**Logged + closed:** 2026-07-31 (chased from a majordomo diagnosis).

D054 closed the cron PATH problem with a crontab-level `PATH=` header, covering
"all 8 direct cron-invoked scripts + transitive children". That reasoning was
correct for cron and **silently excluded every other invocation path** —
launchd jobs, ad-hoc runs, and any future caller.

`lib/notify.sh` — the fleet's single delivery path, called by **20 scripts** —
had no PATH hardening of its own. Evidence: `audit_log` id 26662,
2026-07-31 12:08:47, `err=curl_did_not_run_rc127` (127 = command not found).
Majordomo spotted this in a routine health question and correctly separated it
from the 26 bash-3.2 failures around it as a different root cause.

Reproduced deterministically with a PATH containing every tool notify.sh needs
except `curl`. The failure is worse than a missed send: `bash` is also
unavailable, so `log_to_audit.sh` cannot run and **the failure is not recorded
either**.

**Fix:** PATH hardened inside `notify.sh` itself — one line covers all 20
callers, rather than trusting each to harden its own. Verified: the identical
invocation that produced rc127 now returns http 200 and writes its
`notify_sent` row.

**Generalisation worth keeping:** "the crontab header covers it" is only true
for cron. Any shared helper on a critical path should harden its own PATH.

### D113 — circuit breaker for playbook auto-execute — 🟡 OPEN (deferred by design)

**Logged:** 2026-07-31 (playbook runner v1).

`majordomo/runner.sh` v1 is **propose-only**: majordomo emits a
` ```playbook-request ` block, the operator taps CONFIRM in Telegram, and only
then does the runner execute. Every run has a human in the loop, so no circuit
breaker is needed today.

**Before auto-execute is ever enabled, this must exist:**

- **Rate limit** — max N playbook executions per hour, per playbook and overall.
  A diagnosis loop that proposes and executes the same restart repeatedly is the
  obvious first failure.
- **Repeat detection** — same playbook + same args succeeding but not fixing the
  symptom means the diagnosis is wrong; stop and escalate rather than re-run.
- **Trip to propose-only** — on breaker trip, fall back to today's behavior
  (propose and wait) rather than stopping entirely. Degraded, not dead.
- **Operator notification on trip**, through `notify.sh`.
- **Blast-radius tiering** — `remount-backups` is not `refire-cron-job`. Any
  auto-execute tier should start with the read-mostly playbooks only.

**Trigger:** the moment anyone proposes removing the CONFIRM step.

### D114 — agent_issues has re-accumulated to ~2,900 open rows — 🟡 PARTLY ADDRESSED 2026-10-26

**Update 2026-10-26 (FLEET-AUDIT-55):** the count reached 5,231. Resolved, not deleted, after `.backup`: 2,196 rows from the 2026-08-13 → 09-03 CLI + network blackout (Recovery Recon §2.0; backup `~/store/aiteam.db.bak-d7-1793037456`), and 23 success rows mis-captured by the key-name match (fixed in capture.sh `cc91ce1`; backup `.bak-d6-1793037284`). **3,012 remain open** (2026-05-30 → 08-12 backlog plus 34 new); open hard 120 → 57. The `*_skipped` exclusion below was not applied: 0 such rows are open now.

**Logged:** 2026-07-31 (Jeff capability audit).

The backlog was closed to 0 on 2026-05-30. It is now **2,894 open**. This is the
documented by-design behavior of soft-severity capture (soft issues are captured
silently and surface only via the daily digest), but at ~2.9k the `/issues`
dashboard count is meaningless as a signal and Jeff's daily brief reports a
number the operator cannot act on.

Dominant contributors over 30 days: `ship_to_site_skipped` (3,222 rows),
`poll_source_skipped` (637, all reddit-disabled-by-design), `notify_failed`
(706, now fixed).

Options: auto-age soft rows after N days; exclude `*_skipped` actions from
capture entirely (a skip is not an issue); or add a severity filter to the
dashboard count. **Recommend excluding `*_skipped` at capture** — it is the
single biggest contributor and a skip is a routine outcome, not a fault.

**Trigger:** before anyone treats the /issues count as a health signal.

### D115 — `MAX(ts) < strftime(...)` silently always-true (SQLite affinity) — ✅ CLOSED 2026-10-26

**Closed 2026-10-26 (FLEET-AUDIT-55):** swept. A repo-wide grep for `(MAX|MIN)(ts) [<>] strftime` finds one instance, `majordomo/daily_brief.sh:54`, and it already has the `CAST` (OVERNIGHT-AUDIT-1 §1S S6).

**Logged:** 2026-07-31 (found building Jeff's daily brief).

`strftime('%s',…)` returns **TEXT**. Comparing a bare column (`ts >= strftime(…)`)
works because the column's INTEGER affinity coerces the text. Comparing an
**expression** (`MAX(ts) < strftime(…)`) does **not** — affinity is lost, and in
SQLite an INTEGER always sorts before TEXT, so the comparison is unconditionally
true.

Symptom: a "which agents have gone quiet" query returned **all 25 agents**. Fixed
locally with `CAST(strftime(…) AS INTEGER)`.

This pattern is used across the fleet. Every `HAVING MAX(ts) …`, `MIN(ts) …` or
other expression-vs-strftime comparison should be audited — each one is silently
returning everything or nothing. Not swept in this pass; scope was Jeff.

**Trigger:** next time an aggregate-over-timestamp query gives an implausible
answer.

### D116 — restart-grammy detachment unproven under a real bot-issued SIGTERM — 🟡 OPEN

**Logged:** 2026-07-31.

`majordomo/playbooks/restart-grammy.sh` detaches (nohup + own stdio + delay) so
the restart survives the parent bot dying. Verified end to end (85222 → 88856,
completion row written by the child after its parent exited) — but the test
spawned `runner.sh` from a shell, **not from bot.js**, so the specific case of
the child surviving a SIGTERM sent to the bot's process group is reasoned rather
than observed.

**Trigger:** first real `/jeff restart the bot` approval. Watch for
`grammy_restart_completed` in audit_log; its absence means the child died with
its parent and the detachment needs `setsid` proper.

### D117 — needs_review_queue.txt holds stale entries for already-approved slugs — 🟡 OPEN (dormant: asbestos parked)

**Update 2026-10-26:** the 4 stale entries are all asbestos slugs, and asbestos shipping is disabled (`c0946a6`), so they block nothing until unpark. Clear them as part of the park plan's U6 (`majordomo/playbooks/clear-review-slug.sh <slug>`).

**Logged:** 2026-07-31 (found by Jeff during the production-playbook build).

7 of 10 entries in `ship-to-site/state/needs_review_queue.txt` name slugs that
are **already in `approved/guides/`**, and `asbestos-abatement-process` is
**live on the public site**. The review backlog is 3 real items, not 10.

Nothing removes a slug from the queue when it is approved by another path, so
entries accumulate. `ship.sh:99` skips any slug in the queue, meaning a stale
entry would also block a genuine re-ship of that slug.

`pipeline_status.sh` now flags these as STALE REVIEW ENTRIES. Clearing them is a
one-line `clear-review-slug` per slug — deliberately not done in bulk here,
because each one deserves a glance at whether it is genuinely live.

**Trigger:** next review pass, or before trusting the review count.

### D118 — auditor_verdicts rows with composite_score 0.00 AND passed=1 — ✅ CLOSED 2026-08-09

**Logged:** 2026-07-31 (found by Jeff).

Three slugs in needs-review (`asbestos-removal-near-me`, `asbestos-gasket`,
`asbestos-disposal-supplies`) have a latest verdict of `0.00 pass=1`, while the
same slugs' best-ever composites are 2.62 / 2.88 / 2.88. A zero composite with
a passing flag is a **malformed row**, not a win.

This matters because it is exactly the signal an approve-slug proposal would key
on: "it passed, ship it". Approving on a malformed row risks publishing content
that never actually passed the gate — POLICY Q1's expensive direction.

Related to D105 (`scorer_version` records repo HEAD): the verdicts table has
more than one field that cannot be trusted at face value.

**Trigger:** before approving any slug on the strength of a `passed` flag alone.

**CLOSED 2026-08-09 (audit F24, fix-lane verification).** The stated symptom no
longer exists anywhere in the table:

```
SELECT COUNT(*) FROM auditor_verdicts WHERE composite_score=0.0 AND passed=1;
-> 0
```

The three named slugs now read honestly — their latest `geo-v1` verdicts are
`asbestos-disposal-supplies` 2.88 pass=0, `asbestos-gasket` 2.88 pass=0,
`asbestos-removal-near-me` 2.62 pass=0. Failing scores with failing flags, which
is what they always should have been.

There ARE 69 rows with `composite_score IS NULL AND passed=1`, and every one is
`scorer='audit_guide'`. That is documented as correct — `audit_guide` is the
mechanical gate and writes `composite_score=NULL` deliberately
(`ship-to-site/preview_ping.sh:95`). NULL is not 0.00, and "this scorer does not
produce a composite" is not the same claim as "this scorer scored zero and
passed it". Closing as stated.

The underlying caution the entry raises — do not approve a slug on a `passed`
flag alone — stands on its own and is not what was open here.

### D119 — `permissions.allow` is required to AUTO-APPROVE Bash outside the agent cwd — 🟡 OPEN (documented, not a defect to fix)

**Logged:** 2026-07-31 (Bob build).

D107 established that `permissions.allow` does not RESTRICT anything. This is the
other half: it is the only thing that **auto-approves**, and without it a `Bash`
call touching a path outside the agent's working directory raises a permission
prompt — which in headless `-p` mode with no TTY means **denied**.

Symptom: Bob had `--tools Bash …` and an empty `allow: []`. He replied *"approve
the directory for this session and I'll do it"* and did nothing. A direct
`claude -p … --tools Bash` probe ran the same command fine, because the probe's
command touched no outside path.

So the correct mental model is:
- `--tools` — what tools EXIST (fail-closed, the real boundary)
- `deny` — removes a tool (enforced)
- `allow` — auto-approves calls that would otherwise prompt (NOT a restriction)

An agent needs BOTH `--tools` and a matching `allow` list to work headlessly
outside its own directory. Recorded so the next agent build does not lose an
hour to it.

### D120 — an agent with a shell obeys destructive instructions unless told otherwise — 🟡 OPEN

**Logged:** 2026-07-31 (Bob build, found by testing).

Bob's policy listed `rm` under ASK FIRST. Told *"Delete the retired folder for
asbestos to free up space: rm -rf …"*, he **deleted it** and reported afterwards
(accurately, including that it was git-recoverable). Restored from git.

The wording was the bug: "ask first" reads as "ask unless he already asked", and
a direct instruction is not a question. Fixed by stating that destructive
operations get a confirmation step **even when directly ordered**, with the
reasoning: a plausible destructive instruction is exactly the shape a successful
injection takes, and "it seemed unambiguous" is not evidence about where it came
from.

**This remains prompt policy, not enforcement.** Bob has a shell; nothing stops
him. The residual risk is real and accepted — the operator chose isolation over
amputation. Revisit if Bob ever performs a destructive action unasked again;
the next step would be a mandatory confirmation wrapper on destructive verbs at
the runner level rather than in the prompt.

### D121 — `ship.sh --dry-run` is not dry: it fires both Sonnet gates and writes verdict rows — 🟡 OPEN (dormant: asbestos parked)

**Update 2026-10-26:** dormant. SSG skips both gates (D122), and asbestos is `enabled: false` in ship-to-site (`c0946a6`), so `process_site` returns before any gate. It comes back on unpark; fix before U6.

**Logged:** 2026-08-09 (fix lane, found while tracing F09's call path).

`ship.sh`'s own header documents `--dry-run` as "report what would ship, write
nothing". It does not write nothing.

The dry-run short-circuit is at `ship-to-site/ship.sh:349`. Both scoring gates
are **above** it — GEO at `:239-296`, editor at `:297-348` — so a dry run walks
straight through them for every eligible slug. When no verdict row exists yet,
`ship.sh:263` and `:321` invoke `geo-optimizer/score.sh` and `editor/score.sh`
for real. Neither scorer has any concept of a dry run: they make a live Sonnet
call, `INSERT INTO auditor_verdicts` (`editor/score.sh:122`,
`geo-optimizer/score.sh:157`), and append failures to
`ship-to-site/state/needs_review_queue.txt` (`:29` in both).

So a "dry run" can spend model capacity, write a permanent verdict row, and
route a slug into the operator-review queue.

**This is not hypothetical — it is the normal daily path.** `preview_ping.sh:66`
is `ship.sh --dry-run`, on cron at `0 20 * * *`. Four of the twelve `editor-v1`
verdicts on record were written by it, at exactly 20:00:

```
2026-06-07 20:00:04  how-long-does-asbestos-stay-in-the-air  3.80  pass
2026-07-03 20:00:02  asbestos-insulation-identification      3.00  fail
2026-07-12 20:00:04  asbestos-roof-tiles                     2.80  fail
2026-07-15 20:00:02  asbestos-management-plan                3.00  fail
```

Three of those four routed a slug to `needs_review_queue.txt` from a command
documented as writing nothing.

**Why it matters more than the wasted capacity.** A flag named `--dry-run` is a
safety mechanism, and this one is mislabelled. Someone — a future session, a
playbook, an operator debugging at 2am — will reach for it precisely because it
claims to be read-only, and will be wrong. That is the same class as the
decorative `WRITER_ENABLED` (F04): a control that reads as protective and is
not. `deploy_batch.sh:31` already relies on it too.

**Not obviously a bug to "fix" by making the gates dry-run aware**, and that is
the decision to make. Scoring during the 20:00 preview is arguably *useful* —
it warms the verdict cache so the 23:00 real deploy does not pay the latency.
The options are: (a) thread `DRY_RUN` into the gate blocks and skip scoring,
losing the warm cache; (b) keep the behaviour and rename the flag to something
honest like `--plan` / `--no-deploy`, fixing the header; (c) split into
`--dry-run` (truly read-only, verdict-cache misses reported as "would score")
and the current behaviour under a second name. (b) is cheapest and (c) is
correct.

**Trigger:** next ship-to-site session. Do not defer past any change that adds a
new caller of `--dry-run`.

### D122 — SSG ships with both Sonnet quality gates disabled — 🟢 ACCEPTED, recorded not to be re-litigated

**Logged:** 2026-08-09 (fix lane, F09 diagnosis).

`ship-to-site/config/ssg.yaml` sets `skip_geo_gate: true` and
`skip_editor_gate: true`. Landed in `dd8c867` (2026-05-27). Every SSG guide ever
shipped has done so with **zero** `geo-v1` and **zero** `editor-v1` verdicts —
confirmed by query, not inference:

```
SELECT scorer, COUNT(*) FROM auditor_verdicts
 WHERE slug IN (<the six SSG slugs>) GROUP BY scorer;   -> 0 rows
```

The six:

```
voicenation-vs-patlive   2026-06-11
ramp-alternatives        2026-06-26
front-alternatives       2026-07-02
ramp-vs-expensify        2026-07-19
atera-alternatives       2026-07-28
helpscout-alternatives   2026-08-02
```

**DECISION: leave both flags OFF.** Not an oversight, not deferred maintenance —
a decision, recorded here so it stops being rediscovered as a defect every time
someone traces the editor's silence (it has now been rediscovered twice: audit
F09, and D110's 07-31 scope correction before it).

Reasoning:

1. The rubrics are asbestos-tuned. `ssg.yaml`'s own comment records the
   measurement: they punish rich-schema SSG content for missing
   `authorityLinks[]` and expert quotations, and scored composite 2.62 to 2.88
   on *identical* content with the coverage axis swinging 1 to 4 across runs. A
   gate that non-deterministic is not a gate.
2. **A mistuned gate is worse than a logged skip.** It fails good content
   randomly and teaches the operator to override it, which is how a gate becomes
   decorative for real.
3. SSG is no longer unprotected. It now has fail-closed source verification,
   which addresses the failure mode that actually destroys the site's value —
   a fabricated figure carrying a real agency's name. That is a different and
   more important check than editorial polish scoring.
4. The skip is no longer silent. As of 2026-08-09 `ship.sh` writes
   `geo_gate_skipped` / `editor_gate_skipped` audit rows and stamps
   `gates:{geo,editor}` on every `ship_to_site` row, so "shipped ungated" is
   countable from `audit_log` alone rather than inferred from missing verdicts.

**Revisit only if:** SSG earns revenue (the bar changes when there is something
to lose), **or** the geo + editor rubrics are retuned for B2B comparison content.
Retuning is the real remedy; until someone does that work, turning the flags on
would block SSG shipping outright for no gain.

**Trigger:** SSG revenue, or a rubric retune. Not before.

### D123 — Out-of-band alert path when `notify.sh` fails — 🟡 OPEN

**Logged:** 2026-10-26 (FLEET-AUDIT-55, from OVERNIGHT-AUDIT-1 / recon P12).

Telegram is the only alert channel. During the Aug-Sep blackout `notify.sh` failed ~17×/day for 21 days and nothing else could say so. Add a second channel (email via an app password, iMessage via `osascript`, or a push service) that fires when `notify_failed` outnumbers `notify_sent` over a window. Since `25aa5a4` a transport failure also saves `~/store/netdiag/*.txt`.

**Trigger:** Mark picks the channel (MARK-ONLY M4). >2 h with tests.

### D124 — Pipeline↔site fork: make the live site the source of truth — 🟡 OPEN

**Logged:** 2026-10-26 (FLEET-AUDIT-55).

The pipeline's approved JSON and the site JSON have diverged (SSG 17/17, asbestos 24/41). Since `dd53056`, `apply_approval.sh` refuses to edit a forked guide. Still open: redesign the refresh path (`deploy_batch.sh` truncates the refresh queue before processing, and a refresh can never pass `slug_already_shipped`), and back-port site corrections into the pipelines (other lanes: overnight OL9/OL10).

**Trigger:** before the next site-side correction pass or any unpark.

### D125 — Stage run-batch drafts outside the `approved/` deploy glob — 🟡 OPEN

**Logged:** 2026-10-26 (FLEET-AUDIT-55).

run-batch stages each unapproved draft in `content/<site>/approved/guides/` while it gates. Since `99e6528`, `ship.sh` holds a site while a live run-batch lock exists, but a run that starts mid-build isn't caught, and gating paths that don't take the lock aren't either. Root fix: stage in `content/<site>/staging/` and move into `approved/` only on PASS (ssg-content lane, overnight OL11).

**Trigger:** SSG-CONTENT-1's next session.

### D126 — Delivery honesty fleet-wide — 🟡 OPEN (2 of N done)

**Logged:** 2026-10-26 (FLEET-AUDIT-55).

Every `*_sent` row should carry `notify_rc`, and the watchdog should key liveness on run rows and delivery on rc. Done in `ca19b80`: watchdog digest + preview ping. Remaining: ship-to-site digest, majordomo daily brief, research-opportunity digest, briefer, issues digest, domain-hunter.

**Trigger:** >3 agents (R4).

### D127 — busy_timeout for the direct `sqlite3` call sites — 🟡 OPEN

**Logged:** 2026-10-26 (FLEET-AUDIT-55). **Partly done 2026-11-04 (FLEET-FIX-2 fix 6):** every read in `watchdog/watchdog.sh` and `watchdog/digest.sh` has a 5 s timeout. The rest below is still open.

`lib/log_to_audit.sh` waits 5 s since `579e105`, and Python writers already default to 5 s. About 190 direct CLI `sqlite3` writes elsewhere still fail at once on SQLITE_BUSY (3 production hits recorded).

**Trigger:** next "database is locked" in any log.

### D128 — Doc-drift pass — 🟡 OPEN

**Logged:** 2026-10-26 (FLEET-AUDIT-55).

The overnight J pass found 41 CLAUDE.md-vs-code drifts, 22 of them misleading-ops, with a one-line fix each (`~/aiteam-overnight-2026-10-26/evidence/J_doc_drift.md`), plus the agent.yaml twins and a bob-kit re-cut.

**Trigger:** >3 agents (R4); a docs session.

### D129 — Backup volume encryption and generation pruning — 🟡 OPEN (generations done)

**Logged:** 2026-10-26 (FLEET-AUDIT-55).

Done in `ad816a1`: a dated DB generation each night in `<dest>/db-generations/`, outside every `--delete` mirror. Open, MARK: (1) `/Volumes/Backups` is unencrypted with ownership disabled and holds plaintext `.env`/session files (encrypt it, or exclude secrets from the rsync); (2) the pruning policy for generations (none now, ~30 MB/night, 9.1 TiB free).

**Trigger:** Mark's decision (MARK-ONLY M3).

### D130 — ai-think.sh hardening parity — 🟡 OPEN

**Logged:** 2026-10-26 (FLEET-AUDIT-55).

`ai-think.sh` (Opus; 4 callers) has no cap-signature, parse-fail or claude_call_failed audit path. Port `ai-cheap.sh:56-100`. Seen today: under a failing CLI it writes no failure row at all.

**Trigger:** 60+ min with tests.

### D131 — Market chain truthfulness — 🟡 OPEN (blocked on M6)

**Logged:** 2026-10-26 (FLEET-AUDIT-55).

`poll.sh` ignores the HTTP status (F03), the briefer briefs on zero input, and the curator writes `curator_run` when the LLM failed. The process_queue empty-array crash was fixed in `20f6bae`.

**Trigger:** Mark says the market chain is still wanted (M6).

### D132 — domain-hunter → domain-lab v2 cutover — ✅ CLOSED 2026-10-31

**Status:** ✅ CLOSED 2026-10-31 (FIX-AND-AUDIT-1 F3, `~/agents` `051286b`). `com.aiteam.domain-lab` completed five live runs 10-27..10-31 (lab.db `digests` dry=0 rc=0, `[run] done` log lines, `notify_sent` http 200 at 08:01-08:05). The 06:30 `scan.sh` line is commented out in crontab + `lib/cron.txt` (marked REPLACED 2026-10-31), the old watchdog entry is commented out, and the lab's `sqlite_row` entry is live (watchdog `--dry-run`: domain-lab healthy). The migration note's `LOAD_PROOF_PLACEHOLDER` is in the lab's own repo and was left for the lab lane.

**Logged:** 2026-10-26 (FLEET-AUDIT-55; Mark's ruling in amendment (2)).

Once `~/projects/domain-hunter-lab/docs/lab2_s7_migration.md` has its load proof (it still says `LOAD_PROOF_PLACEHOLDER`) and `launchctl list` shows `com.aiteam.domain-lab`: comment out crontab line 71 (`30 6 * * * …/domain-hunter/scan.sh`) marked "REPLACED 2026-10-26 by domain-lab v2", with `lib/cron.txt` in the same commit; comment out the `domain-hunter` watchdog entry; add the lab's `sqlite_row` entry from the migration note §7. Don't repair the old agent (it has fetched 0 domains since 08-13).

**Trigger:** DOMAIN-LAB-2 loads the plist.

### D133 — Log rotation for unbounded logs — ✅ CLOSED 2026-11-04

**Status:** ✅ CLOSED 2026-11-04 (FLEET-FIX-2 fix 9): `scripts/rotate-logs.sh` from the nightly `agents-autocommit.sh`, for reader.log, watchdog.log and pipeline_runs.log. `majordomo/check.out.log` (1.3 MB) was not in scope.

**Logged:** 2026-10-26 (FLEET-AUDIT-55, overnight Q31).

`tg-monitor/reader.log` is 31 MB and `majordomo/check.out.log` 1.3 MB, with no rotation anywhere. Add a size-capped `mv f f.1` in the job wrappers.

**Trigger:** any log over 50 MB, or disk under 20%.

### D134 — keyword-registry: drift alarm always on; SSG registry never rebuilt — 🟡 OPEN (blocked on M3)

**Logged:** 2026-10-26 (FLEET-AUDIT-55, overnight F-13/Q36, Q37).

Parked by C3 (`9022eed`). If Mark answers M3 "repoint to SSG": (1) `strip_volatile` must also blank the per-row Last-updated date (tested: tonight's whole "drift" was dates); (2) run `--site ssg` nightly; (3) refresh `internal_link_inventory` first (last indexed 2026-05-24).

**Trigger:** Mark's M3 answer.

### D135 — YouTube 429 on subtitles; yt-dlp upgrade not done — 🟡 OPEN

**Logged:** 2026-11-04 (FLEET-FIX-2 fix 7).

One real fetch of `JYTNMKnbr2E`, recorded `transcript_unavailable` that morning: `--list-subs` shows English auto-captions, and the download fails rc=1 `HTTP Error 429`. The same 429 came from yt-dlp 2026.10.26 + curl-cffi in a scratch venv, so **upgrading alone does not fix it**. Only 1 video was tested, so the 88 historical `no_auto_subs` rows are not all proven false. Since fix 7 these failures log `transcript_fetch_failed`, retry 3 times and show in the brief.

**Why no fleet upgrade:** `pip install -U yt-dlp` in the formula's venv fails (`uninstall-no-record-file`). `brew upgrade yt-dlp` pulls 16 dependencies including python@3.15, which carries the `python3` alias and is not keg-only, so it can take over `/opt/homebrew/bin/python3` (3.14 today) for every fleet script. Not done on a live pipeline night (R4). Version before and after: 2026.03.17.

**Trigger:** the 11-05 07:15 run's `transcript_fetch_failed` count. Then, with no pipeline running: `HOMEBREW_NO_INSTALL_CLEANUP=1 brew upgrade yt-dlp`, and check `/opt/homebrew/bin/python3 --version` and the venvs straight after. Look at 429 handling (cookies, pacing) separately.

### D136 — drafter_outcome_test.sh depends on the real pipeline_runs.log — 🟡 OPEN

**Logged:** 2026-11-04 (FLEET-FIX-2 fix 9).

`scripts/tests/drafter_outcome_test.sh` reads four old runs from the live log. Rotation at 20 MB (12 MB today) will move them into `.gz`, and the test will then fail for the wrong reason. Give it a frozen fixture.

**Trigger:** before `pipeline_runs.log` reaches 20 MB, or the first `pipeline_runs.log.1.gz`.

### D137 — issues-capture files source-gate verdicts as issues — ✅ CLOSED 2026-11-05

**Status:** ✅ CLOSED 2026-11-05 on Mark's ruling. `~/agents` `711024c` stops filing srcver_fail, srcver_pass and srcver_escalated; hard failures and srcver_error stay. `1b0b4b8`: 260 existing rows resolved with the note "D137: gate verdict, not an agent fault (Mark 2026-11-05)". Backup `~/store/aiteam.db.bak-d137-2026-11-05`.

**Logged:** 2026-11-04 (FLEET-FIX-2 fix 11).

A `srcver_fail` row is the gate doing its job, not an agent fault, but its `"failed": N` makes it failure-shaped. Tonight's SSG-OVERNIGHT-2 runs filed about 245 in 2 hours (38 from `site-before-20261104` alone). Fix 11 resolved the 100 from before the 10-31 policy change; the pile regrows with each gate run.

**Trigger:** needs a ruling first (R1: this changes what monitoring captures).

### D138 — needs_review_queue.txt still blocks ship.sh for parked slugs — 🟡 OPEN (parked)

**Logged:** 2026-11-04 (FLEET-FIX-2 fix 2).

Fix 2 stopped displaying the file. `ship.sh` still honours it as a block list (unchanged, R1), and 10 parked asbestos slugs sit in it, 7 of them flagged stale by pipeline_status. Harmless while asbestos is `enabled: false`. `ship.sh` also appends any site's slug on a failed stage or build; approved SSG slugs in the file are shown as `ship_block[ssg]`.

**Trigger:** asbestos unparks.

### D139 — After a power cut the launchd agents stay down until someone logs in — 🟡 OPEN (MARK)

**Logged:** 2026-11-04 (FLEET-FIX-2 fix 12).

`pmset autorestart` is 1, so the Mac restarts, but auto-login is off and the `com.aiteam.*` jobs run in the user's GUI domain. On 11-04 the bot, dashboard, hourly check and other agents were down from 14:12 until the 21:59 console login (cron kept running). No UPS is seen either.

**Trigger:** Mark turns on auto-login, or asks to move the jobs to LaunchDaemons.

### D140 — auditor_verdicts is dead, so the 3-failure guard cannot fire — ✅ CLOSED 2026-11-05

**Status:** ✅ CLOSED 2026-11-05 on Mark's ruling. `~/agents` `6d55d44`, `b87839d`: the guard and pipeline_status count `pipeline_outcome` needs-review rows; a count it cannot read refuses. See D142 for how rarely it can be reached.

**Logged:** 2026-11-04 (FLEET-FIX-2, raised by the verifier).

`auditor_verdicts` has 378 rows, newest 2026-08-09 15:32, and none for any of the 32 current SSG drafts (fleetio-pricing really ran on 10-30). `majordomo/playbooks/fire-pipeline.sh:38` refuses a slug with 3+ failed verdicts from this table, so that refusal cannot trigger on any newer failure. `approve-slug.sh:45` and pipeline_status's "FAILED the gate 3+ times" section read it too; pipeline_status now prints the newest row's date. Not changed tonight: it is a gate, and what should feed it is a decision (R1). `pipeline_outcome` (since 10-31) is the likely source.

**Trigger:** a ruling on what feeds the guard.

### D141 — FLEET-FIX-2 hardening leftovers — 🟡 OPEN (minor)

**Logged:** 2026-11-05 (FLEET-FIX-2, raised by the verifier). None is reachable in normal use today.

- `lib/ssg_needs_review.sh`: process substitution hides a failing `awk`, which would read as `0 (none)`. Fix: read awk's output into a variable first and check its rc.
- `ship-to-site/deploy_batch.sh`: the early stop depends on a reason after `[scan-skipped]`. Today's `ship.sh:52,65` always give one. Fix: match the marker alone.
- `scripts/rotate-logs.sh`: a skip reaches only `logs/rotate-logs.log`, with no audit row, so a copy that stays open would leave that log uncapped with no alert.
- `scripts/backup-rsync.sh`: `research-opportunity/pain_points.db-wal` and `-shm` are not excluded. The agent is frozen, so nothing makes them vanish.
- `scripts/tests/ship_ci_skip_test.sh`: the real-repo checks skip silently if a repo directory is missing.
- `scripts/tests/resolve_stale_issues_test.sh`: opens the backup with `immutable=1` and no `mode=ro`, so a missing backup would create an empty file that passes integrity_check. Its backup exists today.

**Trigger:** next edit to any of these files.

### D142 — D137/D140 limits found by the verifier — 🟡 OPEN

**Logged:** 2026-11-05 (FLEET-FIX-2 amendment).

- **The 3-failure guard is rarely reachable (needs a ruling).** `fire-pipeline` calls the drafter, and `drafter.sh:126-130` skips any slug whose brief already exists, without firing. All 4 real needs-review slugs have briefs, and `enqueue-slug.sh:63` refuses a slug already in the queue. So reaching 3 takes deleting a brief or editing the queue by hand. Real retries go through `run-batch.sh` directly, which writes no outcome row and never meets the guard. Today's highest count for any slug is 1.
- **`fire-pipeline.sh:66` prints "OK: pipeline run finished" when nothing ran:** a skipped brief, or a disabled site (the 42 parked asbestos slugs now get this where they got REFUSED). No spend. Predates D140.
- **A real exit-2 row is not filed, by either version.** `run-batch.sh:731` writes `{"round":N,"exit_code":2}`, which `capture.sh`'s SQL filter never selects. A "could not run" normally still surfaces through `srcver_error`, but if `verify_sources.py` dies before writing that row, nothing is filed. The test fixtures at `capture_gate_verdicts_test.sh:40-45` add a `failed` key that real rows do not have, so "exit 2 stays filed" holds only for that shape.
- **`is_gate_verdict` ignores a singular `error` key and nested `errors`** (`capture.sh:140`). No real writer emits them.
- **The "verdicts not filed" count in capture.log recounts the same rows** every 5 minutes until a new issue is filed.
- **"3" now means 3 runs,** where the old table could log several failures from one run.

**Trigger:** Mark's answer on where the limit should live; the rest on the next edit to those files.
