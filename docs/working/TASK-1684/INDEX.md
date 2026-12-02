# TASK-1684 INDEX

- 現在フェーズ: C-3 待ち
- C-1: WARN（Q-1 の Human 判断待ち 1 件）
- C-2: R1〜R9 実施・**未収束**（R9 で新クラス C16。R7 以降、新クラスは毎回前ラウンドの是正が作った面から出ている）。詳細は review-external.md「R9 収束判定」
- 次のアクション（Human）: H-1 ruleset 確認 / Q-1（AC-3 の数え方）決定 / C-2 を続けるか exec の TDD・変異注入へ検証を移すかの決定 / C-3 判断と c3.json 発行
- ファイル: pbi-input.md / plan.md（設計 D-1〜D-6）/ todo.md / test-cases.md / review-self.md / review-external.md / status.md
- 変更予定ファイル: tests/run-tests.sh / tests/extras/ta-121-extras-selection.sh（新規）/ tests/extras/ta-61-extra-contract.sh / tests/extras/README.md / evidence/test-yml-matrix.patch（test.yml は Human 適用）
