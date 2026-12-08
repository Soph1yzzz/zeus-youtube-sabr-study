# Experimental Methodology & Instrumentation (v2.1.0)

## 1. Test Harness & Build Provenance

All 16 experiments ($N = 110$ trials: 49 logged-in, 61 logged-out; 102 per-trial logged + 8 arm-median-only in Exp 3) were executed on **2026-12-08 (UTC)** inside **Zeus Browser** (Zephium/Chromium, `pkg_version 1.0.5`, WebView2 Runtime `158.0.4370.61`, Native QA Bridge API v2) in a dedicated ordinary browser tab with `youtube_prewarm` disabled (`enabled: false`) during measurement:

- **Phase 1 Logged-In (Exp 1–6, $n = 40$ trials)**: `build_id: 45e127ea21f4-clean-1796730073`, `LOGGED_IN = true`, `gl = JP`, `hl = ja`.
- **Phase 2 Logged-Out & Same-Build Logged-In Parity (Exp 7–16, $n = 70$ trials: 61 logged-out, 9 logged-in)**: `build_id: 6e5147d210a9-clean-1796735981`, `gl = JP`, `hl = ja` (`LOGGED_IN` explicitly verified via `window.ytcfg.get('LOGGED_IN')` in both Exp 7–15 and Exp 16).
- **Filter-Set Provenance**:
  - Exp 1–13: SHA-256 `60118671c00c1417ddcdb3d9f0433a9e9cbda7f98dcd64f316727b83a1ac5f3a`.
  - Exp 14–16: SHA-256 `5c89920611b75364bc67dbc5a2a5cdab6c026f615229bc4d92737453bcf82e3d`.
- **Ordering, Timestamps, Timeouts & Confound Controls**: Multi-arm comparisons used `order: "interleaved"` with `ensure_visible: true`. Every experiment recorded `visibility_confounded`, `clock_skew_ms` (`0–2 ms`), explicit `timed_out: true` flags whenever a server backoff (`8,800 ms` or `12,000 ms`) exceeded the observation window (`nav_to_playing_ms: null`), and (for Exp 14–16) per-trial `epoch_ms` timestamps in `data/trials_anonymized.json`, which record each **trial's completion/commit wall-clock time**. The reported Exp 14–15 cooldown intervals (`-18.2 s`, `0.0 s`, `+5.4 s`, `+46.4 s`, `+108.7 s`, `+154.5 s`, `+232.7 s`) are anchored separately to **ad-watch completion / content resumption (`t = 0.0 s`, `epoch_ms = 1796741990106` when `nav55`'s `15.06 s` non-skippable ad ended and the `117B` content UMP arrived)**, measuring elapsed wall-clock time to each probe's UMP arrival (`+5.31 s`, `+46.30 s`, `+108.63 s`, `+154.44 s`, `+232.64 s`; pre-ad `nav54` trial commit at `-18.25 s`, UMP arrival at `-24.37 s`).

## 2. Metric Separation: `ad_start_ms` vs. `content_start_ms`

Because `<video>` fires the HTML5 `playing` event when *either* a pre-roll ad *or* main content begins playing, we explicitly separate:
- **`ad_start_ms`**: Time to `playing` while `#movie_player` has `ad-showing` active (`adShowing = 1`, e.g., `raw_mode` / `no_scriptlets` in Exp 1, 2, 8, 11B, 13, 14, 15).
- **`content_start_ms`**: Time to `playing` of the main video (`adShowing = 0`, e.g., `baseline` / `eAFgAQ` trials and post-ad suppressed trials). In **Exp 13, 14, and 15**, `ad_start_ms`, `content_start_ms`, total ad duration, and observed skip-button readiness (`skip_ready_video_s`, `is_skippable`) were tracked independently within each observation window.

## 3. Client-Side Instrumentation & Wire Decoding

1. **Pre-Gzip `playerRequest.params` Injection**: Intercepts `JSON.stringify` before `window.fetch` gzip-compresses `/youtubei/v1/get_watch` POST bodies to inject `val.playerRequest.params = "eAFgAQ"`.
2. **Server-Raw `adPlacements` Classification**: Clones `/youtubei/v1/get_watch` responses *prior* to adblock scriptlet pruning to count `preroll` (`AD_PLACEMENT_KIND_START`), `postroll` (`AD_PLACEMENT_KIND_END`), and timed `midroll` placements, alongside initial-HTML `adPlacementRenderer` counts on cold reloads (Exp 12, 14, 15, 16).
3. **Snackbar & UMP Binary Capture**: Hooks `mp.addEventListener('onSnackbarMessage', cb)` and captures raw `application/vnd.yt-ump` bodies via CDP, verified with `scripts/ump_independent_decoder.py` (aligned with `Part 57 SABR_CONTEXT_UPDATE` `scope = 4 CONTENT_ADS`, `Part 67 SNACKBAR_MESSAGE`, `Part 35 NEXT_REQUEST_POLICY`).

## 4. Statistical Protocol & Dependence Caveat (`scripts/analyze_results.py`)

Implemented deterministically (NumPy, SciPy, fixed RNG seed `42`) with **zero hardcoded values**:
- **Repeated-Measures Dependence**: Multiple trials share the same video IDs (`Y_I_NOHVwzI`, `PE_iyDsY5xM`, `dQw4w9WgXcQ`) and browser sessions, introducing within-video and within-session statistical dependence. Standard trial-level tests (Fisher's Exact, Mann-Whitney U, permutation) assume i.i.d. observations and can therefore understate variance; we report them alongside **cluster-paired video × session aggregation** (`k = 6` pairs) so readers can evaluate effect consistency at the cluster level.
- **Exhaustive 4-Quadrant Partition (Exp 4+7)**: Binary partition into `Slow/Snackbar` (`startup_ms >= 3,500 ms` OR `snackbar_events >= 1`) vs. `Fast & No-Snackbar` (`startup_ms < 3,500 ms` AND `snackbar_events == 0`), plus explicit count of intermediate `[2,500, 3,500) ms` trials (`0`). Tested via two-sided Fisher's Exact Test.
- **Trial-Level & Cluster-Aware Latency Tests**: Two-sided Mann-Whitney U, 10,000-resample exact permutation test, and **video × session cluster-paired Wilcoxon signed-rank test** (`k = 6` pairs) with cluster bootstrap 95% CIs.
- **Session, Same-Build Parity & Burst Diagnostics**: Mann-Whitney U + bootstrap median-difference 95% CIs for logged-in vs. logged-out comparison (explicitly distinguishing non-significance from formal equivalence), same-build logged-in SPA Mann-Whitney U (Exp 16, $n = 3$ vs. $3$), and Spearman rank correlation for the 10-trial burst (Exp 10).
