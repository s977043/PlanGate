---
task_id: TASK-1623
artifact_type: handoff
schema_version: 1
status: final
issued_at: 2026-12-04
issued_at_commit: 6378f57def1c2b693ef90dec5a02f20aa874f757
author: qa-reviewer
v1_release: ""
---

# TASK-1623 Handoff（前半 #1623-a）

> 対象は前半（#1623-a）のみ。**#1623 は後半（#1623-b、AC-2）待ちで Open のまま**。
> 本文の SHA・件数は `issued_at_commit`（`origin/main` = `6378f57d`）時点の測定値。根拠は plan.md / review-external.md / evidence / status.md からの転記で、新しい判断は含まない。

## メタ情報

```yaml
task: TASK-1623
related_issue: https://github.com/s977043/PlanGate/issues/1623
author: qa-reviewer
issued_at: 2026-12-04
issued_at_commit: 6378f57def1c2b693ef90dec5a02f20aa874f757
v1_release: 841b23fa1383434bce5a2bc5977d00e95bafafce  # #1669 squash merge
```

## 1. 要件適合確認結果

| 受入基準 | 判定 | 根拠 / コメント |
|---------|------|---------------|
| AC-1 最悪ケース event の組み立てと byte 計算が fixture テストで再現できる | PASS（前半範囲） | 数値の自己再現まで（plan「AC の前半/後半割当」、R-028）。TA-118 7 件 PASS（`evidence/mc2b-ci.txt`）。構造の出典 `6756a597` は MC-2a の Human 突き合わせで束縛（C-3 時点 `evidence/mc2a-c3.txt`、C-4 時点 `evidence/mc2a-c4.txt` / H-03b）。`validate_event` 通過は H-1391-6（#1667 で証跡あり、#1391 投稿参照） |
| AC-1a 3 定数の導出根拠が残る | PASS | `limits.py` に 3 定数と導出根拠。上限 27,042 bytes = 入力由来 26,259 + 固定 268 + envelope 515（status.md「T-08 の完了と T-09 自己レビューでの是正」） |
| AC-1b escape・最大桁・任意 field を含む | PASS | outcome・artifact 有無の 7 組 × 配分 257 通り、計 1,799 event をローカル測定（status.md「T-05d と追加の算定検証」） |
| AC-2 I-11 が上限超過の入力を `DecisionInputError` にする | **未達（後半待ち）** | 前半では合格と記載しない（plan Stop Condition）。#1623-b で #1393 core と同時かその直後 |
| AC-2a 上限ちょうどは受理 | **未達（後半待ち）** | 同上 |
| AC-3 #1392 reserve が同じ定数を参照できる | PASS（契約 fixture まで） | `TERMINAL_RESERVE` は fixture 内の契約値（R-007）。#1392 store 本体の配線は #1392 |
| AC-4 ta-118 が skip / expected failure / `Ran 0 tests` / rc≠0 を FAIL にする | PASS | 行頭固定の正規表現で要約行を判定（R-027）。T-09 R3 で 12 入力を検証（status.md）。CI で skip 0・expected failures 0（`evidence/mc2b-ci.txt`） |
| AC-5 V2 構造が tree にあるとき写像検査は FAIL し実 validator 照合へ | 移管（D-3） | #1391 後半（H-1391-4 / H-1391-6） |

**総合**: 前半割当の 5 基準（AC-1 / AC-1a / AC-1b / AC-3 / AC-4）PASS。AC-2 / AC-2a は未達（後半待ち）、AC-5 は D-3 で #1391 へ移管。
**FAIL / WARN の扱い**: AC-2 未達は D-1（案 B、前半/後半分割）による計画どおりの状態。**後半マージまで byte 上限は I-11 で強制されていない**（MC-1 / R-006）。

## 2. 既知課題一覧

| 課題 | Severity | 状態 | V2 候補か |
|------|---------|------|---------|
| byte 上限が I-11 で強制されていない（AC-2 未達） | major | open（#1623-b） | No（本 TASK 後半） |
| H-03c: 実際の投稿文は `evidence/mc4-draft.md` の文案（未チェックのチェックリスト）ではなく完了報告の形。Human は投稿文面を投稿前に名指しで承認したと回答（2026-12-04） | minor | accepted（status.md「H-03c の記録」） | No |
| Human 確認（H-03b / H-03c / H-04）の記録が merge 後の 2026-12-04 になった | minor | accepted | No |

**Critical 課題の対応**: 該当なし。

### 残存脅威モデル（plan.md から転記、R-013 / D-3 で更新）

- 守るもの: 定数と最悪ケース fixture の byte 数の整合（fixture テスト）、テストの skip による未実行（AC-4）
- 守らないもの:
  - 前半マージ〜#1391 後半の間、`6756a597` と前半 fixture の構造ズレは CI で検出されない。保証の主体は MC-2a の Human 突き合わせ（C-3・前半 C-4 の 2 回）と、#1391 後半の実照合（H-1391-1 / H-1391-6）
  - ta-118 の `skipped=` 判定は、テストの未収集・削除・改名による未実行を検出しない（R-016 / R-021。C-4 レビューと #1391 後半 H-1391-5 が主体）
  - ta-118 の判定は、テスト内の早期 return・トートロジー assert による実質未検査を検出しない（R-027。C-4 レビューと WB6 の mutation が主体）
  - 前半の AC-1 は数値の自己再現であり、fixture の構造が `6756a597` と一致することは CI で保証しない（R-028。MC-2a と H-1391-1 / H-1391-6 が主体）
  - 前半マージ後も byte 上限は I-11 で強制されていない（MC-1、後半が主体）
  - 正本 `c4-preconditions.md` の文面ハッシュ照合は手順であり CI で強制しない（R-035）
  - MC-2a の C-4 時点の照合は `git diff --name-only` のパス判定であり、`docs/working/TASK-1623/` 配下の非 evidence の変更は区別しない（R-033。C-4 レビューが主体）
- 本検査は多層防御の 1 層。完全性は主張しない（C-2 は R2:4 / R3:3 / R4:1 / R5:1 / R6:0 で収束、T-09 は R2→R3 で 1→0）

## 3. V2 候補

| V2 候補 | 理由 | 推定優先度 | 関連 Issue（あれば） |
|--------|------|----------|-----------------|
| #1623-b: I-11 byte 検査（AC-2 / AC-2a）、`make_decision_input` で超過を `DecisionInputError` | D-1 で後半へ分割。#1393 core が main に無い | High | #1623 / #1393 |
| #1392 store 本体の terminal reserve 配線 | 前半は契約 fixture まで（R-007） | High | #1392 |
| RT-8: 後半で I-11 の数え方が Q-2 確定値と食い違えば前半の定数を測り直す | 後半向け予約 | Medium | #1623 |

## 4. 妥協点

| 選択した実装 | 諦めた代替案 | 理由 |
|------------|-----------|------|
| 案 B: 前半（定数・fixture）を先行 merge、後半で I-11 接続（D-1） | 案 A（#1393 最小入口の先行）/ 案 C（H-10 見直し）/ 案 D（fixture で AC-2 合格扱い） | AC 文面を変えず critical path を最短で解除。A は #1393 に波及、C は skip 持ち越し、D は不採用（plan Q-1） |
| 前半からズレ検出・番兵を外す（D-3） | 前半に定義行 sha256 照合・番兵を置く | C-2 で新回避クラスが収束せず（R2:4, R3:3）、main に無い構造を main で照合する設計自体を変更 |
| 構造の出典は Human 突き合わせ（MC-2a）で束縛 | CI での構造照合 | 構造が main に無いため。実照合は #1391 後半（H-1391-1 / H-1391-6） |

## 5. 引き継ぎ文書

### 概要

#1623-a は #1669（`841b23fa`、2026-11-28T23:15:42Z、s977043）で merge 済み。`limits.py` に byte 系 3 定数（`MAX_DECISION_EVENT_BYTES` / `DECISION_FIXED_OVERHEAD` / `ENVELOPE_OVERHEAD`、上限 27,042 bytes）、outcome 別の最悪ケース fixture、#1392 reserve 契約 fixture、TA-118 の未実行検知が入った。C-4 は Human が 2026-12-04 に「#1669 の merge を C-4 APPROVE として記録する」と回答（H-04）。

**AC-2 は未達で後半待ち。後半マージまで byte 上限は I-11 で強制されていない。** #1623 は Open のまま（PR 本文は `Refs #1623` のみ = MC-1）。

### #1391 への引き継ぎ事項 H-1391-1〜6（plan.md から転記。正本は `3a7373f0`:`docs/working/TASK-1391/c4-preconditions.md`、文面 SHA-256 `ba4a1f169180801c42539f7da78fa5859937eff804b1515ea2fbda54b6a6704b`）

| ID | 1 行要約（正本ではない） |
|---|---|
| H-1391-1 | #1391 後半で前半 fixture の構造を実 `run_event` validator と照合する検査を新設 |
| H-1391-2 | H-1391-1 の検査が #1391 PR の CI で実行・PASS したことを evidence 化 |
| H-1391-3 | 監視対象定義行が `6756a597` から変わったら fixture と定数を測り直してからマージ |
| H-1391-4 | 番兵を設けるなら判定条件が main で偽になることを実測し 3 値判定 |
| H-1391-5 | 実照合テストの未実行検出（固定リストの扱い） |
| H-1391-6 | 前半の最悪ケース event が実 `validate_event` を通り byte 数が同値 |

### MC-4 投稿（T-12）

- URL: https://github.com/s977043/PlanGate/issues/1391#issuecomment-7304523649 （2026-12-01T07:49:26Z）
- 投稿文は H-1391-1〜6 が #1667（main `2ac20bc5`）で満たされたことを報告する完了報告の形。`evidence/mc4-draft.md` の文案とは異なる。Human は投稿前に文面を名指しで承認したと回答（H-03c、status.md）
- 本 URL は #1623-b の C-3 前提（H-05）

### 触れないでほしいファイル

- `scripts/ai-loop-v2/fixtures/decision_event_worst_case.py`: 定数と byte 数の整合の根拠。変えるなら定数を測り直す（RT-9 / H-1391-3）
- `docs/working/TASK-1623/evidence/`: MC-2a / MC-2b の証跡。H-03b の照合対象

### 次に手を入れるなら

- #1623-b を #1393 core の plan 側で計画し、別 C-3 を取る。C-3 条件は MC-4 投稿 URL と H-1391-1〜6 すべての evidence（H-05）
- 避けるべきこと: 暫定 core / fixture 模擬で AC-2 を合格扱いにする（plan Stop Condition / 案 D 不採用）

### 参照リンク

- 親 Issue: https://github.com/s977043/PlanGate/issues/1623
- plan.md / review-external.md / status.md: `docs/working/TASK-1623/`
- 計画 PR: https://github.com/s977043/PlanGate/pull/1668 / 実装 PR: https://github.com/s977043/PlanGate/pull/1669

## 6. テスト結果サマリ

| レイヤー | 件数 | PASS | FAIL / SKIP | カバレッジ |
|---------|------|------|-----------|----------|
| Unit（TA-118、head `8df59d57` の CI） | 7 | 7 | 0 / 0 | — |
| Unit（TA-118、head `18a9df0b` の CI） | 7 | 7 | 0 / 0 | — |
| Integration | 該当なし（実 validator 照合は #1391 後半） | — | — | — |
| E2E | 該当なし | — | — | — |

- CI: https://github.com/s977043/PlanGate/actions/runs/45992772085/job/140484534229 （`8df59d57`）、https://github.com/s977043/PlanGate/actions/runs/45994162467/job/140489234556 （`18a9df0b`、全 11 チェック PASS。#1669 本文）
- mutation（T-08）: 上限 −1、escape の過少計上、二重計上、skip、expected failure、0 件収集、outcome 1 種欠落、理由の重複を数えない旧算定をすべて検出（status.md）

**FAIL / SKIP の詳細**: なし。

## 7. Metrics summary

該当なし（metrics 未取得）。
