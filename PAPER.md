# Causal Dissection of YouTube SABR/USDAI Ad-Slot Startup Delay ("Slow") Under Client-Side Ad Blocking

**Version**: 2.1.0 (Minor Revision — Targeted Follow-Up Verification)  
**Author**: Soph1yzzz (Zeus Browser Research)  
**Study Date**: 2026-12-08 (UTC)  
**Environment**: Zeus Browser (Zephium/Chromium, `pkg_version 1.0.5`, WebView2 `158.0.4370.61`) Native QA Bridge v2, `gl=JP`, `hl=ja`  
**Build & Filter Provenance**:
- Phase 1 Logged-In (Exp 1–6): `45e127ea21f4-clean-1796730073`
- Phase 2 Logged-Out & Same-Build Logged-In Parity (Exp 7–16): `6e5147d210a9-clean-1796735981`
- Filter Set SHA-256:
  - Exp 1–13: `60118671c00c1417ddcdb3d9f0433a9e9cbda7f98dcd64f316727b83a1ac5f3a`
  - Exp 14–16: `5c89920611b75364bc67dbc5a2a5cdab6c026f615229bc4d92737453bcf82e3d`

**Dataset**: 16 Controlled Experiments, $N = 110$ Trials (49 Logged-In, 61 Logged-Out; 102 per-trial logged, 8 arm-median-only in Exp 3)

## Abstract

Since YouTube migrated web playback to Server-Adaptive Bitrate (SABR) over the Unified Media Protocol (UMP) alongside Server-Side Ad Insertion (SSAI/USDAI), users of client-side ad blockers frequently observe a 4–12 second startup stall accompanied by the player snackbar *"Experiencing interruptions? Find out why"*. Community discourse often frames this stall as an adblock-only server throttle. Through 16 controlled browser experiments ($N = 110$ trials across logged-in and logged-out sessions) combining CDP binary body capture, independent UMP/protobuf wire decoding, and active client-parameter interventions, we refine this narrative into a **three-layer causal model** that reconciles both normal stalls and apparent counterexamples:

1. **Three-Layer Separation & Frequency-Cap Verification (Exp 4, 7, 8, 9, 14, 15)**: Static `adPlacements` in `/youtubei/v1/get_watch` or initial HTML is *necessary* for pre-roll scheduling, but *not sufficient* on its own. In **Exp 9** (`kqtD5dpn9C8`), `adPlacements = 23` yielded fast playback (`1,020 ms`, `380 ms`) with zero snackbar. In **Exp 14–15**, controlled same-video before-vs.-after ad exposure on `Y_I_NOHVwzI` confirmed an immediate reversal: a pre-ad `105B UMP (4,000 ms)` stall (`5,154.8 ms`, `snackbar = 1`) vanished after watching a `15.06 s` non-skippable ad (`+5.4 s`, `+46.4 s`, `+108.7 s` on `Y_I_NOHVwzI`, and `+154.5 s` cross-video on `PE_iyDsY5xM`: `117B`/`93B` only, `snackbar = 0`, `1,394.5–2,902.4 ms`, despite static `adPlacementRenderer = 3` remaining in HTML), before both ad delivery and `105B UMP` recurred at `+232.7 s` (`dQw4w9WgXcQ`). While session frequency capping is the leading mechanism consistent with this cooldown-and-recurrence pattern, server-side ad inventory/bidding state remains an unobservable alternative contributor.
2. **Protocol-Level Parity, Skippability vs. Backoff, & Metric Separation (`ad_start_ms` vs. `content_start_ms`)**: Unmodified `raw_mode` clients receive **structurally identical 105-byte UMP holds** (`Part 57 SABR_CONTEXT_UPDATE` `type = 5, scope = 4 [CONTENT_ADS]` + `Part 67 SNACKBAR_MESSAGE` `08 01` + `Part 35 NEXT_REQUEST_POLICY` `backoff_time_ms`). Directly comparing skippable and non-skippable creatives refines [Brave Issue #56550](https://github.com/brave/brave-browser/issues/56550)'s "80% of total ad duration" hypothesis: a **`15.06 s` non-skippable ad** (**Exp 14**) received `12,000 ms` (`79.68%` of total length), whereas a **`15.02 s` skippable ad** (**Exp 13**) and a **`30.06 s` skippable ad** with observed skip readiness at `5.20 s` (**Exp 15 T2**) both received **`4,000 ms`** (`26.63%` and `13.31%` of total duration; `80.0%` of the nominal `5.0 s` skip window). Across all 105B UMP trials, `#movie_player` fired `onSnackbarMessage` in 100% of stripped-ad trials (`adShowing = 0`) and 0% of `raw_mode` ad-playing trials (`adShowing = 1`), an observational correlate consistent with an `!adShowing` UI gate.
3. **Pre-Request `eAFgAQ` Intervention & Same-Build Logged-In Parity (Exp 3, 4, 7, 9, 10, 16)**: Injecting `playerRequest.params = "eAFgAQ"` (`field 15 = 1, field 12 = 1`) into `/youtubei/v1/get_watch` eliminates server-side `adPlacements` (`1 → 0` on standard videos; `23 → 0` including all 21 mid-rolls on 1-hour `kqtD5dpn9C8`). Across the non-capped 4-quadrant SPA subset (**Exp 4 + Exp 7**, $N = 30$), this yielded 0/30 counterexamples (Fisher's exact $p = 6.99 \times 10^{-8}$) and reduced monetized `content_start_ms` by **-3,826.0 ms (-75.05%)** (Mann-Whitney $U = 81.0, p = 4.12 \times 10^{-4}$; cluster-paired across 6 video×session pairs: median delta `-3,815.75 ms`, Wilcoxon $p = 0.03125$). **Exp 16** eliminated the browser build-version confound between Exp 4 and Exp 7 by replicating logged-in parity on the exact same Zeus build (`6e5147d210a9-clean-1796735981`, sharing filter set `5c899206...` with Exp 14–15; a filter-list update remains relative to Exp 7's `60118671...`): interleaved SPA `eAFgAQ` reduced median `content_start_ms` from `5,335.0 ms` (3/3 `105B UMP`, 3/3 `snackbar = 1`) to `1,032.0 ms` (0/3 `105B UMP`, 0/3 `snackbar = 0`; `-4,303.0 ms / -80.66%`).
4. **Cold-Reload Endpoint Asymmetry & Observed Single-Request Cold-Start Time (`&pp=eAFgAQ`, Exp 5, 6, 12, 16)**: On cold reloads, `/youtubei/v1/player` (`mp.loadVideoById`, **Exp 5**) ignores `eAFgAQ` (`5,602.5 ms`), whereas `/youtubei/v1/get_watch` re-navigation (**Exp 6**) cuts startup to `3,893.7 ms` (`snackbar = 0`). Appending `&pp=eAFgAQ` directly to `/watch?v=...` (**Exp 12**, logged-out; **Exp 16**, logged-in) removes `adPlacements` from the initial HTML itself across 4/4 monetized videos logged-out (`1,285–1,711 ms`, `DCL + 81–206 ms`) and logged-in (`html_ad_placement_count = 0`, `DCL = 1,619 ms`), establishing the observed single-request cold-navigation playback start time.

---

## 1. Introduction & Attribution to Prior Work

Users running client-side content blockers on YouTube frequently encounter a 4–12 second playback stall before main content starts, accompanied by a lower-left toast (*"Experiencing interruptions? Find out why"*). Prior community investigations—most notably [Brave Browser Issue #56550](https://github.com/brave/brave-browser/issues/56550) (Nov 2026), [SmartTube Issue #6281](https://github.com/yuliskov/SmartTube/issues/6281), and [uBlockOrigin/uAssets](https://github.com/uBlockOrigin/uAssets/blob/master/filters/quick-fixes.txt)—already decoded the 105-byte UMP packet (`Part 57` `scope = 4 CONTENT_ADS` with a 37-byte trailing block, `Part 67` `SNACKBAR_MESSAGE` `08 01`, `Part 35` `NEXT_REQUEST_POLICY`), verified server-side backoff enforcement, hypothesized that `backoff_time_ms` equals ~80% of ad duration, and reported that `params: "eAFgAQ"` suppresses ad slots.

This study does **not** claim those prior protocol discoveries as novel. Instead, we contribute:
1. **Controlled `raw_mode` vs. adblock parity proofs** showing unmodified clients receive structurally identical 105B UMP holds (including escalated `8,800 ms` holds) and separating `ad_start_ms` from `content_start_ms`.
2. **A three-layer causal model with targeted cooldown verification** (**Exp 8 T2, Exp 9, Exp 13 T2, Exp 14, Exp 15**) explaining why static `adPlacements` does not trigger a hold during post-ad suppression, and tracking same-video and cross-video recurrence over `+5.4 s` to `+232.7 s`.
3. **Skippable vs. non-skippable test of the 80%-of-ad-duration hypothesis** (**Exp 13, 14, 15**): contrasting `15.06 s` non-skippable (`12,000 ms`, `79.68%`) against `15.02 s` and `30.06 s` skippable ads (observed skip-ready at `5.20 s`, both `4,000 ms` = `26.63%` and `13.31%` of total length).
4. **Same-build logged-in parity** (**Exp 16**), **cold-reload endpoint asymmetry (`/player` vs. `/get_watch` vs. `&pp=eAFgAQ`)** (**Exp 5, 6, 12, 16**), 1-hour mid-roll metadata elimination (**Exp 9**), and reproducible open datasets/scripts built via **Zeus Native QA Bridge** (see `ZEUS_QA_METHODOLOGY.md`).

---

## 2. Three-Layer Causal Model

To resolve the apparent contradiction between **Exp 4/7** (where `adPlacements >= 1` always stalled) and **Exp 9** (where `adPlacements = 23` started in `1,020 ms` and `380 ms` with `snackbar = 0`), we explicitly separate three distinct layers:

1. **Layer 1 — Static Ad Placement Metadata (`adPlacements` / `playerAds`)**: Returned in `/youtubei/v1/get_watch` JSON or HTML `ytInitialPlayerResponse`. Declares *candidate* pre-roll, mid-roll, and post-roll slots. Eliminating Layer 1 via `eAFgAQ` prevents Layers 2 and 3.
2. **Layer 2 — Runtime Pre-Roll Ad Allocation & Post-Ad Suppression**: Even when Layer 1 declares `adPlacements >= 1` (e.g., `adPlacementRenderer = 3` in Exp 14–15 or `adPlacements = 23` in Exp 9), YouTube's backend decides per-playback whether to actually serve a pre-roll ad. Immediately after a pre-roll ad plays in `raw_mode` (**Exp 8 T1**, **Exp 13 T1**, **Exp 14 T2**), runtime pre-roll allocation is suppressed on subsequent loads—both on the same video (**Exp 14**: `+5.4 s`, `+46.4 s`, `+108.7 s`) and across a different monetized video (**Exp 15 T1**: `+154.5 s`, `117B`/`93B` only, no `105B`, `snackbar = 0`)—before recurring at `+232.7 s` (**Exp 15 T2**). Session frequency capping is the leading hypothesis explaining this reversible cooldown, though server-side ad inventory/bidding or session-state transitions cannot be excluded without server-side visibility.
3. **Layer 3 — SABR 105-Byte UMP Hold & Player UI Correlate**: When Layer 2 allocates a pre-roll ad, `googlevideo.com/videoplayback` delivers a **105-byte UMP control response** (`Part 57 SABR_CONTEXT_UPDATE`, `Part 67 SNACKBAR_MESSAGE`, `Part 35 NEXT_REQUEST_POLICY`) holding the content stream for `backoff_time_ms` (`4,000–12,000 ms`). In `raw_mode`, the pre-roll ad plays (`adShowing = 1`, fast `ad_start_ms`), masking the content hold and yielding `snackbar_events = 0`. Under client-side ad stripping (`adShowing = 0`), the content hold is exposed as a blank stall and `#movie_player` emits `onSnackbarMessage`.

---

## 3. Experimental Findings (Exp 1–16, $N = 110$ Trials)

### 3.1 Blocker Ablation, `raw_mode` Parity & `ad_start_ms` vs. `content_start_ms` (Exp 1, 2, 8)

In **Exp 1** (`afe7501c5697fbc72ed0af20b75d2445`, logged-in, `Y_I_NOHVwzI`, $n = 10$ including 2 cold-reload `eafg_hits = 0` auxiliary trials):
- `baseline_default` (`5,455.7`, `6,841.6 ms`, median `6,148.65 ms`) and `no_network_block` (`6,508.3`, `5,602.8 ms`, median `6,055.55 ms`) stripped the ad (`adShowing = 0`), received `105B UMP (4,000–4,800 ms)`, and measured **`content_start_ms`**.
- `no_scriptlets` (`1,718.1`, `1,667.1 ms`) and `raw_mode` (`1,277.9`, `2,859.4 ms`) **also received structurally identical `105B UMP (4,000 ms)`** on the content stream while playing a `15–30 s` pre-roll ad (`adShowing = 1`). Their `nav_to_playing_ms` reflects **`ad_start_ms`**, not main-content startup.

Pooling every trial with a directly verified `105B UMP` across **Exp 2, 8, 11, 13, 14, 15, and 16**:
- **`baseline` (`adShowing = 0`)**: `onSnackbarMessage` fired in **100%** of trials (including 9/9 in Exp 2/8/11, 1/1 in Exp 14 pre-ad, and 5/5 in Exp 16 logged-in baseline).
- **`raw_mode` (`adShowing = 1`)**: `onSnackbarMessage` fired in **0%** of trials (0/4 in Exp 2/8/11B, 0/1 in Exp 13 T1, 0/1 in Exp 14 T2, and 0/1 in Exp 15 T2) despite receiving structurally identical `105B UMP` (`4,000`, `8,800`, and `12,000 ms`).

*Causal Caveat on `adShowing`*: Because `raw_mode` differs from `baseline` by both ad playback (`adShowing = 1`) and absence of scriptlet DOM/JSON pruning, our data establishes a 100%-vs-0% **observational correlate** consistent with an `!adShowing` UI gate, rather than an isolated standalone intervention toggling `adShowing` while holding scriptlets constant.

### 3.2 Protobuf `params` Comparison, Non-Capped 4-Quadrant SPA Separation & Same-Build Logged-In Parity (Exp 3, 4, 7, 16)

Decoding historical `playerRequest.params` tokens via `scripts/ump_independent_decoder.py --decode-params eAFgAQ oAEBogYBLg 8AUB`:
- `eAFgAQ` (`78 01 60 01`): `field 15 = 1`, `field 12 = 1`
- `oAEBogYBLg` (`a0 01 01 a2 06 01 2e`): `field 20 = 1`, `field 100 = "."`
- `8AUB` (`f0 05 01`): `field 94 = 1`

In **Exp 3** (`946c05e7d26fd79c9d49aed0ff8733ef`, logged-in, $n = 8$, arm-median-only from session log), `oAEBogYBLg` (`5,673.5 ms`) and `8AUB` (`5,256.0 ms`) matched `baseline` (`5,578.0 ms`, `ad_placements = 1`), whereas `eAFgAQ` dropped `ad_placements` to `0` and median `content_start_ms` to `1,051.0 ms`.

Pooling **Exp 4** (logged-in, $n = 10$, `visibility_confounded = false`) and **Exp 7** (logged-out, $n = 20$, `visibility_confounded = true` on T1 focus transition) across 5 videos (3 monetized, 2 naturally ad-free) using an **exhaustive binary partition** (`Slow/Snackbar`: `startup_ms >= 3,500 ms` OR `snackbar >= 1`; `Fast/No-Snackbar`: `startup_ms < 3,500 ms` AND `snackbar == 0`; 0 trials fell in `2,500–3,500 ms`):

| Server `adPlacements` (Exp 4 + Exp 7, no active frequency cap) | Slow / Snackbar | Fast & No Snackbar | Total |
| :--- | ---: | ---: | ---: |
| **`adPlacements >= 1`** (Monetized Baseline) | **9** | **0** | **9** |
| **`adPlacements == 0`** (6 Natural Ad-Free + 15 `eAFgAQ`) | **0** | **21** | **21** |
| **Total** | **9** | **21** | **30** |

- **Trial-Level Statistics (Non-Independent Repeated-Measures Caveat)**: Fisher's exact $p = 6.99 \times 10^{-8}$ (0/30 counterexamples *within Exp 4+7*; see §3.3 for Exp 9 & Exp 14–15). Pooled monetized `content_start_ms`: median **5,098.0 ms** (95% CI `[4,946.0, 5,743.0]`) → **1,272.0 ms** (95% CI `[957.0, 1,752.0]`), reduction **-3,826.0 ms (-75.05%)**, Mann-Whitney $U = 81.0, p = 4.12 \times 10^{-4}$ (permutation $p = 0.0036$). Because repeated trials share the same 3 monetized videos and 2 browser sessions, trial-level $p$-values assume independence and may overstate precision; we therefore pair them with cluster-level tests below.
- **Cluster-Aware Video×Session Analysis**: Aggregating to the 6 paired `(video, session)` clusters (`3` monetized videos × `2` sessions), every cluster showed a large negative shift (`-3,535.0` to `-4,120.0 ms`, median **-3,815.75 ms**, cluster bootstrap 95% CI `[-4,117.5, -3,642.5]`, exact two-sided paired Wilcoxon $p = 0.03125$, the theoretical minimum for 6 clusters). Note that because these 6 `(video, session)` clusters form a crossed design sharing the same 3 monetized video IDs across 2 sessions on one host, the 6 pairs are not strictly independent and should be interpreted as a descriptive within-pair consistency check.
- **Same-Build Logged-In Confound Removal (Exp 16)**: Because Exp 4 (build `45e127ea...`) and Exp 7 (build `6e5147d2...`) originally ran on different Zeus builds, **Exp 16** (`664d013e8d82db5fe573d8fd2122c6b4` + `924e9cb0ba8b5d747a3f79889cb405fa`, $n = 9$) re-verified logged-in behavior on the **exact same browser build** as Exp 7 (`6e5147d210a9-clean-1796735981`), **same filter set** as Exp 14–15 (`5c899206...`, though updated from Exp 7's `60118671...`), and **same 3 monetized videos** (`PE_iyDsY5xM`, `dQw4w9WgXcQ`, `Y_I_NOHVwzI`):
  - `li_baseline_reload` (`Y_I_NOHVwzI`, $n = 2$): `5,724.8 ms` and `5,638.2 ms` (`105B UMP 4,000 ms`, `snackbar = 1`, `html_ad_placement_count = 2`).
  - `li_url_pp_eafg_check` (`Y_I_NOHVwzI&pp=eAFgAQ`, $n = 1$): `html_ad_placement_count = 0`, `DCL = 1,619 ms`, `logged_in = true`.
  - Interleaved SPA ($n = 3$ vs. $3$): `li_baseline_spa` `5,060 / 5,335 / 5,446 ms` (median **`5,335.0 ms`**, 3/3 `105B UMP 4,000 ms`, 3/3 `snackbar = 1`) vs. `li_eafg_spa` `938 / 1,032 / 1,091 ms` (median **`1,032.0 ms`**, 0/3 `105B UMP`, 0/3 `snackbar = 0`, 3/3 `eafg_hits = 1`; median reduction **`-4,303.0 ms` / `-80.66%`**, Mann-Whitney $U = 9.0, p = 0.1000$). This confirms the effect holds in logged-in sessions without build-version confounding (while small subgroup $n$ still distinguishes directional consistency from formal equivalence testing).

### 3.3 Counterexample Reconciliation (Exp 9), Frequency-Cap Causality (Exp 14–15), & 10x Burst Stability (Exp 10)

- **Exp 9** (`81c1115609d15e4610e4f902bcd40e03`, 1-hour video `kqtD5dpn9C8`, `3,606 s`, logged-out): Baseline `/get_watch` returned **23 `adPlacements`** (`1 pre + 21 mid + 1 post`) and `1 playerAd` in 2/2 trials, yet started in **`1,020 ms` and `380 ms`** with `snackbar = 0`, ~60 s after Exp 8 T1 `raw_mode` played a pre-roll ad. Injecting `eAFgAQ` eliminated all 23 placements (`23 → 0`, including all 21 mid-rolls; startup `542 ms`, `293 ms`, `playabilityStatus = OK`).
- **Exp 14 & Exp 15A — Same-Video Before/After & Elapsed-Time Recurrence (`02c992fe...`, `dc2c5b7e...`, `6b2d0e01...`, `a70089aa...`, `64c49715...`)**: To directly test whether post-ad suppression explains Exp 9, we ran a timed sequence in a single logged-out session (all `t` offsets below are anchored to **ad-watch completion / content resumption at `t = 0.0 s`, `epoch_ms = 1796741990106`** when `nav55`'s `15.06 s` non-skippable ad ended, whereas per-trial `epoch_ms` in `data/trials_anonymized.json` records each trial's completion/commit time):
  1. `t = -18.2 s` (`Y_I_NOHVwzI`, `baseline`): `105B UMP` (`backoff = 4,000 ms`), `snackbar = 1`, `nav_to_playing = 5,154.8 ms` (`content_start = 5,326.0 ms`, `DCL = 1,543.6 ms`).
  2. `t = 0.0 s` (`Y_I_NOHVwzI`, `raw_mode`): Played a **`15.06 s` non-skippable ad** (`ad_played_s = 14.99 s`, `105B UMP 12,000 ms`, `ad_start = 1,633 ms`, `content_start = 16,882 ms`, `snackbar = 0`).
  3. `t = +5.4 s`, `+46.4 s`, `+108.7 s` (`Y_I_NOHVwzI`, `baseline`): Static HTML still contained `adPlacementRenderer = 3` at `+46.4 s` and `+108.7 s`, yet all three reloads received `117B` only (**zero `105B UMP`**), `snackbar = 0`, and fast startup (`2,902.4 ms`, `1,560.3 ms`, `1,428.1 ms`; `playing - DCL = 112.9–150.6 ms`).
  4. `t = +154.5 s` (`PE_iyDsY5xM`, `raw_mode`, **Exp 15 T1**): Static HTML had `adPlacementRenderer = 3` and `js_ad_placements = 2`, yet `ad_seen = false`, `93B` only (no `105B`), `nav_to_playing = 1,394.5 ms` — demonstrating **session-wide cross-video suppression**.
  5. `t = +232.7 s` (`dQw4w9WgXcQ`, `raw_mode`, **Exp 15 T2**): Pre-roll ad delivery and `105B UMP (4,000 ms)` **recurred**.
  
  *Epistemic Status*: The controlled before/after reversal on the identical video, decoupling of static `adPlacementRenderer = 3` from runtime `105B UMP`, cross-video persistence (`+154.5 s`), and recurrence (`+232.7 s`) strongly support **session frequency capping** as the leading hypothesis for Exp 9. Because YouTube's server-side ad-decision engine is unobservable, alternative contributors (real-time ad inventory/bidding or session-state transitions) remain possible and are explicitly separated from proven facts.
- **Exp 10** (`a3ca0766117cf315009c210bc3acc2da`, logged-out): 10 consecutive `eAFgAQ` SPA navigations across 5 monetized videos yielded 10/10 `playabilityStatus = OK`, 0/10 `adPlacements`, 0/10 snackbars, median **337.0 ms** (IQR `122.25 ms`, range `225–748 ms`), and no observed latency trend (Spearman $\rho = 0.1273, p = 0.7261$). This rules out immediate short-burst degradation over 10 loads (~2 min), but does not claim absence of longer-horizon or higher-volume rate limits.

### 3.4 Wire-Level 105B UMP Decode, Backoff Escalation & Skippable vs. Non-Skippable Test (Exp 11, 13, 14, 15)

Sanitized real 105-byte UMP captures and full decoded JSON from Exp 11, 11B, and 13 are archived in `data/ump_captures_sanitized.json` (`captures`), alongside sanitized decoded `binary_summary` records for Exp 14 (`12,000 ms`, `nav55`) and Exp 15 (`4,000 ms`, `nav60`) under `decoded_summary_only_captures` (stored without raw hex because `qa-research.db` persisted parsed `binary_summary` metadata with `byte_len = 0` for those runs). Every full-hex 105-byte frame decoded cleanly with zero unknown bytes:
1. **Part 57 (`SABR_CONTEXT_UPDATE`, 92 B)**: `context_type = 5`, `scope = 4 (CONTENT_ADS)`, `send_by_default = true`, `write_policy = 2`. `value.field_1` (39 B) encodes server `timestamp_ms`, `duration_ms` (`4,000`, `8,800`, or `12,000`), and a 23-char ASCII `ei` event ID. `value.field_2` (37 B) consistently decomposes structurally as `0x01` + 4-byte constant prefix `d1dfcc96` + 32-byte high-entropy opaque block (reported strictly as a **structural observation**, not a cryptographically verified HMAC/signature, as the server key is unknown).
2. **Part 67 (`SNACKBAR_MESSAGE`, 2 B)**: Literal `08 01` (`field 1 = 1`).
3. **Part 35 (`NEXT_REQUEST_POLICY`, 5 B)**: `20 <varint> 3a 00` (`field 4 backoff_time_ms` matching Part 57 `duration_ms`).

- **Backoff Plateau & `raw_mode` Structural Match (Exp 11 & 11B)**: Across 6 consecutive logged-out baseline reloads (`2e60023119fac1f5e762b276b01f6d7c`), `backoff_time_ms` stepped from **4,000 ms (T1)** to an **8,800 ms plateau (T2–T6, 5/5)**. An immediate follow-up `raw_mode` reload (`1499466b5882b9df5b97596d6562269b`) received a **structurally identical 8,800 ms 105B UMP** (identical framing, `scope = 4`, `01d1dfcc96` prefix, `Part 67 = 08 01`, `Part 35 = 20 e0 44 3a 00`; per-request `timestamp_ms`, `ei`, and 32-byte trailing block vary per response) while playing the pre-roll ad (`ad_start_ms = 1,161.2 ms`, `adShowing = 1`, `snackbar = 0`).
- **Comparing Backoff Hypotheses Across Skippable & Non-Skippable Ads (Exp 13, 14, 15)**:

| Experiment / Trial | Ad Creative Duration | Skippability & Observed Skip-Ready Time | Observed `105B UMP` Backoff | Ratio to Total Duration | Ratio to Effective Watch Window |
| :--- | ---: | :--- | ---: | ---: | ---: |
| **Exp 13 T1** (`Y_I_NOHVwzI`) | `15.02 s` | Skippable (nominal `5.0 s`) | **`4,000 ms`** | `26.63%` | `80.0%` (of `5.0 s`) |
| **Exp 14 T2** (`Y_I_NOHVwzI`) | `15.06 s` | **Non-skippable** (`ad_played = 14.99 s`) | **`12,000 ms`** | **`79.68%`** | `79.68%` (of `15.06 s`) |
| **Exp 15 T2** (`dQw4w9WgXcQ`) | `30.06 s` | **Skippable** (skip clickable at `5.20 s`) | **`4,000 ms`** | `13.31%` | `80.0%` (of `5.0 s`) |

  *Fair Hypothesis Comparison*: Brave #56550's **"80% of total ad duration"** hypothesis holds for the `15.06 s` non-skippable ad (`12,000 ms = 79.68%`), but is falsified by both skippable creatives (`15.02 s → 4,000 ms` [26.63%] and `30.06 s → 4,000 ms` [13.31%]). The refined **"~80% of effective required watch time (`min(total_duration, skip_offset)`)"** hypothesis accounts for all three directly observed creatives, including a dramatic 3× backoff contrast (`4,000 ms` vs. `12,000 ms`) between two nearly identical `~15 s` creatives on the same video (`Y_I_NOHVwzI`). However, because Exp 11 also exhibited a `4,000 → 8,800 ms` step across repeated blocked reloads (where the unplayed creative's skippability could not be observed) and we observed only $n = 3$ `raw_mode` creatives with measured duration, we treat "~80% of effective required watch time" as a well-supported working hypothesis rather than a universal server constant.

### 3.5 Cold-Reload Endpoint Asymmetry & Observed Single-Request Cold-Start Time (Exp 5, 6, 12, 16)

On cold reloads, `ytInitialPlayerResponse` is embedded directly in HTML:
- **Exp 5** (`7b2c77e074b591b49360c2b6fddefd37`): `mp.loadVideoById()` with `params: "eAFgAQ"` calls `/youtubei/v1/player`, which still returned `adPlacements = 1` and `105B UMP` (`5,602.5 ms` vs. `6,218.05 ms` baseline).
- **Exp 6** (`3240a8d4dcea93adbd85417cbba93c22`): Re-navigating via `yt-navigate` (`/youtubei/v1/get_watch` + `eAFgAQ`) eliminated the snackbar (`1 → 0`) and reduced cold start from `5,388.0 ms` to `3,893.7 ms` (`-1,494.3 ms`).
- **Exp 12** (`f0afacb9b0c02de613a175ef79b0756f`, logged-out) & **Exp 16** (logged-in): While baseline cold reloads without `pp` embedded `adPlacements` and `playerAds` in HTML and stalled on `105B UMP`, appending `&pp=eAFgAQ` to `/watch?v=...` across **4/4 monetized videos logged-out** (`Y_I_NOHVwzI`, `PE_iyDsY5xM`, `dQw4w9WgXcQ`, `kqtD5dpn9C8`) and **logged-in** (`Y_I_NOHVwzI`, Exp 16) caused YouTube's server to omit `adPlacements` and `playerAds` directly in the initial HTML (`playabilityStatus = OK`), yielding an **observed single-request cold-navigation playback start time** of **1,285–1,711 ms** (`DCL + 81–206 ms`) on the 3 timed videos with zero secondary navigation. (In Figure 5B, directly measured `DCL` and `playing - DCL` segments are visually distinguished from estimated sub-phase breakdowns.)

---

## 4. Conclusion

YouTube's "Slow" interruption is best explained by a **three-layer causal chain**—static `adPlacements` metadata, runtime pre-roll allocation (reversibly suppressed after ad playback as verified across `+5.4 s` to `+232.7 s` in Exp 14–15, with session frequency capping as the leading hypothesis), and a server-side 105-byte SABR/UMP hold (`Part 57 scope=4 CONTENT_ADS` + `Part 67 SNACKBAR_MESSAGE` + `Part 35 NEXT_REQUEST_POLICY`) delivered to both blocked and unmodified `raw_mode` clients alike. Backoff duration tracks effective required watch time rather than total ad length (`15.06 s` non-skippable `→ 12,000 ms` vs. `15.02 s` / `30.06 s` skippable `→ 4,000 ms`). Preventing ad-slot allocation prior to request dispatch via `/youtubei/v1/get_watch` (`playerRequest.params = "eAFgAQ"`) or cold-load URL `&pp=eAFgAQ` eliminates the hold, the snackbar, and mid-roll placement metadata across both logged-out and same-build logged-in sessions (**Exp 16**) without ad-impression forgery. All 110 trials, sanitized UMP captures, prior-phase handoff logs, and data-driven analysis scripts are published for independent verification and falsification.