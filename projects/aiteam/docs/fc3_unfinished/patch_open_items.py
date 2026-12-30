import sys
p = sys.argv[1]
s = open(p).read()


def rep(old, new):
    global s
    assert s.count(old) == 1, old[:70]
    s = s.replace(old, new)


rep("**Created:** 2026-11-04 by FLEET-FIX-2 (fix 14). **State as of:** 2026-11-05 09:45 PT.",
    "**Created:** 2026-11-04 by FLEET-FIX-2 (fix 14). **State as of:** 2026-12-12 (FLEET-CHECK-3). Rows below the FLEET-CHECK-3 blocks are from 11-05; FLEET-CHECK-3 re-checked the ones it names.")
rep("- **Resume:** `~/Downloads/AITEAM_Resume_<window>_2026-10-31.md`.",
    "- **Resume:** `~/Downloads/AITEAM_Resume_<window>_2026-10-31.md`.\n- **FC3:** `docs/AITEAM_Fleet_Check_3_2026-12-11.md` (FLEET-CHECK-3) and `docs/staged/`.")

rep("## Mark only\n", """## Mark only

### FLEET-CHECK-3 (2026-12-11), recommended answers in `docs/staged/`

| Item | Recommended answer | Owner | Status | Date | Source |
|---|---|---|---|---|---|
| **Wrong Service Fusion prices live** on 2 guides (hub half fixed in code, waits for the Google pause) | Narrow ruling 1: allow job 2's same-wording price corrections that verify on the vendor's page, on pages that otherwise fail the gate | MARK | open | 2026-12-11 | FC3-01 |
| **34 corrected guides never shipped** (`fix/ssg-2026-11-04`; live 1,447 failing claims vs branch 323) | A CC session cherry-picks guide by guide, hand-merges 12 site-care link fixes, re-gates, ships ≤5 a night | MARK | open | 2026-12-11 | FC3-02 |
| 3 approved guides held by the pace guard since 11-05 | Source-fix each (1, 1 and 4 failing claims today), then `clear-review-slug` one a night | MARK | open | 2026-12-11 | FC3-06 |
| SSG drafter queue empty since 12-01 | Ask Jeff for 5 slugs from keyword_research.md; `enqueue-slug` | MARK | open | 2026-12-11 | FC3-05 |
| Site-care jobs 7 and 8 hang reading ~/Downloads | Grant Downloads (or Full Disk Access) to homebrew Python.app in System Settings; also drop a Search Console export in ~/Downloads | MARK | open | 2026-12-11 | FC3-07 |
| yt-dlp 429s (D135) | Run the venv test in `FC3-10_ytdlp_upgrade.md`; switch only if it fetches | MARK | open | 2026-12-11 | FC3-10 |
| Job 2's 40-call cap | Keep 40 until ruling 1 is decided | MARK | open | 2026-12-11 | FC3-08 |
| Year sweep will miss Dec 19 | Accept it | MARK | open | 2026-12-11 | FC3-13 |
| Off-site copy of the lab and ssg-site-care | `gh` + private repos (lab code only) or a second disk | MARK | open | 2026-12-11 | FC3-15 |
| Vercel checkpoint on both sites 21:45-22:10 | Information; check Vercel Firewall only if it recurs with no crawl running | MARK | info | 2026-12-11 | FC3-38 |

### Older Mark-only items (from 11-05)
""")
rep("| Power and network: the Mac is on **Wi-Fi (en1), no UPS** | No A7 answer. Plug in Ethernet and connect a UPS. **The power cut on 2026-11-04 makes the UPS the priority** | MARK | open, still true 2026-11-04 | 2026-10-31 | FA1 top findings; FF2 fix 12 |",
    "| Power and network: the Mac is on **Wi-Fi (en1), no UPS** | No A7 answer. Plug in Ethernet and connect a UPS. **The power cut on 2026-11-04 makes the UPS the priority** | MARK | open, still true 2026-12-11 (FC3-22) | 2026-10-31 | FA1 top findings; FF2 fix 12 |")
rep("| Vercel apex and vercel.app redirects | **308 for both apex → www** (both measured 307 on 10-31; not rechecked) and a 308 from the production *.vercel.app host to www | MARK | open | 2026-10-25 | FA1 A7 #6; Resume SSG-SITE-AUDIT-1, FLEET-AUDIT-55 |",
    "| Vercel apex and vercel.app redirects | **308 for both apex → www** and a 308 from the production *.vercel.app host to www. Rechecked 12-11: apex still 307; `smartsourceguide.vercel.app` serves the site 200 with no redirect | MARK | open | 2026-10-25 | FA1 A7 #6; FC3-21 |")

rep("## CC lane: fleet (`~/agents`)\n", """## CC lane: fleet (`~/agents`)

### FLEET-CHECK-3 (2026-12-11)

| Item | Owner | Status | Date | Source |
|---|---|---|---|---|
| Apply `docs/staged/FC3-09_watchdog_sitecare.patch` (16 site-care watchdog entries; dry run 15 healthy, job08 missing) once no other session is in `~/agents` | CC lane | ready, not applied | 2026-12-11 | FC3-09 |
| ⚠ First real runs to confirm: 07:00 digest + 07:30 brief (`a5ef22d` reasons, `11613ac` UNKNOWN path); lab 07:15 (`05abc76`, `4c0b0f9`, `d03c61f`, `59cf21e`: expect topic results, a watchdog recovery for domain-lab, and a dossier with candidates or the new "nothing was checked" line); AuditKit `add689e` on the next pipeline run | CC lane | to watch | 2026-12-11 | FC3 sign-off table |
| Domain lab: 9 `test_dossier` tests fail at HEAD (cause unknown) | CC lane (lab) | open | 2026-12-11 | FC3-37 |
| gsc-submit digest one-off failure 12-10: likely SQLITE_BUSY (no busy timeout on its 4 queries) | CC lane | open, minor | 2026-12-11 | FC3-30 |
| `check.out.log`, `capture.log`, `notify_telegram.log` not in the rotation list | CC lane | open, minor | 2026-12-11 | FC3-35 |
| Site-care `lib/opus.py` opens the fleet DB with `mode=ro` (fails closed when `-shm` is absent; 0 seen) | CC lane (site-care) | open, latent | 2026-12-11 | FC3-36 |
| Job 9 checks only 12 of 44 guides for indexing | CC lane (site-care) | staged (paid Serper) | 2026-12-11 | FC3-17 |
| 19 of 29 approved guide files differ from the site copies; a re-ship from approved would undo site-care edits | CC lane (SSG) | open, risk | 2026-12-11 | FC3-25 |

### Older CC-lane items (from 11-05)
""")
rep("| D135: YouTube answers **HTTP 429** on subtitle downloads. First real run 11-05 07:15: 6 videos, all `transcript_fetch_failed` 429, 0 fetched. Upgrading yt-dlp did not help in a scratch test on 1 video. See FF2 fix 7 | CC lane | open | 2026-11-04 | FF2 fix 7 |",
    "| D135: YouTube answers **HTTP 429** on subtitle downloads. Still true 12-11: 406 failed vs 47 fetched since 11-05 (FC3-10, staged) | CC lane | open | 2026-11-04 | FF2 fix 7; FC3-10 |")
rep("| Open soft issues, 204 at 09:43 on 11-05: idea-agent 114, unknown actor 60, `transcript_fetch_failed` 6, others. Cause not proven gone, so left open | CC lane | open | 2026-11-04 | FF2 fix 11 |",
    "| Open soft issues: 625 on 12-11 (406 `transcript_fetch_failed`, idea-agent 111, unknown 47, ...). Cause not proven gone, so left open | CC lane | open | 2026-11-04 | FF2 fix 11; FC3 1D |")
rep("| First real runs still to watch: fix 4 night line 11-05 23:00; rotation with `bfb7ee3` 11-05 23:50 | CC lane | to watch | 2026-11-04 | FF2 |",
    "| ~~First real runs still to watch: fix 4 night line; rotation~~ Seen: `deploy_night_line` on 36 nights since 11-05; rotation runs nightly ('under the cap') | CC lane | closed 2026-12-11 | 2026-11-04 | FF2; FC3 1C |")
rep("| SSG drafts in `needs-review/`: count at close is in FF2, and it moves while SSG-OVERNIGHT-2 runs. Now shown daily | CC lane (SSG) | open | 2026-11-04 | FF2 fix 2 |",
    "| SSG drafts in `needs-review/`: 60 on 12-11 (40 on 11-05). Approval rate since 11-05: 2 of 27 | CC lane (SSG) | open | 2026-11-04 | FF2 fix 2; FC3-11 |")
rep("| domain-lab `expireddomains` source returns 0 rows (`no_table`); 0 domains sent on the 5 days checked | CC lane (lab) | open | 2026-10-31 | FA1 verifier #4 |",
    "| domain-lab: 0 domains sent in its lifetime; model step dead 11-23 to 12-11 (fixed `05abc76`, ⚠ until the 07:15 run); `expireddomains` DISABLED by design | CC lane (lab) | open | 2026-10-31 | FA1 verifier #4; FC3-03 |")

open(p, 'w').write(s)
print('patched')
