# FC3-10 staged: YouTube subtitle downloads fail (HTTP 429), D135

**Status: STAGED** (R7: upgrading brew packages is stage-only).

## Facts
- Since 11-05: 406 `transcript_fetch_failed` (all `HTTP Error 429: Too Many Requests`) vs 47 fetched. The market brief is built from about 1 transcript a day.
- yt-dlp 2026.03.17 ("older than 90 days" warning); tonight's probe: subtitle *listing* works, the download is 429, and yt-dlp warns "no impersonate target is available" (no curl_cffi).
- FF2 tested 2026.10.26 + curl-cffi in a scratch venv on 1 video and still got 429 (11-04). Not re-tested.

## Steps (do at a quiet time, not 06:45-09:30)
1. Test first, without touching the fleet: `python3.12 -m venv /tmp/ytv && /tmp/ytv/bin/pip install -U "yt-dlp[default,curl-cffi]" && /tmp/ytv/bin/yt-dlp --skip-download --write-auto-subs --sub-langs en --impersonate chrome -o /tmp/ytv/p "https://www.youtube.com/watch?v=w_D7oCravg0"`
2. Only if that writes `/tmp/ytv/p.en.vtt`: point the scribe at that venv's yt-dlp (the `yt-dlp` calls in `market/scribe/fetch_transcript.sh` use PATH; set the full path there), or `brew upgrade yt-dlp` (FF2 warned it pulls python@3.15 and may move the `python3` alias the fleet uses; check `python3 --version` afterwards).
3. If step 1 still gets 429, the limit is on this IP: transcripts need a cookie file or a different source; that is a design decision.

**Recommended:** step 1 now; step 2 only on success.
**If nothing is done:** about 90% of transcripts keep failing and the market brief stays thin.
