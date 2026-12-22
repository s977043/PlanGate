# TASK-1722 INDEX

- 現在フェーズ: PR 作成済（次は C-4 待ち）
- V-1 総合判定: 4/5 PASS・AC-5 WARN（ローカル全件の本 PBI 外 FAIL のため CI で確定。handoff.md §1）
- V-3: R1・R2 とも新クラス 0（Codex 不可・Claude 独立サブエージェントで代替）
- handoff.md 発行済み（issued_at_commit ae0c5d0f）
- Mode: high-risk（承認境界周辺の変更。`lite_eligible=false`、C-3 同期・人間必須）
- Human 決定（2026-12-16「全部推奨案で」）: Q-1 案 A / Q-2 案 A / Q-3 案 S（AC-4 は対応表モデル）
- C-1: 簡易再実行 PASS（軽微 WARN 1: K-4。review-self.md）
- C-2: R1〜R10 実施。R9 で収束、R10（Claude で代替）で R9 是正の有効性を確認し新クラス 0。判定 WARN。R-001〜R-044 反映（review-external.md）
- 次のアクション: Human が PR を C-4 レビュー（todo.md H-3。merge は Human）
- ファイル: pbi-input.md / plan.md / todo.md / test-cases.md / review-self.md / review-external.md / status.md / decision-log.jsonl / handoff.md / evidence/test-runs/
- 変更予定ファイル: docs/ai/ai-loop/ho-paths.md / scripts/ai-loop/test_arbiter.py / tests/extras/ta-125-ho-paths-parity.sh（新規）/ tests/extras/ta-30-install-skills.sh / tests/extras/README.md / plugin 同梱の写し（sync 生成）
