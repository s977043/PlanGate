---
task_id: TASK-1393
artifact_type: handoff
schema_version: 1
status: draft
issued_at: 2026-12-25
issued_at_commit: 7652a4890af430e5e2ab271b5acce42d6e06c5ae
author: implementer
v1_release: ""
---

# TASK-1393 Handoff（S1 時点）

> S1 だけの引き継ぎ。**S2〜S4 は未完了で、#1393 は完了していない。** 測定値は `issued_at_commit` の時点のもの。S4 の後に全体の handoff として書き直す。

## メタ情報

```yaml
task: TASK-1393
related_issue: https://github.com/s977043/plangate/issues/1393
author: implementer
issued_at: 2026-12-25
issued_at_commit: 7652a4890af430e5e2ab271b5acce42d6e06c5ae
v1_release: ""
```

## 1. 要件適合確認結果

pbi-input.md の "First-slice decisions" に対する、S1 時点の判定。

| 受入基準 | 判定 | 根拠 |
|---|---|---|
| required の deterministic FAIL + repairable の FailureRecord → repair | PASS | DV-02、DD-01、DP-07 |
| model の PASS は deterministic の FAIL を上書きしない | PASS | DV-03 |
| 同じ失敗で、artifact・evidence・blocker に進みが無い → stop / HUMAN_ESCALATED / NO_PROGRESS（DENIED があれば BLOCKED） | PASS | DD-04、DD-05、DP-23 |
| 新しい deterministic PASS + 収束した PR → stop / MERGE_READY | PASS | DP-01、DP-02、DP-03 |
| unavailable / inconclusive は MERGE_READY にならない | PASS | DP-04〜DP-06 |
| Decision が実際の Delivery で使われる | 未完了 | 呼び出し元が無い。ratchet は S4、delivery は #1395 S4 |

**総合**: 条件付き PASS（S1 の範囲）。残る条件は、settings の適用（`doctor --check-settings` が FAIL）と、PR の CI での実行。詳細は [s1-v1.md](evidence/verification/s1-v1.md)。

## 2. 既知課題一覧

| 課題 | Severity | 状態 | 後のスライスか |
|---|---|---|---|
| R-174: P-1 は `failure_ref` の集合だけを比べる。写し間違いで fingerprint が変わると、NO_PROGRESS が repair になる | minor | open。直すには承認済みの P-1 を変えるので、Human の判断が要る | 計画の改訂 |
| I-11 の byte 検査が無い | 計画どおり | open | S2（#1623-b） |
| R-181 / R-182 / R-187 / R-188: 直接の構築や不正な型の扱いの隙間 | info | accepted。accepted event からは起きない | No |
| R-184: TA-102 は `def` だけを見る | info | accepted。以前からの範囲 | No |
| R-185: `tests/test_certification_shadow_spec.py` のコメントが古い | info | open。S1 で変えてよいのは docstring だけ | Yes |
| R-189: `FORCE_COLOR=1` で TA-1393 と TA-118 が偽の FAIL になる | info | open | Yes |
| macOS の `mktemp` で ta-100 / ta-101 が `run-tests.sh` を途中で終わらせる | minor | open。main にもある | 別 Issue |

Critical の課題は無い。

## 3. V2 候補

| 候補 | 理由 | 優先度 | 関連 |
|---|---|---|---|
| S2: byte 検査 | S1 の範囲外 | High | #1623 |
| S3: event draft adapter | S1 の範囲外 | High | #1393 |
| S4: ratchet の移行（I4 のレビューと Human の独立した確認が要る） | S1 の範囲外 | High | #1393 |
| Certification の Mode B | owner の seam はできたが、実行時の呼び出し元が無い | Medium | #1467 |

## 4. 妥協点

| 選択した実装 | 諦めた代替案 | 理由 |
|---|---|---|
| R-174 を直さず記録する | P-1 で fingerprint も比べる | 承認済みの判定規則が変わる。plan の Stop Condition に当たる |
| 到達しない手順 8 を残す | 消す | 計画の手順 1〜8 と 1 対 1 にし、規則が変わったときに停止へ倒す |

計画に明記の無い、厳しくする側の検査が 5 つある（R-183 / R-186）: `evidence_refs` の型、`observed_seq >= 1`、Decision の stop reason の語彙、空の `verifier_id` の拒否、blocker の要素を空でない文字列に限ること。

## 5. 引き継ぎ文書

### 概要

`scripts/ai-loop-v2/decision_engine.py` に、I/O の無い Decision Engine を追加した。`make_*` で値を作り、`make_decision_input` で全規則を検査し、`decide` が Decision を返す。呼び出し元はまだ無く、実行時の挙動は変わらない。TA-102 は、`artifact_verdicts` の定義をこのファイルだけに許す。

### 触れないでほしいファイル

- `scripts/ai-loop-v2/decision_core.py`: `delivery_runtime.py` と `ratchet.py` がまだ使っている
- plan.md: 変えると C-3 の `plan_hash` と一致しなくなる

### 次に手を入れるなら

- S2（byte 検査）と S3（adapter）。テストは `test_decision_engine.py` に足す
- 呼び出し側は、stream にある result・FailureRecord・policy verdict を漏れなく渡す。渡し忘れは、この core では見つからない
- #1395 への申し送り（R-190）: `verifier_id`・id・fingerprint・`repairability` / `result`・`evidence_refs` の形を、記録する前に保証する。#1391 が受理しても core が拒否する値があり、1 件でも記録されると、それを渡す入力はすべて `DecisionInputError` になる
- S1 を戻すときは、先に S2〜S4 を戻す（R-133）

### 参照リンク

- [plan.md](plan.md) / [test-cases.md](test-cases.md) / [status.md](status.md)
- 着手前の照合: [s1-preflight.md](evidence/verification/s1-preflight.md)
- レビュー: [review-external.md](review-external.md) の「S1 の実装レビュー」

## 6. テスト結果サマリ

| レイヤー | 件数 | PASS | FAIL / SKIP | カバレッジ |
|---|---|---|---|---|
| Unit（`test_decision_engine.py`） | 76 テスト（S1 の 152 ケースのうち 150） | 76 | 0 | 測定していない |
| 変異注入 | 158 | 158 検出 | 0 | — |
| Integration（全件テスト） | 125 ファイル | 125 | 0（環境による SKIP は既存のもの） | — |
| E2E | 0 | — | — | 呼び出し元が無いので対象外 |

CI（Linux）での実行は未確認。
