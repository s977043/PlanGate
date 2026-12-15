# STATUS: TASK-1708

## モード判定

light

## フェーズ履歴

| 日時 | フェーズ | 内容 |
|------|---------|------|
| 2026-12-15 16:45 | plan | pbi-input / plan / todo / test-cases 作成 |
| 2026-12-15 16:55 | C-1 | PASS（Plan 項目のみ） |
| 2026-12-15 16:56 | C-3 待ち | Human の c3.json 発行待ち |
| 2026-12-15 18:50 | exec | C-3 APPROVED（c3.json の plan_hash = plan.md の sha256 を確認）。T-1〜T-5 実施 |
| 2026-12-15 19:01 | verify（L-0 / V-1〜V-4）| V-1 PASS（AC 4/4）。doctor --check-settings PASS |
| 2026-12-15 19:05 | PR 作成済 | handoff 発行・PR 作成 |

## 全体構成

- ブランチ: `fix/release-prep-empty-unreleased`

## exec 記録

- T-1: ta-124 の空きを確認（origin/main に ta-122 / ta-124 なし。ta-122 は open PR #1672 が使用中のため ta-124 を採用）
- T-3（AC-4）: 変更前の `release-prep.sh` で `sh tests/extras/ta-124-release-prep-empty-unreleased.sh` → rc=1。TC-01 FAIL（`M CHANGELOG.md` = v9.9.9 節が作られた）、TC-02 PASS、TC-03 PASS。変異で FAIL するのは TC-01（TC-02 は変更前でも止まる回帰固定。plan どおり）
- T-4: `scripts/release-prep.sh` の 1 行（Unreleased 抽出の正規表現）を plan どおり差し替え
- T-5: ta-124 standalone rc=0（3/3）、ta-117 standalone rc=0（4/4）、harness 経路 `env PG_EXTRAS_INCLUDE="ta-124… ta-117… ta-81…" sh tests/run-tests.sh` rc=0（55 passed, 0 failed）

## 残タスク

- [x] C-3（Human）
- [x] exec T-1〜T-6
- [ ] CI 緑の確認
- [ ] C-4（Human）

## 計画からの変更点

なし（変更ファイル 2 + working context 文書のみ）

## 次回セッション用プロンプト

TASK-1708 の PR の CI 結果とレビューコメントを確認し、C-4 に渡す。
