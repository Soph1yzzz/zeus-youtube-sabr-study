# Changelog

All notable revisions to the **Zeus YouTube SABR/USDAI Study** portfolio are documented here.

## [2.1.3] — 2026-12-08 (Bilingual GitHub Release: EN / JA)

### Added — Japanese README & GitHub Language Switcher (Zero Changes to Study Data/Stats)
- **Japanese README (`README.ja.md`)**: Added a natural, publication-grade Japanese version of `README.md` covering both independent contributions (YouTube SABR/USDAI causal model + Zeus Browser Native QA Bridge platform value), empirical snapshot, design philosophy, statistical summary, all 5 embedded figures, repository structure, and quickstart reproduction commands.
- **Bidirectional Language Switcher**: Added GitHub-friendly `English | 日本語` switcher links at the top of both `README.md` and `README.ja.md`, updated `evidence/manifest.json` to index all 21 files, and packaged a clean GitHub-ready ZIP archive.

## [2.1.2] — 2026-12-08 (Zeus Platform Framing & README Restructuring)

### Changed — README Positioning Only (Zero Changes to Study Results, Data, or Statistics)
- **Dual-Contribution Framing (`README.md`)**: Restructured the opening of `README.md` to explicitly present both independent contributions—(1) experimental dissection of YouTube SABR/USDAI startup delay and (2) real-world validation of **Zeus Browser (Native QA Bridge)** as an AI-native browser research platform, positioning YouTube as a production-scale case study of Zeus.
- **Empirical Workflow Snapshot (`README.md`)**: Surfaced key platform-demonstration metrics at the top of `README.md` (16 experiments / 110 trials, 10 explicitly rejected hypotheses, ~4 h self-reported active AI time, ~10 self-reported substantive human interventions, zero manual binary parsing/transcription, GPT↔Neon cross-model handoff, and full third-party reproducibility).
- **Design Philosophy & Strict Claims (`README.md`)**: Articulated Zeus's closed-loop research design (expanding AI observability and experimentability without changing model weights) and its seven integrated capabilities, while explicitly acknowledging that Playwright/raw CDP can implement individual primitives and avoiding unverified superlative claims.

## [2.1.1] — 2026-12-08 (Targeted Peer-Review Polish)

### Changed — Epistemic & Provenance Refinements (No New Experiments)
- **Filter-Set Confound Narrowing (Exp 7 vs. Exp 16)**: Narrowed claims across `CHANGELOG.md`, `LIMITATIONS.md`, `RELATED_WORK.md`, `README.md`, and `PAPER.md` to state that Exp 16 eliminated **browser build-version** confounding against Exp 7 (`6e5147d210a9-clean-1796735981`) and shared filter set `5c899206...` with Exp 14–15, while noting that a filter-list update remains between Exp 7 (`60118671...`) and Exp 14–16 (`5c899206...`).
- **Frequency-Cap Timing Anchor (`epoch_ms` vs. `t = 0.0 s`)**: Explicitly documented in `METHODOLOGY.md` and `PAPER.md` that per-trial `epoch_ms` in `data/trials_anonymized.json` records trial completion/commit time, whereas Exp 14–15 cooldown intervals (`-18.2 s` through `+232.7 s`) are anchored to `nav55` ad-watch completion / content resumption (`t = 0.0 s`, `epoch_ms = 1796741990106`).
- **Exp 14 & Exp 15 Decoded UMP Provenance**: Added `decoded_summary_only_captures` for Exp 14 (`nav55`, `105B`, `12,000 ms`) and Exp 15 (`nav60`, `105B`, `4,000 ms`) to `data/ump_captures_sanitized.json`, clearly separated from the 4 full-hex raw captures (`Exp 11/11B/13`) because `qa-research.db` persisted parsed `binary_summary` metadata without raw UMP payload bytes.
- **GPT Prior-Phase `O123` Clarification**: Updated `ZEUS_QA_METHODOLOGY.md` to distinguish that `O123` refuted global/irreversible media failure via a clean **subsequent SPA navigation (new session)** rather than proving automatic recovery of the original detached session.
- **Crossed Cluster Non-Independence Caveat**: Clarified in `PAPER.md` and `LIMITATIONS.md` that the 6 `(video, session)` pairs in Exp 4+7 (`k = 6`, Wilcoxon `p = 0.03125`) form a crossed design sharing the same 3 monetized video IDs across 2 sessions on one host and are therefore not strictly independent.

## [2.1.0] — 2026-12-08 (External Minor Revision Release)

### Added — New Controlled Experiments (`Exp 14–16`, +16 Trials → `N = 110` Total)
- **Exp 14 (`Exp14_FrequencyCap_Causality_And_Cooldown_LoggedOut`, 5 trials)**: Direct same-video (`Y_I_NOHVwzI`), same-session before/after ad-exposure test. Pre-ad baseline triggered `105B UMP` (`4,000 ms`), `snackbar=1`, and `5,154.8 ms` startup; `raw_mode` played a `15.06 s` **non-skippable** ad (`14.99 s` watched, **`105B UMP` `12,000 ms` = `79.7%`**); post-ad baselines at `+5.4 s`, `+46.4 s`, and `+108.7 s` received **zero `105B UMP`**, `snackbar=0`, and fast playback (`2,902.4 / 1,560.3 / 1,428.1 ms`) even while static HTML retained `adPlacementRenderer = 3`.
- **Exp 15 (`Exp15_AdDuration_SkipReady_And_CrossVideoCooldown_LoggedOut`, 2 trials)**: Verified session-wide cross-video suppression on `PE_iyDsY5xM` at `+154.5 s` (`raw_mode`, `adPlacements=2`, zero ad / zero `105B UMP`) and recurrence on `dQw4w9WgXcQ` at `+232.7 s` with a **`30.06 s` skippable ad** (**observed skip button clickable at `5.20 s`**) receiving **`105B UMP` `4,000 ms`** (`13.3%` of total duration; `80.0%` of nominal 5 s skip window). Together with Exp 13 & Exp 14, this refutes the naive "80% of total ad duration" hypothesis and supports `~80%` of effective required watch time (`min(total_duration, skip_offset)`).
- **Exp 16 (`Exp16_SameBuild_LoggedIn_Parity_Verification`, 9 trials)**: Eliminated **browser build-version** confounding against Exp 7 by replicating cold-reload `105B UMP` hold (`5,638.2–5,724.8 ms`, `snackbar=1`), URL `&pp=eAFgAQ` HTML omission (`adPlacementRenderer = 0`), and interleaved SPA `baseline` (`5,335.0 ms`) vs. `eAFgAQ` (`1,032.0 ms`, `-4,303.0 ms` / `-80.7%`) in **logged-in** mode on the exact same Zeus build (`6e5147d210a9-clean-1796735981`, sharing filter set `5c899206...` with Exp 14–15; filter-set hash differs from Exp 7's `60118671...`).

### Added — GPT Prior-Investigation Phase & Process Transparency
- Added `data/gpt_handoff_summary_sanitized.json` summarizing the GPT prior-investigation phase (`O1–O130` observation/audit records, `H1–H15` hypotheses) with all local paths and personal identifiers removed.
- Updated `ZEUS_QA_METHODOLOGY.md` and `METHODOLOGY.md` to document the 4-role multi-model workflow (GPT prior phase → Neon main phase → GPT peer review → Developer direction), separate `H1–H15` from `O43–O130` harness audits without double-counting SQLite refuted hypotheses, and report active AI research time (~1 h GPT + ~3 h Neon ≈ ~4 h) and categorized human interventions honestly as developer self-reported approximations.

### Changed — Localized Document, Statistical & Figure Fixes
- **Cold Start Terminology**: Replaced "theoretical lower bound" with **"observed cold-navigation playback start time"** across `PAPER.md`, `README.md`, `RESULTS.md`, `METHODOLOGY.md`, `LIMITATIONS.md`, and Figure 5.
- **Figure 5 (`fig5_ump105b_escalation_and_cold_lower_bound.png`)**: Clearly distinguished **observed** metrics (solid bars) from **estimated** post-DCL segments (hatched bars with explicit `(est.)` labels) and updated Panel A with the 3-point skippable vs. non-skippable proof (Exp 13/14/15).
- **Tooling Positioning (`ZEUS_QA_METHODOLOGY.md`)**: Acknowledged that Playwright and raw CDP scripts can also capture binary bodies, positioning Zeus Native QA Bridge's advantage on integrated research workflow (CDP + native blocker ablation + SQLite hypothesis ledger + confound auditing).
- **Statistical Dependence & Provenance**: Added explicit notes on repeated video/session trial dependence and recorded per-trial `epoch_ms` and `clock_skew_ms` (`0–2 ms`) for all v2.1.0 live runs.
- **Consistency**: Synchronized all counts (`16 experiments, 110 trials: 49 LI, 61 LO; 102 per-trial + 8 arm-median-only`), `data/statistical_summary.json`, `evidence/manifest.json`, and `zeus-youtube-sabr-study.zip`.

## [2.0.0] — 2026-12-08 (External Major Revision Release)
- Integrated Exp 12 & Exp 13 (`13 experiments, 94 trials`), 3-layer causal model explaining Exp 9's counterexample, full sanitized 105B UMP hex captures (`data/ump_captures_sanitized.json`), Brave Issue #56550 prior-work audit (`RELATED_WORK.md`), fixed `ump_independent_decoder.py` (`scope=4 CONTENT_ADS` + `--decode-params`), zero-hardcode `analyze_results.py` generating all 5 figures, and `ZEUS_QA_METHODOLOGY.md`.
