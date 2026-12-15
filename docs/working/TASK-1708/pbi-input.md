# PBI INPUT PACKAGE: TASK-1708

> 出典: Issue [#1708](https://github.com/s977043/plangate/issues/1708)（2026-12-15 v8.26.0 リリース準備で発見）

## Context / Why

`sh scripts/release-prep.sh v<VERSION>` の準備実行は、CHANGELOG.md の `## Unreleased` 節が空なら止まる設計（`assert m.group(1).strip()`）。しかし v8.26.0 の準備では空なのに止まらず、中身の無い `## v8.26.0` 節が作られた（手で補って #1706 で merge 済み）。

原因は `scripts/release-prep.sh:120` の `re.search(r"## Unreleased\n(.+?)\n## v", s, re.S)`。`(.+?)` が 1 文字以上を要求するため、`## Unreleased\n\n## v…` の形では直後の見出しに一致できず、**前リリースの見出しと本文まで**を group(1) に取り込み、空判定をすり抜ける（v 節が 2 つ以上ある実際の CHANGELOG で再現）。

## What（Scope）

- In scope
  - `scripts/release-prep.sh` の準備実行における Unreleased 抽出の正規表現
  - 新規テスト `tests/extras/ta-124-*`
- Out of scope
  - release-prep.sh のほかの検査（`--check` 系、version bump、sync-release-docs）
  - HO パス（`.claude/rules/` / `CLAUDE.md` / `.github/workflows/` 等）

## 受入基準

- AC-1: Unreleased が空（見出しの直後が次の `## ` 見出し）のとき、rc≠0 で止まり CHANGELOG.md を書き換えない
- AC-2: 空白行だけの Unreleased も空として止まる
- AC-3: 中身がある場合は従来どおり v 節を作る
- AC-4: 上記をテストで固定し、変更前のコードで新テストが FAIL することを確かめる

## Notes from Refinement

- 修正方針の候補（Issue 起票時）: 「次の `## ` 見出しの手前まで」を取る `## Unreleased\n(.*?)(?=^## )`（`re.M | re.S`）。plan で妥当性を実測する（plan.md §Approach）。

## Estimation Evidence

- Risks: 正規表現変更で中身ありの正常系を拒否する回帰 → TC-03（positive control）で固定
- Unknowns: 空白行だけの Unreleased を変更前コードが既に止めるか → plan で実測（plan.md §Approach 表）
- Assumptions: テストは ta-117 と同じく mktemp の合成 repo へ release-prep.sh を複製して動かす
