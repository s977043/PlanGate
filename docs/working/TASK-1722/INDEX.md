# TASK-1722 INDEX

- 現在フェーズ: C-3 待ち
- Mode: high-risk（承認境界周辺の変更。`lite_eligible=false`、C-3 同期・人間必須）
- C-1: WARN（Q-1〜Q-3 が Human 判断待ち。review-self.md）
- C-2: R1〜R3 実施・**未収束**（R-001〜R-019 全件反映。R3 で新クラス 2 件。review-external.md）
- 次のアクション: Human が Q-1〜Q-3 と C-2 継続要否を決め、C-3 を判断する（todo.md H-1 / H-2）
- ファイル: pbi-input.md / plan.md / todo.md / test-cases.md / review-self.md / review-external.md / status.md / decision-log.jsonl
- 変更予定ファイル: docs/ai/ai-loop/ho-paths.md / scripts/ai-loop/test_arbiter.py / plugin 同梱の写し（sync 生成）。Q-2 案 A なら tests/extras/ta-125-ho-paths-parity.sh（新規）・tests/extras/ta-30-install-skills.sh・tests/extras/README.md
