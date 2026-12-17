# TASK-1722 INDEX

- 現在フェーズ: BLOCKED（C-3 APPROVED 後の exec S-0 で Replan Trigger 該当。詳細は status.md）
- Mode: high-risk（承認境界周辺の変更。`lite_eligible=false`、C-3 同期・人間必須）
- Human 決定（2026-12-16「全部推奨案で」）: Q-1 案 A / Q-2 案 A / Q-3 案 S（AC-4 は対応表モデル）
- C-1: 簡易再実行 PASS（軽微 WARN 1: K-4。review-self.md）
- C-2: R1〜R10 実施。R9 で収束、R10（Claude で代替）で R9 是正の有効性を確認し新クラス 0。判定 WARN。R-001〜R-044 反映（review-external.md）
- 次のアクション: Human が plan.md D-3 の対応表・`KNOWN_GAPS` を含めて C-3 を判断する（todo.md H-2）
- ファイル: pbi-input.md / plan.md / todo.md / test-cases.md / review-self.md / review-external.md / status.md / decision-log.jsonl
- 変更予定ファイル: docs/ai/ai-loop/ho-paths.md / scripts/ai-loop/test_arbiter.py / tests/extras/ta-125-ho-paths-parity.sh（新規）/ tests/extras/ta-30-install-skills.sh / tests/extras/README.md / plugin 同梱の写し（sync 生成）
