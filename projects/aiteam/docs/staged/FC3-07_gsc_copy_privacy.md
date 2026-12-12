# FC3-07 staged: site-care jobs 7 and 8 hang reading ~/Downloads

**Status: STAGED** (needs System Settings, or a launchd plist change; both Mark-only or stage-only under R7).

## Facts
- `lib/gsc.py` runs `/bin/bash lib/gsc_copy.sh` from Python with a 120 s timeout. In all 4 launchd runs that reached it (11-06 jobs 7 and 8, 12-02 job 7, 12-03 job 8) it never got past `ls -1t ~/Downloads`; the job then dies on `TimeoutExpired` (job 8 has never succeeded; job 7's decay check never ran).
- From an interactive shell and from a plain launchd `bash -c ls ~/Downloads` probe (FLEET-CHECK-3, 21:18) the same listing returns at once.
- The difference: in the job, the `ls` is a grandchild of homebrew Python, which runs as an app bundle (`.../Python.framework/Versions/3.12/Resources/Python.app`). macOS privacy attributes the Downloads read to that bundle, which has no grant, and the read waits on a consent prompt no one sees. **Suspected, not proven:** proving it would put a privacy dialog on your screen.

## Mark decides (pick one)
1. **Recommended, 1 minute:** System Settings → Privacy & Security → Files and Folders (or Full Disk Access) → add `/opt/homebrew/opt/python@3.12/Frameworks/Python.framework/Versions/3.12/Resources/Python.app` and allow Downloads. Then from a terminal: `launchctl kickstart gui/$(id -u)/com.aiteam.site-care.job08` and check `~/projects/ssg-site-care/state/last_run/job8.json` reads `ok` or `partial`, not `failed`.
2. Or let a CC session change the job 7 and 8 plists to run `lib/gsc_copy.sh` from bash before `run.sh` (bash already holds the grant). That is a plist change, so it is staged, not applied.

Either way you still need a Search Console export in `~/Downloads` (`*smartsourceguide*Performance*`) for decay and cannibalization to have data.

**If nothing is done:** job 8 fails every 3rd of the month and job 7's decay check never runs.
