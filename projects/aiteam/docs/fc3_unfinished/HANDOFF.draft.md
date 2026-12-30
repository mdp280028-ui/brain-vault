# AITEAM Project Handoff
**Last updated:** 2026-12-12 (FLEET-CHECK-3, Claude Code; started 2026-12-11 21:00 PT)
**Last session summary:** FLEET-CHECK-3 checked the whole fleet after 37 days unwatched, found 38 issues (2 wrong-content-live), fixed 13 with tested commits, and staged the rest for Mark. Report: `docs/AITEAM_Fleet_Check_3_2026-12-11.md`.

---

## Current phase
**SSG live but stalled; asbestoshq.com PARKED (site up, pipeline off).** No new guide since 11-24 (queue empty since 12-01, 3 approved guides held by site-care's pace guard since 11-05). Site-care edits paused by the Google December core update. Revenue: none.

## Completed (cumulative, this loop)
- [x] FLEET-CHECK-3 recon: 36 findings at 21:37 (S1 2, S2 8, S3 15, S4 11), 2 more in Phase 2 (FC3-37, FC3-38).
- [x] Fixes (SHA, test, revert in the report's Phase 2 table): ssg-content `add689e`; ssg-site-care `3611ce5`, `7b784c2`, `36a31a0`; domain-hunter-lab `05abc76`, `4c0b0f9`, `d03c61f`, `59cf21e`; agents `bfc9f68`, `a5ef22d`, `6835c86`, `b118d1e`, `11613ac`.
- [x] R3 run once: AuditKit TOPIC check passed vendor names found only in URLs; drafter halt.flag 21:38-21:42, fixed and cleared.
- [x] Staged for Mark: `docs/staged/` (9 files, incl. a ready patch for site-care watchdog entries).

## In progress
- [ ] First real runs to watch (⚠ until seen): lab 07:15 (token fix, funnel wording, GoDaddy check, dossier preface); 07:00 digest and 07:30 brief (ship_block reasons, brief UNKNOWN path); site-care job 15 23:30 (hub price re-check, first night); backup 23:30 (ssg-site-care source). See the report's sign-off table.

## Blocked
- Wrong Service Fusion prices on 2 guides: needs Mark's ruling 1 (narrow rail b). Hub half waits for the Google pause to lift.
- 34 corrected guides on `fix/ssg-2026-11-04`: Mark decides; 12 need a hand merge with site-care's link fixes.
- Site-care watchdog entries: patch ready, not applied (another session held `expected_schedule.yaml`).

## Known bugs
| Bug | Severity | File(s) | Notes |
|---|---|---|---|
| Wrong prices live (Service Fusion) | S1 | site `/fleet-tracking/` + 2 guides | FC3-01; staged |
| 1,447 failing gate claims on 34 live guides; corrections unshipped | S1 | `fix/ssg-2026-11-04` | FC3-02; staged |
| Site-care job 8 never succeeds; job 7 decay never runs | S2 | `lib/gsc.py`, `lib/gsc_copy.sh` | FC3-07; likely macOS privacy on Python.app; staged |
| Job 2 price watch 75% unjudged (40-call cap) | S2 | `config.yaml` | FC3-08; staged |
| YouTube transcripts ~90% HTTP 429 | S2 | `market/scribe/fetch_transcript.sh`, yt-dlp 2026.03.17 | FC3-10 / D135; staged |
| Lab test suite: 9 test_dossier failures at HEAD | S3 | `domain-hunter-lab/tests/test_dossier.py` | FC3-37; cause unknown |

## Architecture decisions (recent)
| Decision | Reasoning | Date |
|---|---|---|
| The lab reads `~/.claude_oauth_token` itself | launchd env had no token; the interactive login expired 11-23 and the lab failed 1,400 calls silently | 2026-12-11 |
| Watchdog's lab probe requires a model success | a digest with rc=0 is not proof the lab worked | 2026-12-11 |
| Site-care job 15 re-gates live hubs | hub prices were never checked again after shipping | 2026-12-11 |

## Deferred items
- D143-D147 in DEFERRED.md (FLEET-CHECK-3).

## Next session should
1. Read the report's top 10 lines and MARK DECIDES; check every ⚠ sign-off against the real 07:00-07:30 and 23:30 runs.
2. Apply `docs/staged/FC3-09_watchdog_sitecare.patch` once no other session is in `~/agents`.
3. Fix the lab's 9 red tests (FC3-37) before any other lab change.

## Files to reference
- `docs/AITEAM_Fleet_Check_3_2026-12-11.md`: this loop's report.
- `docs/staged/`: every staged change with steps and recommendation.
- `OPEN_ITEMS.md`: open items by owner.

## Gotchas for future me
- `sqlite3 "file:...?mode=ro"` on a WAL DB fails (rc 14) whenever no other connection holds `-shm`. Copy db + wal + shm and query the copy.
- Crawling our own sites at ~2 requests a second with several sub-agents tripped Vercel's Security Checkpoint on both projects for ~25 minutes.
- Some fleet tests default to the real `~/agents` tree (`AGENTS_UNDER_TEST`, `CHECK_UNDER_TEST`, `YAML_UNDER_TEST`): a test run from a clone without them tests live code.
- `set -o pipefail` plus `grep -q` or `head` in a test gives SIGPIPE flakes.
- Another Claude Code session may commit in `~/agents` mid-loop (OPP-SCOUT-1 did, 21:57 on 12-11); land with `pull --ff-only` from a clone and check `git status` first.
- Claude Code updates itself (2.1.318 → 2.1.346 on 12-11 21:10); anything not using the OAuth token depends on an interactive login that expires.
