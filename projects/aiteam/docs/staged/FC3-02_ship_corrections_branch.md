# FC3-02 staged: ship the 34 corrected guides on `fix/ssg-2026-11-04`

**Status: STAGED, not applied** (R4: no hand edits to the live site; R7: shipping content is Mark's call; rebase conflicts need editorial choices).

## What it is
SSG-OVERNIGHT-2 (11-04/05) corrected facts and citations on 34 live guides and left them on branch `fix/ssg-2026-11-04` (worktree `~/projects/ssg-site-2026-11-04`, pushed to origin) with a ship order of "at most 5 per night over 7 nights" (`ssg-content/docs/AITEAM_SSG_Overnight_2026-11-04.md`, "Ship order for the staged guides"). Nothing was set to ship them, so after 37 days none is live.

Re-verified example (FLEET-CHECK-3, 12-11 22:20): live `ramp-alternatives` says Ramp "issues USD-denominated virtual cards only"; ramp.com/pricing today lists "Local currency card issuing in 30+ countries". The branch version has the corrected sentence (`e436720`).

## Today's gate, branch vs live (12-11, real `verify_sources.py`, mechanical only, adjudication off so AMBIGUOUS fails closed, fresh fetches)
Failing gated claims per guide. Lower is better. "Conflict" = site-care edited the same file on main after the branch point (`fa2061f`), so a rebase needs a hand merge.

| Guide | Live failing | Branch failing | Branch verdict | Conflict |
|---|---|---|---|---|
| airbase-alternatives | 14 | 11 | FAIL | yes |
| answerconnect-review | 41 | 10 | FAIL | no |
| answering-service-pricing | 100 | 13 | FAIL | no |
| atera-alternatives | 71 | 20 | FAIL | yes |
| best-ai-answering-service | 30 | 9 | FAIL | no |
| best-answering-service-law-firm | 14 | 11 | FAIL | no |
| best-answering-services | 32 | 15 | FAIL | no |
| best-bilingual-answering-service | 27 | 6 | FAIL | no |
| best-field-service-management-software-for-small-business | 9 | 8 | FAIL | yes |
| best-fleet-dash-cam | 9 | 5 | FAIL | no |
| best-fleet-fuel-cards | 29 | 7 | FAIL | no |
| best-fleet-gps-tracking | 57 | 12 | FAIL | no |
| best-fleet-maintenance-software | 18 | 8 | FAIL | no |
| best-it-support-law-firm | 29 | 0 | PASS | no |
| brex-alternatives | 0 | 7 | FAIL | yes |
| datto-alternatives | 72 | 14 | FAIL | yes |
| divvy-vs-ramp | 9 | 3 | FAIL | yes |
| fleet-tracking-contracts | 74 | 9 | FAIL | no |
| front-alternatives | 42 | 7 | FAIL | yes |
| helpscout-alternatives | 25 | 2 | FAIL | yes |
| hipaa-compliant-medical-answering-service | 52 | 14 | FAIL | no |
| linxup-reviews | 45 | 0 | PASS | no |
| managed-it-services-pricing | 54 | 7 | FAIL | no |
| managed-it-vs-break-fix | 57 | 1 | FAIL | no |
| manageengine-alternatives | 52 | 8 | FAIL | no |
| motive-vs-samsara | 66 | 2 | FAIL | no |
| ninjaone-reviews | 44 | 5 | FAIL | yes |
| ninjaone-vs-atera | 66 | 15 | FAIL | no |
| outsource-help-desk-guide | 21 | 0 | PASS | no |
| ramp-alternatives | 58 | 13 | FAIL | yes |
| ramp-vs-expensify | 35 | 12 | FAIL | yes |
| samsara-pricing | 106 | 8 | FAIL | no |
| tidio-alternatives | 24 | 15 | FAIL | yes |
| voicenation-vs-patlive | 65 | 46 | FAIL | no |

Totals: **live 1,447 failing claims, branch 323**. Branch better on 33 of 34 (brex-alternatives is the exception: live 0, branch 7). Branch passes outright: best-it-support-law-firm, linxup-reviews, outsource-help-desk-guide. Evidence: `scratchpad/fc3/regate/` (temporary).

## Recommended procedure (a CC session, between 00:00 and 08:30, outside every G4 window)
1. Branch from `main`, cherry-pick the branch commits guide by guide (the per-guide commit list is in the overnight report's ship-order table).
2. For each conflicting guide, keep the branch's prose and figures and re-apply site-care's link fix from `main` on top (`git log fa2061f..main -- <file>` shows it).
3. Re-run the full gate stack per guide (source gate **with** adjudication, AuditKit both passes, pricing guard). Ship only guides that pass, **at most 5 per night** through the normal path so site-care's rail-a budget counts them (`lib/budget.py` counts any source's edits to a live guide).
4. Set each shipped guide's `dateModified` to its ship date (sitemap lastmod follows it).
5. brex-alternatives: keep the live version.

## What happens if nothing is done
The live pages keep 1,447 failing claims, including contradicted vendor facts; the branch ages further and the conflicts grow with each site-care edit.

## Revert
Each shipped guide is one commit on the site repo: `git -C ~/projects/smartsourceguide revert <sha>` and push.
