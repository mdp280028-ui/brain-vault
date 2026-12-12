# AITEAM Opportunity Scout — Build Report (OPP-SCOUT-1, D075)

**Started:** 2026-12-11 21:10 PT (Claude Code, Fable 5.2)
**Scope:** OPP-SCOUT-1 plus the "agent operators" amendment (A1–A9), which arrived during recon and is built in from the start.
**Finished:** 2026-12-11 22:10 PT
**Status:** BUILT, TESTED, SCHEDULED. No stop condition was hit. `~/agents` commit `83ce53c`. First scheduled run: Monday 2026-12-14 03:10.

**In one paragraph:** the scout runs Mon/Wed/Fri at 03:10 as three separate Opus sessions (find, check and score, then Python load and render). Tonight it imported 35 ideas from the three old docs and found 25 new ideas in one real Monday-lens run that took 13 minutes and $3.19 of Max-subscription value (not real dollars). All 8 tests passed. The ledger holds 60 ideas; the ranked file is `~/brain/projects/aiteam/opportunities/AITEAM_Opportunity_Ideas_Ranked.md`.

---

## 1. RECON (read-only; written before any edit)

### 1A Docs read
PRIME.md, HANDOFF.md (last updated 2026-10-31), POLICY.md, LESSONS.md (searched for headless / cron / tools / timeout lessons), D075 in DEFERRED.md (line 700).

- D075 as written is the old design (Reddit/HN pollers, own SQLite file, Sonnet rubric with an `agent_runnability` gate, coverage check against existing sites). The rulings in OPP-SCOUT-1 replace it: ledger in `aiteam.db` (`opp_` tables), no filter on low scores, no tailoring, three separate sessions.
- PRIME says "All retrieval goes through retrieve_context()". The scout's research sessions read no brain files at all (R3), so this does not apply to them.
- HANDOFF phase line: "Revenue: none yet (Scaling Rules: 1+ sites live, 0 revenue = do not scale)". The scout is a new agent built on Mark's direct instruction; noted, not a blocker.

### 1B How claude is called today
| Caller | Model flag | Tools | Timeout | token_usage |
|---|---|---|---|---|
| `lib/ai-think.sh` | `--model opus` (resolves to `claude-opus-5-5`; 38 rows in the last 10 days) | none passed (default tool set) | `perl alarm`, 1200 s default | `log_token_usage.sh <json>` with `AGENT_ID` |
| `lib/ai-do.sh` | `--model sonnet` (override to opus allowed) | optional `AI_DO_TOOLS` → `--tools` | `perl alarm`, 3600 s default | same |
| `scout/run.sh` | `--model sonnet --max-turns 15` | `--tools WebSearch WebFetch Read` (fail-closed) + `.claude/settings.json` deny list | `perl alarm`, 600 s | same, `AGENT_ID=scout` |

- `log_token_usage.sh` reads the `--output-format json` result, inserts **one row per model in `modelUsage`** (ts, agent_id, model, input, output, `costUSD`, correlation_id, session_id, cache read, cache write), then calls `check_cost_caps.sh`.
- **ai-think.sh maps to Opus** (`--model opus` → `claude-opus-5-5`). It cannot pass a tool list, has a single timeout, and kills by SIGALRM on one process only. So per R5 the scout calls `claude` headless directly and writes token_usage through the same `log_token_usage.sh`.

**CLI flags confirmed with `claude --help` (v2.1.346) and live probes from a cron-like `env -i` shell (G8):**
- `-p`, `--model`, `--max-turns`, `--tools`, `--allowedTools`, `--strict-mcp-config`, `--setting-sources`, `--settings`, `--permission-prompts none`, `--output-format stream-json --verbose`, `--max-budget-usd` all exist.
- `--tools WebSearch WebFetch Agent`: the session's init event lists exactly `Task` (the sub-agent tool), `WebSearch`, `WebFetch`. A helper agent asked to run `echo hi` reported it has no shell. A helper asked to write `/tmp/x.txt` had no write tool.
- `--tools WebFetch Agent` (CHECK): no search tool, in the session or in helpers.
- WebFetch needs an allow rule in headless mode. Without `--allowedTools WebFetch` it is refused ("haven't granted it yet").
- **Finding 1 (R3):** with the normal HOME, Claude Code attaches the account email to every session. A FIND session would have seen it. With an isolated HOME (token passed in the environment) the session reported no email, no CLAUDE.md, no memory.
- **Finding 2 (R3):** a session started under `~/agents/` loads `~/agents/CLAUDE.md`. `--setting-sources user` with the isolated HOME stops this (canary test: a CLAUDE.md with a canary word in the parent folder was not seen).
- **Finding 3:** the user's claude.ai connectors (Ahrefs, Gmail, Drive…) are MCP tools and `--tools` does not remove them. `--strict-mcp-config` does (init event: `mcp_servers: []`).
- **Finding 4:** a `PreToolUse` hook passed with `--settings` can hard-stop searches and fetches at a count (probe: third search refused at a limit of 2). It does not fire under `--safe-mode`, so safe mode is not used.
- Web search requests are billed under the Haiku model inside the same session; `modelUsage` shows both models, so token_usage gets one row each.

### 1C Frozen agents
- **idea-agent and research-opportunity are frozen since 2026-11-04**, commit `b295ac6` ("freeze: idea-agent and research-opportunity cron lines until first revenue (FLEET-FIX-2 fix 8)"). Four cron lines carry `# FROZEN 2026-11-04 until first revenue (Scaling Rules)`. Last idea-agent run: 2026-11-04 07:11, healthy (79 s, 1 idea). **Cause: an operator decision, not a fault.**
- research-opportunity was also parked earlier: `RESEARCH_OPPORTUNITY_ENABLED=false` (2026-10-26, asbestos park plan). Its last token_usage row is 2026-08-13; its last failures (2026-09-03) were `connect_failed` on every call, during the Aug–Sep network blackout noted in HANDOFF.
- **Would the scout inherit it?** No shared wrapper, kill switch, cost cap or PATH fault is behind the freeze. Two things are shared in a general way: (a) the scout obeys `SYSTEM_PAUSED` / `LLM_SPAWN_ENABLED` like everything else; (b) a network outage would fail any web agent, and the scout records that as FAILED with the cause.

### 1D Telegram helper
`~/agents/lib/notify.sh "<message>" [plain|HTML|MarkdownV2]`. Splits at 4,000 chars on line ends, retries transport faults 3 times. **Success = exit code 0 plus an `audit_log` row `notify_sent` (http 200)**; failure = exit 4 and `notify_failed`. `TELEGRAM_OUTBOUND_ENABLED=false` makes it a stub (`notify_stub`). `NOTIFY_DEBUG=1` prints Telegram's `message_id`.

### 1E Kill switches and cost cap
- Switches live in `~/agents/config/.env`: `SYSTEM_PAUSED=false`, `LLM_SPAWN_ENABLED=true` (both read today). `SYSTEM_PAUSED` is the env value; the file `~/store/flags/SYSTEM_PAUSED` is only a marker written by the cap script (not present today). **S3 is clear.**
- Cap: `lib/check_cost_caps.sh`, run after every token_usage insert. **Soft $25** → `DRAFTER_PAUSED` flag + Telegram, drafter pauses. **Hard $50** → rewrites `.env` to `SYSTEM_PAUSED=true`, every wrapper refuses to call claude, manual review. Figures are Max-subscription value (as-if-API dollars), not real money. Spend of `majordomo`, `scout`, `orchestrator`, `telegram_bot_orchestrator` is counted in a separate $20 lane.
- Reset: launchd `com.aiteam.cost-cap-reset` at 00:00 local (`scripts/reset-caps.sh`).
- Today's pipeline-lane total: $0.36. Last 8 days: $0.06–$3.40 per day.

### 1F Watchdog
An agent is covered by adding an entry to `~/agents/watchdog/expected_schedule.yaml` (actor_id, cron_pattern, signal_type `audit_log`, `expected_actions`, grace_minutes, check_window_hours). The probe looks for any listed action by that actor inside the window. The file's own rule: list only actions the agent really writes, and never list a failure action.

### 1G Migrations and crontab
- `~/agents/lib/migrations/YYYY-MM-DD_<name>.sql`, idempotent (`CREATE TABLE IF NOT EXISTS`), additive only, never edited after being applied. Agents apply their own migration at start (link-monitor/check.sh does this).
- **`lib/cron.txt` is the source of truth; `crontab -l` is identical to it today** (diff empty). Convention: edit cron.txt, back up the live crontab, install with `cat file | crontab -` (the file-argument form has failed before), then diff.

### 1H Jobs between 00:00 and 06:00 local
| Time | Job | Scheduler |
|---|---|---|
| 00:00 | cost-cap reset | launchd |
| 02:00 daily | librarian (finishes in ~10 s; last four runs 02:00:07–02:00:12) | cron |
| 06:00 daily | watchdog digest; Mondays also link-monitor | cron |
| every 5 min | tg-monitor reader, issues-capture, issues notify, site-care first-cycle | cron / launchd |
| every 15 min | watchdog, site-care job 12 | cron / launchd |
| hourly at :00 | majordomo check; watchdog heartbeat (hourly from load) | launchd |

Parked or frozen (not running): keyword-registry 03:00, domain-hunter 06:30. The machine does not sleep (`pmset sleep 0`; up 37 days), and the 02:00 librarian has fired every night this week, so cron at night is reliable now.

**Chosen start: 03:10, Mon/Wed/Fri.** The default 02:10 is only 10 minutes after the librarian, so it fails the "30 minutes clear before" rule. 03:10 has 70 minutes clear before (since 02:00) and is clear to 04:40 and beyond (next fixed job 06:00). The every-5/15-minute and hourly jobs cannot be avoided at any time; they are light and are not counted. A 60-minute run ends by 04:10.

### 1I Old idea docs
All three found, each in two or three byte-identical copies (sha256 checked):
- `PASSIVE_INCOME_SCORECARD_KNOWLEDGE_TRANSFER.md` (26 KB) — `~/Desktop/Downloads/` and `~/Desktop/OldMacFiles_Sorted/06-Ideas/`
- `ai_agent_revolution_10_ideas_ranked.md` (32 KB) — `~/Desktop/Downloads/` and `~/Desktop/OldMacFiles_Sorted/08-Masters-Canonical/`
- `AITEAM_Master_Rankings_v4.md` (71 KB) — `~/Desktop/Downloads/`, `OldMacFiles_Sorted/08-Masters-Canonical/` and `~/Desktop/AITEAM FILES/00-canonical/oldmac-imports/`

Copied (not moved) from `~/Desktop/Downloads/` into `opportunities/seed_docs/` at the start of Phase 2.

### Other recon notes
- Another session's untracked file `docs/AITEAM_Fleet_Check_3_2026-12-11.md` is in the brain repo. Not touched.
- `**/workspace/` is git-ignored in `~/agents`, so the scout's runtime state goes in `opportunity-scout/workspace/`.
- Highest D-number today: D142. D075 already exists, so no new number is needed.

---
## 2. DECISIONS (things the prompt left open, decided conservatively)

| # | Decision | Why |
|---|---|---|
| D1 | **Start time 03:10** Mon/Wed/Fri, not the default 02:10. | 02:10 is 10 minutes after the 02:00 librarian. 03:10 has 70 minutes clear before and is clear past 04:40. |
| D2 | **Direct headless `claude` call, not `ai-think.sh`** (R5). Model `--model opus`, the same as ai-think.sh. token_usage is written by the same `lib/log_token_usage.sh` the wrappers use, agent ids `opportunity-scout-find`, `-check`, `-seed`. | ai-think.sh cannot pass a tool list or these timeouts. No shared library was edited. |
| D3 | **Each session runs with an isolated HOME** (`workspace/claude-home`), an empty working folder, `--setting-sources user`, `--strict-mcp-config`. | Recon findings 1–3: otherwise FIND sees the account email, `~/agents/CLAUDE.md`, and the account's Ahrefs/Gmail/Drive connectors. R3 says the research step gets no operator information. |
| D4 | **Runtime fail-closed check.** run.py reads each session's init event and kills the session if any tool outside the list, or any MCP server, is present. | A CLI update could change what `--tools` means. The run then fails loudly instead of researching with a shell. |
| D5 | **Search/fetch budget is enforced by a hook** (`budget_hook.py`), not only stated in the prompt. Calls past 40 searches / 30 fetches are refused. CHECK gets one fetch per link plus 10 spare and no search tool. | A budget only in the prompt is a request. |
| D6 | **Ideas are emitted one by one and read from the stream**, so a session killed at its timeout keeps what it already produced. The run is then PARTIAL with the cause, not FAILED. A session killed with nothing kept is FAILED. | A 40-minute research session lost whole at minute 40 is the worst outcome. |
| D7 | **Ideas CHECK did not reach are loaded as "not scored yet"** with the cause, shown at the end of the table, and checked first on the next run (up to 30). | R1: every idea found is recorded. They carry no score until a link check has happened. |
| D8 | **Proof and Income ceilings are computed in Python** from CHECK's per-link verdicts. Only links marked `supported` that show money from outside customers count. Ceiling by best counted link: payment-verified 5; listing financials or platform-shown 4; named business 3; self-reported 2 (3 if two or more separate sites). No counted link: Proof 1 **and Income 1**. Seller-only (A5): 2. The final Proof is the lower of CHECK's score and the ceiling. | R13, A5, A6. Income 1 with no counted link is my reading of "only money from outside customers counts"; it is strict. |
| D9 | **Cost cap test uses the soft cap ($25), not the hard cap ($50).** Expected cost = the largest of the last three measured runs; $15 before any run is measured. Each session also gets `--max-budget-usd` = room left under the cap. | "Never trip the cap": the soft cap pauses the drafter, which is also a trip. |
| D10 | **`OPP_SCOUT_ENABLED` lives in `opportunity-scout/scout.env`.** If the key is added to `config/.env` it is obeyed too; "not true" in either place stops the scout. Missing everywhere = no run. | `config/.env` is outside the lane (G2). |
| D11 | **Old-doc ideas are scored by the extraction session** against the same anchors, then Python forces Proof ≤ 2, confidence ≤ 3, proof level "not re-checked". Items in the old docs that are not income ideas (internal tools, add-ons to one existing site) are not imported. | R16 needs a score to rank them; R3 rules out site add-ons. |
| D12 | **Seed import runs at the start of a scheduled run** (10-minute limit, taken out of the hour) when a new doc is waiting, and can be run alone with `--seed-only`. Docs are marked imported only when the session finished cleanly. | Files dropped later import on the next run (R16). |
| D13 | **Dedup:** title reduced to a token set (lower case, plurals and filler words such as "AI", "agent", "automated" dropped). Same idea = equal sets, or overlap ≥ 75%, or one set inside the other covering ≥ 60%. FIND's `update_of` and CHECK's `duplicate_of` also merge. A merge adds evidence to the existing row; nothing is lost. | R9. |
| D14 | **Throttle counts completed runs since the last pick**, not since the start. A skipped Wed/Fri run sends one notice in total until the next pick. | R19 says one notice; R17 says every skip sends a message. R19 is the more specific rule. |
| D15 | **A skip for a kill switch or the cost cap sends a message every time** it happens (up to 3 a week). | R17. |
| D16 | **Statuses:** OK, PARTIAL (something was cut short; cause listed), FAILED, SKIPPED. Throttle counts OK and PARTIAL as completed. | G6. |
| D17 | **Watchdog and cron.txt were edited** (one entry, one block). They are outside the G2 lane list but R21 and Phase 4 order both. Named in the commit. | - |
| D18 | **T7 and T8 are one execution:** the real Monday run was started through `run.sh` under `env -i`. The seed import was a second `env -i` wrapper run. | A second full run would cost another hour and about the same Max-sub value for no new information. |
| D19 | **A9 fixture is tested at the loader** (a CHECK result that says "supported, claimant sells: yes" and asks for Proof 5 comes out as 2). The live T1 covers the three planted fakes. | A live seller page that stays put and stays unverified cannot be planted from here. |
| D20 | **A run on a day other than Mon/Wed/Fri needs `--lens`**; with none it does nothing. | The lens is set by weekday (R7). |

---
## 3. WHAT WAS BUILT

`~/agents/opportunity-scout/`: `run.py` (runner), `oppscout.py` (ledger, dedup, score, ceilings, pick), `render.py`, `budget_hook.py`, `run.sh` (cron wrapper), `pick.sh`, `prompts/` (`find.md`, `lenses.json`, `check_score.md`, `seed_extract.md`), `families.txt`, `scout.env`, `agent.yaml`, `CLAUDE.md`, `tests/`.
Outside the folder: `lib/migrations/2026-12-11_opportunity_scout.sql` (4 new `opp_` tables), one block in `lib/cron.txt` + crontab, one entry in `watchdog/expected_schedule.yaml`, the D075 entry in DEFERRED.md, this report, `opportunities/` in the brain.

Amendment A1–A9 is in: the agent-operators track with 10 searches and 8 fetches reserved (FIND prompt), `agent_platform` / `platform_locked` / `claimant_sells` fields, the seller-only Proof ceiling of 2, the outside-money rule, the "Agent platform" table column, `claimant sells` beside each evidence link, the Telegram line `agent-operator ideas: N new`, and the Friday seller-only share.

---

## 4. TEST RESULTS

Sign-off rule used: a test is PASS only if it was executed and the evidence below was read from the database, the file or the process table. "The file exists" is not counted.

| Test | Mark | Evidence |
|---|---|---|
| **T1** planted fakes, real CHECK+SCORE session, scratch DB | **PASS** (first attempt, 0 fix attempts) | `https://example.com/` with a claimed "$4,000 a month" → `unsupported` ("only the 'Example Domain' placeholder"), Proof 1, Income 1. A 404 page with a claimed "Stripe-verified $2,300" → `link dead` ("HTTP 404"), Proof 1. A domain that does not exist → `link dead` ("ENOTFOUND"), Proof 1. 3 fetches, 57 s, $0.14. |
| **T1 / A9** only claim from a course seller | **PASS** (at the loader; see D19) | CHECK result "supported, claimant sells yes, Proof 5" stored as Proof 2 with the reason written into the row. Two sellers on separate sites: still 2. Seller but payment-verified: 5 (not capped). Token-volume only: Proof 1, Income 1. |
| **T2** same idea, reworded title | **PASS** | Run 1 "Done-for-you podcast show notes service run by AI agents", run 2 "AI-agent-run show notes service for podcasts (done for you)" → 1 row in `opp_ideas`, 2 evidence rows, second run new=0 updated=1. Two wordings inside one batch also merge; a different idea stays separate. |
| **T3** score arithmetic | **PASS** | all 5s → 100; all 1s → 20; three mixed vectors → 65, 51 (51.25 floored), 58 (58.75 floored, not 59). |
| **T4** render | **PASS** | Scores in file order 76, 76, 56, 56, not scored; ID order in the file equals the ledger's score order; 5 table rows + 1 dropped row = 6 ledger rows. Agent-platform column and `claimant sells` present. |
| **T5** kill switch and cost cap | **PASS** | `SYSTEM_PAUSED=true` → row SKIPPED, zero claude calls, one message naming the switch. `OPP_SCOUT_ENABLED=false` → same. $12.50 spent + $15 expected against $25 → SKIPPED "cost cap", zero claude calls, one message. Nothing loaded by any of the three. |
| **T6** hung child | **PASS** | Fake claude that hangs and starts its own child: both pids dead after the 6 s limit; run row FAILED "FIND hit its 6 s hard timeout; child process group killed; nothing could be kept"; one failure message; a bystander `sleep` started by the test in another session was still running. Extra: a session cut off after writing one idea → run PARTIAL, that idea kept and checked. |
| **T7** real Monday-lens run, production DB | **PASS** | See section 5. 6 of 6 target families covered (no warning). |
| **T8** cron wrapper under `env -i` | **PASS** | Both production runs (seed import, then the Monday run) were started as `env -i HOME=… LOGNAME=… SHELL=/bin/sh PATH=/usr/bin:/bin /bin/sh -c '…/run.sh …'`; both exit 0, log in `opportunity-scout/logs/run.log`. T7 and T8 are the same execution (D18). |

Offline suite: `tests/run_tests.py`, **32 checks, 32 passed**, scratch database, fake claude. It also covers: a session that reports an extra tool (Bash) is killed and the run FAILED; the auto-throttle (12 runs, one notice, Monday still runs, one pick restores Wednesday); `pick.sh` with no argument refuses; seed import forces Proof ≤ 2 / confidence ≤ 3 and does not import a doc twice; the Friday roll-up lines; "no ideas found" as a named zero.

Honest limits of the testing:
- After T7, one fix went into `run.py`: Telegram confirmation now matches the audit row by this message's size (another job's send landed 14 seconds earlier and could have been taken for ours). Re-tested: offline suite 32/32, and one live send confirmed against its own row (audit_log 56950). The Monday run itself was not repeated.
- The Wednesday and Friday lenses, the Friday roll-up and the seller-only share have run only against the fake claude.
- FIND did not use helper agents in the real run, so the budget hook is proven on the main session only (the stream count is the second counter).
- First warning sign seen during the build: 3 of 31 offline checks failed on the first run; cause was the runner refusing a deliberately tiny FIND limit, fixed in the runner (it now tests time left, not the limit).

---

## 5. FIRST-RUN NUMBERS (all cost figures are Max-subscription value, not real dollars)

| | Seed import (run 1) | Monday lens (run 2) |
|---|---|---|
| Started | 21:37:52 | 21:43:09 |
| Duration | 5 min 7 s | 13 min 17 s (FIND 7 min 54 s, CHECK 5 min 22 s) |
| Status | OK | OK |
| Ideas | 35 imported (13 + 11 + 11 from the three docs) | 26 found: 25 new, 1 update, 0 rejected, 0 unchecked, 0 parse failures |
| Agent-operator ideas | - | 13 new |
| Target families covered | - | 6 of 6 |
| Searches / fetches | 0 / 0 | FIND 27 of 40 searches, 30 of 30 fetches (1 more refused by the hook); CHECK 26 fetches for 26 distinct links (35 link uses) |
| Link verdicts | not re-checked | 32 supported, 2 blocked, 0 unsupported, 0 dead |
| Tokens (in / out / cache read / cache write) | 2 / 37,837 / - / - | 835,426 / 168,850 / 1,322,004 / 148,250 |
| Max-sub value | $1.27 | $3.19 (FIND $2.05, CHECK $1.14) |
| token_usage rows | `opportunity-scout-seed` | `opportunity-scout-find` and `-check`, one row per model (Opus + Haiku) |
| Telegram | delivered, audit_log 56942 | delivered, audit_log 56948 (http 200, 2,186 chars) |
| Audit row | 56943 `opp_run_complete` | 56949 `opp_run_complete` |

- The run used a third of its hour and 27 of 40 searches. The full budget was available; FIND stopped when its fetches ran out.
- Session tool lists reported by claude: FIND `Task, WebFetch, WebSearch`; CHECK `Task, WebFetch`; seed none. MCP servers: none in all three.
- The FIND prompt contains none of: the account email, "asbestos", "mmm2", "AITEAM" (grep count 0).
- Ledger now: 60 ideas. Top new: OPP-0053 personal finance data bridge for AI agents (72), OPP-0050 paid agent skills and personas store (72), OPP-0051 agent-native social posting API (70).
- The seller rule fired for real: OPP-0049 (a how-to PDF sold by the person telling the story) has two supported links, both `claimant sells: yes`, and Proof 2.
- Today's total after the build: $5.60 against the $25 soft cap (the recon probes ran outside the wrapper and are not in token_usage; they came to roughly $0.80).

**Blocked sources in the Monday run**
- indiehackers.com: HTTP 403 on two product pages.
- acquire.com: one listing 404; two listing pages came back empty to the link check (JavaScript app or login wall); one listing not fetched because the fetch budget was used up.
- dev.to: one post 404.

Messages sent to Mark's Telegram tonight by this build: 3 (seed import result, Monday run result, one short delivery-check message).

---

## 6. CLOSE

| Step | Mark | Evidence |
|---|---|---|
| Crontab block | **DONE** | Re-read right before writing; live crontab equalled `lib/cron.txt`. Block appended to `cron.txt`, installed with `cat lib/cron.txt \| crontab -`. Diff old vs new: 9 added lines, 0 removed. crontab == cron.txt after. Backup: `opportunity-scout/workspace/crontab.backup.2026-12-11_before_opp_scout`. Line: `10 3 * * 1,3,5 /Users/mmm2/agents/opportunity-scout/run.sh --trigger cron >> …/logs/cron.log 2>&1` |
| Watchdog | **DONE** | Entry `opportunity-scout` (actions `opp_run_complete`, `opp_run_partial`, `opp_run_skipped`; window 80 h). `watchdog.sh --dry-run`: `[healthy] opportunity-scout window=80h last_seen=2026-12-11 21:56:26 action=opp_run_complete`. |
| Commit | **DONE** | `83ce53c`, 21 files, staged by explicit path. Message names the migration, cron.txt and the watchdog file. |
| D075 | **DONE** | Marked BUILT with what differs from the old design. D-number check first: highest is D142, D075 already existed, no new number taken. |
| Report | **DONE** | This file. |

---

## 7. LEFT OPEN

1. **Tokens of a killed session are unknown.** claude reports tokens only at the end, so a session killed at its timeout adds nothing to `token_usage`. The run row and the Telegram message say "unknown" when it happens. Not seen yet.
2. **CHECK's `payment_verified` label is a model judgment.** Several top ideas have Proof 5 from TrustMRR pages. The numbers on the page are read and noted (for example OPP-0038: "$17 last 30d", which gave Income 1), but whether a category page counts as payment-verified for one startup on it deserves a spot check before trusting a Proof 5.
3. **Indie Hackers and Acquire block plain fetches.** Both are named sources in R7/A3. They are logged as blocked each run; no workaround was attempted.
4. **`workspace/runs/` is never pruned** (prompts, raw streams, results; a few MB per run).
5. **HANDOFF.md was not updated** (outside the lane in G2). The next ctx save should add the scout.
6. **The auto-throttle will start after 12 completed runs with no pick** (about four weeks). One `pick.sh ID` resets the count.
7. **Brain files are uncommitted** (`opportunities/`, this report, DEFERRED.md); the 23:55 brain auto-commit will take them. Another session's untracked files in the brain were not touched.
8. **Seen, not mine, not touched:** the watchdog dry-run shows `domain-lab` missing since 2026-11-22.
9. **Title dedup can merge two different ideas with near-identical names.** A merge adds evidence to the older row, so nothing is deleted, but the newer wording is not kept.
