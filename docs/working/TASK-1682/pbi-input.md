# PBI INPUT PACKAGE: ai-loop v2 P1 preview — 上流で試せる最小の縦切り（#1682）

> 作成: AI（2026-12-04）/ 改訂: 2026-12-07（Human 決定 D-006 / D-007 で範囲変更）。出典は Issue #1682、実行計画 `docs/working/_reports/ailoop-v2-delivery-critical-path-2026-10-27.md`「2026-12-02 更新」節、north-star §17 / §18。測定基準は `origin/main` = `b2f63fa0`。

## Context / Why

ai-loop v2 は Delivery first release（north-star §17）に向けて実装中で、#1391〜#1395 は未完了。それでも、イベントの粒度や停止理由の表し方が利用者に通じるかは、正式版の前に聞いておきたい。旧案（Plugin で preview 配布）は C-2 で配布経路の穴が収束せず、P1 の目的に対して過大と判断された（D-007）。

## What（Scope）

### In scope

- 上流 clone で、Verify FAIL → Repair → Verify PASS → MERGE_READY と、NO_PROGRESS による安全停止を、コマンド 1 つで実行できる試用スクリプト（暫定 runtime を使うため「非正式」と明示）
- 試す手順・期待出力・成功確認・やめ方・意見の出し方をまとめた手順書
- `feedback` ラベル付き issue のテンプレート（§18 の指標を記入できる欄つき）
- 上記を検査する extras テスト

### Out of scope

- Plugin 配布（P2 以降）
- 利用者自身のリポジトリで回す経路（暫定 runtime が fixture 専用のため。Q-8）
- `scripts/ai-loop-v2/` の変更、#1391〜#1395 の実装

## 受入基準

1. clone した上流でコマンド 1 つで 2 シナリオが実行でき、期待どおりの outcome になる
2. 暫定 runtime を使う部分が「非正式」と明示される
3. 試用が clone に痕跡を残さない
4. 手順書の期待出力が実際の出力と機械的に一致する
5. `feedback` ラベル付き issue で §18 の指標を記入できる

## Notes from Refinement

- 2026-12-04: Q-1〜Q-4（Plugin 配布前提）を決定 → 2026-12-07 に D-006 / D-007 で置き換え
- 依存 issue は未完了だが、main の暫定実装（`delivery_runtime.run_spec_fixture`）で縦切りが通ることを主管が実走で確認した（plan.md「依存 issue の実測」）

## Estimation Evidence

### Risks

- 暫定 runtime を正式と誤認される
- #1395 で `run_spec_fixture` が移行・変更され、手順が壊れる
- `scripts/ai-loop-v2/__pycache__/` が ignore 対象外で、clone を汚しうる

### Unknowns

- 利用者は fixture の変種実行だけで有意な意見を出せるか（Q-8）
- feedback テンプレートは既定ブランチ反映前は開けない

### Assumptions

- 利用者は Python 3（3.14.7 で実走確認）と git を持つ
- `feedback` / `ai-loop` ラベルは実在する（2026-12-07 に `feedback` を `gh label list` で確認。`ai-loop` は R2-b で確認済み）
