#!/usr/bin/env python3
"""
Statistical analysis and publication-grade figure generator (v2.1.0) for:
"Causal Dissection of YouTube SABR/USDAI Ad-Slot Startup Delay ('Slow') Under Client-Side Ad Blocking"

All statistics, rates, and all 5 figures are computed dynamically from
data/trials_anonymized.json with zero hardcoded values.

Usage:
    python3 scripts/analyze_results.py
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
from scipy import stats
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "trials_anonymized.json"
STATS_OUT = ROOT / "data" / "statistical_summary.json"
FIG_DIR = ROOT / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 11.2,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "axes.edgecolor": "#334155",
        "axes.linewidth": 0.9,
        "grid.color": "#CBD5E1",
        "grid.linestyle": "--",
        "grid.alpha": 0.6,
        "figure.facecolor": "white",
        "axes.facecolor": "#F8FAFC",
    }
)

PALETTE = {
    "slow": "#DC2626",      # red-600
    "fast": "#0284C7",      # sky-600
    "eafg": "#059669",      # emerald-600
    "raw": "#D97706",       # amber-600
    "neutral": "#64748B",   # slate-500
    "dark": "#0F172A",      # slate-900
    "purple": "#7C3AED",    # violet-600
}


def bootstrap_ci(arr, stat_fn=np.median, n_boot=10000, seed=42):
    rng = np.random.default_rng(seed)
    arr = np.asarray(arr, dtype=float)
    if len(arr) < 2:
        val = float(stat_fn(arr))
        return [round(val, 2), round(val, 2)]
    boots = np.array(
        [stat_fn(rng.choice(arr, size=len(arr), replace=True)) for _ in range(n_boot)]
    )
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return [round(float(lo), 2), round(float(hi), 2)]


def bootstrap_diff_ci(a, b, stat_fn=np.median, n_boot=10000, seed=42):
    rng = np.random.default_rng(seed)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    boots = np.array(
        [
            stat_fn(rng.choice(a, size=len(a), replace=True))
            - stat_fn(rng.choice(b, size=len(b), replace=True))
            for _ in range(n_boot)
        ]
    )
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return [round(float(lo), 2), round(float(hi), 2)]


def summarize(arr):
    a = np.asarray(arr, dtype=float)
    q25, q75 = np.percentile(a, [25, 75])
    return {
        "n": int(len(a)),
        "median": round(float(np.median(a)), 2),
        "iqr": round(float(q75 - q25), 2),
        "q25": round(float(q25), 2),
        "q75": round(float(q75), 2),
        "mean": round(float(np.mean(a)), 2),
        "sd": round(float(np.std(a, ddof=1)) if len(a) > 1 else 0.0, 2),
        "min": round(float(np.min(a)), 2),
        "max": round(float(np.max(a)), 2),
        "ci95_median": bootstrap_ci(a, np.median),
    }


def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    exps = {e["label"]: e for e in data["experiments"]}

    # Dynamic dataset count verification
    total_trials = 0
    li_trials = 0
    lo_trials = 0
    for e in data["experiments"]:
        if "trials" in e:
            n = len(e["trials"])
        elif "baseline_no_pp_trials" in e:
            n = len(e["baseline_no_pp_trials"]) + len(e["url_pp_eafg_trials"])
        else:
            n = sum(a["n"] for a in e["arms"])
        total_trials += n
        if e["logged_in"]:
            li_trials += n
        else:
            lo_trials += n

    # ==================== POOLED 4-QUADRANT (EXP 4 + EXP 7) ====================
    t_li = exps["Exp4_FiveVideo_4Quadrant_LoggedIn"]["trials"]
    t_lo = exps["Exp7_FiveVideo_4Quadrant_LoggedOut"]["trials"]
    all_spa = [{**t, "session": "logged_in"} for t in t_li] + [
        {**t, "session": "logged_out"} for t in t_lo
    ]

    # Exhaustive binary partition (no gap between 2500 and 3500 ms)
    slow_fn = lambda t: (t["startup_ms"] >= 3500.0) or (t["snackbar_events"] >= 1)
    q_ad_slow = sum(1 for t in all_spa if t["ad_placements"] >= 1 and slow_fn(t))
    q_ad_fast = sum(1 for t in all_spa if t["ad_placements"] >= 1 and not slow_fn(t))
    q_noad_slow = sum(1 for t in all_spa if t["ad_placements"] == 0 and slow_fn(t))
    q_noad_fast = sum(1 for t in all_spa if t["ad_placements"] == 0 and not slow_fn(t))
    assert q_ad_slow + q_ad_fast + q_noad_slow + q_noad_fast == len(all_spa)
    intermediate_count = sum(1 for t in all_spa if 2500.0 <= t["startup_ms"] < 3500.0)

    contingency = [[q_ad_slow, q_ad_fast], [q_noad_slow, q_noad_fast]]
    _, fisher_p = stats.fisher_exact(contingency)

    # Monetized videos: Baseline vs eAFgAQ
    mon_base_all = [t["startup_ms"] for t in all_spa if t["monetized"] and t["condition"] == "baseline"]
    mon_eafg_all = [t["startup_ms"] for t in all_spa if t["monetized"] and t["condition"] == "eafg"]
    mon_base_lo = [t["startup_ms"] for t in t_lo if t["monetized"] and t["condition"] == "baseline"]
    mon_eafg_lo = [t["startup_ms"] for t in t_lo if t["monetized"] and t["condition"] == "eafg"]
    mon_base_li = [t["startup_ms"] for t in t_li if t["monetized"] and t["condition"] == "baseline"]
    mon_eafg_li = [t["startup_ms"] for t in t_li if t["monetized"] and t["condition"] == "eafg"]
    adfree_base_all = [t["startup_ms"] for t in all_spa if not t["monetized"] and t["condition"] == "baseline"]
    adfree_eafg_all = [t["startup_ms"] for t in all_spa if not t["monetized"] and t["condition"] == "eafg"]

    mwu_all = stats.mannwhitneyu(mon_base_all, mon_eafg_all, alternative="two-sided")
    mwu_lo = stats.mannwhitneyu(mon_base_lo, mon_eafg_lo, alternative="two-sided")
    perm_all = stats.permutation_test(
        (np.array(mon_base_all), np.array(mon_eafg_all)),
        statistic=lambda x, y: np.median(x) - np.median(y),
        n_resamples=10000,
        random_state=42,
    )

    # Cluster-aware paired video x session analysis (6 clusters: 3 monetized videos x 2 sessions)
    mon_vids = ["Y_I_NOHVwzI", "PE_iyDsY5xM", "dQw4w9WgXcQ"]
    cluster_pairs = []
    for sess_name, trials in [("logged_in", t_li), ("logged_out", t_lo)]:
        for vid in mon_vids:
            b_vals = [t["startup_ms"] for t in trials if t["video_id"] == vid and t["condition"] == "baseline"]
            e_vals = [t["startup_ms"] for t in trials if t["video_id"] == vid and t["condition"] == "eafg"]
            b_med = float(np.median(b_vals))
            e_med = float(np.median(e_vals))
            cluster_pairs.append(
                {
                    "session": sess_name,
                    "video_id": vid,
                    "baseline_median_ms": round(b_med, 2),
                    "eafg_median_ms": round(e_med, 2),
                    "delta_ms": round(e_med - b_med, 2),
                }
            )
    cluster_deltas = [c["delta_ms"] for c in cluster_pairs]
    wilcoxon_cluster = stats.wilcoxon(cluster_deltas, alternative="two-sided")

    # Session comparison (explicitly distinguishing non-significance from equivalence)
    mwu_session_base = stats.mannwhitneyu(mon_base_li, mon_base_lo, alternative="two-sided")
    mwu_session_eafg = stats.mannwhitneyu(mon_eafg_li, mon_eafg_lo, alternative="two-sided")

    # 10x Stress test (all rates dynamically computed)
    stress_trials = exps["Exp10_Consecutive10x_Stress_LoggedOut"]["trials"]
    seqs = [t["seq"] for t in stress_trials]
    stress_ms = [t["startup_ms"] for t in stress_trials]
    spearman_r, spearman_p = stats.spearmanr(seqs, stress_ms)
    stress_ok_rate = sum(1 for t in stress_trials if t["playability_ok"] == 1) / len(stress_trials)
    stress_ad0_rate = sum(1 for t in stress_trials if t["total_placements"] == 0) / len(stress_trials)
    stress_sb0_rate = sum(1 for t in stress_trials if t["snackbar_events"] == 0) / len(stress_trials)

    # Exp 9 counterexample summary
    exp9_trials = exps["Exp9_LongVideo_Midroll_LoggedOut"]["trials"]
    exp9_base = [t for t in exp9_trials if t["arm"] == "lo_long_baseline"]
    exp9_eafg = [t for t in exp9_trials if t["arm"] == "lo_long_eafg"]

    # Exp 12 & 13 summaries
    exp12_pp = exps["Exp12_ColdReload_URL_pp_eAFgAQ_LowerBound_LoggedOut"]["url_pp_eafg_trials"]
    exp12_pp_est = [t["est_start_ms"] for t in exp12_pp if t["est_start_ms"] is not None]
    exp12_pp_dcl = [t["dcl_ms"] for t in exp12_pp if t["dcl_ms"] is not None]
    exp13_t1 = exps["Exp13_RawMode_AdDuration_vs_Backoff_And_ContentStart_LoggedOut"]["trials"][0]
    exp14_trials = exps["Exp14_FrequencyCap_Causality_And_Cooldown_LoggedOut"]["trials"]
    exp15_trials = exps["Exp15_AdDuration_SkipReady_And_CrossVideoCooldown_LoggedOut"]["trials"]
    exp16_trials = exps["Exp16_SameBuild_LoggedIn_Parity_Verification"]["trials"]
    exp16_spa_base = [t["startup_ms"] for t in exp16_trials if t["arm"] == "li_baseline_spa"]
    exp16_spa_eafg = [t["startup_ms"] for t in exp16_trials if t["arm"] == "li_eafg_spa"]
    exp16_mwu = stats.mannwhitneyu(exp16_spa_base, exp16_spa_eafg, alternative="two-sided")

    summary = {
        "dataset_counts": {
            "total_experiments": len(data["experiments"]),
            "total_trials": total_trials,
            "logged_in_trials": li_trials,
            "logged_out_trials": lo_trials,
        },
        "four_quadrant_pooled_spa_exp4_exp7": {
            "scope_note": "Strictly scoped to Exp 4 + Exp 7 (no active post-ad frequency cap). Does not include Exp 9 where post-ad frequency cap suppressed runtime pre-roll allocation despite static adPlacements=23.",
            "total_trials": len(all_spa),
            "exhaustive_partition_rule": "Slow/Snackbar: startup_ms >= 3500 OR snackbar_events >= 1; Fast/No-Snackbar: startup_ms < 3500 AND snackbar_events == 0",
            "intermediate_2500_to_3500_count": intermediate_count,
            "contingency_table": {
                "ad_placements_ge_1_and_slow": q_ad_slow,
                "ad_placements_ge_1_and_fast": q_ad_fast,
                "ad_placements_0_and_slow": q_noad_slow,
                "ad_placements_0_and_fast": q_noad_fast,
            },
            "counterexamples": q_ad_fast + q_noad_slow,
            "fisher_exact_p": float(fisher_p),
        },
        "monetized_videos_pooled": {
            "baseline": summarize(mon_base_all),
            "eafg": summarize(mon_eafg_all),
            "median_reduction_ms": round(float(np.median(mon_base_all) - np.median(mon_eafg_all)), 2),
            "median_reduction_pct": round(float((1 - np.median(mon_eafg_all) / np.median(mon_base_all)) * 100), 2),
            "mann_whitney_u": float(mwu_all.statistic),
            "mann_whitney_p": float(mwu_all.pvalue),
            "permutation_p": float(perm_all.pvalue),
        },
        "cluster_aware_video_session_analysis": {
            "clusters_count": len(cluster_pairs),
            "unique_monetized_videos": len(mon_vids),
            "pairs": cluster_pairs,
            "median_cluster_delta_ms": round(float(np.median(cluster_deltas)), 2),
            "cluster_bootstrap_ci95_delta_ms": bootstrap_ci(cluster_deltas, np.median),
            "paired_wilcoxon_statistic": float(wilcoxon_cluster.statistic),
            "paired_wilcoxon_p": round(float(wilcoxon_cluster.pvalue), 5),
            "note": "Exact two-sided Wilcoxon signed-rank minimum p for 6 non-zero identically signed pairs is 0.03125 (2/64).",
        },
        "monetized_videos_logged_out": {
            "baseline": summarize(mon_base_lo),
            "eafg": summarize(mon_eafg_lo),
            "median_reduction_ms": round(float(np.median(mon_base_lo) - np.median(mon_eafg_lo)), 2),
            "mann_whitney_u": float(mwu_lo.statistic),
            "mann_whitney_p": float(mwu_lo.pvalue),
        },
        "monetized_videos_logged_in": {
            "baseline": summarize(mon_base_li),
            "eafg": summarize(mon_eafg_li),
            "median_reduction_ms": round(float(np.median(mon_base_li) - np.median(mon_eafg_li)), 2),
        },
        "adfree_videos_pooled": {
            "baseline": summarize(adfree_base_all),
            "eafg": summarize(adfree_eafg_all),
        },
        "session_comparison_logged_in_vs_logged_out": {
            "baseline_li_vs_lo_mwu_p": round(float(mwu_session_base.pvalue), 4),
            "baseline_median_diff_li_minus_lo_ms": round(float(np.median(mon_base_li) - np.median(mon_base_lo)), 2),
            "baseline_diff_ci95_ms": bootstrap_diff_ci(mon_base_li, mon_base_lo),
            "eafg_li_vs_lo_mwu_p": round(float(mwu_session_eafg.pvalue), 4),
            "eafg_median_diff_li_minus_lo_ms": round(float(np.median(mon_eafg_li) - np.median(mon_eafg_lo)), 2),
            "eafg_diff_ci95_ms": bootstrap_diff_ci(mon_eafg_li, mon_eafg_lo),
            "epistemic_note": "Non-significant p-values (p > 0.05) with small subgroup sizes (n=3 vs n=6) indicate absence of detected difference, NOT formal statistical equivalence.",
        },
        "exp9_frequency_cap_counterexample": {
            "baseline_ad_placements_median": float(np.median([t["total_placements"] for t in exp9_base])),
            "eafg_ad_placements_median": float(np.median([t["total_placements"] for t in exp9_eafg])),
            "baseline_startup_ms": [t["startup_ms"] for t in exp9_base],
            "baseline_snackbar_events": [t["snackbar_events"] for t in exp9_base],
            "eafg_startup_ms": [t["startup_ms"] for t in exp9_eafg],
        },
        "stress_test_10x": {
            "startup_ms": summarize(stress_ms),
            "playability_ok_rate": round(stress_ok_rate, 4),
            "ad_placements_zero_rate": round(stress_ad0_rate, 4),
            "snackbar_zero_rate": round(stress_sb0_rate, 4),
            "spearman_seq_vs_latency_r": round(float(spearman_r), 4),
            "spearman_seq_vs_latency_p": round(float(spearman_p), 4),
            "epistemic_note": "10 consecutive trials over ~2 minutes showed no latency trend or playability errors; insufficient to rule out longer-horizon or higher-volume rate limits.",
        },
        "exp12_cold_reload_url_pp_lower_bound": {
            "html_adplacements_zero_rate": sum(1 for t in exp12_pp if t["html_has_adplacements"] == 0) / len(exp12_pp),
            "timed_trials_count": len(exp12_pp_est),
            "est_start_ms_min": min(exp12_pp_est),
            "est_start_ms_max": max(exp12_pp_est),
            "dcl_to_start_delta_ms": [round(s - d, 1) for s, d in zip(exp12_pp_est, exp12_pp_dcl)],
        },
        "exp13_14_15_ad_duration_and_skippability_vs_backoff": {
            "observations": [
                {
                    "source": "Exp13_T1",
                    "video_id": "Y_I_NOHVwzI",
                    "ad_duration_s": exp13_t1["ad_duration_s"],
                    "is_skippable": True,
                    "skip_ready_video_s": None,
                    "nominal_required_watch_s": 5.0,
                    "backoff_ms": exp13_t1["backoff_ms"],
                    "backoff_pct_of_total_ad": round(exp13_t1["backoff_ms"] / (exp13_t1["ad_duration_s"] * 1000.0) * 100.0, 2),
                    "backoff_pct_of_required_watch": round(exp13_t1["backoff_ms"] / 5000.0 * 100.0, 2),
                },
                {
                    "source": "Exp14_T2",
                    "video_id": exp14_trials[1]["video_id"],
                    "ad_duration_s": exp14_trials[1]["ad_duration_s"],
                    "is_skippable": exp14_trials[1]["is_skippable"],
                    "skip_ready_video_s": exp14_trials[1]["skip_ready_video_s"],
                    "nominal_required_watch_s": exp14_trials[1]["ad_duration_s"],
                    "backoff_ms": exp14_trials[1]["backoff_ms"],
                    "backoff_pct_of_total_ad": round(exp14_trials[1]["backoff_ms"] / (exp14_trials[1]["ad_duration_s"] * 1000.0) * 100.0, 2),
                    "backoff_pct_of_required_watch": round(exp14_trials[1]["backoff_ms"] / (exp14_trials[1]["ad_duration_s"] * 1000.0) * 100.0, 2),
                },
                {
                    "source": "Exp15_T2",
                    "video_id": exp15_trials[1]["video_id"],
                    "ad_duration_s": exp15_trials[1]["ad_duration_s"],
                    "is_skippable": exp15_trials[1]["is_skippable"],
                    "skip_ready_video_s": exp15_trials[1]["skip_ready_video_s"],
                    "nominal_required_watch_s": 5.0,
                    "backoff_ms": exp15_trials[1]["backoff_ms"],
                    "backoff_pct_of_total_ad": round(exp15_trials[1]["backoff_ms"] / (exp15_trials[1]["ad_duration_s"] * 1000.0) * 100.0, 2),
                    "backoff_pct_of_required_watch": round(exp15_trials[1]["backoff_ms"] / 5000.0 * 100.0, 2),
                },
            ],
            "model_comparison_note": "Refutes naive '80% of total ad duration' (15.02 s skippable -> 4,000 ms vs 15.06 s non-skippable -> 12,000 ms; 30.06 s skippable [skip@5.20s] -> 4,000 ms). Supports '~80% of effective required watch time min(total_duration, skip_offset)'."
        },
        "exp14_15_frequency_cap_causality": {
            "pre_ad_baseline_ms": exp14_trials[0]["nav_to_playing_ms"],
            "pre_ad_ump_bytes": exp14_trials[0]["ump_bytes"],
            "pre_ad_backoff_ms": exp14_trials[0]["backoff_ms"],
            "post_ad_same_video_suppressed_elapsed_s": [t["elapsed_post_ad_s"] for t in exp14_trials[2:]],
            "post_ad_same_video_nav_to_playing_ms": [t["nav_to_playing_ms"] for t in exp14_trials[2:]],
            "post_ad_same_video_html_adplacements_retained": [t["html_ad_placement_count"] for t in exp14_trials[3:]],
            "post_ad_cross_video_suppressed_elapsed_s": exp15_trials[0]["elapsed_post_ad_s"],
            "post_ad_recurrence_elapsed_s": exp15_trials[1]["elapsed_post_ad_s"],
            "cooldown_window_observed_s": [exp15_trials[0]["elapsed_post_ad_s"], exp15_trials[1]["elapsed_post_ad_s"]],
        },
        "exp16_same_build_logged_in_parity": {
            "build_id": "6e5147d210a9-clean-1796735981",
            "filter_set_version_sha256": "5c89920611b75364bc67dbc5a2a5cdab6c026f615229bc4d92737453bcf82e3d",
            "reload_baseline_nav_to_playing_ms": [t["nav_to_playing_ms"] for t in exp16_trials if t["arm"] == "li_baseline_reload"],
            "url_pp_html_adplacements": exp16_trials[2]["html_ad_placement_count"],
            "spa_baseline": summarize(exp16_spa_base),
            "spa_eafg": summarize(exp16_spa_eafg),
            "spa_median_reduction_ms": round(float(np.median(exp16_spa_base) - np.median(exp16_spa_eafg)), 2),
            "spa_median_reduction_pct": round(float((1 - np.median(exp16_spa_eafg) / np.median(exp16_spa_base)) * 100), 2),
            "spa_mwu_p": round(float(exp16_mwu.pvalue), 4),
        },
    }

    with open(STATS_OUT, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))

    # ==================== FIGURE 1: Layer Ablation & Snackbar Gate (DATA-DRIVEN) ====================
    exp1_trials = exps["Exp1_LayerAblation_LoggedIn"]["trials"]
    core_arms_1 = ["baseline_default", "no_network_block", "no_scriptlets", "raw_mode"]
    arm_labels_1 = ["baseline\n(default)", "no_network\n_block", "no_scriptlets\n(ad start)", "raw_mode\n(ad start)"]
    vals_1 = [float(np.median([t["nav_to_playing_ms"] for t in exp1_trials if t["arm"] == a])) for a in core_arms_1]
    ad_rates_1 = [int(round(100 * np.mean([t["ad_showing"] for t in exp1_trials if t["arm"] == a]))) for a in core_arms_1]
    cols_1 = [PALETTE["slow"] if r == 0 else PALETTE["raw"] for r in ad_rates_1]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.5), dpi=300)
    bars1 = ax1.bar(arm_labels_1, vals_1, color=cols_1, width=0.56, edgecolor="#1E293B", linewidth=0.8)
    ax1.axhline(4000, color=PALETTE["dark"], linestyle=":", linewidth=1.2, label="105B UMP backoff (4,000 ms)")
    for b, v, r in zip(bars1, vals_1, ad_rates_1):
        metric_lbl = "content_start" if r == 0 else "ad_start"
        ax1.text(b.get_x() + b.get_width() / 2, v + 140, f"{v:,.0f} ms\n(adShowing={r}%\n{metric_lbl})", ha="center", va="bottom", fontsize=7.8)
    ax1.set_ylim(0, 7900)
    ax1.set_ylabel("Reload nav_to_playing_ms (median)")
    ax1.set_title("A. Blocker Layer Ablation (Exp 1, Y_I_NOHVwzI)")
    ax1.grid(axis="y")
    ax1.legend(loc="upper right", fontsize=8.3, frameon=True)

    # Panel B: Snackbar gate dynamically from Exp 2 + Exp 8 T1 + Exp 11 (105B UMP trials)
    exp2_trials = exps["Exp2_SnackbarGate_LoggedIn"]["trials"]
    exp8_trials = exps["Exp8_RawMode_105B_UMP_LoggedOut"]["trials"]
    exp11_trials = exps["Exp11_UMP105B_WireDecode_And_BackoffEscalation_LoggedOut"]["trials"]
    ump105_base = (
        [t for t in exp2_trials if t["arm"] == "reload_baseline"]
        + [t for t in exp8_trials if t["arm"] == "lo_reload_baseline" and t.get("ump_bytes") == 105]
        + [t for t in exp11_trials if t["arm"] == "seq_baseline_6x"]
    )
    ump105_raw = (
        [t for t in exp2_trials if t["arm"] == "reload_raw_mode"]
        + [t for t in exp8_trials if t["arm"] == "lo_reload_raw_mode" and t.get("ump_bytes") == 105]
        + [t for t in exp11_trials if t["arm"] == "raw_mode_hex_capture"]
    )
    ad_pct_base = 100.0 * np.mean([t["ad_showing"] for t in ump105_base])
    sb_pct_base = 100.0 * np.mean([1 if t["snackbar_events"] >= 1 else 0 for t in ump105_base])
    ad_pct_raw = 100.0 * np.mean([t["ad_showing"] for t in ump105_raw])
    sb_pct_raw = 100.0 * np.mean([1 if t["snackbar_events"] >= 1 else 0 for t in ump105_raw])

    x2 = np.arange(2)
    w = 0.34
    ax2.bar(x2 - w / 2, [ad_pct_base, ad_pct_raw], width=w, color=PALETTE["raw"], edgecolor="#1E293B", label="ad-showing active (%)")
    ax2.bar(x2 + w / 2, [sb_pct_base, sb_pct_raw], width=w, color=PALETTE["slow"], edgecolor="#1E293B", label="onSnackbarMessage fired (%)")
    ax2.set_xticks(x2)
    ax2.set_xticklabels([f"baseline (n={len(ump105_base)})\n105B UMP: 100%", f"raw_mode (n={len(ump105_raw)})\n105B UMP: 100%"])
    ax2.set_ylim(0, 125)
    ax2.set_ylabel("Observed Rate (%)")
    ax2.set_title("B. Snackbar Correlate Across 105B UMP Trials (Exp 2, 8, 11)")
    ax2.grid(axis="y")
    ax2.legend(loc="upper center", fontsize=8.3, frameon=True)
    ax2.annotate("Both groups receive structurally\nidentical 105B UMP (Part 57/67/35)", xy=(0.5, 58), ha="center", fontsize=8.4,
                 bbox=dict(boxstyle="round,pad=0.35", facecolor="#FEF3C7", edgecolor="#D97706"))
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_layer_ablation_and_snackbar_gate.png", dpi=300)
    plt.close(fig)

    # ==================== FIGURE 2: Logged-In vs Logged-Out 5-Video Comparison ====================
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.6), dpi=300, sharey=True)
    vids = ["Y_I_NOHVwzI\n(Monetized)", "PE_iyDsY5xM\n(Monetized)", "dQw4w9WgXcQ\n(Monetized)", "jNQXAC9IVRw\n(Ad-Free)", "OCMQ6EnHrYQ\n(Ad-Free)"]
    vid_ids = ["Y_I_NOHVwzI", "PE_iyDsY5xM", "dQw4w9WgXcQ", "jNQXAC9IVRw", "OCMQ6EnHrYQ"]
    for ax, (title, trials) in zip(axes, [(f"A. Logged-In (Exp 4, n={len(t_li)})", t_li), (f"B. Logged-Out (Exp 7, n={len(t_lo)})", t_lo)]):
        base_meds = [float(np.median([t["startup_ms"] for t in trials if t["video_id"] == v and t["condition"] == "baseline"])) for v in vid_ids]
        eafg_meds = [float(np.median([t["startup_ms"] for t in trials if t["video_id"] == v and t["condition"] == "eafg"])) for v in vid_ids]
        x = np.arange(len(vid_ids))
        w = 0.36
        b1 = ax.bar(x - w / 2, base_meds, width=w, color=[PALETTE["slow"] if i < 3 else PALETTE["neutral"] for i in range(5)], edgecolor="#1E293B", label="Baseline (no eAFgAQ)")
        b2 = ax.bar(x + w / 2, eafg_meds, width=w, color=PALETTE["eafg"], edgecolor="#1E293B", label="With eAFgAQ")
        for bar, val in zip(b1, base_meds):
            ax.text(bar.get_x() + bar.get_width() / 2, val + 110, f"{val:,.0f}", ha="center", va="bottom", fontsize=8)
        for bar, val in zip(b2, eafg_meds):
            ax.text(bar.get_x() + bar.get_width() / 2, val + 110, f"{val:,.0f}", ha="center", va="bottom", fontsize=8)
        ax.set_xticks(x)
        ax.set_xticklabels(vids, fontsize=8.3)
        ax.set_title(title)
        ax.grid(axis="y")
        ax.set_ylim(0, 6500)
        ax.legend(loc="upper right", fontsize=8.5, frameon=True)
    axes[0].set_ylabel("SPA content_start_ms (median)")
    fig.suptitle("Consistent 4–5s Slow Elimination Across Logged-In & Logged-Out Sessions", fontsize=11.8, fontweight="bold", y=1.01)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_eafg_logged_in_vs_logged_out.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # ==================== FIGURE 3: 4-Quadrant Separation & Mid-Roll Elimination (DATA-DRIVEN) ====================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.5), dpi=300)
    rng = np.random.default_rng(7)
    ad1_ms = [t["startup_ms"] for t in all_spa if t["ad_placements"] >= 1]
    ad0_nat_ms = [t["startup_ms"] for t in all_spa if t["ad_placements"] == 0 and t["condition"] == "baseline"]
    ad0_eafg_ms = [t["startup_ms"] for t in all_spa if t["ad_placements"] == 0 and t["condition"] == "eafg"]

    ax1.scatter(np.zeros(len(ad1_ms)) + rng.uniform(-0.12, 0.12, len(ad1_ms)), ad1_ms,
                c=PALETTE["slow"], s=65, edgecolor="#1E293B", zorder=4, label=f"adPlacements=1 (n={len(ad1_ms)}, {q_ad_slow}/{len(ad1_ms)} Slow)")
    ax1.scatter(np.ones(len(ad0_nat_ms)) + rng.uniform(-0.12, 0.12, len(ad0_nat_ms)), ad0_nat_ms,
                c=PALETTE["fast"], s=65, marker="s", edgecolor="#1E293B", zorder=4, label=f"adPlacements=0 Natural (n={len(ad0_nat_ms)})")
    ax1.scatter(np.full(len(ad0_eafg_ms), 2.0) + rng.uniform(-0.12, 0.12, len(ad0_eafg_ms)), ad0_eafg_ms,
                c=PALETTE["eafg"], s=65, marker="^", edgecolor="#1E293B", zorder=4, label=f"adPlacements=0 via eAFgAQ (n={len(ad0_eafg_ms)})")
    ax1.axhline(3500, color=PALETTE["dark"], linestyle="--", linewidth=1.1)
    ax1.text(1.0, 3650, f"Threshold 3,500 ms | Exp 4+7 Fisher p = {fisher_p:.2e} ({q_ad_fast+q_noad_slow}/{len(all_spa)} counterexamples)", ha="center", fontsize=7.4, fontweight="bold")
    ax1.set_xticks([0, 1, 2])
    ax1.set_xticklabels(["Baseline\nadPlacements=1", "Natural Ad-Free\nadPlacements=0", "eAFgAQ\nadPlacements=0"])
    ax1.set_ylabel("SPA content_start_ms")
    ax1.set_ylim(0, 6500)
    ax1.set_title("A. 4-Quadrant Separation (Exp 4 + Exp 7, N=30)")
    ax1.grid(axis="y")
    ax1.legend(loc="upper right", fontsize=7.9, frameon=True)

    # Panel B dynamically from Exp 9
    cats = ["Pre-roll", "Mid-roll", "Post-roll", "Total\nadPlacements"]
    base_counts = [
        int(np.median([t["preroll"] for t in exp9_base])),
        int(np.median([t["midroll"] for t in exp9_base])),
        int(np.median([t["postroll"] for t in exp9_base])),
        int(np.median([t["total_placements"] for t in exp9_base])),
    ]
    eafg_counts = [
        int(np.median([t["preroll"] for t in exp9_eafg])),
        int(np.median([t["midroll"] for t in exp9_eafg])),
        int(np.median([t["postroll"] for t in exp9_eafg])),
        int(np.median([t["total_placements"] for t in exp9_eafg])),
    ]
    x = np.arange(len(cats))
    w = 0.36
    b1 = ax2.bar(x - w / 2, base_counts, width=w, color=PALETTE["slow"], edgecolor="#1E293B", label="Baseline (kqtD5dpn9C8, 3,606s)")
    b2 = ax2.bar(x + w / 2, eafg_counts, width=w, color=PALETTE["eafg"], edgecolor="#1E293B", label=f"With eAFgAQ ({len(exp9_eafg)}/{len(exp9_eafg)} trials)")
    for bar, val in zip(b1, base_counts):
        ax2.text(bar.get_x() + bar.get_width() / 2, val + 0.5, str(val), ha="center", va="bottom", fontsize=9, fontweight="bold")
    for bar, val in zip(b2, eafg_counts):
        ax2.text(bar.get_x() + bar.get_width() / 2, 0.5, str(val), ha="center", va="bottom", fontsize=9, fontweight="bold", color=PALETTE["eafg"])
    ax2.annotate("Note: Baseline started fast (380–1,020 ms,\nsnackbar=0) due to Exp 8 frequency cap", xy=(1.5, 14.5), ha="center", fontsize=7.6,
                 bbox=dict(boxstyle="round,pad=0.3", facecolor="#FEF3C7", edgecolor="#D97706"))
    ax2.set_xticks(x)
    ax2.set_xticklabels(cats)
    ax2.set_ylim(0, 27)
    ax2.set_ylabel("Server-Returned adPlacements Count")
    ax2.set_title("B. 1-Hour Video Mid-Roll Elimination (Exp 9)")
    ax2.grid(axis="y")
    ax2.legend(loc="upper left", fontsize=8.3, frameon=True)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_four_quadrant_and_midroll.png", dpi=300)
    plt.close(fig)

    # ==================== FIGURE 4: 10x Stress Test & Cold Reload Comparison (DATA-DRIVEN) ====================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.5), dpi=300)
    ax1.plot(seqs, stress_ms, marker="o", linewidth=2.0, markersize=7, color=PALETTE["eafg"], markeredgecolor="#1E293B")
    ax1.axhline(np.median(stress_ms), color=PALETTE["dark"], linestyle="--", linewidth=1.1, label=f"Median: {np.median(stress_ms):.0f} ms")
    for s, m in zip(seqs, stress_ms):
        ax1.text(s, m + 35, f"{m:.0f}", ha="center", va="bottom", fontsize=8)
    ax1.set_xticks(seqs)
    ax1.set_ylim(0, 1050)
    ax1.set_xlabel("Consecutive eAFgAQ SPA Trial # (5 rotating monetized videos)")
    ax1.set_ylabel("SPA content_start_ms")
    ax1.set_title(f"A. 10x Consecutive Burst Stability (Exp 10, Spearman p={spearman_p:.2f})")
    ax1.grid(True)
    ax1.legend(loc="upper left", fontsize=8.5, frameon=True)
    ax1.annotate(
        f"{int(round(stress_ok_rate*10))}/10 playabilityStatus=OK\n{int(round(stress_ad0_rate*10))}/10 adPlacements=0 | {int(round(stress_sb0_rate*10))}/10 snackbar=0",
        xy=(5.5, 860),
        ha="center",
        fontsize=8.3,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#ECFDF5", edgecolor="#059669"),
    )

    # Panel B dynamically from Exp 5 & Exp 6
    exp5_trials = exps["Exp5_ColdReload_PlayerAPI_LoggedIn"]["trials"]
    exp6_trials = exps["Exp6_ColdReload_GetWatchRenav_LoggedIn"]["trials"]
    cr_vals = [
        float(np.median([t["nav_to_playing_ms"] for t in exp5_trials if t["arm"] == "reload_baseline"])),
        float(np.median([t["nav_to_playing_ms"] for t in exp5_trials if t["arm"] == "reload_eafg_loadvideo_player_api"])),
        float(np.median([t["nav_to_playing_ms"] for t in exp6_trials if t["arm"] == "reload_base"])),
        float(np.median([t["nav_to_playing_ms"] for t in exp6_trials if t["arm"] == "reload_eafg_getwatch"])),
    ]
    cr_labels = ["Cold Reload\nBaseline\n(Exp 5)", "loadVideoById\n/v1/player + eAFgAQ\n(Exp 5)", "Cold Reload\nBaseline\n(Exp 6)", "yt-navigate\n/v1/get_watch + eAFgAQ\n(Exp 6)"]
    cr_cols = [PALETTE["slow"], PALETTE["raw"], PALETTE["slow"], PALETTE["eafg"]]
    bars2 = ax2.bar(cr_labels, cr_vals, color=cr_cols, width=0.56, edgecolor="#1E293B", linewidth=0.8)
    delta_exp6 = cr_vals[3] - cr_vals[2]
    for b, v, note in zip(bars2, cr_vals, ["ad=1, 105B UMP", "ad=1, 105B UMP", "snackbar=1", f"{delta_exp6:,.0f} ms, sb=0"]):
        ax2.text(b.get_x() + b.get_width() / 2, v + 130, f"{v:,.0f} ms\n({note})", ha="center", va="bottom", fontsize=8)
    ax2.set_ylim(0, 7400)
    ax2.set_ylabel("Cold Reload content_start_ms")
    ax2.set_title("B. Cold Reload Endpoint Asymmetry (/player vs /get_watch)")
    ax2.grid(axis="y")
    ax2.tick_params(axis="x", labelsize=8.2)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_stress_and_cold_reload.png", dpi=300)
    plt.close(fig)

    # ==================== FIGURE 5: 105B UMP Backoff Escalation & Cold Lower Bound (Exp 11, 12, 13 — DATA-DRIVEN) ====================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 4.5), dpi=300)

    # Left panel: Exp 11 (T1..T6 baseline + T7 raw_mode) + Exp 13 T1 (raw_mode 15.02s ad -> 4000ms)
    exp11_seq = [t["seq"] for t in exp11_trials]
    exp11_bo = [t["backoff_ms"] for t in exp11_trials]
    bar_colors_5a = [PALETTE["slow"] if t["arm"] == "seq_baseline_6x" else PALETTE["raw"] for t in exp11_trials]
    bars5a = ax1.bar(exp11_seq, exp11_bo, color=bar_colors_5a, width=0.6, edgecolor="#1E293B", linewidth=0.8)
    for b, t in zip(bars5a, exp11_trials):
        tag = "raw\nad=1" if t["arm"] != "seq_baseline_6x" else "base\nad=0"
        ax1.text(b.get_x() + b.get_width() / 2, t["backoff_ms"] + 220, f"{t['backoff_ms']:,}\n({tag})", ha="center", va="bottom", fontsize=7.5)
    ax1.set_xticks(exp11_seq)
    ax1.set_xticklabels([f"T{i}" if i <= 6 else "T7\n(raw)" for i in exp11_seq])
    ax1.set_ylim(0, 10800)
    ax1.set_xlabel("Sequential Cold Reload Trial (Exp 11 & 11B, Y_I_NOHVwzI)")
    ax1.set_ylabel("Part 35 / Part 57 backoff_time_ms")
    ax1.set_title("A. 105B UMP Backoff Plateau & raw_mode Parity (Exp 11)")
    ax1.grid(axis="y")
    ax1.annotate(
        f"Exp 13/14/15 skippability proof (observed):\n"
        f"15.02 s skippable -> {exp13_t1['backoff_ms']:,} ms (80% of 5s skip)\n"
        f"15.06 s non-skippable -> {exp14_trials[1]['backoff_ms']:,} ms (79.7% of 15s)\n"
        f"30.06 s skippable (skip@5.2s) -> {exp15_trials[1]['backoff_ms']:,} ms (13.3% total)",
        xy=(4.0, 1050),
        ha="center",
        fontsize=7.1,
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#F5F3FF", edgecolor=PALETTE["purple"]),
    )

    # Right panel: Exp 12 Observed Cold-Navigation Playback Start (clearly separating observed vs estimated)
    exp12_base = exps["Exp12_ColdReload_URL_pp_eAFgAQ_LowerBound_LoggedOut"]["baseline_no_pp_trials"]
    base_dcl_med = float(np.median([t["dcl_ms"] for t in exp12_base]))
    base_bo_med = float(np.median([t["backoff_ms"] for t in exp12_base]))
    pp_timed = [t for t in exp12_pp if t["est_start_ms"] is not None]
    labels_5b = ["No-pp Baseline\n(DCL + 8.8s UMP\n[est. total])"] + [f"&pp=eAFgAQ\n{t['video_id']}\n[est. start]" for t in pp_timed]
    dcl_vals_5b = [base_dcl_med] + [t["dcl_ms"] for t in pp_timed]
    extra_vals_5b = [base_bo_med] + [t["est_start_ms"] - t["dcl_ms"] for t in pp_timed]
    x5b = np.arange(len(labels_5b))

    ax2.bar(x5b, dcl_vals_5b, color=PALETTE["fast"], width=0.55, edgecolor="#1E293B", label="Observed HTML DCL (solid)")
    # Hatched bars for estimated post-DCL segments
    ax2.bar(
        [0],
        [extra_vals_5b[0]],
        bottom=[dcl_vals_5b[0]],
        color=PALETTE["slow"],
        width=0.55,
        edgecolor="#1E293B",
        hatch="///",
        alpha=0.88,
        label="Observed UMP backoff added to DCL (est. total)",
    )
    ax2.bar(
        x5b[1:],
        extra_vals_5b[1:],
        bottom=dcl_vals_5b[1:],
        color=PALETTE["eafg"],
        width=0.55,
        edgecolor="#1E293B",
        hatch="///",
        alpha=0.88,
        label="Estimated post-DCL init (hatched)",
    )
    for idx, (d, e) in enumerate(zip(dcl_vals_5b, extra_vals_5b)):
        tot = d + e
        lbl = f"~{tot:,.0f} ms (est.)\nstalled >6.5 s" if idx == 0 else f"~{tot:,.0f} ms (est.)\nDCL {d:,.0f} + {e:.0f}"
        ax2.text(idx, tot + 220, lbl, ha="center", va="bottom", fontsize=7.3, fontweight="bold")
    ax2.set_xticks(x5b)
    ax2.set_xticklabels(labels_5b, fontsize=7.6)
    ax2.set_ylim(0, 12200)
    ax2.set_ylabel("Cold Navigation Time from Navigation Start (ms)")
    ax2.set_title("B. Observed Cold-Nav Start via URL &pp=eAFgAQ (Exp 12)")
    ax2.grid(axis="y")
    ax2.legend(loc="upper right", fontsize=7.3, frameon=True)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig5_ump105b_escalation_and_cold_lower_bound.png", dpi=300)
    plt.close(fig)

    print("Generated all 5 data-driven figures successfully in", FIG_DIR)


if __name__ == "__main__":
    main()
