# AITEAM fleet check 3, 2026-12-11 (FLEET-CHECK-3)

Claude Code (Opus 5.5) on the Mac mini. Started 2026-12-11 ~21:00 PT. Fix cutoff (R9): 2026-12-12 05:00 PT.

> **STATUS 2026-12-29 19:10 PT: UNFINISHED.** The session stopped for a machine shutdown. Phases 1 and 2 are done. Phase 3 and Phase 4 are not.
>
> - **Fixes are durable.** All 13 fix commits are in the real repos' HEAD (checked 12-29): ssg-content `add689e` and agents `bfc9f68 a5ef22d 6835c86 b118d1e 11613ac`, both pushed; ssg-site-care `3611ce5 7b784c2 36a31a0` and domain-hunter-lab `05abc76 4c0b0f9 d03c61f 59cf21e`, local only (those repos have no remote).
> - **Real-run sign-offs on 12-11:** ✅ FC3-05, FC3-06 (check.sh), FC3-04 (watchdog, 22:00 alert), FC3-01 (job 15, 23:30 run flagged /fleet-tracking/), FC3-15 (backup 23:30: sources=10, ssg-site-care mirrored). Nothing else was confirmed on a real run.
> - **Phase 3 (independent verifier) did not finish.** It was still re-running the lab tests when the shutdown came. No fix has been independently confirmed or reverted. Re-run Phase 3 from the SHAs above.
> - **Phase 4 not done.** There is no final summary, MARK DECIDES block or final Telegram. OPEN_ITEMS, HANDOFF, LESSONS and DEFERRED (next free D143) are not updated. The drafts are in `docs/fc3_unfinished/`; they date from 12-11, so check them first.
> - **Staged items** (not applied, need Mark) are in `docs/staged/FC3-*`.
> - **Still broken as of 12-11:** FC3-01 wrong Service Fusion prices live (hub and 2 guides); FC3-02 34 corrected guides unshipped; FC3-06 3 guides held; FC3-07 job 8 never succeeds; FC3-08 job 2 cap; FC3-09 no site-care watchdog entries; FC3-10 transcript 429s. None of these has been re-checked since 12-11.

_Summary goes here at close (Phase 4)._

---

## Phase 1: Recon (read-only)

### G2 pre-flight (21:14 PT)

- Other Claude Code sessions: 4, all started 11-04 22:06 to 22:32 and still running 37 days later (PIDs 37409 cwd `~/projects`, 37835 cwd `~/agents`, 38077 cwd `~/projects/domain-hunter-lab`, 70565 cwd `~/projects`). Mine is PID 35202.
- Uncommitted changes: `~/brain` 3 untracked YouTube files from 12-10 (tg/YouTube monitor output, picked up by the 23:55 autocommit); `domain-hunter-lab` untracked dossiers 11-05 onward (see 1I). All other repos clean.
- Worktrees: `smartsourceguide` has the leftover `~/projects/ssg-site-2026-11-04` worktree on `fix/ssg-2026-11-04` (5753742, 11-05).
- Locks: `ssg-content/.claude/scheduled_tasks.lock` from 2026-06-08 (pid 99306, dead). No `index.lock`, no run-batch lock at 21:14.
- No file another session has modified was touched. All edits in Phase 2 go through fresh clones or worktrees.
- **21:38: a fifth session appeared** (PID 37061, started ~21:16, cwd `~/agents`). It is building `~/agents/opportunity-scout/` and `lib/migrations/2026-12-11_opportunity_scout.sql` (untracked) and running its own `claude -p` tests. Its files are off limits to this loop. Note: the 23:50 `agents-autocommit.sh` (`git add -A`) will commit whatever it has left in the tree.

### G4 no-edit windows (built from the real schedule, PT)

| Job | Scheduled | No edit to its code, no ship to site |
|---|---|---|
| preview ping | 20:00 daily | 19:30-20:30 |
| site-care job 1 (pace guard) | 22:40 daily | 22:10-23:10 |
| deploy_batch | 23:00 daily | 22:30-23:30 |
| site-care job 15, backup | 23:30 daily | 23:00-00:00 |
| domain-lab | 07:15 daily | 06:45-07:45 |
| drafter (fire-pipeline, run-batch) | 09:00 daily, plus any time a run-batch lock is held | 08:30-09:30 and while locked |
| site-care editing jobs | 10:00, 10:30, 11:00, 12:00, 13:00, 23:30 (job by calendar) | 30 min either side of each |
| site-care job 12 (uptime) | every 15 min | never clear; job 12 code not edited at all (R8, stricter reading) |

Ship-to-site freeze: no site push by me at any time (R4 forbids hand edits anyway).

### 1A Machine (checked 21:14-21:20 PT)

| Item | Found | Evidence |
|---|---|---|
| Date, uptime | Fri 2026-12-11 21:14 PT, up 37 d 7 h | `uptime`; `kern.boottime` = 2026-11-04 14:12:53 |
| Boots/shutdowns since 11-05 | **None.** Last boots 11-04 14:10 and 14:12 (the power loss FF2 fix 12 described; `kern.shutdownreason` still shows `uv,vddmain_uvlo uv,vdd_boost_uvlo por`). Last clean shutdown 10-31 14:41 | `last reboot`, `last shutdown` |
| Sleep | `sleep 0`, `autorestart 1`, `powernap 1` | `pmset -g` |
| Auto-login | **Off** (no `autoLoginUser`). FileVault off | `defaults read /Library/Preferences/com.apple.loginwindow`, `fdesetup status` |
| Network | **Wi-Fi en1** (192.168.1.23); en0 inactive | `route -n get default`, `ifconfig` |
| UPS | **None visible** (`Now drawing from 'AC Power'`, no UPS line) | `pmset -g ps` |
| Disk | `/` 325 GiB free of 460; Backups 9.1 TiB free (15 GiB used); TimeMachine 3.5 TiB free (107 GiB used); ActiveSSD 3.6 TiB free (~1 MB used) | `df -h` |
| Memory, swap | 24 GiB, 45% free, swap 0 | `vm.swapusage`, `memory_pressure` |
| Biggest logs | watchdog.log 13.7 MB, pipeline_runs.log 13.6 MB (frozen since 12-01), tg-monitor reader.log 8.4 MB, majordomo check.out.log 4.5 MB, capture.log 3.2 MB, notify_telegram.log 2.2 MB. All under the 20 MB cap | `find -size +2M` |
| Log rotation | Runs nightly 23:50 from `agents-autocommit.sh`; every night "under the cap". Last real rotation 11-04 22:31. check.out.log, capture.log and notify_telegram.log are **not** in the rotation list (growing, small) | `logs/rotate-logs.log` (111 lines) |
| Claude Code | **2.1.346, self-updated at 21:10 tonight** from 2.1.318 (`versionBeforeUpdate` in `~/.claude.json`; package.json mtime 21:10:09; npm debug logs 21:10). HANDOFF still says 2.1.316. npm global install under `/opt/homebrew/lib/node_modules`. The four 37-day-old sessions run the old binary in memory | as stated |
| Node, Python | node v26.0.0 (`/opt/homebrew/bin/node`). `python3` is **3.14.5** under cron and launchd PATH (`/opt/homebrew/bin` first), 3.12.13 in an interactive shell (python@3.12 libexec first), 3.9.6 at `/usr/bin` | `which -a`, `--version` |
| Folder access from launchd | **OK** for Downloads, Desktop, Documents, /Volumes/Backups, /Volumes/TimeMachine, /Volumes/ActiveSSD. Probe ran as a one-off `launchctl submit` job (removed after). Default launchd PATH has no `claude` or `node`, so each plist must set PATH (all fleet plists checked do). No "Operation not permitted" in any launchd err log | `scratchpad/fc3/launchd_probe.txt` |
| Someone at the Mac | `UserIsActive` (USB mouse input 7 s before the check). Not a fleet fact; noted because Mark may be at the desk | `pmset -g assertions` |

### 1B Timeline: gaps over 6 hours since 11-05

**Zero, of the kind "read OK, none found".** The longest silence in `audit_log` since 2026-11-05 08:00 is under 2 hours, and the same holds with the pure monitors (watchdog, heartbeat, issues-capture, check) excluded. Last `audit_log` row 21:15:02 tonight; last `token_usage` row 07:15:51 today. The machine has not been down since the 11-04 power loss.

What the timeline does show is **work stopping while monitoring kept running**:

| Date | What stopped | Evidence |
|---|---|---|
| 2026-11-24 23:01 | Last nightly deploy (`deployed` ramp-vs-brex). 16 nights since: `deploy_batch_empty` | audit 4 `deployed` rows since 11-05, last 11-24; site `main` last commit 58f8b28 11-24 23:00 |
| 2026-11-24 18:00 | Last site-care records commit (see 1G) | `git -C ssg-site-care log` |
| 2026-12-01 09:07 | Last drafter-fired pipeline run (nextiva-pricing). Queue drained: `pending 0` every day since 12-02 | audit `queue_low` rows 53202..56795; `drafter_queue.txt` 83 ✓ + 10 comments, 0 pending |
| 2026-12-01 23:40 | Last ssg-content auto-commit (nothing to commit since) | `git -C ssg-content log` |
| 2026-11-04 22:00 | Last operator conversation with the bot: `conversation_log` has 0 rows since 11-05 | `conversation_log` |

### 1C Inventory (checked 21:20-21:35 PT)

Sources: `crontab -l` (== `lib/cron.txt`), `launchctl list`, every plist in `~/Library/LaunchAgents` (25 files, 24 loaded; `site-care.first-cycle` finished 11-05 and unloaded itself, harmless if reloaded), `audit_log`, job logs. "Consumer" = Telegram (HTTP 200 `notify_sent` at that slot), file, commit or live page. Last 7 days of each Telegram slot checked: all 200 (1J).

| Job | Schedule | Last real run (evidence) | Exit | Last real output | Reached consumer | Status |
|---|---|---|---|---|---|---|
| assignment-drafter | cron 09:00 | 12-11 09:00 `drafter_tick_started` + `queue_low pending 0` | 0 | **Nothing drafted since 12-01** (nextiva-pricing) | queue-low Telegram daily | **SILENT (starved)**: queue 0 pending since 12-01 |
| run-batch (pipeline) | fired by drafter | 12-01 09:07 `pipeline_outcome` | 0 | needs-review | outcome line Telegram | SILENT (no input) |
| deploy_batch | cron 23:00 | 12-10 23:00 `deploy_night_line` "Shipped: none (0 of 2)" | 0 | last real ship 11-24 ramp-vs-brex | night line Telegram nightly | OK (empty by input; 3 approved held, FC3-06) |
| preview_ping | cron 20:00 | 12-11 20:00 `preview_ping_sent` | 0 | ping | Telegram 200 | OK |
| ship digest | cron 07:00 | 12-11 07:00 `shipping_digest_sent` | 0 | digest | Telegram 200 | OK |
| watchdog | cron */15 | 12-11 21:15 `watchdog_check_complete` | 0 | healthy=35 missing=0 | alerts on transition | OK (but blind to site-care, FC3-09; lab check weak, FC3-04) |
| watchdog digest | cron 06:00 | 12-11 06:00 `watchdog_digest_sent` | 0 | digest | Telegram 200 (digest.log empty since 05-18; audit is the record) | OK |
| watchdog-heartbeat | launchd hourly | 12-11 21:01 `heartbeat.out.log` "ok" | 0 | ok | log only | OK |
| issues-capture / notify / digest | cron */5, */5, 06:05 | 21:15 capture.log; 06:05 digest "soft_24h=17 open_hard=57" | 0 | rows filed | Telegram 200 | OK |
| tg-monitor reader / analyzer | cron */5, 07:00 | reader.log 21:15; analyzer 07:00 "classified=67 … delivery=telegram_bot" | 0 | digest | Telegram (own bot path) | OK |
| market scribe poll / process_queue / curator / briefer | 07:00 / 07:15 / 08:15 / 08:45 | all 12-11 | 0 | brief sent; **transcripts 1 fetched, 22 failed today** | Telegram 200 08:45 | **FAILING (inputs)**: FC3-10 |
| orchestrator diary | cron 23:45 | 12-10 23:45 `diary_written` | 0 | diary | file | OK (no known reader, OPEN_ITEMS) |
| librarian | cron 02:00 | 12-11 02:00 "moved 0, skipped 1" | 0 | nothing to sort | file moves | OK (idle) |
| notes-agent | cron Sun 10:00 | 12-06 "no inbox files to sort" | 0 | none | — | OK (idle) |
| gsc-submit digest | cron 08:00 | 12-11 08:00 "total=43 listed=12" | 0 | reminder | Telegram 200; **12-10 `digest_failed`** one-off | OK (S4 one-off, FC3-30) |
| link-monitor | cron Mon 06:00 | 12-07 06:06 "no status changes" | 0 | silent by design | alert on change (3 since 11-05) | OK |
| content-autocommit asbestos / ssg | cron 23:35 / 23:40 | ssg last commit 12-01 (nothing to commit since) | — | — | push | OK (idle) |
| agents-autocommit + rotate-logs | cron 23:50 | 12-10 23:50 "Everything up-to-date", rotation "under the cap" | 0 | — | push | OK |
| brain-autocommit | cron 23:55 | 12-10 23:55 commit 938c1c8, pushed | 0 | commit | GitHub | OK |
| backup | launchd 23:30 | 12-10 23:30:48 `backup_ok` (37/37) | 0 | mirror 15 G | /Volumes/Backups | OK (single disk, FC3-15) |
| cost-cap-reset | launchd 00:00 | 12-11 00:00:01 `caps_reset` (37/37), "env_rc=0 flags_rc=0" | 0 | flags cleared | .env + flags | OK; no cap tripped since 11-05 |
| jeff-brief | launchd 07:30 | 12-11 07:30 `daily_brief_sent` | 0 | brief | Telegram 200 | OK |
| majordomo-check | launchd hourly | 21:00 "32 checks — 29 OK, 3 WARN" | 1 (WARN exits 1) | health | file, injected into Jeff/Bob | OK, **but the queue line lies (FC3-05)** |
| grammy-bot | launchd KeepAlive | PID 35833 since 11-04 21:59, TCP to Telegram ESTABLISHED | running | — | — | **UNKNOWN (answering)**: 0 operator messages since 11-05, FC3-31 |
| dashboard | launchd KeepAlive | PID 35825, :3141 200, latest audit row 21:30 tonight | running | current data | browser | OK |
| domain-lab | launchd 07:15 | 12-11 07:15-07:55, digest 200 | 0 | **"Checked 0, sent 0"; model dead since 11-23** | Telegram 200 | **FAILING, reported as OK** (FC3-03/04) |
| site-care jobs 1-15 + summary | launchd (16 labels) | all on schedule (1G) | 0 except job08=1 | see 1G | see 1G | job 8 FAILING; editing jobs OFF-ON-PURPOSE (Google pause) |
| idea-agent, research-opportunity | cron lines FROZEN 11-04 | last audit 11-04 07:11 / 11-04 11:00, no token rows since | — | — | — | OFF-ON-PURPOSE, still frozen |
| keyword-registry, backlink-prospector | cron PARKED 10-25 | last 10-26 / 08-30 | — | — | — | OFF-ON-PURPOSE |
| domain-hunter (old) | cron REPLACED 10-31 | last 10-31 06:30 | — | — | — | OFF-ON-PURPOSE |

- Scheduled twice (cron and launchd): **none** (cost-cap reset and domain-hunter cron lines are commented).
- Plists pointing at missing paths: **none** (every ProgramArguments target exists).
- Frozen jobs not frozen: **none**.
- Running with no doc: none found beyond Claude Code's own git fsmonitor daemons and the 4 other CC sessions.
- `~/agents` folders with no schedule and no caller (known dead code, OPEN_ITEMS): auto-refresh, fix-runner, skills, _template, exports; editor and geo-optimizer run only as ship gates (`*_gate_skipped` for SSG).

### 1D Database (on a fresh copy; the live DB is never opened read-only, see FC3-39)

- `PRAGMA integrity_check`: **ok**. `journal_mode` wal. WAL 0 bytes (checkpointed). DB 37.5 MB.
- Growth since the 11-05 05:00 backup: audit_log +14,032, token_usage +1,076, agent_issues +427, link_monitor_* +103, hive_mind +36, gsc_submission_queue +3. Zero growth in source_verifications (17,793; the gate now keeps its store in files), auditor_verdicts (378, dead since 08-09), conversation_log (160: **no operator chat since 11-05**), majordomo_runs (43).
- Stale locks: none (`/tmp/run-batch-ssg-content.lock` absent, no `index.lock`). One stale `ssg-content/.claude/scheduled_tasks.lock` from 2026-06-08 (dead PID 99306), harmless.
- Issue pile: **682 open** (57 hard, 625 soft). Top: `transcript_fetch_failed` 406 (all since 11-05, FC3-10), idea-agent 111 (frozen agent, old), unknown `claude_call_failed` 47, assignment-drafter hard 41 (Jun-Aug), `timeout_kill` 15 (Jun), `transcript_metadata_failed` 11, site-care `job_failed` 4.
- **D137 live:** 788 gate-verdict rows since 711024c (721 fail, 61 pass, 6 escalated), **0 filed**.
- **D140 live:** `fire_pipeline_guard_test.sh` PASS on current code, incl. junk DB, no DB and no table → REFUSED. Real slugs at 3+: 0.
- **Cost-cap reset fires:** `caps_reset` on 37 of 37 nights at 00:00:01; no cap tripped since 11-05 (max day $22.26 Max value, 11-05; soft cap $25).

### 1E Content pipeline

- **Drafter runs since 11-05: 27, all one slug a day, 11-05 to 12-01.** Outcomes: **2 approved** (pulseway-vs-ninjaone 11-11, ramp-vs-brex 11-24), 25 needs-review. Then 10 days of nothing: queue 0 pending (83 ✓, 10 comment lines).
- Approval rate by week: W44 0/4, W45 1/7, W46 0/7, W47 1/7, W48 0/2, W49 0/0. **2 of 27 = 7%.** Failing checks: SAT1 ×7, src FAIL_TIER/ABSENT ×7, PRICING_GUARD ×3, other AuditKit ×6, auditor ×4.
- needs-review: **60** drafts (40 on 11-05).
- Approved but not shipped: **3, 36 days old** (gong-alternatives, outsourced-sdr-services, ringcentral-alternatives; approved 11-05 by SSG-OVERNIGHT-2; held by site-care job 1's pace guard 11-05 22:40 "3 new this week, limit 4"; ship.sh has skipped each 107 times). FC3-06.
- Deployed rows since 11-05: 3 batch (dialpad-alternatives 11-05, pulseway-vs-ninjaone 11-11, ramp-vs-brex 11-24), all 200 live. Deployed-without-live 0; live-without-record 0 (1H).
- Guide counts: site data 44 = sitemap 44 = live 44; ssg-content approved 32 (29 on site + 3 held; 15 site guides predate the pipeline or were shipped by hand).
- Leftovers: worktree `~/projects/ssg-site-2026-11-04` (313 MB) on branch `fix/ssg-2026-11-04`, pushed, **61 commits on 34 guides never merged** (FC3-02). site-care branch `unconfirmed/rulings-1-2-third-attempt` (by design).
- **b2b-telemarketing-companies ESCALATION_MISSING_DRAFT (11-05 00:58): cause proven and fixed** (auditor moved the draft itself; ssg-content 5f17e1a, 22e3dc5, 8945f27). 0 such rows since. The slug sits in needs-review, never re-run.

### 1F Gates (sandbox copies only)

| Gate | Plant | Result | Evidence |
|---|---|---|---|
| Source gate (real `verify_sources.py`, sandbox HOME, stub audit, adjudication off) | ramp-vs-brex body `$15` → `$19` on ramp.com/pricing | **FAIL_ABSENT** both runs | `scratchpad/fc3/gate/reports/wrong1,wrong2` |
| Source gate, correct price | original `$15` per user per month, ramp.com/pricing | **VERIFIED TIER1** both runs | `reports/c1.json`, `correct2` |
| Source gate, same input twice | correct ×2, wrong ×2 | identical verdicts | as above. Limit: the adjudicator path (model) was off; its repeatability rests on F6's stored verdicts |
| AuditKit (both passes as run-batch runs them) | one per family: S1 word count, SEO1/2 title, SAT1 n-gram, V1 em dash, FAQ2 bold, FRESH1 old date, CAP1 no capsule figure, TBL1 no table, L1 no links, SPEC1 no numbers, G1 | **all FAIL** as planted; baseline PASS both passes | `scratchpad/fc3/gate/ak/*.json`, `ak.sh` |
| AuditKit TOPIC1/TOPIC2 | vendor names removed from all prose, left in citation URLs | **PASS 3/3 (should fail)** | FC3-16 |
| AuditKit INTENT1 | intro + takeaway stripped of intent words | **PASS 2/6** (matches `pricing` inside URLs in the early body) | FC3-16 |
| AuditKit FAQ1 | 1 FAQ | WARN only, by design (`FAQ1_MIN` WARN below) | not a must-pass |
| Kill switches (real scripts, sandbox HOME, stub claude/curl/git/audit) | SYSTEM_PAUSED, LLM_SPAWN_ENABLED on ai-cheap/ai-do/ai-think; TELEGRAM_OUTBOUND_ENABLED; MAJORDOMO_ENABLED; BOB_ENABLED; MAJORDOMO_SCOUT_ENABLED; PUBLISHER_DEPLOY_ENABLED + halt.flag on ship.sh; drafter halt.flag + SYSTEM_PAUSED | **20/20 PASS**, each with a passing control | `scratchpad/fc3/ks/killswitch_test.sh` |
| Site-care rails (`test_rails.py`, scratch clone, harness refuses real targets) | budget 6th page, ship windows, SITE_CARE_ENABLED and every switch, planted price, failed live check → revert | **144/144 PASS** in 42 s; with the budget, blackout and revert rails stubbed the suite FAILS (4, 10, 4 fails) | `scratchpad/fc3/sc/` |
| 3-failure guard | unreadable count (junk DB, no DB, no table) | **REFUSED** | `fire_pipeline_guard_test.sh` RESULT: PASS |

### 1G Site-care (read-only sub-agent, figures re-checked against vendor pages today)

| Job | Expected runs since 11-05 | Actual | Last run | Exit | Status |
|---|---|---|---|---|---|
| 1 pace | 36 | 36 | 12-10 22:40 | 0 | OK (holds 3 approved slugs since 11-05, FC3-06) |
| 2 prices | 6 | 6 | 12-07 10:11 | 0 | **UNKNOWN**: 83 of 110 flagged prices never judged (40-call cap hit every run), 64 fetches UNKNOWN; exits 0 on partial (FC3-08) |
| 3 technical | 37 | 37 | 12-11 10:36 | 0 | OK (apex 307, Mark-only) |
| 4 links | 5 | 5 | 12-08 10:05 | 0 | OK; edits paused since 11-25 |
| 5 linker | 37 | 37 | 12-11 11:00 | 0 | OK; edits paused |
| 6 GEO | 37 | 37 | 12-11 12:00 | 0 | OK; 0 ships ever |
| 7 decay + year | 10 | 10 | 12-11 10:00 | 0 (12-02 was 1) | **FAILING** (decay never ran); year sweep 0 of 39 titles, paused (FC3-14) |
| 8 cannibal | 1 | 1 | 12-03 10:02 | **1** | **FAILING**: never succeeded, `gsc_copy.sh` times out at `ls ~/Downloads` (FC3-07) |
| 9 indexing | 5 | 5 | 12-09 10:00 | 0 | OK: 5 of 12 indexed, 12 Serper queries of a 60/week cap, balance 1252 |
| 10 trust | 1 | 1 | 12-04 10:00 | 0 | OK |
| 11 radar | 6 | 6 | 12-10 10:12 | 0 | UNKNOWN (partial: 31 vendor pages unreadable) |
| 12 uptime | ~3,540 | 3,484 (max gap 16.4 min) | 21:24 | 0 | OK. TLS www 29 days, domain 116 days |
| 13 Google | 37 | 37 | 12-11 07:00 | 0 | OK; pause on (Dec core update, `end: None`, 17 days) |
| 14 scan | 37 | 37 | 12-11 13:06 | 0 | OK; npm 2 vulns, no non-breaking fix |
| 15 hubs | 36 (+extras) | 49 | 12-10 23:30 | 0 | OK; edits paused; 0 hub edits since 11-08 |
| summary | 37 | 37 | 12-11 18:00 | 0 | OK (Telegram 200 daily). Records commit a no-op since 11-24 because nothing changed; git exit codes ignored |

- **Live edits since 11-05: 24 ships**, all SHAs in site `main`, all still live. **Auto-reverts: 0.** Budget ledger: 25 tokens for 24 commits (one hub ship counts SITEWIDE + hub), no night over 5. **Adds up.**
- **Figure check (only 2 site-care edits carried figures, both hubs; all 22 figures checked, no sampling needed):** 17 match the vendor's page today, **5 wrong: Service Fusion on `/fleet-tracking/`** (live $208/$245/$325/$382/$533; vendor today $220/$259/$339/$399/$552), under the heading "Published prices, checked today" (checked 11-06). The same stale Service Fusion prices are live on `field-service-management-software-quickbooks` and `best-field-service-management-software-for-small-business`. Job 2 has proposed $208→$220 every run since 11-16 and is blocked by rail b (page fails the source gate) or the call cap. FC3-01.
- Google pause: set by job 13 on 11-11 (Nov core), cleared 11-24, set again 11-25 (Dec core). Blocks jobs 4, 5, 6, 7, 8, 11, 15: edits blocked on 30 of the last 31 days. No TTL. 12-09 Telegram said "Edits resume" when only the spam update ended. 7 ships landed inside rollouts (job 13 polls once at 07:00). FC3-13.
- Starved: no Search Console export anywhere; job 7's "please export" Telegram can never fire because the copy hangs first.
- TLS/domain today: www cert `notAfter Jan 10 2027` (29 days), apex cert 30 days (job 12 checks www only), domain 2027-04-07 (116 days). Matches job 12.
- Error-folding suspects (read, not run; see 1M): `summary.py` ignores git exit codes; `run.py` exits 0 on `partial`; `opus.py` unreadable call counter reads 0 (cap fails open); `job09` unreadable `indexing.json` resets the weekly Serper usage (paid cap fails open); `job13` an empty feed deletes the pause.

### 1H Live site (read-only sub-agent, 75 requests, 21:18-21:26)

- Sitemap: **51 URLs, 51/51 200**, canonical = URL 51/51, indexable 51/51, **JSON-LD 133/133 parse**, 54 unique internal hrefs all 200. No failures.
- **Live = fresh build of main `58f8b28`: 54/54 pages byte-identical** (rendered HTML, RSC payload, JSON-LD) apart from Vercel's buildId and chunk hashes. All 605 `$` figures in the 44 guide files appear live.
- Guides: 44 data = 44 sitemap = 44 live.
- Hubs: open it-support 12, answering-services 9, fleet-tracking 10, helpdesk-support 3, spend-management 8; closed (noindex, out of sitemap) soc2-compliance 1, voip-phone 1, sales-engagement 0. **No open hub under 2 guides.** Shipping the 3 held slugs would open sales-engagement and voip-phone.
- robots.txt allows all, names the sitemap; matches the repo. lastmod = each guide's `dateModified`; **18 guides edited by site-care kept their old lastmod** (S4).
- Indexing (job 9, 12-09): 5 of 12 recently shipped guides indexed; pulseway-vs-ninjaone dropped out on 12-09; **32 of 44 guides never checked**.
- Redirects: `https://smartsourceguide.com` **307** (should be 308, Mark-only); **`https://smartsourceguide.vercel.app/` serves the live site 200, `index, follow`, no redirect** (canonical points to www).

### 1I Domain lab (read-only sub-agent)

- 37 of 37 runs started 07:15 and finished (36-83 min); digest reached Telegram 37/37 (HTTP 200 `notify_sent` at the same second as each `digests` row).
- **Since 11-23 every model call has failed: 1,400 calls, 0 OK**, error `Failed to authenticate: this login reached its time limit and cannot be renewed`. The lab runs `claude -p` with the plist's env only and never loads `CLAUDE_CODE_OAUTH_TOKEN`, so it relied on the interactive login, which expired. Topic step: 0 on-topic / 95-117 UNKNOWN daily; dossiers 0; sends 0. FC3-03.
- **The digest says `Zero at: topic_classification 0 (filtered_out)`** (`pipeline._funnel()` labels any zero-out as filtered_out, ignoring UNKNOWN); launchd exit 0; watchdog checks `MAX(ts) FROM digests WHERE rc=0` only. Only the Monday `[TEST] FAILED` lines (11-23, 11-30, 12-07) showed it. FC3-04.
- Sources: SnapNames 37/37, park.io 37/37, GoDaddy 34/37 (truncated zip `BadZipFile` 11-08, 11-19, 12-02), expireddomains DISABLED (by design).
- UNKNOWN names return next day, so new names read fell from 119/day to 14-34/day.
- Disk: 13 G total (data/cc 8.1 G dated 10-25, data/sources 4.1 G never pruned, lab.db 624 M).
- Max-subscription value used: $0.30, $0.53, $0.56 in the three weeks to 11-22; $0 since (all calls fail before spending). **Sends: 0 every week; 0 lifetime.**
- Note: Mark ran `/login` at the start of this session (21:00). That likely renews the interactive login the lab was using, so tomorrow's 07:15 run may work by accident. The durable fix is the token (Phase 2).

### 1J Messaging

- Bot (`grammy-bot`, PID 35833) alive since 11-04 21:59, TCP ESTABLISHED to Telegram. **No operator message in 37 days**, so "answering" end to end is UNKNOWN (FC3-31).
- Probes through their own scripts (one cheap message each): **Jeff** `majordomo/run.sh` → "pong" (7.6 s); **Bob** `orchestrator/run.sh` → "pong" (8.3 s); **Scout** `scout/run.sh` → "The capital of France is Paris." (2.9 s, $0.02 Max value, file in `scout/out/`).
- Digests, last 7 scheduled days (12-05..12-11), matched to a `notify_sent` HTTP 200 within 4 min of the slot: watchdog digest 06:00 7/7, issues digest 06:05 7/7, ship digest 07:00 7/7, tg-monitor analyzer 07:00 7/7 (log), lab digest ~08:00 7/7 (1I), morning brief 07:30 7/7, gsc digest 08:00 7/7, market brief 08:45 7/7, drafter queue-low 09:00 7/7, site-care line 18:00 7/7, preview ping 20:00 7/7, deploy night line 23:00 6/6 (tonight pending).
- YouTube monitor (market scribe): **406 `transcript_fetch_failed` vs 47 fetched since 11-05**, all `HTTP Error 429`. yt-dlp 2026.03.17 ("older than 90 days"); probe tonight: subtitle list works, download 429; "no impersonate target is available". FC3-10.

### 1K Watchdog

- 35 active entries cover every cron/launchd job in 1C except: **all 16 site-care labels** (the 11-04 migration note was never applied) and the lab's real output (checks digest rc only). FC3-09, FC3-04.
- Alerts since 11-05: 2 real (12-04 `market-channel-audiking` after a poll timeout; 12-10 `gsc-submit-digest` after `digest_failed`), both recovered next day; 1 `heartbeat_probe_unknown` (sqlite busy, 11-07, correctly not alerted). False alerts: 0.
- Sandbox: stale actor (orchestrator diary rows removed from a DB copy) → `healthy->missing`, `watchdog_alert` row, Telegram text; control copy healthy. Unreadable DB → `unknown|evidence_query_failed` (`watchdog_unknown_test.sh` PASS).

### 1L Backups (read-only sub-agent; restores done)

- Nightly rsync: 37/37 `backup_ok`, last 12-10 23:30:48 (22 h), drive found by UUID `E77DF891-…` (matches `/Volumes/Backups` today). 15 G mirror = sources (lab 13 G). Single `--delete` generation; `aiteam.db` has 46 dated generations.
- Time Machine: latest 2026-12-11 20:49 (0.6 h), hourly, 73 backups.
- **Both are on one physical 14 TB USB disk** (disk4 holds both containers). FC3-15.
- GitHub: brain-vault, agents-vault, ssg-content, smartsourceguide all equal local main (pushed 12-10, 11-05, 12-01, 11-24). **ssg-site-care and domain-hunter-lab have no remote.** ssg-site-care is **not in the nightly rsync** either (Time Machine only).
- Restores to `/tmp/fc3-restore/`, diffed: rsync mirror 3 files identical + lab.db `quick_check ok` + db generation `integrity_check ok`; Time Machine 2 files identical (`tmutil restore`); GitHub 4 files identical (local objects; ls-remote SHAs equal).

### 1M Error-folding sweep

| Suspect | Proven how | Result |
|---|---|---|
| `majordomo/check.sh` queue line counts raw lines, not pending entries | real data: 93 lines, 0 pending → `OK queue drafter[ssg] — 93 lines` | **PROVEN** (FC3-05) |
| check.sh / brief / digest `ship_block` sentence says "after a failed stage or build" for pace holds | real data: the 3 slugs were added by site-care job 1 `pace_hold` (audit 43589) | **PROVEN false cause** (FC3-06) |
| `majordomo/daily_brief.sh` `q()` drops errors | sandbox, junk DB, dry-run: lists 15 BROKEN lines (good) but still prints **"Spend today: $0 (agents $0 of $10)"** | **PROVEN** false zero (FC3-20) |
| domain-lab `_funnel()` zero-kind | real data, 19 days of `filtered_out` with 95-117 UNKNOWN | **PROVEN** (FC3-04) |
| watchdog domain-lab entry | real data: healthy daily while sends could not happen | **PROVEN** (FC3-04) |
| issues digest | code: non-numeric count → "DB query FAILED" | already guarded |
| check.sh DB lines, watchdog DB reads | sandbox junk DB → UNKNOWN/FAIL | already guarded (FF2) |
| site-care `summary.py`, `run.py` partial, `opus.py` counter, `job09` usage reset, `job13` empty feed | read by sub-agent, **not run in a sandbox** | SUSPECTED, logged (FC3-20) |

### 1N Hygiene

- `.env` files: `config/.env`, `telegram/.env`, `tg-monitor/.env` and `~/.claude_oauth_token` all `-rw-------`. **OK.**
- Secrets in commits since 11-05 (6 repos, all branches): 0 secret-shaped added lines; 0 hits for the literal values of the 5 real secrets. **OK.**
- npm audit: **site** `next` critical + `postcss` high, fix only by semver-major (next 14 → 16); **dashboard** `hono` high + `@hono/node-server` moderate, non-breaking fix available; telegram 0. FC3-23.
- Serper: job 9 used 12 of 60/week, balance 1252; lab 0 since 11-23.
- Dashboard :3141: up, `/api/health` ok, latest audit row 21:30 tonight, token view current.
- Top Max-capacity consumers, last 30 days (Max-subscription value, not real dollars): ssg-writer $25.50, ssg-auditor $17.83, site-care job 2 price $10.56, analyst_meetkevin $4.41, site-care job 2 ambiguous $2.91. Week of 12-07: $4.88 total (was ~$23/week).
- Spending with no output: **site-care job 2, $13.47 in 30 days, 0 fixes ever shipped** (reports only, 75% unjudged). Lab: 1,400 calls since 11-23, $0 spent (fail before spending), 0 output.

### 1O Docs vs reality

| Doc | Says | Reality |
|---|---|---|
| HANDOFF.md | last updated 10-31; CC 2.1.316; 8 launchd jobs | not refreshed by FF2; CC 2.1.346; 24 launchd jobs (16 site-care) |
| OPEN_ITEMS.md | "State as of 11-05"; 40 SSG drafts; 204 open soft issues; "watch 11-05 23:00 night line" | 60 drafts; 625 open soft; night line runs nightly since 11-05 |
| LESSONS.md | last entry 2026-08-09 | three loops since added none |
| PRIME.md | "Never publish without operator approval" | SSG auto-approves and deploys; site-care edits live pages unattended (already a Mark item) |
| SSG-OVERNIGHT-2 report | 34 staged guides ship 5/night over 7 nights | 0 shipped; no job or owner ever picked them up |
| SITE-CARE-1 report | year sweep starts Dec 1; "all 15 jobs live" | no Dec 1 run (plist: 2nd + Dec 3-19); editing paused 30 of 31 days |
| DOMAIN-LAB-3 report | "everything committed"; raise watchdog grace to 180 | 37 untracked dossiers; grace still 120 |
| check.sh / brief / digest | ship_block = "after a failed stage or build" | pace holds |
| `assignment-drafter/CLAUDE.md` | cron */30, Sonnet 4.6, asbestos pipeline | cron 09:00 daily, SSG, aliases |
| FF2 / D136 | pipeline_runs.log "will rotate at 20 MB (12 MB now)" | 13.6 MB, frozen since 12-01 |
| DEFERRED.md | — | **No D-number collisions** (D097 is a heading + addendum). Highest D142; D427 is a UUID fragment. Next free: **D143** |

### Phase 1 findings (recon section closed 21:37 PT; Telegram count line sent 21:37:26, audit 56938)

Severity: S1 fleet down, data loss or wrong content live; S2 a job failing or silent; S3 degraded; S4 docs or cosmetic. **Counts at the 21:37 Telegram: S1 2, S2 8, S3 15, S4 11 (36). Added during Phase 2: FC3-37 (S3), FC3-38 (S3). Total 38: S1 2, S2 8, S3 17, S4 11.**

| # | Sev | Finding | Evidence | Cause |
|---|---|---|---|---|
| FC3-01 | S1 | **Wrong prices live.** Service Fusion on `/fleet-tracking/` hub (5 of 5 wrong, under "Published prices, checked today", checked 11-06) and on `field-service-management-software-quickbooks` and `best-field-service-management-software-for-small-business` ($208/$245/$325/$382/$533/$627 live; vendor today $220/$259/$339/$399/$552/$649). Site-care job 2 has seen it on the guides since 11-16 and cannot fix it (rail b, call cap, pause); nothing re-checks hub figures | 1G figure table; live pages; `job15_hubs.py:39-46,113`; job 2 rows 11-16..12-07 | PROVEN |
| FC3-02 | S1 | **Corrections for 34 live guides have sat unshipped on `fix/ssg-2026-11-04` since 11-05** (61 commits; SSG-OVERNIGHT-2 measured 33 of 41 live guides failing the source gate). No job or owner was set to ship them. Re-verified example today: live ramp-alternatives says Ramp issues "USD-denominated virtual cards only"; ramp.com/pricing lists "Local currency card issuing in 30+ countries" | `git cherry main fix/ssg-2026-11-04` 61 `+`; live page vs vendor page 22:20 | PROVEN (example; full current count UNKNOWN) |
| FC3-03 | S2 | Domain lab model step dead since 11-23: 1,400 calls, 0 OK, expired interactive login; lab never loads `CLAUDE_CODE_OAUTH_TOKEN`. 19 days, 0 grades, 0 sends | `lab.db llm_usage` ids 1093+; plist env; `dhlab/llm.py`, `cli.py` | PROVEN |
| FC3-04 | S2 | Lab failure reported as healthy: digest "filtered_out", launchd 0, watchdog checks digest rc only, empty dossiers say "verified" | `pipeline._funnel()`; `expected_schedule.yaml:392`; dossiers 11-23+ | PROVEN |
| FC3-05 | S2 | Drafter queue empty since 12-01, nothing refills it; check.sh says `OK queue drafter[ssg] — 93 lines` | `parse_queue.sh` 0 pending; `check.sh:276-281` | PROVEN |
| FC3-06 | S2 | 3 approved guides held 36 days by site-care job 1's pace guard (no release path; ruling 2 not live). check.sh, brief and digest say they were blocked "after a failed stage or build" | audit 43589 `pace_hold`; `needs_review_queue.txt`; 107 skips each | PROVEN |
| FC3-07 | S2 | Site-care job 8 has never succeeded; job 7's decay never ran: `lib/gsc_copy.sh` hangs at `ls ~/Downloads` and hits its 120 s timeout | `last_run/job8.json`; job 7 rows 11-06, 12-02; `state/gsc/` empty | hang PROVEN; cause (Downloads privacy on launchd→python→bash) SUSPECTED |
| FC3-08 | S2 | Site-care job 2 price watch mostly unjudged: the 40-call cap is hit every run, 83 of 110 flagged prices "Opus failed: call_cap", 64 fetches UNKNOWN; exits 0 on partial. $13.47 Max value in 30 days, 0 fixes ever | job 2 rows; `state/opus-calls-*.count` = 40; `jobs/run.py:25` | PROVEN |
| FC3-09 | S2 | Watchdog has no entry for any of the 16 site-care labels (migration note never applied) | `expected_schedule.yaml` 35 entries, 0 site-care | PROVEN |
| FC3-10 | S2 | YouTube transcripts failing for 37 days: 406 `transcript_fetch_failed` (HTTP 429) vs 47 fetched; yt-dlp 2026.03.17 has no impersonation target (D135) | audit; probe tonight | symptom PROVEN; fix SUSPECTED (upgrade + curl_cffi) |
| FC3-11 | S3 | Approval rate 2 of 27 (7%) since 11-05; needs-review 60 (40 on 11-05) | `pipeline_outcome` rows | PROVEN |
| FC3-12 | S3 | Site-care editing blocked by the Google pause on 30 of 31 days; no TTL; 12-09 "Edits resume" Telegram wrong; 7 ships landed inside rollouts (once-a-day poll) | 1G | PROVEN |
| FC3-13 | S3 | Year sweep changed 0 of 39 titles; window ends Dec 19 | job 7 rows | block PROVEN; miss SUSPECTED |
| FC3-14 | S3 | Rail b leaves 42 of 44 pages unable to take a content fix (ruling 1 not live; Mark's decision pending since 11-05) | job 2 12-01 `full_gate_FAIL 42` | PROVEN |
| FC3-15 | S3 | Both backups on one physical USB disk; ssg-site-care (no remote) not in the nightly rsync; lab has no remote and 37 untracked dossiers | `diskutil list disk4`; `backup-rsync.sh` SOURCES | PROVEN |
| FC3-16 | S3 | AuditKit TOPIC1/TOPIC2/INTENT1 count text inside citation URLs: a guide that names no vendor in prose passes "must name real vendors" | sandbox `ak/TOPIC_urlsonly.json` PASS 3/3; `audit_guide.py:179-181` | PROVEN |
| FC3-17 | S3 | Indexing: 5 of 12 recent guides indexed, 1 dropped out 12-09, 32 of 44 never checked | `state/indexing.json` | PROVEN |
| FC3-18 | S3 | Lab GoDaddy download truncated on 3 of 37 days, no size check or retry | `BadZipFile`, zip sizes | SUSPECTED |
| FC3-19 | S3 | Lab read slots taken by UNKNOWN re-reads (new names 119/day → 14-34/day) | per-day table | PROVEN (follows FC3-03) |
| FC3-20 | S3 | Error folds: daily brief prints "Spend today: $0" on an unreadable DB; site-care suspects (summary git rc ignored, partial exits 0, call counter unreadable = 0, Serper usage reset, empty Google feed clears pause) | sandbox brief; 1G item 8 | brief PROVEN; site-care SUSPECTED |
| FC3-21 | S3 | Apex `https://smartsourceguide.com` 307 (not 308); `smartsourceguide.vercel.app` serves the live site 200 with no redirect | curl today | PROVEN (Vercel setting, Mark-only) |
| FC3-22 | S3 | Mac still on Wi-Fi, no UPS, auto-login off (D139), 41 days after first raised | 1A | PROVEN |
| FC3-23 | S3 | npm audit: site `next` critical + `postcss` high (major upgrade only); dashboard `hono` high (non-breaking fix) | `npm audit` | PROVEN |
| FC3-24 | S3 | Claude Code self-updated tonight 2.1.318 → 2.1.346 (check.sh does print the version hourly). Every fleet `claude -p` now runs it; tonight's probes, the lab call and site-care calls worked. Sweep: every scheduled caller loads the OAuth token except the lab (fixed, FC3-03) | `~/.claude.json`, package mtime 21:10; check.out.log | PROVEN (update); no breakage seen |
| FC3-25 | S3 | 19 of 29 approved guide files differ from the site copies (site-care edits only on the site); a re-ship from approved would overwrite them | 1H item 3 | SUSPECTED risk |
| FC3-26 | S4 | Hubs: "checked today" heading hardcoded; plan conditions omitted (Ramp platform fee, Linxup 3-year contract); 3 open hubs have no hub content | 1G | PROVEN |
| FC3-27 | S4 | Sitemap lastmod / `dateModified` do not move for site-care edits (18 guides) | `app/sitemap.ts` | PROVEN |
| FC3-28 | S4 | Docs drift (1O table) | 1O | PROVEN |
| FC3-29 | S4 | Leftovers: worktree `ssg-site-2026-11-04` (313 MB, local + pushed branch), stale `ssg-content/.claude/scheduled_tasks.lock` (06-08) | 1E, G2 | PROVEN |
| FC3-30 | S4 | gsc-submit `digest_failed` 12-10 "listing_query_empty_despite_nonzero_total", recovered 12-11 | audit 56411 | UNKNOWN |
| FC3-31 | S4 | Bot answering end to end UNKNOWN: alive and connected, scripts answer, but no operator message in 37 days | `conversation_log` | UNKNOWN |
| FC3-32 | S4 | Lab: 0 sends lifetime; reference data 47 days old; downloads never pruned (4.1 G); watchdog grace still 120 | 1I | PROVEN (pruning SUSPECTED) |
| FC3-33 | S4 | Site-care summary says "0 (none)" for blocked edits; job 5 flags its own anchors daily; job 12 does not check the apex certificate | 1G | PROVEN |
| FC3-34 | S4 | Deploy audit gaps: vanta-vs-drata has no `deployed` row; 24 live guides predate the audit trail | 1H item 6 | PROVEN |
| FC3-35 | S4 | `check.out.log` (4.5 MB), `capture.log`, `notify_telegram.log` grow outside the rotation list | 1A | PROVEN |
| FC3-37 | S3 | (found in Phase 2) Domain lab test suite red at HEAD `53e8ddd`: 9 `test_dossier` tests fail on a clean checkout (DOMAIN-LAB-3 said all pass), e.g. `KeyError: 'n_unknown'`, WATCH expected / SKIP returned | clean-clone run 21:55 | cause UNKNOWN |
| FC3-38 | S3 | (found in Phase 2) **Transient, cleared by 22:10.** From about 21:45, both sites answered every non-browser client (this Mac, any user agent, an outside fetcher) with 403 "Vercel Security Checkpoint" (`x-vercel-mitigated: challenge`); other Vercel sites answered 200 from this Mac. site-care job 12 saw 403 on 3 paths at 21:55 (1 failure, its alert needs 2 in a row) and 200 at 22:10; check.sh's 22:00 run had 2 FAIL lines. Possibly an automatic Vercel mitigation after tonight's crawl volume (~100 site requests 21:18-21:40 from this loop's sub-agents and checks), or a setting change; not provable from here | curl 21:55 and 22:12; job 12 rows 21:55/22:10; check.out.log 22:00 | cause UNKNOWN |
| FC3-36 | S4 | Site-care `opus.fleet_spend_today()` opens the WAL DB with `mode=ro`, which fails (rc 14) whenever `-shm` is absent; fails closed, 0 occurrences recorded | `lib/opus.py:62`; my own read failed this way at 21:19 | SUSPECTED (latent) |


---

## Phase 2: Fix (21:38-22:15 PT)

### R3 triggered once (FC3-16)
21:38:33 drafter `halt.flag` set and Telegram sent (audit 56939): AuditKit's vendor-name check passed a guide that names vendors only inside link URLs. Queue was empty, so no run was lost. Fix landed (ssg-content `add689e`); the planted defect FAILED on the real tree at 21:42; flag removed 21:42:26; Telegram (audit 56941).

### Fixes applied (each: proven cause, test that fails on the parent, single-purpose commit, fast-forward from a clone)

| Finding | Repo / commit | What | Test (parent → commit) | Revert |
|---|---|---|---|---|
| FC3-16 (S1 via R3) | ssg-content `add689e`, pushed | TOPIC1/TOPIC2/INTENT1 count prose, not link targets. 0 verdict changes on 96 real guides/drafts | `tests/test_auditkit_prose_only.sh`: FAIL (3) → PASS | `git -C ~/projects/ssg-content revert add689e && git -C ~/projects/ssg-content push origin main` |
| FC3-01 hub half (S1) | ssg-site-care `3611ce5` (local) | Job 15 re-gates live hubs; a price gone from its cited page is a refresh reason. Dry run on live hubs: fleet-tracking flagged with exactly $208/$245/$325/$382/$533. Ships only through rails a-f, so not while the Google pause is on | `tests/test_job15.py`: control FAIL → 25/25; stubbed FAIL | `git -C ~/projects/ssg-site-care revert 3611ce5` |
| FC3-03 (S2) | domain-hunter-lab `05abc76` (local) | `llm.call()` loads `CLAUDE_CODE_OAUTH_TOKEN` from `~/.claude_oauth_token`; errors name the auth source. Real call in a launchd-like env: `auth source: token_file`, reply OK | `tests/test_llm_auth.py`: 3/5 fail → 5/5 | `git -C ~/projects/domain-hunter-lab revert 05abc76` |
| FC3-04 lab (S2) | domain-hunter-lab `4c0b0f9` | Funnel zero is "unknown (N of M could not be checked)", not "filtered_out" | `tests/test_funnel_unknown.py`: 3/5 fail → 5/5 | `git -C ~/projects/domain-hunter-lab revert 4c0b0f9` |
| FC3-04 watchdog (S2) | agents `bfc9f68`, pushed | domain-lab healthy only if that run's model calls had a success (or none were needed). **Real run 22:00: `watchdog_alert domain-lab` (audit 56952), incident written** | `scripts/tests/watchdog_lab_model_test.sh`: FAIL (1) → PASS | `git -C ~/agents revert bfc9f68 && git -C ~/agents push origin main` |
| FC3-06 (S2) | agents `a5ef22d`, pushed | ship_block names each hold's reason (site-care pace hold since 2026-11-05); callers' text no longer says "failed stage or build"; Jeff's CLAUDE.md updated. **Real run 22:00 check.sh shows the reasons** | `scripts/tests/ssg_needs_review_test.sh`: FAIL (10) → PASS | `git -C ~/agents revert a5ef22d && git -C ~/agents push origin main` |
| FC3-05 (S2) | agents `6835c86`, pushed | check.sh counts pending queue entries; 0 on an enabled site WARNs. **Real run 22:00: `WARN queue drafter[ssg] — 0 pending (93 lines…) nothing drafts at 09:00`** | `scripts/tests/check_queue_pending_test.sh`: FAIL (5) → PASS | `git -C ~/agents revert 6835c86 && git -C ~/agents push origin main` |
| FC3-12 (S3) | ssg-site-care `7b784c2` | Job 13 says "Edits stay paused: <rollout>" when one update ends during another | `tests/test_job13.py`: FAIL → 21/21; stubbed FAIL | `git -C ~/projects/ssg-site-care revert 7b784c2` |
| FC3-15 part (S3) | agents `b118d1e`, pushed | ssg-site-care added to the nightly rsync | `scripts/tests/backup_sitecare_source_test.sh`: FAIL (2) → PASS | `git -C ~/agents revert b118d1e && git -C ~/agents push origin main` |
| FC3-18 (S3) | domain-hunter-lab `d03c61f` | GoDaddy zip must match `FileSize` and open as a zip; one retry; bad file kept as `.bad`. Real files: 12-11 ok; 12-02, 11-19, 11-08 caught | `tests/test_godaddy_truncated.py`: 3/4 fail → 4/4 | `git -C ~/projects/domain-hunter-lab revert d03c61f` |
| FC3-20 brief (S3) | agents `11613ac`, pushed | Brief proves one DB read; on failure: "DB read FAILED", spend UNKNOWN, no "nothing broke" | `scripts/tests/brief_db_unknown_test.sh`: FAIL (4) → PASS | `git -C ~/agents revert 11613ac && git -C ~/agents push origin main` |
| FC3-26 (S4) | ssg-site-care `36a31a0` | Hub heading "Published prices" (no "checked today") | `tests/test_job15.py`: FAIL → 26/26 | `git -C ~/projects/ssg-site-care revert 36a31a0` |
| FC3-32 (S4) | domain-hunter-lab `59cf21e` | Empty dossier says nothing was checked, with the day's first zero | `tests/test_dossier_preface.py`: ERROR → 2/2 | `git -C ~/projects/domain-hunter-lab revert 59cf21e` |

Side effects of my own work, disclosed: one `srcver_fail fleet-tracking` audit row (56945) from the job 15 dry run (a gate verdict, not filed under D137); 2 adjudicated gate runs on the held guides (Haiku via the real `ai-cheap.sh`: token_usage and `srcver_*` rows); Jeff/Bob/Scout probes ($0.33 Max value; one file in `scout/out/`); one Haiku call from the lab probe (logged nowhere: no DB connection). My agents pushes also carried the other session's `83ce53c` to GitHub (the 23:50 autocommit would have pushed it).

### Staged, not applied (`docs/staged/`)

| Item | File | Why staged (rule) |
|---|---|---|
| FC3-01 guide half (wrong Service Fusion prices on 2 guides) | `FC3-01_service_fusion_prices.md` | Needs a narrower ruling 1 (rail b): loosening (R7) |
| FC3-02 ship the 34 corrected guides | `FC3-02_ship_corrections_branch.md` (branch vs live gate table) | R4 (no hand edits), 12 rebase conflicts need editorial choices |
| FC3-06 release the 3 held guides | `FC3-06_release_held_guides.md` | Publishing; each needs a source fix first (today's gate: 1, 1, 4 failing claims) |
| FC3-07 job 7/8 Downloads hang | `FC3-07_gsc_copy_privacy.md` | System Settings or a plist change (R7) |
| FC3-08 job 2 call cap | `FC3-08_job2_call_cap.md` | Raising a cap (R7) |
| FC3-09 watchdog site-care entries | `FC3-09_watchdog_sitecare.patch` + `.md` (dry run: 15 healthy, job08 missing) | Another session modified `expected_schedule.yaml` at ~21:57 (G2, R8) |
| FC3-10 yt-dlp | `FC3-10_ytdlp_upgrade.md` | brew upgrade (R7) |
| FC3-05 refill queue, FC3-13, FC3-15 off-site, FC3-17, FC3-21, FC3-22, FC3-23, FC3-24, FC3-37, FC3-38 | `FC3-misc_mark_and_stage.md` | Mark-only, paid, upgrades, or cause unproven |

### Not fixed, with reason
- FC3-30 gsc digest one-off: likely a SQLITE_BUSY at 08:00 (listing query has `2>/dev/null` and no busy timeout), not proven. Suggested diff: add `-cmd ".timeout 5000"` to the four `sqlite3` calls in `gsc-submit/digest.sh` (D127 pattern).
- FC3-33 summary "0 (none)": the line already appends "[Google rollout pause on]"; no change needed.
- FC3-35 log rotation list, FC3-36 `mode=ro` (latent, 0 occurrences), FC3-27 lastmod (site code: a ship), FC3-29 leftovers (deleting is R7; the worktree is FC3-02's working copy), FC3-25, FC3-11, FC3-19 (follows FC3-03).
