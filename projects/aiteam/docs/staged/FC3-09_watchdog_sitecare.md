# FC3-09 staged: watchdog entries for the 16 site-care labels

**Status: STAGED, ready patch, not applied.** Built and dry-run tested on top of agents `83ce53c`.
Not applied because another Claude Code session (PID 37061, OPP-SCOUT-1) modified and committed `watchdog/expected_schedule.yaml` at ~21:57 while it was still working in `~/agents` (G2: never touch a file another session has modified; R8 stricter reading).

## Apply (one command, any time the other session is closed)
```
cd ~/agents && git am ~/brain/projects/aiteam/docs/staged/FC3-09_watchdog_sitecare.patch && bash watchdog/watchdog.sh --dry-run | grep site-care && git push origin main
```
Expect 15 `[healthy]` and `site-care-job08 [missing]` (job 8 has never succeeded, FC3-07). The first real watchdog pass then sends one "site-care-job08 missing" alert.

## Revert
`git -C ~/agents revert <sha of the applied commit>`

## If nothing is done
A site-care job that stops or fails is seen only in the 18:00 summary line, as on every day since 11-05.
