---
task_id: TASK-1393
artifact_type: handoff
schema_version: 1
status: draft
issued_at: 2026-12-26
issued_at_commit: 9977de320493b905c94e06dfc22f9be708bca027
author: implementer
v1_release: ""
---

# TASK-1393 Handoff（S2 時点）

> S1 と S2 の引き継ぎ。**S3・S4 は未完了で、#1393 は完了していない。** S1 は PR #1786 で main に merge 済み（`79a03f1f`）。S2 の測定値は `issued_at_commit`、S1 の測定値は `7652a489` の時点のもの。S4 の後に全体の handoff として書き直す。

## メタ情報

```yaml
task: TASK-1393
related_issue: https://github.com/s977043/plangate/issues/1393
author: implementer
issued_at: 2026-12-26
issued_at_commit: 9977de320493b905c94e06dfc22f9be708bca027
v1_release: ""
```

## 1. 要件適合確認結果

pbi-input.md の "First-slice decisions" に対する、S2 時点の判定。S2 は判定の手順を変えない。

| 受入基準 | 判定 | 根拠 |
|---|---|---|
| required の deterministic FAIL + repairable の FailureRecord → repair | PASS | DV-02、DD-01、DP-07 |
| model の PASS は deterministic の FAIL を上書きしない | PASS | DV-03 |
| 同じ失敗で、artifact・evidence・blocker に進みが無い → stop / HUMAN_ESCALATED / NO_PROGRESS（DENIED があれば BLOCKED） | PASS | DD-04、DD-05、DP-23 |
| 新しい deterministic PASS + 収束した PR → stop / MERGE_READY | PASS | DP-01、DP-02、DP-03 |
| unavailable / inconclusive は MERGE_READY にならない | PASS | DP-04〜DP-06 |
| Decision が実際の Delivery で使われる | 未完了 | 呼び出し元が無い。ratchet は S4、delivery は #1395 S4 |

S2 の完了条件（DI-45 の (a)(b)）は PASS。

**総合**: 条件付き PASS（S1・S2 の範囲）。残る条件は、settings の適用（`doctor --check-settings` が FAIL）と、S2 の PR の CI での実行。詳細は [s1-v1.md](evidence/verification/s1-v1.md) と [s2-v1.md](evidence/verification/s2-v1.md)。

## 2. 既知課題一覧

| 課題 | Severity | 状態 | 後のスライスか |
|---|---|---|---|
| R-174: P-1 は `failure_ref` の集合だけを比べる。写し間違いで fingerprint が変わると、NO_PROGRESS が repair になる | minor | open。直すには承認済みの P-1 を変えるので、Human の判断が要る | 計画の改訂 |
| DC-13: 実際の event の byte 数を確かめていない | 計画どおり | open | S3 と一緒に行う |
| R-196: 件数の検査で落ちる入力でも、先に verdict を集計する | minor | accepted。1 件あたり 1 ms 程度の増加 | No |
| R-199 / R-200: Python の整数の桁数の設定を変えると、テストの結果や拒否までの処理が変わる | info | accepted。CI は既定値。本体はどちらの設定でも拒否する | No |
| R-181 / R-182 / R-187 / R-188: 直接の構築や不正な型の扱いの隙間 | info | accepted。accepted event からは起きない | No |
| R-184: TA-102 は `def` だけを見る | info | accepted。以前からの範囲 | No |
| R-185: `tests/test_certification_shadow_spec.py` のコメントが古い | info | open。S1 で変えてよいのは docstring だけ | Yes |
| R-189: `FORCE_COLOR=1` で TA-1393 と TA-118 が偽の FAIL になる | info | open | Yes |
| macOS の `mktemp` で ta-100 / ta-101 が `run-tests.sh` を途中で終わらせる | minor | open。main にもある | 別 Issue |

Critical の課題は無い。

## 3. V2 候補

| 候補 | 理由 | 優先度 | 関連 |
|---|---|---|---|
| S3: event draft adapter と DC-13 | S2 の範囲外 | High | #1393 / #1623 |
| S4: ratchet の移行（I4 のレビューと Human の独立した確認が要る） | S2 の範囲外 | High | #1393 |
| Certification の Mode B | owner の seam はできたが、実行時の呼び出し元が無い | Medium | #1467 |

## 4. 妥協点

| 選択した実装 | 諦めた代替案 | 理由 |
|---|---|---|
| byte 数を `decision_engine.py` の中で計算する | `json` か、`run_event.py` の `canonical_bytes` を import する | 計画に無い import で、import の許可リストを広げることになる。`canonical_bytes` との一致はテストで固定した |
| 文字列にできない長さの seq は、上限を超えたとして拒否する | seq に上限を設ける | seq の上限は計画の規則に無い |
| R-174 を直さず記録する | P-1 で fingerprint も比べる | 承認済みの判定規則が変わる。plan の Stop Condition に当たる |
| 到達しない手順 8 を残す | 消す | 計画の手順 1〜8 と 1 対 1 にし、規則が変わったときに停止へ倒す |

計画に明記の無い、厳しくする側の検査が 5 つある（R-183 / R-186）: `evidence_refs` の型、`observed_seq >= 1`、Decision の stop reason の語彙、空の `verifier_id` の拒否、blocker の要素を空でない文字列に限ること。

## 5. 引き継ぎ文書

### 概要

`scripts/ai-loop-v2/decision_engine.py` に、I/O の無い Decision Engine がある。`make_*` で値を作り、`make_decision_input` で全規則を検査し、`decide` が Decision を返す。S2 は、`decision_made` の event が 27042 byte を超えうる入力を `make_decision_input` で拒否する検査を足した。seq が 4 桁までなら、件数と長さの規則が先に効くので、この検査は発火しない。呼び出し元はまだ無く、実行時の挙動は変わらない。TA-102 は、`artifact_verdicts` の定義をこのファイルだけに許す。

### 触れないでほしいファイル

- `scripts/ai-loop-v2/decision_core.py`: `delivery_runtime.py` と `ratchet.py` がまだ使っている
- plan.md: 変えると C-3 の `plan_hash` と一致しなくなる

### 次に手を入れるなら

- S3（adapter）。テストは `test_decision_engine.py` に足す。`event_size_bound` は検査の左辺を測る関数なので、DC-13 では実際の event を `canonical_bytes` で測る
- `decision_made` の key を増やすときは、`make_decision_input` の byte 検査の key と `limits.py` の定数も一緒に見直す
- 呼び出し側は、stream にある result・FailureRecord・policy verdict を漏れなく渡す。渡し忘れは、この core では見つからない
- #1395 への申し送り（R-190）: `verifier_id`・id・fingerprint・`repairability` / `result`・`evidence_refs` の形を、記録する前に保証する。#1391 が受理しても core が拒否する値があり、1 件でも記録されると、それを渡す入力はすべて `DecisionInputError` になる
- S2 は単独で戻せる（検査だけが外れる）。S1 を戻すときは、先に S2〜S4 を戻す（R-133）

### 参照リンク

- [plan.md](plan.md) / [test-cases.md](test-cases.md) / [status.md](status.md)
- 着手前の照合: [s1-preflight.md](evidence/verification/s1-preflight.md)、[s2-v1.md](evidence/verification/s2-v1.md)
- レビュー: [review-external.md](review-external.md) の「S1 の実装レビュー」「S2 の実装レビュー」

## 6. テスト結果サマリ

| レイヤー | 件数 | PASS | FAIL / SKIP | カバレッジ |
|---|---|---|---|---|
| Unit（`test_decision_engine.py`） | 79 テスト（S1 の 76 と、DI-45 の 3） | 79 | 0 | 測定していない |
| 変異注入 | S1 158、S2 50 | 208 検出 | 0 | — |
| Integration（S1 の全件テスト） | 125 ファイル | 125 | 0（環境による SKIP は既存のもの） | — |
| Integration（S2 で選んだ extras） | 14 ファイル（s2-v1.md の表） | 13 | 1（TA-62 の TC-D がマシンの負荷で時間切れ。CI で確かめる） | — |
| E2E | 0 | — | — | 呼び出し元が無いので対象外 |

S1 は PR #1786 の CI（Linux）で成功した。S2 の全件テストと CI での実行は、まだ行っていない。
