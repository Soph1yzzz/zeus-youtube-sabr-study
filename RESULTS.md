# Complete Experimental Results (Exp 1–16, N = 110 Trials)

All experiment IDs, body IDs, and trial-level records map 1-to-1 to `data/trials_anonymized.json`, `data/ump_captures_sanitized.json`, and `evidence/manifest.json`. Counts are computed dynamically by `scripts/analyze_results.py`.

- **Total**: **16 controlled experiments, 110 trials** (**49 logged-in**, **61 logged-out**; **102 per-trial logged** + **8 arm-median-only** in Exp 3).
- **Study Date**: `2026-12-08` (UTC)
- **Provenance**:
  - Exp 1–6 (Logged-In, initial phase): `45e127ea21f4-clean-1796730073`, Filter Set `60118671c00c1417ddcdb3d9f0433a9e9cbda7f98dcd64f316727b83a1ac5f3a`
  - Exp 7–13 (Logged-Out, initial phase): `6e5147d210a9-clean-1796735981`, Filter Set `60118671c00c1417ddcdb3d9f0433a9e9cbda7f98dcd64f316727b83a1ac5f3a`
  - Exp 14–16 (v2.1.0 Logged-Out & Same-Build Logged-In Parity): `6e5147d210a9-clean-1796735981`, Filter Set `5c89920611b75364bc67dbc5a2a5cdab6c026f615229bc4d92737453bcf82e3d`, WebView2 `158.0.4370.61`, `clock_skew_ms`: `0–2 ms`.

## Summary Matrix of All 16 Experiments

| Exp | Experiment ID | Session | Mode | Target Video(s) | Trials | Vis. Confounded | Headline Finding |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| **Exp 1** | `afe7501c5697fbc72ed0af20b75d2445` | Logged-In | Reload | `Y_I_NOHVwzI` | 10 | `false` | All 4 core arms + auxiliary cold `eafg_hits=0` arm received `105B UMP`; `no_scriptlets`/`raw_mode` measured `ad_start_ms` (`1,278–2,859 ms`), `baseline`/`no_net` measured `content_start_ms` (`5,456–6,842 ms`). |
| **Exp 2** | `689bd4c11e0ff866413245ce05580f0d` | Logged-In | Reload | `Y_I_NOHVwzI` | 6 | `false` | `onSnackbarMessage`: 2/2 in `baseline` (`adShowing=0`, `5,510–6,640 ms`) + 2/2 in `reload_eafg_refetch` vs. 0/2 in `raw_mode` (`adShowing=1`, `1,122–1,209 ms` `ad_start_ms`). |
| **Exp 3** | `946c05e7d26fd79c9d49aed0ff8733ef` | Logged-In | SPA | `Y_I_NOHVwzI` | 8* | `false` | `eAFgAQ` cut startup `5,578 → 1,051 ms` (`ad=0`); legacy `oAEBogYBLg` (`5,673.5 ms`) and `8AUB` (`5,256.0 ms`) failed. |
| **Exp 4** | `6add73107dea1dd7909f55cd1fe08c7a` | Logged-In | SPA | 5 videos | 10 | `false` | 3/3 `ad=1` Slow (`4,946–5,023 ms`, `sb=1`); 7/7 `ad=0` Fast (`908–1,487 ms`, `sb=0`). 0/10 counterexamples. |
| **Exp 5** | `7b2c77e074b591b49360c2b6fddefd37` | Logged-In | Reload | `Y_I_NOHVwzI` | 4 | `false` | `mp.loadVideoById` (`/v1/player`) + `eAFgAQ` still returned `ad=1` & `105B UMP` (`5,564–5,641 ms` vs. `5,749–6,687 ms`). |
| **Exp 6** | `3240a8d4dcea93adbd85417cbba93c22` | Logged-In | Reload | `Y_I_NOHVwzI` | 2 | `false` | `yt-navigate` (`/v1/get_watch`) + `eAFgAQ` cut cold reload `5,388.0 → 3,893.7 ms` (`-1,494.3 ms`, `sb=0`). |
| **Exp 7** | `a2abcf865dbf029df0294563835ad487` | Logged-Out | SPA | 5 videos | 20 | `true`† | 6/6 `ad=1` Slow (`4,924–5,759 ms`, `sb=1`); 14/14 `ad=0` Fast (`831–1,966 ms`, `sb=0`), 100% `OK`. |
| **Exp 8** | `36167d54da132c867810e15d21b12099` | Logged-Out | Reload | `Y_I_NOHVwzI` | 4 | `false` | T1 `baseline` hit **`12,000 ms` backoff** (timed out at 8 s); T1 `raw_mode` received `105B UMP` (`4,000 ms`, `ad_start=1,758.5 ms`, `sb=0`); T2 post-ad frequency cap skipped pre-roll (`117B UMP`, `~1.5 s`). |
| **Exp 9** | `81c1115609d15e4610e4f902bcd40e03` | Logged-Out | SPA | `kqtD5dpn9C8` (3,606 s) | 4 | `false` | `eAFgAQ` eliminated all **23 static `adPlacements`** (1 pre + **21 mid-rolls** + 1 post) → `0`. **Counterexample**: baseline started fast (`1,020 / 380 ms`, `sb=0`) due to Exp 8 frequency cap (Layer 2). |
| **Exp 10** | `a3ca0766117cf315009c210bc3acc2da` | Logged-Out | SPA | 5 monetized videos | 10 | `false` | 10/10 consecutive `eAFgAQ` bursts: `100% OK`, `0% adPlacements`, median `337.0 ms`, Spearman $\rho=0.13$ ($p=0.73$). |
| **Exp 11** | `2e60023119fac1f5e762b276b01f6d7c` + `1499466b5882b9df5b97596d6562269b` | Logged-Out | Reload | `Y_I_NOHVwzI` | 7 | `false` | Full 105B UMP wire decode (`Part 57 scope=4`, `Part 67 08 01`, `Part 35`). Backoff stepped `4,000 ms (T1)` → `8,800 ms (T2–T6, timed out at 6.5 s)`; follow-up `raw_mode` T7 received structurally identical `8,800 ms` 105B UMP (`ad_start=1,161.2 ms`, `sb=0`). |
| **Exp 12** | `f0afacb9b0c02de613a175ef79b0756f` | Logged-Out | Cold Nav | 4 monetized videos | 7 | `false` | 3/3 baseline no-`pp` stalled (`8,800 ms`, `sb=1`); 4/4 URL `&pp=eAFgAQ` omitted `adPlacements` in initial HTML (`4/4 OK`, observed cold-nav estimated start `1,285–1,711 ms`, `DCL + 81–206 ms`). |
| **Exp 13** | `c3b840c5219e191ee4e0b58454aebce3` | Logged-Out | Reload | `Y_I_NOHVwzI` | 2 | `false` | `raw_mode` T1: `15.02 s` skippable ad received `4,000 ms` backoff (`26.63%` of total ad / `80%` of 5 s skip window), `ad_start=1,694 ms`; T2: post-ad suppression (`117B UMP`, `content_start=1,603 ms`). |
| **Exp 14** | `02c992fe595b2b1db2533dd07369bc2c` + `dc2c5b7e0546b5a80dfd03f6dfd143d2` + `6b2d0e01687d840b4077b6151b1a1bf4` | Logged-Out | Reload | `Y_I_NOHVwzI` | 5 | `false` | **Frequency Cap Causality (same video & session)**: Pre-ad baseline stalled (`5,154.8 ms`, `105B UMP 4,000 ms`, `sb=1`); `raw_mode` played **`15.06 s` non-skippable ad** (`14.99 s` watched, **`105B UMP 12,000 ms` = `79.7%`**); post-ad `+5.4 s`, `+46.4 s`, `+108.7 s` baselines had **0 `105B UMP`**, `sb=0`, fast start (`2,902.4 / 1,560.3 / 1,428.1 ms`) even though static HTML still contained `adPlacementRenderer = 3`. |
| **Exp 15** | `a70089aa7948090fa170aa41ea543edd` + `64c4971530acf4c6b38e71bd4f604018` | Logged-Out | Reload | `PE_iyDsY5xM`, `dQw4w9WgXcQ` | 2 | `false` | **Cross-video cooldown & 30 s skippable ad**: At `+154.5 s`, `PE_iyDsY5xM` (`raw_mode`, `adPlacements=2`) served **no ad / no `105B UMP`** (`1,394.5 ms`). At `+232.7 s`, `dQw4w9WgXcQ` served a **`30.06 s` skippable ad** (**skip button ready at `5.20 s`**) with **`105B UMP 4,000 ms`** (`13.3%` of total; `80%` of nominal 5 s skip window). |
| **Exp 16** | `664d013e8d82db5fe573d8fd2122c6b4` + `924e9cb0ba8b5d747a3f79889cb405fa` | Logged-In | Reload + SPA | `Y_I_NOHVwzI`, `PE_iyDsY5xM`, `dQw4w9WgXcQ` | 9 | `false` | **Same-build logged-in parity** (`6e5147d210a9` + filter `5c899206`): cold-reload baseline `5,724.8 / 5,638.2 ms` (`105B UMP 4,000 ms`, `sb=1`); URL `&pp=eAFgAQ` HTML `adPlacementRenderer=0`; interleaved SPA baseline median `5,335.0 ms` (`3/3 105B UMP`, `3/3 sb=1`) vs. `eAFgAQ` median `1,032.0 ms` (`0/3 105B UMP`, `0/3 sb=0`; **`-4,303.0 ms` / `-80.7%`**). |

*\*Exp 3: Per-arm $n=2$ medians retained from session log; individual 2-trial splits rolled off SQLite retention.*  
*†Exp 7: Trial 1 began during tab-visibility transition before focus settled; all remaining 19 trials were `visibility_confounded: false`.*

## Detailed Statistical Breakdown (`data/statistical_summary.json`)

### 1. Non-Capped 4-Quadrant Separation (Exp 4 + Exp 7, $N = 30$)
- Exhaustive partition: `Slow/Snackbar` (`startup_ms >= 3,500 ms` OR `snackbar_events >= 1`) vs. `Fast & No-Snackbar` (`startup_ms < 3,500 ms` AND `snackbar_events == 0`). Intermediate trials in `[2,500, 3,500) ms`: **0**.
- `adPlacements >= 1` & Slow/Snackbar: **9 / 9**; `adPlacements == 0` & Fast/No-Snackbar: **21 / 21**; Counterexamples: **0 / 30** (*strictly within Exp 4+7; see Exp 9 & Exp 14–15 for frequency-cap suppression*).
- **Fisher's Exact Test**: $p = 6.99 \times 10^{-8}$. *Note: Trials are clustered across 5 repeated videos and 2 sessions; see cluster-aware analysis below.*

### 2. Monetized `content_start_ms` (`baseline` vs. `eAFgAQ`)
- **Pooled Trial-Level (Exp 4 + 7, $n=9$ vs. $9$)**: Baseline median **5,098.0 ms** (IQR `268.0`, 95% CI `[4,946.0, 5,743.0]`) → `eAFgAQ` median **1,272.0 ms** (IQR `352.0`, 95% CI `[957.0, 1,752.0]`); delta **-3,826.0 ms (-75.05%)**, Mann-Whitney $U = 81.0, p = 4.12 \times 10^{-4}$; permutation $p = 0.0036$.
- **Cluster-Aware Video × Session Paired Analysis ($k = 6$ clusters)**: Median paired delta **-3,815.75 ms** (range `-3,535.0` to `-4,120.0 ms`, cluster bootstrap 95% CI `[-4,117.5, -3,642.5]`, exact two-sided paired Wilcoxon $W = 0, p = 0.03125$).
- **Same-Build Logged-In Parity Replication (Exp 16, $n=3$ vs. $3$ interleaved SPA)**: Baseline median **5,335.0 ms** (`5,060 / 5,335 / 5,446 ms`, 3/3 `105B UMP`, 3/3 `snackbar=1`) → `eAFgAQ` median **1,032.0 ms** (`938 / 1,032 / 1,091 ms`, 0/3 `105B UMP`, 0/3 `snackbar=0`); delta **-4,303.0 ms (-80.66%)**, MWU $p = 0.1000$ (exact two-sided minimum for $n=3$ vs. $3$).

### 3. Ad Duration & Skippability vs. `backoff_time_ms` (Exp 13, 14, 15)

| Trial | Video | Ad Duration | Skippable? | Observed Skip-Ready | Nominal Required Watch | Observed `backoff_ms` | % of Total Ad | % of Required Watch |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Exp 13 T1** | `Y_I_NOHVwzI` | `15.02 s` | Yes | *(not polled)* | `5.0 s` | **`4,000 ms`** | `26.6%` | **`80.0%`** |
| **Exp 14 T2** | `Y_I_NOHVwzI` | `15.06 s` | **No** | N/A (played `14.99 s`) | `15.06 s` | **`12,000 ms`** | **`79.7%`** | **`79.7%`** |
| **Exp 15 T2** | `dQw4w9WgXcQ` | `30.06 s` | Yes | **`5.20 s`** | `5.0 s` | **`4,000 ms`** | `13.3%` | **`80.0%`** |
