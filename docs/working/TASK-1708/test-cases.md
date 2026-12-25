# TEST CASES: TASK-1708

テストファイル: `tests/extras/ta-124-release-prep-empty-unreleased.sh`（mktemp の合成 git repo で `release-prep.sh v9.9.9` を実行）

## AC → TC マッピング

| AC | TC |
|----|----|
| AC-1 空で止まり書き換えない | TC-01 |
| AC-2 空白行だけでも止まる | TC-02 |
| AC-3 中身ありは v 節を作る | TC-03 |
| AC-4 変更前で FAIL | TC-01 を変更前コードで実行（期待: FAIL） |

## テストケース

| ID | 前提（CHANGELOG.md） | 操作 | 期待 | 変更前の期待 | 種別 |
|----|---------------------|------|------|-------------|------|
| TC-01 | `## Unreleased\n\n## v1.1.0 - …\n- b\n\n## v1.0.0 - …\n- a\n`（v 節 2 つ） | `release-prep.sh v9.9.9` | rc≠0 かつ CHANGELOG.md が fixture と同一（`git status --porcelain` に CHANGELOG.md なし） | **FAIL**（`## v9.9.9` 節が作られる） | 回帰 |
| TC-02 | `## Unreleased\n\n  \n\t\n## v1.1.0 …## v1.0.0 …`（空白行だけ・v 節 2 つ） | 同上 | 同上 | PASS（変更前でも止まる。回帰固定） | 回帰 |
| TC-03 | `## Unreleased\n- new\n\n## v1.1.0 …## v1.0.0 …` | 同上 | CHANGELOG.md に `## v9.9.9 - ` 行があり、`- new` がその直下に残る（rc は判定に使わない） | PASS | positive control |

## エッジケース

- 中身あり・後続の `## ` 見出しなし（初回リリース相当）: 変更前後とも拒否。範囲外（plan.md §Approach 表）。テストしない
- 見出し末尾に空白（`## Unreleased `）: 変更前後とも一致せず拒否。範囲外
