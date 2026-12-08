# Causal Dissection of YouTube SABR/USDAI Startup Delay — A Real-World Case Study of the Zeus AI-Native Browser Research Platform

[![Version](https://img.shields.io/badge/Version-2.1.3%20(Bilingual%20EN%2FJA)-0F172A)](#repository-structure)

> 🌐 **Language**: **English** | [日本語](README.ja.md)
[![Experiments](https://img.shields.io/badge/Controlled%20Experiments-16%20(N%3D110%20trials)-0284C7)](#statistical-summary)
[![Reproducibility](https://img.shields.io/badge/Data--Driven%20Figures-5%2F5%20Zero--Hardcode-059669)](REPRODUCIBILITY.md)
[![Ethics](https://img.shields.io/badge/Policy-Zero%20Ad--Impression%20Forgery-334155)](LIMITATIONS.md)

This repository presents **two independent contributions** demonstrated together in a single, reproducible portfolio:

1. **Protocol-Level Domain Contribution**: An experimental dissection of why YouTube's Server-Adaptive Bitrate (SABR/USDAI) playback pipeline triggers a 4–12 second startup hold (*"Experiencing interruptions? Find out why"*) under client-side ad blocking, resolved into a three-layer causal model across 16 controlled experiments ($N = 110$ trials, `gl=JP`, `hl=ja`, `2026-12-08`).
2. **Systems & Platform Contribution**: A real-world demonstration of **[Zeus Browser (Native QA Bridge)](ZEUS_QA_METHODOLOGY.md)**—an AI-native browser research environment designed and built by the developer (Takuto)—showing how giving AI agents direct, closed-loop observability and experimental control over a live browser enables end-to-end empirical systems research.

YouTube SABR/USDAI is not only the target protocol under study; it serves as a **live, adversarial, production-scale case study** validating Zeus as a practical research platform.

## Empirical Demonstration Snapshot (Zeus Closed-Loop Workflow)

| Dimension | Verified / Reported Record | Provenance & Scope |
| :--- | :--- | :--- |
| **Controlled Experiments Executed** | **16 experiments (`N = 110` trials)** | 49 logged-in + 61 logged-out (`data/trials_anonymized.json`) |
| **Explicit Hypothesis Refutations** | **10 hypotheses explicitly rejected** | GPT prior phase `H1–H15` (`data/gpt_handoff_summary_sanitized.json`); 3 additional SQLite refutations tracked separately without double-counting |
| **AI Active Research Time** | **~4 hours total** *(self-reported approx.)* | ~1 h GPT prior phase + ~3 h Neon main/revision phase; excludes Zeus C++/Rust development, build, and idle time |
| **Substantive Human Research Interventions** | **~10 interventions** *(self-reported approx.)* | Research direction and quality gating; routine `"Next"` continuations and local ops (restarts, login/logout) tracked separately |
| **Manual Binary Parsing / Data Transcription** | **Zero (0)** | No manual DevTools HAR exports, hex decoding, or spreadsheet transcription by the developer |
| **Cross-Model Research Handoff** | **GPT → Neon → GPT (Peer Review)** | Structured state transfer across distinct AI models via SQLite ledger and sanitized handoff logs, directed by the developer |
| **Independent Reproducibility** | **Stats, 5/5 figures, & UMP decoding** | Zero-hardcode `analyze_results.py`, standalone `ump_independent_decoder.py --self-test`, and SHA-256 `evidence/manifest.json` |

## Zeus — A Preview of AI-Native Browser Research

**Zeus Browser is still in development and has not been publicly released.** This study is an early demonstration of what it can already enable: AI agents investigating a complex, live web system through direct observation and controlled experimentation, rather than relying on human-operated diagnostic tools. The broader ambition is to make this workflow available for many other real-world web research problems.

Conventional web browsers are designed primarily for **human information consumption and manual UI interaction**. When researchers or engineers need to investigate opaque client-server protocols, they typically stitch together ad-hoc scripts, external proxies, DevTools exports, and separate notebooks.

**Zeus Browser (Native QA Bridge)** is designed around a different premise: a browser built as a **closed-loop research environment** in which AI agents themselves can iteratively **observe → hypothesize → intervene → verify → record**. Rather than claiming novelty for any single primitive—standard automation tools such as **Playwright** or **raw CDP scripts** can also capture binary responses and drive scripted probes when custom-wired—Zeus's technical contribution lies in **integrating seven capabilities into one AI-operable, stateful environment**:

1. **Raw Binary & Internal Browser-State Observability**: Native CDP capture of `googlevideo.com/videoplayback` (`application/vnd.yt-ump`) binary responses, `/youtubei/v1/get_watch` payloads, and `#movie_player` lifecycle events (`onSnackbarMessage`, `adShowing`, `DCL`, `playing`).
2. **Granular Native Filtering-Layer Control**: Per-trial toggling of internal browser C++/Rust network blocking, document-start scriptlet injection, and cosmetic filtering (`baseline_default`, `no_network_block`, `no_scriptlets`, `raw_mode`) without profile contamination or external proxy wiring.
3. **Parameterized Intervention & Iterative Execution**: Interleaved A/B and sequential SPA/cold-reload runners capable of injecting request hooks (`playerRequest.params = "eAFgAQ"`) and repeating controlled arms deterministically.
4. **Persistent Hypothesis, Evidence & Refutation Ledger**: Relational SQLite storage (`v_runs`, `v_events`, `v_blobs`, `v_hypotheses`, `v_evidence`) preserving every run's `build_id`, `filter_set_version`, supporting evidence, and rejected hypotheses.
5. **Built-In Measurement Confound Auditing**: Automatic tracking of `visibility_confounded`, `clock_skew_ms` (`0–2 ms`), explicit `timed_out` states, and instrumentation-bug separation (`O43–O130`).
6. **Cross-Model State Handoff**: Persistent, structured artifacts enabling one model (GPT) to complete exploratory elimination and instrumentation auditing and hand off cleanly to another model (Neon) for causal dissection, wire decoding, and follow-up experiments.
7. **Third-Party Reproducible Artifacts**: Direct generation of anonymized per-trial datasets, sanitized UMP captures, standalone verification scripts, and SHA-256 manifests so external reviewers can audit and recompute every claim without running Zeus.

Taken together, this study serves as a concrete empirical demonstration that **without modifying model weights**, expanding an AI agent's **observability and experimentability** inside an integrated browser harness enables it to execute rigorous, falsifiable systems research under lightweight human direction. *(All claims are scoped strictly to this demonstrated workflow; no unverified claims of "world-first", universal speed multipliers over existing tools, or general superiority over human researchers are made. See [ZEUS_QA_METHODOLOGY.md](ZEUS_QA_METHODOLOGY.md) for the full architecture comparison and audit trail.)*

## Key Findings (Three-Layer Causal Model)

1. **Static Metadata vs. Runtime Allocation & Frequency-Cap Cooldown (Exp 4, 7, 8, 9, 14, 15)**:
   Static `adPlacements` in `/youtubei/v1/get_watch` or HTML is necessary for pre-roll scheduling, but not sufficient on its own. In **Exp 9** (`kqtD5dpn9C8`), `adPlacements = 23` yielded fast playback (`1,020 ms`, `380 ms`) with zero snackbar. **Exp 14–15** verified this reversibly on the same video (`Y_I_NOHVwzI`): a pre-ad `105B UMP (4,000 ms)` stall (`5,154.8 ms`, `snackbar = 1`) disappeared after watching a `15.06 s` non-skippable ad (`+5.4 s`, `+46.4 s`, `+108.7 s`, and cross-video at `+154.5 s` on `PE_iyDsY5xM`: `117B`/`93B` only, `snackbar = 0`, despite static `adPlacementRenderer = 3`), before ad delivery and `105B UMP` recurred at `+232.7 s` (`dQw4w9WgXcQ`). Session frequency capping is the leading hypothesis, with server ad-inventory/bidding state noted as an unobservable alternative.
2. **Unmodified `raw_mode` Parity & Skippable vs. Non-Skippable Backoff (Exp 1, 2, 8, 11B, 13, 14, 15)**:
   Unmodified `raw_mode` clients receive structurally identical 105B UMP holds (`4,000`, `8,800`, and `12,000 ms`). Contrasting creatives refines [Brave #56550](https://github.com/brave/brave-browser/issues/56550)'s "80% of total ad duration" hypothesis: a **`15.06 s` non-skippable ad** (**Exp 14**) received `12,000 ms` (`79.68%` of total length), whereas a **`15.02 s` skippable ad** (**Exp 13**) and a **`30.06 s` skippable ad** with observed skip readiness at `5.20 s` (**Exp 15 T2**) both received **`4,000 ms`** (`26.63%` and `13.31%` of total length; `80.0%` of the nominal `5.0 s` skip window). Fast `nav_to_playing_ms` in `raw_mode` reflects **`ad_start_ms`**, not `content_start_ms`. Across all 105B UMP trials, `#movie_player` fired `onSnackbarMessage` in 100% of `baseline` (`adShowing = 0`) vs. 0% of `raw_mode` (`adShowing = 1`) trials.
3. **`playerRequest.params = "eAFgAQ"` Quantified & Same-Build Logged-In Parity (Exp 3, 4, 7, 9, 10, 16)**:
   Building on prior community reports ([Brave #56550](https://github.com/brave/brave-browser/issues/56550), [uAssets](https://github.com/uBlockOrigin/uAssets/blob/master/filters/quick-fixes.txt)), injecting `eAFgAQ` (`field 15 = 1, field 12 = 1`) into `/youtubei/v1/get_watch` eliminated `adPlacements` (`1 → 0` on standard videos; `23 → 0` including all 21 mid-rolls on 1-hour `kqtD5dpn9C8`), yielding 0/30 counterexamples within the non-capped 4-quadrant SPA subset (Exp 4+7, Fisher $p = 6.99 \times 10^{-8}$) and reducing monetized `content_start_ms` by **-3,826.0 ms (-75.05%)** (cluster-paired across 6 video×session pairs: median `-3,815.75 ms`, Wilcoxon $p = 0.03125$). **Exp 16** confirmed logged-in parity on the exact same browser build as Exp 7 (`6e5147d210a9-clean-1796735981`, sharing filter set `5c899206...` with Exp 14–15, though filter hashes differ from Exp 7's `60118671...`): median SPA `content_start_ms` fell from `5,335.0 ms` to `1,032.0 ms` (`-4,303.0 ms / -80.66%`, 0/3 `105B UMP`, 0/3 `snackbar`).
4. **Cold-Reload Endpoint Asymmetry & Observed Single-Request Cold-Start Time (Exp 5, 6, 12, 16)**:
   `/youtubei/v1/player` (`mp.loadVideoById`, Exp 5) ignores `eAFgAQ` (`5,602.5 ms`); `/youtubei/v1/get_watch` re-navigation (Exp 6) cuts cold start to `3,893.7 ms` (`snackbar = 0`); appending `&pp=eAFgAQ` directly to `/watch?v=...` removes `adPlacements` from the initial HTML across 4/4 monetized videos logged-out (Exp 12: `1,285–1,711 ms`, `DCL + 81–206 ms`) and logged-in (Exp 16: `html_ad_placement_count = 0`, `DCL = 1,619 ms`).

## Statistical Summary

| Metric / Test | Baseline (Monetized) | `eAFgAQ` (Monetized) | Effect / Statistic | $p$-value |
| :--- | ---: | ---: | :--- | ---: |
| **4-Quadrant Separation** (Exp 4+7 non-capped SPA, $N=30$) | 9/9 Slow/Snackbar | 21/21 Fast & No Snackbar | Exhaustive partition, Fisher's Exact | **$6.99 \times 10^{-8}$** |
| **Monetized SPA `content_start_ms`** (Pooled, $n=9$ vs $9$) | **5,098.0 ms** (IQR 268) | **1,272.0 ms** (IQR 352) | **-3,826.0 ms (-75.1%)**, $U=81.0$ | **$4.12 \times 10^{-4}$** |
| **Cluster-Paired (Video × Session)** ($k=6$ pairs) | — | — | Median **-3,815.75 ms**, Wilcoxon $W=0$ | **$0.03125$** |
| **Same-Build Logged-In SPA Parity** (Exp 16, $n=3$ vs $3$) | **5,335.0 ms** (3/3 `105B`) | **1,032.0 ms** (0/3 `105B`) | **-4,303.0 ms (-80.7%)**, $U=9.0$ | $0.1000$ |
| **1-Hour Video `adPlacements`** (`kqtD5dpn9C8`, Exp 9) | **23** (1 pre + 21 mid + 1 post) | **0** (0 pre + 0 mid + 0 post) | **-100%** static metadata slots* | — |
| **10x Consecutive `eAFgAQ` Burst** (Exp 10, Logged-Out) | — | **337.0 ms** median (10/10 `OK`) | Spearman $\rho = 0.127$ | $0.726$ (no short-burst trend) |
| **Cold Reload URL `&pp=eAFgAQ`** (Exp 12 + Exp 16) | Stalled (`105B UMP` hold) | **1,285–1,711 ms** (`DCL + 81–206 ms`) | 5/5 HTML `adPlacements = 0` (4 LO + 1 LI) | — |

*\*In Exp 9, baseline started fast (`1,020 ms`, `380 ms`, `snackbar = 0`) during post-ad suppression following Exp 8 T1 `raw_mode` ad playback (replicated reversibly in Exp 14–15).*

## Key Figures (All 5 Generated Dynamically from `data/trials_anonymized.json`)

| Layer Ablation & Snackbar Correlate (Exp 1, 2, 8, 11) | Logged-In vs. Logged-Out Comparison (Exp 4, 7) |
| :---: | :---: |
| ![Figure 1](figures/fig1_layer_ablation_and_snackbar_gate.png) | ![Figure 2](figures/fig2_eafg_logged_in_vs_logged_out.png) |
| **4-Quadrant Separation & Mid-Roll Elimination (Exp 4, 7, 9)** | **10x Burst Stability & Cold Reload Asymmetry (Exp 5, 6, 10)** |
| ![Figure 3](figures/fig3_four_quadrant_and_midroll.png) | ![Figure 4](figures/fig4_stress_and_cold_reload.png) |

**105B UMP Backoff Escalation, Skippability Contrast & Observed Cold-Navigation Start Times (Exp 11–15)**:
![Figure 5](figures/fig5_ump105b_escalation_and_cold_lower_bound.png)

## Repository Structure

```text
zeus-youtube-sabr-study/
├── README.md                              # Executive overview, Zeus platform value & findings (English, v2.1.3)
├── README.ja.md                           # 日本語版 README（Zeus基盤の技術的価値・実証結果・再現手順）
├── CHANGELOG.md                           # Version history (v1.0.0 → v2.0.0 → v2.1.0 → v2.1.1 → v2.1.2 → v2.1.3)
├── PAPER.md                               # Full peer-review-revised technical paper
├── ZEUS_QA_METHODOLOGY.md                 # Zeus Native QA Bridge multi-model investigation audit
├── METHODOLOGY.md                         # Experimental protocol, hooks, provenance & statistics
├── RESULTS.md                             # Complete experiment-by-experiment tables (Exp 1–16)
├── RELATED_WORK.md                        # Brave #56550 audit & prior-vs-novel attribution
├── LIMITATIONS.md                         # Scope boundaries, epistemic limits & ethics policy
├── REPRODUCIBILITY.md                     # Step-by-step third-party verification guide
├── data/
│   ├── trials_anonymized.json             # 16 experiments, 110 trials (102 per-trial + 8 Exp 3 medians)
│   ├── ump_captures_sanitized.json        # Sanitized real 105B UMP hex captures & decoded JSON
│   ├── statistical_summary.json           # Machine-readable test statistics & cluster CIs
│   └── gpt_handoff_summary_sanitized.json # Sanitized Phase-0 GPT handoff observations (O1–O130, H1–H15)
├── evidence/
│   └── manifest.json                      # Index of experiment IDs, builds, filter hashes & SHA-256 checksums
├── figures/
│   ├── fig1_layer_ablation_and_snackbar_gate.png
│   ├── fig2_eafg_logged_in_vs_logged_out.png
│   ├── fig3_four_quadrant_and_midroll.png
│   ├── fig4_stress_and_cold_reload.png
│   └── fig5_ump105b_escalation_and_cold_lower_bound.png
└── scripts/
    ├── analyze_results.py                 # Zero-hardcode stats & regenerates all 5 figures
    └── ump_independent_decoder.py         # Standalone UMP varint (scope=4) & --decode-params CLI
```

## Quickstart Reproduction

```bash
# 1. Recompute all statistics (Fisher, MWU, cluster Wilcoxon, permutation, Spearman) and regenerate all 5 figures
python3 scripts/analyze_results.py

# 2. Run UMP decoder self-test against real Exp 11 105B UMP capture & decode playerRequest.params tokens
python3 scripts/ump_independent_decoder.py --self-test
python3 scripts/ump_independent_decoder.py --decode-params eAFgAQ oAEBogYBLg 8AUB
```
