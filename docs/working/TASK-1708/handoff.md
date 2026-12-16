---
task_id: TASK-1708
artifact_type: handoff
schema_version: 1
status: final
issued_at: 2026-12-15
issued_at_commit: 58efc4d1
author: qa-reviewer
v1_release: ""
---

# Handoff: TASK-1708

## メタ情報

```yaml
task: TASK-1708
related_issue: https://github.com/s977043/plangate/issues/1708
author: qa-reviewer
issued_at: 2026-12-15
issued_at_commit: 58efc4d1   # 本 handoff を含む実装 commit の親。測定値はこの SHA + 作業ツリー差分時点
v1_release: ""
```

## 1. 要件適合確認結果

| 受入基準 | 判定 | 根拠 / コメント |
|---------|------|---------------|
| AC-1 空の Unreleased で止まり CHANGELOG.md を書き換えない | PASS | ta-124 TC-01（rc=1・CHANGELOG.md 不変） |
| AC-2 空白行だけでも止まる | PASS | ta-124 TC-02 |
| AC-3 中身ありは v 節を作る | PASS | ta-124 TC-03（`## v9.9.9 - ` 直下に `- new`） |
| AC-4 変更前コードでテストが FAIL | PASS | 変更前で TC-01 FAIL（`M CHANGELOG.md`）を実測（status.md exec 記録） |

**総合**: `4/4 基準 PASS`

## 2. 既知課題一覧

| 課題 | Severity | 状態 | V2 候補か |
|------|---------|------|---------|
| 後続の `## ` 見出しが無い CHANGELOG（初回リリース相当）は中身があっても拒否される（変更前と同じ挙動） | minor | accepted | Yes |
| 見出し末尾に空白がある `## Unreleased ` は一致せず拒否（変更前と同じ） | minor | accepted | No |

## 3. V2 候補

| V2 候補 | 理由 | 推定優先度 | 関連 Issue（あれば） |
|--------|------|----------|-----------------|
| 後続見出しなしでも Unreleased を受理（`\Z` を許す） | 挙動変更になるため今回の scope 外（plan.md §Approach） | Low | — |

## 4. 妥協点

| 選択した実装 | 諦めた代替案 | 理由 |
|------------|-----------|------|
| `^## Unreleased\n(.*?)(?=^## )`（re.M \| re.S） | `\Z` も終端に許す拡張 | 中身ありの正常系の挙動を変えないため |

## 5. 引き継ぎ文書

### 概要

`scripts/release-prep.sh v<VERSION>` の Unreleased 抽出が、空の Unreleased の直後の `## v…` 見出しを本文として取り込み、空判定をすり抜けていた（v 節が 2 つ以上あると再現）。正規表現を「次の `## ` 見出しの手前まで」に変え、空なら既存の assert で rc≠0 になり書き込み前に止まる。回帰テスト `tests/extras/ta-124-release-prep-empty-unreleased.sh` を追加。

### 触れないでほしいファイル

- `tests/extras/ta-124-…` の fixture: v 節を 2 つ置くこと（1 つではバグが再現せずテストが素通りする）

### 次に手を入れるなら

- V2 候補（後続見出しなしの受理）は挙動変更なので別 PBI で

### 参照リンク

- Issue: #1708
- status.md: `docs/working/TASK-1708/status.md`

## 6. テスト結果サマリ

| 実行 | 件数 | PASS | FAIL / SKIP |
|------|------|------|-----------|
| ta-124 standalone | 3 | 3 | 0 |
| ta-117 standalone | 4 | 4 | 0 |
| harness（ta-124 / ta-117 / ta-81 選択、`sh tests/run-tests.sh`） | 55 | 55 | 0 |

doctor `--check-settings`: PASS。CI 結果は PR 上で確認。

## 7. Metrics summary

該当なし
