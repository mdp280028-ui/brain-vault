# FC3-06 staged: the 3 approved guides held since 11-05

**Status: STAGED** (releasing = publishing; Mark's call). The misleading status text is fixed (agents `a5ef22d`): every status line now says "site-care pace hold since 2026-11-05".

## Facts
- gong-alternatives, outsourced-sdr-services, ringcentral-alternatives: approved 11-05 00:00-01:04 by SSG-OVERNIGHT-2 Track A; held 11-05 22:40 by site-care job 1 (`pace_hold`, audit 43589: "3 new this week, limit 4 for 41 pages"). Ruling 2 (holds release themselves) is not live, so they have waited 36 days. ship.sh skipped each 107 times. Since 11-05 only 3 new guides shipped in 5 weeks, so the pace limit (4 a week) had room every week.
- Shipping them opens the sales-engagement hub (0 → 2 guides) and voip-phone (1 → 2).
- **Today's source gate (12-11, adjudicated, vendor pages fetched today):** gong-alternatives 1 failing claim (`40%`, salesloft.com/pricing: the figure is on the page but not beside a distinctive term); ringcentral-alternatives 1 (`$20`, ringcentral.com plans page, 1 of 2 claim terms nearby); outsourced-sdr-services (mechanical pass) 4 failing claims (`3 month` and `4 month` are no longer on martal.ca/pricing, plus headings that depend on them).

## Mark decides
**Recommended:** run each through one source-fix round (`cd ~/projects/ssg-content && content/run-batch.sh ssg <slug> --source-fix-only`, about $2 Max-subscription value each), then release the ones that pass, one a night, with `~/agents/majordomo/playbooks/clear-review-slug.sh <slug>`. Each then ships at the next 23:00 deploy. Order: gong-alternatives, ringcentral-alternatives, outsourced-sdr-services.

Alternative: release as approved (they passed the gate on 11-05). Not recommended: each now carries at least one claim the gate cannot back today.

**If nothing is done:** they stay held indefinitely; two hubs stay closed.
