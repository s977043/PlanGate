# TASK-1393 INDEX

> 最終更新: 2026-12-26（S1 の merge と、S2 の実装と検証を反映。plan.md の sha256 は `293863f5…`、全桁は status.md）
> 更新契約: `.claude/rules/working-context.md`「INDEX.md（L0 索引）の鮮度契約」に従い、
> plan 完了時に生成し、**以降はフェーズ遷移のたびに更新する**
> （C-3 承認 / plan 確定反映・再編集 / exec 完了 / V-1 判定確定 / WF-05 発行 / BLOCKED 化・解除）。

## チケット概要（1-2文）

V2 の immutable VerificationResult / FailureRecord と、観測済みの事実だけから Decision（continue / repair / replan / stop と Terminal Outcome）を導く pure Decision Engine を、Delivery 第一リリース境界に必要な最小範囲で実装する（#1393、親 #894）。

## 現在のフェーズ

verify（L-0 / V-1〜V-4）

> S1・S2 の総合判定: 条件付き PASS（handoff.md §1）。残る条件は settings の適用（`doctor --check-settings` が FAIL、Human の操作）と、S2 の PR の CI での実行。S1 は main に merge 済み（#1786）。S3・S4 は未着手。
> C-3 Gate: APPROVED（Human、2026-12-25T06:53:22Z、Revision 2.11、`plan_hash` `sha256:293863f5…`。plan.md の sha256 と一致）。
> 以下は 2026-11-02 時点の記述（履歴。「承認済み」は Revision 2.10 についてのもの）。
> C-3 Gate: APPROVED（Human、`bin/plangate approve`、2026-10-29T10:09:18Z、`plan_hash` `sha256:ed637f48…`。origin/main `46685615` の plan.md の sha256 と一致することを照合済み）。c3.json は承認に使った worktree に untracked で保管されている。plan Revision 2.8 は PR #1619（`62b9a5df`）、exec 第 1 歩の `limits.py` は PR #1622（`46685615`）で main に merge 済み。
> exec 開始済み（第 1 歩 = #1622 merge）。以降のタスク（records / progress assessment / decision / event draft adapter / caller migration 等）は PF-1〜PF-8・#1391 event contract consumable・#1392 RunState input shape frozen・#1422 B-8 / B-13 の語彙決定待ち（todo.md「Preflight」、status.md「残タスク」の BLOCKED 行）。
> 以下は 2026-10-22 時点の記述（履歴）。
> Revision 2.7（PF-5 Human 決定 R-085〜R-088、2026-10-22）を確定反映。改訂後 plan の sha256 は `404c432a60157932cda967b4c3d90c77979c6d00df874a295828bfd8b0af35b3` で、既存 c3.json（Revision 2.6、`ec2a0db8…`）とは一致しない＝当時は Human の c3.json 再発行待ちだった（解消済み: 2026-10-29 に Rev2.10 / `sha256:ed637f48…` で APPROVED、上記）。下記 exec 前依存は現在も残る。
> 前回 C-3 Gate: APPROVED（Human、2026-10-21T09:15:23Z = JST 18:15、Revision 2.6、`plan_hash` `sha256:ec2a0db8…`）。Mode = high-risk。
> - blocker: exec 前依存（#1391 / #1392 / #1422 の owner 実装、PF-2〜PF-8）が未解消（[dependency-reconciliation.md](dependency-reconciliation.md)）
> - owner: #1391 / #1392 / #1422 の各 owner（担当割り当ては Human）
> - unblock_condition: 上記 owner 実装の完了と PF-2〜PF-8 の解消
> - exec 時要件: R-083（ratchet.py で `pr_convergence.scope` を導出、RT-04 に名指し回帰）/ R-084（RT-03 の注入方法と `DecisionInputError` → `ERROR` 明示 assert）。plan 本体は C-3 後のため不変（review-external.md）

## 次のアクション

Human が settings を適用する。S2（`feat/task-1393-s2-byte-check`）を push して PR を作り、CI を確かめて C-4 に渡す。次のスライスは S3（DC-13 も行う）。

依存（リリース条件）: #1392 は (state, action) からの遷移導出と `decision_made` の 4 キー読み取りを**方針として**採用済み（#1406 `e4aaeb91`。model-B の実装・`state_transitioned` は未完で、todo.md の該当行は未チェックのまま。dependency-reconciliation.md の #1392 行を参照）。stream 束縛は #1422（B-1〜B-12 は issue 記載、B-1 の表記と B-13 は追加提案。担当割り当ては Human）。#1395 の budget。

## ファイルマップ（読み込み優先度）

| ファイル | フェーズ依存 | 説明 |
|---------|------------|------|
| pbi-input.md | plan, review | 要件・受入基準 |
| plan.md | exec, review | 実行計画 Revision 2.11（2026-12-25 C-3 APPROVED。履歴: Revision 2.10 `ed637f48…` 2026-10-29 C-3 APPROVED / 2.7 `404c432a…` / 2.6 `ec2a0db8…`） |
| status.md | status | フェーズ履歴（2026-10-21 新規） |
| todo.md | exec | タスク一覧・進捗 |
| test-cases.md | exec, review | テストケース定義 Revision 2.10（DI / DV / DD / DP / PR / AV / DC / RT / IT）とスライスの割り当て |
| review-self.md | C-3, review | C-1 結果（末尾が Revision 2.11 の全項目） |
| review-external.md | C-3, review | 指摘 R-001 以降、Revision 2.11 の指摘（R-093〜）と C-2、回避クラス台帳、監査表 |
| handoff.md | review, 次のスライス | S2 時点の引き継ぎ（S3・S4 は未完了） |
| evidence/verification/ | review | S1 の着手前の照合（s1-preflight.md）と V-1（s1-v1.md）、S2 の照合と V-1（s2-v1.md） |
| current-state.md | status, 復旧 | 現在状態スナップショット |
| dependency-reconciliation.md | preflight, handoff | 2026-10-08 の owner gap・#1381 AC-6 acceptance・Human decision gate。2026-12-25 の追記は 1393-5 で変わる点 |
| decision-log.jsonl | 監査, 振返り | 判断履歴（append-only） |

## 変更ファイル一覧（概要）

S1: `scripts/ai-loop-v2/decision_engine.py`（I/O の無い判断 core）、`test_decision_engine.py`、`tests/extras/ta-1393-…sh`、TA-102、`evidence-certification-promotion.md` §13.1、`tests/test_certification_shadow_spec.py` の docstring。S2: `decision_engine.py` と `test_decision_engine.py` だけ。`decision_to_event_draft` は S3。#1392 storage・GitHub API・merge API は持たない。
