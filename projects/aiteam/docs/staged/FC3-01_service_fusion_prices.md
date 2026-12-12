# FC3-01 staged: wrong Service Fusion prices live

**Status:** the hub half is fixed in code (site-care `3611ce5`; it waits for the Google pause to lift). The guide half is **STAGED**: fixing it needs a looser rail b, which only Mark can approve (R7).

## Evidence (FLEET-CHECK-3, 12-11, vendor page fetched today)

| Page | Live | servicefusion.com today |
|---|---|---|
| `/fleet-tracking/` hub (job 15, shipped 11-06, heading "Published prices, checked today") | Starter $208 annual, $245 monthly; Plus $325, $382; Pro $533 annual | Starter $220 billed annually, $259 monthly; Plus $339, $399; Pro $552 |
| `/fleet-tracking/field-service-management-software-quickbooks/` | $208, $245, $325, $382, $533, $627 | $220, $259, $339, $399, $552, $649 |
| `/fleet-tracking/best-field-service-management-software-for-small-business/` | same six figures | same |

Site-care job 2 has proposed $208 → $220 on the QuickBooks guide on every run since 11-16. It is blocked every time: `source gate FAIL: FAIL_ABSENT=10, FAIL_FETCH=9, FAIL_UNBACKED_HEADING=2`. Rail b requires the whole page to pass. On the small-business guide the flags were never judged (`call_cap: 40 calls today`).

## What is fixed
- `3611ce5` job 15: a hub is now refreshed when one of its prices is no longer on its cited page. A dry run on the live hubs flags fleet-tracking with exactly `$208, $245, $325, $382, $533`. The rewrite goes through rails a-f, so it ships on the first unpaused night with budget room. While the December core update is rolling out (Google pause, job 13), nothing ships.

## Mark decides
1. **Narrow ruling 1** (SITE-CARE-1's own recommendation, still on branch `unconfirmed/rulings-1-2-third-attempt`): allow job 2's *same-wording* price corrections, where the new figure verifies on the vendor's own page, on a page that otherwise fails the gate. No new figures from Opus on failing pages. **Recommended.** This is the only automated path that fixes these two guides.
2. Or accept that wrong prices stay on failing pages until each guide is rewritten through the pipeline (`run-batch.sh --source-fix-only`), at about $2 Max-subscription value each.

**If nothing is done:** the two guides keep prices that are 4-6% below the vendor's, and job 2 reports the same blocked fix every Monday.

## Not done, on purpose
- No hand edit of the live pages (R4).
- No change to the 40-call cap (R7: loosening a cap).
