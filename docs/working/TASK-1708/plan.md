# EXECUTION PLAN: TASK-1708

> Issue #1708 / 簡易 plan（light）。入力: [`pbi-input.md`](./pbi-input.md)

## Goal

`scripts/release-prep.sh v<VERSION>` が、空（または空白行だけ）の `## Unreleased` 節で rc≠0 で止まり CHANGELOG.md を書き換えないようにする。中身がある場合の挙動は変えない。

## Mode判定

**モード**: light

**判定根拠**:
- 変更ファイル数: 2（`scripts/release-prep.sh` / `tests/extras/ta-124-release-prep-empty-unreleased.sh`）→ light
- 受入基準数: 4 → standard 相当だが、うち AC-4 はテストの検証方法の規定であり、挙動の AC は 3
- 変更種別: バグ修正（code）→ light
- リスク: 低（リリース準備スクリプトの 1 行。HO パス非該当: `scripts/release-prep.sh` は `scripts/hooks/*.sh` でも `scripts/check-approval-token-write.sh` でもない）→ light
- **最終判定**: light（Issue の分類と一致）。C-3 は Human が発行する（autonomous APPROVE は使わない）

## 変更内容（Approach）

`scripts/release-prep.sh:120` の 1 行を差し替える。

```python
# 変更前
m = re.search(r"## Unreleased\n(.+?)\n## v", s, re.S)
# 変更後
m = re.search(r"^## Unreleased\n(.*?)(?=^## )", s, re.M | re.S)
```

続く `assert m and m.group(1).strip(), ...` と `s.replace(...)` は変えない。`set -eu` 下で python3 が assert で rc≠0 を返すと、以降の version bump / 書き込みに進まない（書き込み `open(p, "w")` は assert より後）。

### 候補の実測（plan 時点 / scratchpad の Python で各パターンを適用）

「accept」= 空判定をすり抜けて v 節を作る（True が誤り、ただし content 系は True が正）。

| 入力 | 変更前 | 候補 `(?=^## )` | 備考 |
|------|-------|----------------|------|
| 空 + v 節 2 つ（`## Unreleased\n\n## v1.1…## v1.0…`） | **True（バグ再現）** | False | 実 CHANGELOG の形。TC-01 |
| 空 + v 節 1 つ | False | False | v 節 1 つでは再現しない → fixture は v 節 2 つ必須 |
| 空白行だけ（`\n  \n`）+ v 節 2 つ | False | False | 変更前でも止まる → TC-02 は回帰固定 |
| 中身あり | True | True | TC-03（positive control） |
| 中身あり・後続 `## ` 見出しなし | False | False | 変更前と同じ（範囲外・既知課題へ） |

結論: 候補は AC-1〜3 を満たし、中身ありの正常系を変えない。`\Z` を許す拡張（後続見出しなしでも受理）は挙動変更になるため採用しない。

## Work Breakdown

| Step | Output | Owner | Risk | 🚩 |
|------|--------|-------|------|----|
| 1. テスト先行: `ta-124` を作り、変更前コードで実行 | テストファイル / TC-01 が FAIL するログ | agent | 低 | 🚩 TC-01 が FAIL（AC-4） |
| 2. `release-prep.sh:120` を差し替え | 1 行の差分 | agent | 低 | |
| 3. テスト再実行・既存 extras 回帰 | TC-01〜03 PASS / ta-117 PASS | agent | 低 | 🚩 全 PASS |

## 確認方法（Testing Strategy）

- 新規 `tests/extras/ta-124-release-prep-empty-unreleased.sh`（ta-117 の型: mktemp の合成 git repo に `release-prep.sh` ほか必要スクリプトを複製し、`release-prep.sh v9.9.9` を実行）
- 判定は「CHANGELOG.md が変わったか」と rc。TC-03 は readiness 検査（`run_checks`）が合成 repo で NOT READY になりうるため、**rc ではなく CHANGELOG に `## v9.9.9` 節ができたこと**で判定する
- AC-4: Step 1 で変更前コードに対して実行し TC-01 の FAIL を記録。TC-02 は変更前でも PASS（上表）であり、変異で FAIL するのは TC-01 である旨を status.md に記録する
- 実行経路: `sh tests/extras/ta-124-….sh`（standalone）と CI が呼ぶ harness 経路（`tests/run-tests.sh` の extras 選択）の両方

## Stop Condition

- TC-01〜03 が PASS、変更前コードで TC-01 が FAIL した記録がある、ta-117 が PASS → exec 完了

## Replan Triggers

- 合成 repo で準備実行が CHANGELOG 書き込み前に別理由で止まる（TC-03 で CHANGELOG 不変）が 1 回でも出たら停止し再計画
- `release-prep.sh` の差分が 1 行（120 行目）を超える必要が出たら停止
- 変更ファイルが 2 を超えたら停止（Mode 再判定）

## Risks & Mitigations

- 中身ありの正常系を拒否する回帰 → TC-03
- テストの素通り（fixture が v 節 1 つでバグを再現しない）→ fixture は v 節 2 つ、変更前 FAIL の実測で担保

## Questions / Unknowns

- 合成 repo で `version_sites.py` / `sync-release-docs.sh` が何を要求するか（TC-03 の準備物）→ Step 1 で実測。CHANGELOG 書き込みは version bump より前なので、TC-03 の判定には影響しない見込み
