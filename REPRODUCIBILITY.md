# Third-Party Reproducibility Guide (v2.1.0)

Any independent researcher can recompute all statistics, regenerate all 5 figures, and verify all UMP/protobuf decodings in under 60 seconds using Python 3 (`numpy`, `scipy`, `matplotlib`).

## 1. Recompute All Statistics & Regenerate All 5 Figures (Zero Hardcoding)

```bash
pip install numpy scipy matplotlib
python3 scripts/analyze_results.py
```

Reads `data/trials_anonymized.json` (16 experiments, 110 trials), writes `data/statistical_summary.json`, and regenerates all 5 PNG figures (`fig1`–`fig5`) in `figures/` at 300 DPI with fixed RNG seed `42`.

Expected key outputs:
- Dataset counts: `total_experiments = 16`, `total_trials = 110` (`49` logged-in, `61` logged-out; `102` per-trial logged + `8` arm-median-only in Exp 3)
- Non-capped 4-Quadrant Fisher's Exact Test (Exp 4+7, $N = 30$, exhaustive partition): `p = 6.99e-08` (0/30 counterexamples, 0 intermediate trials in `[2500, 3500) ms`)
- Pooled Monetized SPA `content_start_ms`: `5098.0 ms → 1272.0 ms` (`-3826.0 ms`, `-75.05%`), Mann-Whitney `U = 81.0, p = 0.000412`
- Cluster-paired video × session analysis ($k = 6$): median delta `-3815.75 ms`, exact Wilcoxon `p = 0.03125`
- Same-build logged-in SPA parity (Exp 16, $n = 3$ vs. $3$): `5335.0 ms → 1032.0 ms` (`-4303.0 ms`, `-80.66%`), Mann-Whitney `U = 9.0, p = 0.1000`
- 10x Consecutive `eAFgAQ` Burst: median `337.0 ms`, Spearman `r = 0.1273, p = 0.7261`
- Backoff vs. skippability (Exp 13–15): `15.02 s` skippable `→ 4,000 ms` (`26.63%`); `15.06 s` non-skippable `→ 12,000 ms` (`79.68%`); `30.06 s` skippable (skip clickable at `5.20 s`) `→ 4,000 ms` (`13.31%`)

## 2. Independent UMP & Protobuf Verification

```bash
# Verify real Exp 11 105B UMP capture (Part 57 scope=4 CONTENT_ADS, Part 67 0801, Part 35 backoff) + 104B framing
python3 scripts/ump_independent_decoder.py --self-test

# Decode playerRequest.params protobuf tokens
python3 scripts/ump_independent_decoder.py --decode-params eAFgAQ oAEBogYBLg 8AUB

# Decode any sanitized 105B capture from data/ump_captures_sanitized.json directly
python3 -c 'import json, subprocess; d=json.load(open("data/ump_captures_sanitized.json")); print(subprocess.check_output(["python3","scripts/ump_independent_decoder.py","--hex",d["captures"][2]["sanitized_ump_hex"]]).decode())'
```

Expected `--decode-params` outputs:
- `eAFgAQ` (`78016001`) → `field 15 = 1`, `field 12 = 1`
- `oAEBogYBLg` (`a00101a206012e`) → `field 20 = 1`, `field 100 = "."`
- `8AUB` (`f00501`) → `field 94 = 1`

## 3. Process Provenance & Prior-Phase Audit

- `data/gpt_handoff_summary_sanitized.json` preserves the sanitized Phase-0 GPT investigation log (`O1–O130`, `H1–H15`) with all local filesystem paths and PII removed, supporting the multi-model workflow audit in `ZEUS_QA_METHODOLOGY.md`.
- `evidence/manifest.json` lists SHA-256 checksums for all published files, build IDs, filter-set SHA-256 hashes, and experiment IDs across Exp 1–16.

## 4. Replicating Live Browser Measurements

1. Open an ordinary YouTube watch tab (logged-in or signed-out) in any Chromium browser with CDP access (e.g., Zeus Browser, Playwright, or Chromium DevTools).
2. For SPA tests, intercept `JSON.stringify` before `window.fetch` gzip-compresses `/youtubei/v1/get_watch` POST bodies and set `val.playerRequest.params = "eAFgAQ"`.
3. For single-request cold-navigation tests (Exp 12 & Exp 16), navigate directly to `https://www.youtube.com/watch?v=<ID>&pp=eAFgAQ` and inspect `ytInitialPlayerResponse.adPlacements` and `playerAds` in the initial HTML.
4. Separate `ad_start_ms` (`ad-showing` class active) from `content_start_ms` (`ad-showing` absent), record skip-button readiness (`is_skippable`, `skip_ready_video_s`), and log `mp.addEventListener('onSnackbarMessage', cb)`.
5. Capture `application/vnd.yt-ump` responses from `googlevideo.com/videoplayback` via CDP `Network.getResponseBody` and decode them with `scripts/ump_independent_decoder.py`.
