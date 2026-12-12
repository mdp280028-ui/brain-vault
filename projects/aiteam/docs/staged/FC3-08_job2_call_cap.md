# FC3-08 staged: site-care job 2 runs out of model calls every time

**Status: STAGED** (R7: raising a cap is loosening it).

## Facts
- `opus_max_calls_per_day: 40` (config.yaml). Job 2 hit 40 of 40 on every run since 11-09 (`state/opus-calls-*.count`). On 12-07, 83 of 110 flagged prices were never judged ("Opus failed: call_cap") and 64 fetches were UNKNOWN; the run still exits 0 (`jobs/run.py` treats only `failed` as failure).
- Job 2 cost $13.47 of Max-subscription value in 30 days and has shipped 0 fixes: every fix it found is blocked by rail b (FC3-01, FC3-14).

## Mark decides
**Recommended:** leave the cap at 40 until ruling 1 (FC3-01) is decided. Raising it buys more "blocked by rail b" verdicts, not fixes. If you narrow ruling 1, then raise job 2's share to 80 on its run days only.

**If nothing is done:** job 2 keeps judging about a quarter of what it flags.
