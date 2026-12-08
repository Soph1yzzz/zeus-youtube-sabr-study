# YouTube SABR/USDAI 再生開始遅延の因果解剖 — AIネイティブ・ブラウザ研究基盤「Zeus」の実世界ケーススタディ

[![Version](https://img.shields.io/badge/Version-2.1.3%20(Bilingual%20EN%2FJA)-0F172A)](#リポジトリ構成)
[![Experiments](https://img.shields.io/badge/Controlled%20Experiments-16%20(N%3D110%20trials)-0284C7)](#統計サマリー)
[![Reproducibility](https://img.shields.io/badge/Data--Driven%20Figures-5%2F5%20Zero--Hardcode-059669)](REPRODUCIBILITY.md)
[![Ethics](https://img.shields.io/badge/Policy-Zero%20Ad--Impression%20Forgery-334155)](LIMITATIONS.md)

> 🌐 **Language**: [English (`README.md`)](README.md) | **日本語**

本リポジトリは、単一の再現可能なポートフォリオの中で **2つの独立した技術的貢献** を実証しています。

1. **プロトコル解析の貢献（ドメイン研究）**: クライアント側広告ブロック環境で発生する YouTube SABR/USDAI の 4〜12 秒の再生開始遅延（*"問題が発生していますか？原因を確認"* / *"Experiencing interruptions? Find out why"*）について、16の対照実験（$N = 110$ 試行、`gl=JP`、`hl=ja`、`2026-12-08`）を通じて **3層因果モデル** として実験的に解明しました。
2. **システム基盤の貢献（研究プラットフォーム実証）**: 開発者（Takuto）が設計・構築した AI ネイティブなブラウザ研究基盤 **[Zeus Browser（Native QA Bridge）](ZEUS_QA_METHODOLOGY.md)** を使い、AI エージェント自身が生のブラウザ環境で観測・介入・検証を完結できる実用性を実証しました。

本研究において YouTube SABR/USDAI は単なる解析対象ではなく、**不透明かつ実稼働中のプロダクション環境で Zeus の研究基盤としての能力を検証する実世界のケーススタディ** として位置付けています。

## 実証結果スナップショット（Zeus 閉ループ研究ワークフロー）

| 指標 | 実測・報告値 | 出典・スコープ注記 |
| :--- | :--- | :--- |
| **実行した対照実験数** | **16実験（`N = 110` 試行）** | ログイン 49 試行 + 非ログイン 61 試行（`data/trials_anonymized.json`） |
| **明示的に棄却した仮説** | **10仮説を明示的棄却** | GPT 先行調査フェーズ `H1–H15`（`data/gpt_handoff_summary_sanitized.json`）。SQLite 側の棄却3件は重複計上せず分離管理 |
| **AI の実働研究時間** | **合計 約4時間** *(自己申告・概算)* | GPT 先行調査 約1時間 + Neon 本検証・改訂 約3時間。Zeus 本体の C++/Rust 開発・ビルド・待機時間は除外 |
| **人間の実質的な研究介入** | **約10回** *(自己申告・概算)* | 研究方針の指示・品質判断のみ。`"Next"` 等の継続指示および再起動・ログイン切替等の環境操作は別途分離 |
| **人間による手動バイナリ解析・データ転記** | **0回（ゼロ）** | DevTools からの手動 HAR 書き出し、Hex デコード、表計算への手転記は一切なし |
| **モデル横断型の研究体制** | **GPT → Neon → GPT（外部査読）** | SQLite 台帳とサニタイズ済み引き継ぎログを介し、複数 AI モデル間で研究状態を継承（開発者が環境設計・全体指揮） |
| **第三者による再現性** | **統計・全5図表・UMP デコード** | ハードコードなしの `analyze_results.py`、独立検証スクリプト `ump_independent_decoder.py --self-test`、全ファイル SHA-256 マニフェスト |

## Zeus — AIネイティブなブラウザ研究の先行実証

**Zeus Browser は現在開発中であり、まだ一般公開していません。** 本研究は、その環境がすでに何を可能にするかを示す先行実証です。AI エージェント自身が実稼働中の複雑な Web システムを直接観測し、条件を制御しながら研究を進められます。将来的には、この研究ワークフローを YouTube に限らず、さまざまな Web 上の難問へ展開することを目指しています。

従来のウェブブラウザは、**人間による情報閲覧と手動操作** を主目的として設計されています。そのため、複雑なクライアント・サーバ間プロトコルを調査する際は、エンジニアが場当たり的なスクリプト、外部プロキシ、DevTools のエクスポート、別管理のノートブックを人手で繋ぎ合わせる必要がありました。

**Zeus Browser（Native QA Bridge）** はこれとは異なる設計思想に基づいています。すなわち、**AI エージェント自身が「観測 → 仮説形成 → 介入 → 検証 → 記録」のサイクルを自律的に反復できる閉ループの研究環境** としてブラウザを再設計したものです。

なお、Playwright や生の CDP スクリプトであっても、個別に作り込めばバイナリ応答の取得やページ操作自体は実現可能です。Zeus の主要な技術的貢献は個別機能の新規性ではなく、**以下の 7 つの機能を AI から直接操作可能な単一の環境へ統合した点** にあります。

1. **生バイナリ通信・ブラウザ内部状態の観測**: `googlevideo.com/videoplayback`（`application/vnd.yt-ump`）の生バイナリ、`/youtubei/v1/get_watch` ペイロード、`#movie_player` の内部イベント（`onSnackbarMessage`、`adShowing`、`DCL`、`playing`）を CDP 経由で直接取得。
2. **ネイティブフィルタリング層の個別制御**: ブラウザ内部の C++/Rust ネットワーク遮断、ドキュメント開始時の Scriptlet 注入、コスメティックフィルタを、プロファイル汚染や外部プロキシなしで試行単位に切り替え（`baseline_default` / `no_network_block` / `no_scriptlets` / `raw_mode`）。
3. **実験条件の変更と反復実行**: インターリーブ A/B 比較および逐次 SPA / コールドリロード実験ランナーにより、リクエストフック注入（`playerRequest.params = "eAFgAQ"`）と対照試行を再現性高く反復実行。
4. **仮説・証拠・棄却履歴の永続化**: リレーショナル SQLite 台帳（`v_runs`, `v_events`, `v_blobs`, `v_hypotheses`, `v_evidence`）に `build_id`・`filter_set_version`・支持証拠・棄却仮説を構造化保存。
5. **計測環境自体の交絡要因の監査**: `visibility_confounded`・`clock_skew_ms`（`0–2 ms`）・明示的 `timed_out` フラグを自動記録し、計測器側の不具合（`O43–O130`）を YouTube 側の因果現象から厳密に分離。
6. **異なる AI モデル間での研究状態の引き継ぎ**: 構造化された台帳と引き継ぎログにより、あるモデル（GPT）が行った仮説の絞り込みと計測監査を、別モデル（Neon）がそのまま引き継いで因果解剖・バイナリ解読・追加検証を完遂。
7. **第三者が再解析できる研究成果物の生成**: 匿名化済み試行データ、サニタイズ済み UMP キャプチャ、独立デコーダ、ゼロハードコードの統計・作図スクリプト、SHA-256 マニフェストを一貫出力。

本研究は、**モデルの重みを一切変更することなく、ブラウザ環境の「観測可能性（Observability）」と「実験可能性（Experimentability）」を拡張するだけで、AI が高度な実証研究を遂行できること** を示す具体例です。*(※すべての主張は本ワークフローで実証された範囲に限定しており、「世界初」「既存ツール比で何倍高速」「人間の研究者を普遍的に超越」といった未検証の主張は行いません。詳細は [ZEUS_QA_METHODOLOGY.md](ZEUS_QA_METHODOLOGY.md) を参照してください。)*

## 主な研究成果（3層因果モデル）

1. **静的メタデータと実行時広告割当の分離・Frequency Cap によるクールダウン（Exp 4, 7, 8, 9, 14, 15）**:
   `/youtubei/v1/get_watch` や初期 HTML に含まれる静的な `adPlacements` はプリロール発生の必要条件ですが、単独では十分条件ではありません。**Exp 9**（`kqtD5dpn9C8`）では `adPlacements = 23` が残存しながらも高速再生（`1,020 ms`, `380 ms`）かつスナックバー 0 回となりました。**Exp 14–15** では同一動画（`Y_I_NOHVwzI`）の広告視聴前後で可逆性を直接検証し、視聴前に発生していた `105B UMP (4,000 ms)` 遅延（`5,154.8 ms`, `snackbar = 1`）が、`15.06 秒` のスキップ不可広告を視聴した直後から消失（`+5.4 s`, `+46.4 s`, `+108.7 s` および別動画 `PE_iyDsY5xM` での `+154.5 s`：静的 HTML に `adPlacementRenderer = 3` が残ったまま `117B`/`93B` のみ・`snackbar = 0`）し、`+232.7 s`（`dQw4w9WgXcQ`）で広告配信と `105B UMP` が再発することを確認しました。セッション単位の Frequency Cap が最有力仮説ですが、サーバ側広告在庫・入札状態は外部から直接観測できない代替要因として併記しています。
2. **無改変 `raw_mode` とのプロトコル同一性と「実質視聴要求時間」に応じた Backoff（Exp 1, 2, 8, 11B, 13, 14, 15）**:
   広告ブロックを完全無効化した `raw_mode` でも、構造的に同一の `105B UMP` 保留（`4,000` / `8,800` / `12,000 ms`）が送出されます。さらに広告タイプを比較した結果、[Brave #56550](https://github.com/brave/brave-browser/issues/56550) の「広告全尺の 80%」仮説を精密化できました。**`15.06 秒` スキップ不可広告（Exp 14）** は `12,000 ms`（全尺の `79.68%`）だった一方、**`15.02 秒` スキップ可能広告（Exp 13）** と **スキップ可能時刻を `5.20 秒` で実測した `30.06 秒` スキップ可能広告（Exp 15 T2）** はいずれも **`4,000 ms`**（全尺の `26.63%` / `13.31%`、公称 5 秒スキップ枠の `80.0%`）でした。また `raw_mode` で `nav_to_playing_ms` が速く見えるのは本編開始（`content_start_ms`）ではなく広告開始（`ad_start_ms`）を測っているためであり、全 105B UMP 試行を通じて `#movie_player` の `onSnackbarMessage` は `baseline`（`adShowing = 0`）で 100%、`raw_mode`（`adShowing = 1`）で 0% という観測的相関が確認されました。
3. **`playerRequest.params = "eAFgAQ"` 介入の定量評価と同一ビルド・ログイン一致検証（Exp 3, 4, 7, 9, 10, 16）**:
   コミュニティの先行報告（[Brave #56550](https://github.com/brave/brave-browser/issues/56550), [uAssets](https://github.com/uBlockOrigin/uAssets/blob/master/filters/quick-fixes.txt)）を踏まえ、`/youtubei/v1/get_watch` へ `eAFgAQ`（`field 15 = 1, field 12 = 1`）を注入すると `adPlacements` が消滅（通常動画 `1 → 0`、1時間動画 `kqtD5dpn9C8` では全21件のミッドロールを含め `23 → 0`）。非キャップ下の 4象限 SPA サブセット（Exp 4+7, $N=30$）で反例 0/30（Fisher 正確確率 $p = 6.99 \times 10^{-8}$）、収益化動画の `content_start_ms` を **-3,826.0 ms（-75.05%）** 短縮しました（6組の動画×セッション対でのクラスタ中央値差 `-3,815.75 ms`、Wilcoxon $p = 0.03125$ ※交差設計のため記述的一貫性確認として解釈）。**Exp 16** では Exp 7 と同一ブラウザビルド（`6e5147d210a9-clean-1796735981`、Exp 14–15 と同一フィルタ `5c899206...`、Exp 7 の `60118671...` とはフィルタ版差分あり）上のログイン状態で再現し、SPA `content_start_ms` 中央値が `5,335.0 ms` → `1,032.0 ms`（`-4,303.0 ms / -80.66%`、`105B UMP` 0/3、`snackbar` 0/3）となることを確認しました。
4. **コールドリロード時のエンドポイント非対称性と単一リクエスト観測再生開始時間（Exp 5, 6, 12, 16）**:
   `/youtubei/v1/player`（`mp.loadVideoById`, Exp 5）は `eAFgAQ` を無視（`5,602.5 ms`）。`/youtubei/v1/get_watch` 再遷移（Exp 6）は `3,893.7 ms`（`snackbar = 0`）まで短縮。さらに `/watch?v=...` へ `&pp=eAFgAQ` を直接付与すると、初期 HTML 自体から `adPlacements` が除去され、非ログイン 4/4 本（Exp 12: `1,285–1,711 ms`, `DCL + 81–206 ms`）およびログイン（Exp 16: `html_ad_placement_count = 0`, `DCL = 1,619 ms`）の両方で単一リクエスト起動が成立しました。

## 統計サマリー

| 指標 / 検定 | ベースライン（収益化動画） | `eAFgAQ`（収益化動画） | 効果量 / 統計量 | $p$ 値 |
| :--- | ---: | ---: | :--- | ---: |
| **4象限分離**（Exp 4+7 非キャップ SPA, $N=30$） | 9/9 遅延・スナックバー | 21/21 高速・スナックバーなし | 網羅分割、Fisher 正確検定 | **$6.99 \times 10^{-8}$** |
| **収益化動画 SPA `content_start_ms`**（統合, $n=9$ vs $9$） | **5,098.0 ms** (IQR 268) | **1,272.0 ms** (IQR 352) | **-3,826.0 ms (-75.1%)**, $U=81.0$ | **$4.12 \times 10^{-4}$** |
| **クラスタ対応比較（動画 × セッション）**（$k=6$ 組） | — | — | 中央値差 **-3,815.75 ms**, Wilcoxon $W=0$ | **$0.03125$** |
| **同一ビルド・ログイン SPA 検証**（Exp 16, $n=3$ vs $3$） | **5,335.0 ms** (3/3 `105B`) | **1,032.0 ms** (0/3 `105B`) | **-4,303.0 ms (-80.7%)**, $U=9.0$ | $0.1000$ |
| **1時間動画 `adPlacements`**（`kqtD5dpn9C8`, Exp 9） | **23**（前1 + 中21 + 後1） | **0**（前0 + 中0 + 後0） | **-100%** 静的広告スロット* | — |
| **10連続 `eAFgAQ` バースト**（Exp 10, 非ログイン） | — | **337.0 ms** 中央値（10/10 `OK`） | Spearman $\rho = 0.127$ | $0.726$（劣化傾向なし） |
| **コールドリロード URL `&pp=eAFgAQ`**（Exp 12 + Exp 16） | 停止（`105B UMP` 保留） | **1,285–1,711 ms** (`DCL + 81–206 ms`) | 5/5 HTML `adPlacements = 0`（非LI 4 + LI 1） | — |

*\*Exp 9 のベースラインは、Exp 8 T1 の `raw_mode` 広告再生直後のポスト広告抑制状態により高速起動（`1,020 ms`, `380 ms`, `snackbar = 0`）しました（Exp 14–15 で可逆的に再現済み）。*

## 主要図表（全5図は `data/trials_anonymized.json` から自動生成）

| 層アブレーション & Snackbar 相関（Exp 1, 2, 8, 11） | ログイン vs. 非ログイン比較（Exp 4, 7） |
| :---: | :---: |
| ![Figure 1](figures/fig1_layer_ablation_and_snackbar_gate.png) | ![Figure 2](figures/fig2_eafg_logged_in_vs_logged_out.png) |
| **4象限分離 & ミッドロール除去（Exp 4, 7, 9）** | **10連続バースト安定性 & コールドリロード非対称性（Exp 5, 6, 10）** |
| ![Figure 3](figures/fig3_four_quadrant_and_midroll.png) | ![Figure 4](figures/fig4_stress_and_cold_reload.png) |

**105B UMP Backoff 上昇・スキップ可否対比・コールド遷移の実測再生開始時間（Exp 11–15）**:
![Figure 5](figures/fig5_ump105b_escalation_and_cold_lower_bound.png)

## リポジトリ構成

```text
zeus-youtube-sabr-study/
├── README.md                              # 英語版 README（Zeus基盤の価値・研究概要・再現手順, v2.1.3）
├── README.ja.md                           # 日本語版 README（本ファイル）
├── CHANGELOG.md                           # バージョン履歴（v1.0.0 → v2.0.0 → v2.1.0 → v2.1.1 → v2.1.2 → v2.1.3）
├── PAPER.md                               # 外部査読改訂済みの技術論文全文（英語）
├── ZEUS_QA_METHODOLOGY.md                 # Zeus Native QA Bridge 設計・マルチモデル研究監査ログ（英語）
├── METHODOLOGY.md                         # 実験プロトコル・フック・ビルド/フィルタ来歴・統計手法（英語）
├── RESULTS.md                             # Exp 1–16 の全実験結果テーブル（英語）
├── RELATED_WORK.md                        # Brave #56550 先行研究監査・新規性の厳密な切り分け（英語）
├── LIMITATIONS.md                         # 適用限界・認識論的制約・倫理方針（英語）
├── REPRODUCIBILITY.md                     # 第三者向けの再現検証ガイド（英語）
├── data/
│   ├── trials_anonymized.json             # 全16実験・110試行（102個別試行 + Exp 3中央値8件）
│   ├── ump_captures_sanitized.json        # サニタイズ済み 105B UMP Hex 4件 + Exp 14/15 デコード要約2件
│   ├── statistical_summary.json           # 機械可読な検定統計量・クラスタ信頼区間
│   └── gpt_handoff_summary_sanitized.json # サニタイズ済み GPT 先行調査ログ（O1–O130, H1–H15）
├── evidence/
│   └── manifest.json                      # 全実験 ID・ビルド・フィルタハッシュ・全ファイル SHA-256
├── figures/
│   ├── fig1_layer_ablation_and_snackbar_gate.png
│   ├── fig2_eafg_logged_in_vs_logged_out.png
│   ├── fig3_four_quadrant_and_midroll.png
│   ├── fig4_stress_and_cold_reload.png
│   └── fig5_ump105b_escalation_and_cold_lower_bound.png
└── scripts/
    ├── analyze_results.py                 # 全統計の再計算 & 全5図表の再生成（ハードコードなし）
    └── ump_independent_decoder.py         # 独立 UMP varint デコーダ（scope=4）& --decode-params CLI
```

## クイックスタート再現手順

```bash
# 1. 全統計（Fisher, MWU, クラスタ Wilcoxon, 置換検定, Spearman）を再計算し、全5図表を再生成
python3 scripts/analyze_results.py

# 2. 実測 Exp 11 の 105B UMP キャプチャに対するセルフテストと playerRequest.params デコードを実行
python3 scripts/ump_independent_decoder.py --self-test
python3 scripts/ump_independent_decoder.py --decode-params eAFgAQ oAEBogYBLg 8AUB
```
