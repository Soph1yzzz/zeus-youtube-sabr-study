# Zeus Native QA Bridge: Autonomous Investigation Architecture & Audit Log (v2.1.0)

Beyond YouTube's SABR/USDAI protocol findings, this portfolio documents **how the investigation itself was executed** using **Zeus Browser's Native QA Bridge**—an AI-native browser telemetry, CDP capture, and SQLite hypothesis-management harness built on Zephium/Chromium—across a multi-model research workflow.

## 1. End-to-End Autonomous Research Loop

Standard browser automation tools (including Playwright and raw CDP scripts) **can** capture binary network responses and run scripted page probes when custom-wired by an engineer. The practical advantage of **Zeus Native QA Bridge** is not exclusive access to CDP, but **research-workflow integration** inside a single scoped browser environment:

1. **Scoped Browser State & Native Blocker Control**: Per-trial toggling of internal C++/Rust network blocking, document-start scriptlet injection, cosmetic filtering (`raw_mode` vs. `no_scriptlets` vs. `no_network_block` vs. `baseline_default`), and `youtube_prewarm` without restarting the browser or contaminating user profiles.
2. **CDP Binary Body & Event Capture**: Direct interception of `googlevideo.com/videoplayback` (`application/vnd.yt-ump`) raw bytes and `/youtubei/v1/get_watch` gzipped JSON bodies, indexed by immutable `body_id`, `run_id`, and `nav_id` with automatic `visibility_confounded` and `clock_skew_ms` auditing (`0–2 ms` across Exp 14–16).
3. **Interleaved A/B & SPA Experiment Runner**: Deterministic trial ordering (`order: "interleaved"` / `"sequential"`), document-start hook injection (`JSON.stringify` pre-gzip interception, `mp.addEventListener('onSnackbarMessage')`), and automatic playback timing telemetry.
4. **SQLite Research Ledger**: Persistent relational storage (`v_runs`, `v_events`, `v_blobs`, `v_hypotheses`, `v_evidence`) allowing SQL cross-run queries, provenance tracking (`build_id`, `webview2_runtime_version`, `filter_set_version`), and explicit hypothesis refutation tracking.

## 2. Multi-Model Division of Labor & Research Phases

The investigation progressed across four distinct, complementary roles:

| Phase / Role | Actor | Primary Contributions |
| :--- | :--- | :--- |
| **Phase 1: Prior Investigation & Harness Audit** (`2026-12-03` to `2026-12-07`) | **GPT** | Recorded 130 chronological observation & instrumentation-audit entries (`O1–O130`, NOT 130 independent experiments) and 15 initial hypotheses (`H1–H15`), confirmed server-issued `105B UMP` `4,000 ms` backoff (`H13`), refuted 10 candidate explanations (`H1–H5`, `H9–H12`, `H15`), separated `H14`, and audited/fixed instrumentation confounds (`O43–O130`). Sanitized record: `data/gpt_handoff_summary_sanitized.json`. |
| **Phase 2: Causal Dissection, Controlled Experiments & Deliverables** (`2026-12-08`) | **Neon** | Executed 16 controlled experiments ($N = 110$ trials: 49 logged-in, 61 logged-out), built the 3-layer causal model, decoded `Part 57/67/35` UMP wire framing, validated `eAFgAQ` across SPA and cold navigation, ran v2.1.0 follow-ups (Exp 14–16), and generated reproducible code, figures, and manifests. |
| **Phase 3: Independent Verification & Peer Review** (`2026-12-08`) | **GPT (External Reviewer)** | Independently recomputed core statistics from `data/trials_anonymized.json`, flagged Exp 9's counterexample, Brave #56550 prior-work overlap, build-difference confounding, and Figure 5 observed-vs.-estimated distinctions (driving v2.0.0 Major Revision and v2.1.0 Minor Revision). |
| **Phase 4: Environment Design & Research Direction** | **Developer (Soph1yzzz)** | Designed and built Zeus Native QA Bridge, selected models for each phase, managed handoff records, executed local browser restarts and YouTube logout/login transitions, and directed publication quality standards. |

## 3. Hypothesis Generation, Refutation & Harness Audit Ledger

To avoid double-counting or conflating instrumentation bugs with YouTube protocol causality, the hypothesis ledger is strictly partitioned into three non-overlapping categories:

### A. GPT Prior-Investigation Phase (`H1–H15`, `data/gpt_handoff_summary_sanitized.json`)
- **Explicitly Rejected Hypotheses (10)**: `H1` (WebView2 inherently too slow), `H2` (all normal filtering always causes Slow), `H3` (network filter alone is necessary), `H4` (`media_role` label proves main-content false-positive block), `H5` (generic error fabricated purely in local UI), `H9` (total HTTP 403/network failures determine playback failure), `H10` (benchmark instrumentation necessary for failure), `H11` (ordinary HTTP cache alone causes direct-load failure), `H12` (Slow reflects CDN TTFB/slow media transfer), `H15` (complete playback failure occurs only on initial full load). *Conditional scopes (e.g., `rejected_for_compared_runs`, `rejected_as_general_explanation`) are preserved verbatim in `data/gpt_handoff_summary_sanitized.json` and never over-generalized.*
- **Not Supported by Matched Control (1)**: `H14` (`not_supported_by_matched_spa_control`, O21: active network filtering at SPA instant necessary for ~4.1 s gap; caveat: raw SPA override cannot undo prior document-start JS or session state).
- **Confirmed (1)**: `H13` (`confirmed_server_directed_wait_for_observed_slow_cases`, O16–O18/O27: Slow traces reflect server-issued `105B UMP` `4,000 ms` media backoff).
- **Open / Candidate / Source-Risk (3)**: `H6`, `H7`, `H8` (where `H8` later surfaced as a real harness cleanup issue in `O100/O104`, fixed in `O108`).
- **Non-YouTube Harness Quality Audits (`O43–O130`, strictly separated from YouTube causality)**: Fixed `epoch_ms` float precision loss (`O45`), ring-buffer eviction (`O47/O51`), Proxy/Promise observer interference (`O58–O61`, `O67–O70`, `O76–O79`), `String.split`/`RegExp.exec` hook side effects (`O101–O103`), WebView2 `RemoveScriptToExecuteOnDocumentCreated` HRESULT handling (`O100/O104/O108`), and stack truncation (`O124–O127`).

### B. Zeus SQLite Research Ledger (19 Records: 16 Supported + 3 Refuted)
- **3 SQLite Refuted Hypotheses** (*originating from GPT phase `O110/O111/O122–O123` — NOT double-counted against `H1–H15`*):
  1. `initial-detach-implies-irreversible-media-failure` (**Refuted**): `O123` refuted global/irreversible media failure by demonstrating that a **subsequent SPA navigation (new playback session)** succeeds cleanly—without proving automatic recovery of the *original* detached session. Same-session playback recovery after wall-clock backoff expires (unless an external scriptlet loop forces `UNPLAYABLE`) was demonstrated separately in Phase-2 controlled trials.
  2. `invariant-proximate-observed-timeout` (**Refuted**): No invariant `>=250 ms` timer precedes `detach_src`; ablation separated Track 1 (`zephiumPlayerMarker` loop) from Track 2 (server-side SABR `105B UMP` backoff).
  3. `playback-cancellation-after-unplayable-universal` (**Refuted**): Disabling `zephiumPlayerMarker` eliminated `UNPLAYABLE` cancellations while leaving `105B UMP` backoff intact.
- **16 Supported SQLite Hypotheses (Neon Phase)**: Layer ablation, `raw_mode` 105B UMP parity, `eAFgAQ` SPA/HTML ad-slot elimination, cold-reload `/player` vs. `/get_watch` asymmetry, frequency-cap causality (Exp 14–15), effective required-watch-time backoff scaling (Exp 13–15), and same-build logged-in parity (Exp 16).

## 4. Operational Telemetry: Active Research Time & Human Interventions

Because chat transcripts and build logs are not stored inside Zeus's SQLite database, operational time and prompt counts below are explicitly labeled as **developer self-reported approximations** rather than machine-audited telemetry:

| Operational Metric | Reported Value | Provenance & Scope Note |
| :--- | :--- | :--- |
| **AI Active Research Time (Self-Reported / Approx.)** | **~4.0 hours total** (~1.0 h GPT prior phase + ~3.0 h Neon main & v2.1.0 phase) | Active AI analysis/experimentation time only; **excludes** Zeus C++/Rust development, compilation/build, restart, and idle wait time across Dec 3–8. |
| **Human Interventions (Categorized)** | **~10 substantive research interventions** (self-reported) + routine `"Next"` continuation prompts (esp. GPT phase) + environment ops (restarts, 1 logout, 1 login) | Total raw chat turns exceeded 10 due to `"Next"` continuations and environment ops; zero manual DevTools HAR exports, hex decoding, or spreadsheet transcription. |
| **Controlled Experiments Executed** | **16 experiments ($N = 110$ trials)** | 49 logged-in + 61 logged-out; 102 per-trial logged + 8 arm-median-only (Exp 3). |
| **Captured & Decoded Binary UMP Artifacts** | **4 sanitized 105B UMP hex frames** (`data/ump_captures_sanitized.json`) | Cross-verified with standalone Python decoder (`--self-test` + `--decode-params`). |

## 5. Comparison: Zeus Native QA Bridge vs. Standard Browser Automation

| Capability | General Browser Automation (Playwright / Raw CDP) | Zeus Native QA Bridge |
| :--- | :--- | :--- |
| **Raw Binary UMP / Protobuf Capture** | Possible via custom CDP `Network.getResponseBody` scripts or proxy MITM | Built-in CDP body capture indexed in SQLite (`body_id`) with lifecycle timestamps |
| **Native Ad-Blocker Layer Ablation** | Requires external extension/proxy coordination; cannot toggle internal browser C++/Rust engines per trial | Single-call per-arm toggling (`baseline`, `no_network`, `no_scriptlets`, `raw_mode`) inside the browser |
| **Interleaved A/B & Confound Auditing** | Must be built ad hoc per study | Built-in interleaved runner with automatic `visibility_confounded` and `clock_skew_ms` auditing |
| **Persistent Hypothesis & Provenance Ledger** | External notebooks/scripts | Integrated SQLite ledger (`v_runs`, `v_hypotheses`, `build_id`, `filter_set_version`) |
| **Third-Party Falsifiability** | Depends on custom export tooling | Direct export of anonymized per-trial JSON, sanitized UMP hex, and zero-hardcode reproduction scripts |
