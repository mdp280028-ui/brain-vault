# FLEET-CHECK-3: other staged and Mark-only items

Each item: what, recommendation, what happens if nothing is done. None of these was applied (R7).

## FC3-38 Both sites were behind the Vercel Security Checkpoint for about 25 minutes (Mark, information)
From about 21:45 to before 22:10 on 12-11, www.smartsourceguide.com and www.asbestoshq.com returned `403` with `x-vercel-mitigated: challenge` to every non-browser client (this Mac with any user agent, and an outside fetcher). Other Vercel sites answered 200 from this Mac. By 22:10 both were 200 again (site-care job 12 and curl at 22:12). Job 12 saw one failed check, so it did not alert (it needs 2 in a row).
- **Recommended:** if you turned on Attack Challenge Mode or a firewall rule around 21:45, nothing to do. If not, it was probably Vercel's automatic mitigation reacting to this loop's crawl (~100 requests to the sites in 20 minutes). Future checks should crawl slower (this one used 0.5 s spacing). If it happens again with no crawl running, look at Vercel → Firewall → Traffic for the 21:40-22:10 window on 12-11.
- **If nothing is done:** nothing, unless it recurs. While it lasts, site-care's uptime and live checks read the site as down, and a ship would be reverted by rail c.

## FC3-05 The SSG drafter queue is empty (Mark)
0 pending since 12-01; nothing drafts at 09:00. check.sh now says so (agents `6835c86`).
- **Recommended:** ask Jeff on Telegram for 5 specific slugs from `content/ssg/keyword_research.md` and queue them with `enqueue-slug`. About $2 Max-subscription value per slug; recent approval rate 2 of 27, so expect 0-1 new guides a week until the SAT1 and pricing-guard failures are fixed.
- **If nothing is done:** no new guide is drafted.

## FC3-13 The year sweep will likely miss Dec 19 (Mark)
39 of 44 titles still say 2026. Job 7 changes titles only on unpaused nights with a full same-day source-gate pass (2 of 44 pages passed on 12-01), and the Google pause has been on since 11-25.
- **Recommended:** accept it. Titles saying 2026 in early January cost little, and lifting the pause or the gate for titles is a loosening (stage-only).
- **If nothing is done:** most titles say 2026 into January.

## FC3-17 Indexing coverage (stage)
Job 9 checks only the 12 guides shipped in the last 60 days (5 indexed); 32 of 44 have never been checked. Checking all 44 weekly costs 44 Serper queries (cap 60/week, balance 1252).
- **Recommended:** check all 44 once a month (44 queries) inside the weekly cap. Serper is a paid credit, so staged.
- **If nothing is done:** the index state of 32 guides stays UNKNOWN.

## FC3-21 Apex 307 and the open vercel.app host (Mark-only, open since 10-25)
`https://smartsourceguide.com` → 307 (should be 308); `https://smartsourceguide.vercel.app/` serves the live site with 200 and `index, follow`.
- **Recommended:** Vercel → Domains: set the apex redirect to 308, and redirect the vercel.app host to www with 308.

## FC3-22 Power and network (Mark-only, open since 10-31)
Still on Wi-Fi (en1), no UPS, auto-login off (D139). The 11-04 power cut left the agents down 7 h 47 min.
- **Recommended:** Ethernet cable, a UPS with its USB lead, then auto-login.

## FC3-15 Off-site backup (Mark-only)
Nightly mirror and Time Machine share one physical USB disk. ssg-site-care is now in the mirror (agents `b118d1e`); the lab (13 GB) and ssg-site-care still have no git remote.
- **Recommended:** `brew install gh && gh auth login`, then private repos for domain-hunter-lab (code only; `data/` is 12 GB, exclude it) and ssg-site-care. A second disk kept elsewhere covers the rest.

## FC3-23 npm advisories (stage)
Site: `next` critical + `postcss` high, fix only by next 14 → 16 (major). Dashboard: `hono` high, non-breaking fix (`npm audit fix` in `~/agents/dashboard`; the dashboard listens on 127.0.0.1 only).
- **Recommended:** dashboard fix in a CC session with a restart test. Site: a planned upgrade branch with a full build diff, not a night job.

## FC3-24 Claude Code updates itself (stage)
2.1.318 → 2.1.346 at 21:10 on 12-11, unattended; every fleet `claude -p` now runs it. No breakage seen tonight (probes, lab call, site-care calls OK).
- check.sh already prints it hourly (`OK claude CLI — 2.1.346 (Claude Code)`), so a change is visible in `majordomo/check.out.log`. Sweep on 12-11: every fleet caller of `claude` loads the OAuth token (via `config/.env`, `ai-*.sh`, or now the lab's `llm.py`), so the expiring interactive login no longer matters to scheduled work.
- **Recommended:** leave auto-update on. Pinning is a settings change outside the repos (stage).

## FC3-37 Domain lab test suite is red at HEAD (CC lane)
9 `test_dossier` tests fail on a clean checkout of `53e8ddd` (DOMAIN-LAB-3 said all passed). Examples: `KeyError: 'n_unknown'`; WATCH expected, SKIP returned. Cause not proven (code drift or date-dependent fixtures).
- **Recommended:** next CC session in the lab lane. Not touched tonight.
