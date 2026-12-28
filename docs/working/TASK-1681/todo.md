# TASK-1681 EXECUTION TODO

**モード**: high-risk

## Agent タスク

各行は作業単位の定義。ケース・ファイル・OS・変異ごとに1チェック（能動作業2〜5分、実行待ち別）。各単位直後に evidence/run/<Step>-<ID>.md に結果を残し、全単位成立時のみ該当行をチェックする。失敗・未実行は未チェックで停止し原因を記録。ID はケース番号、単一作業は all、OS 別は OS 名を付加。全行 Owner: agent。作業は使い捨て clean checkout の root。F=tests/extras/ta-126-plugin-c3-entry.sh を設定。追加するテストの standalone 契約は引数なし、sh "$F" </dev/null。期待違反 rc=1、正常0、skip 3。既知 FAIL は別記し、期待を変更しない。

- [ ] T-01: git rev-parse HEAD と git ls-files 'tests/extras/ta-126-*' を確認。基準 SHA と採用 main の差分、open PR、CLI/verifier の有無を preflight.md に記録。番号衝突0、未解決の契約変更0。
  - depends_on: H-01
  - rollback: 不要（読取）

- [ ] T-02: F に L01〜12、P01〜12、D04 を1件ずつ追加。sh -n "$F" は0。standalone の全ケース結果を保存し L04/P01 成立、#1646 のみ別集計。L08〜11 の拒否漏れは #1646 側で解消後に再実行し、T-01 から再照合し全件0まで T-03 へ進まない。その他の不一致も停止。
  - depends_on: T-01
  - rollback: F の該当差分を撤回

- [ ] T-03: F に R01〜18 を1件ずつ追加。旧版で standalone の R02 が意図した違反で失敗し R03 は成功。環境エラー、正例欠測、timeout は RED 不成立。
  - depends_on: T-02
  - rollback: F の該当差分を撤回

- [ ] T-04: plan の HO 2ファイル向け patches/entry.patch を提案し git apply --check docs/working/TASK-1681/patches/entry.patch が0。plugin/plangate/README.md は D01、.agents/skills/ai-dev-exec/SKILL.md は R04〜06 と不一致の節だけを対象に1ファイルずつ確認。git diff --check が0。
  - depends_on: T-03
  - rollback: 提案と自分の文書差分のみ撤回

- [ ] T-05a: 隔離コピーで sh scripts/sync-plugin-plangate.sh が0。plugin/plangate の許可外差分0を確認。同期結果を一時 index に stage し再同期、git diff --exit-code -- plugin/plangate が0。D01〜03 を個別照合。
  - depends_on: H-02
  - rollback: 隔離コピーのみ破棄

- [ ] T-05b: macOS / Linux 別に sh、bash、dash で F を stdin 遮断で実行。PG_EXTRAS_INCLUDE=ta-126-plugin-c3-entry.sh PG_EXTRAS_EXCLUDE= sh tests/run-tests.sh も実行。R02 拒否・R03 許可、未実行0、全て0。#1646 残存時は出荷保留。
  - depends_on: T-05a
  - rollback: 隔離コピーのみ破棄

- [ ] T-05c: M01〜08 を各1変異ずつ注入し standalone を再実行。指定検査の違反で1、正例維持、復元後0を各回確認。
  - depends_on: T-05b
  - rollback: 変異コピーのみ破棄

- [ ] T-05d: 両 OS で PG_EXTRAS_INCLUDE= PG_EXTRAS_EXCLUDE= sh tests/run-tests.sh が0。TA-25/26/55/111/112/126 が実行され skip なし。
  - depends_on: T-05b
  - rollback: 隔離コピーのみ破棄

- [ ] T-05e: evidence/run/ で OS・版・ケース別に照合。2 shard の共通 base は同一条件で1回だけ集計。欠測0、kill 8/8。
  - depends_on: T-05c、T-05d
  - rollback: 集計の誤記は追記訂正

- [ ] T-06: summary.md に AC 別結果と残課題、status.md、current-state.md、INDEX.md に同じ判定を1ファイルずつ反映。git diff --check が0。
  - depends_on: T-05e、H-03
  - rollback: 誤記は追記訂正

## Human タスク

- [ ] H-01: 正式 C-1/C-2 後に計画の C-3 判断、承認 record 発行。
  - Owner: human
  - depends_on: C-1、独立 C-2、正規化、簡易 C-1、Q1〜5 の判断
  - files: approvals/c3.json
  - rollback: 不要（判断のみ）
- [ ] H-02: HO patch を確認して適用。
  - Owner: human
  - depends_on: T-04
  - files: .claude/commands/ai-dev-workflow.md、.claude/agents/workflow-conductor.md
  - rollback: Human が適用差分の逆 patch を確認して戻す
- [ ] H-03: macOS / Claude Code 実モデル E2E の環境・費用を確認し test-cases.md「検証の層」の10ケース各5回を実行。未実施分と対応 AC は未検証。
  - Owner: human
  - depends_on: T-05e
  - files: 使い捨て repo のみ
  - rollback: 一時 repo を破棄
- [ ] H-04: 実装 PR の C-4 判断。
  - Owner: human
  - depends_on: T-06
  - files: GitHub PR
  - rollback: 不要（判断のみ）

## 依存関係

H-01 → T-01〜04 → H-02 → T-05a〜e → H-03 → T-06 → H-04。plan-only PR は実装開始や C-3 の代替ではない。L-0 / V-1〜V-4 は既存 workflow に委ねる。
