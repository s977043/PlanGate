# TASK-1684 INDEX

- 現在フェーズ: verify（L-0 / V-1〜V-4）
- V-1: WARN（AC-2 / AC-4 PASS、AC-1 WARN、AC-3 / AC-5 未検証。handoff.md §1）
- C-3: APPROVED（approvals/c3.json、2026-12-03 08:37 JST、Human）
- C-1: PASS（Q-1 は 2026-12-03 に案 A で決定・反映済み）
- C-2: R1〜R9 実施・**未収束のまま Human 決定で打ち切り**（2026-12-03）。残る論点は exec の実測で確定。詳細は review-external.md「C-2 の打ち切り」、plan.md「残存脅威モデル」
- 次のアクション（agent）: todo.md T-03〜T-12 の exec（状況は status.md）
- ファイル: pbi-input.md / plan.md（設計 D-1〜D-6）/ todo.md / test-cases.md / review-self.md / review-external.md / status.md
- 変更予定ファイル: tests/run-tests.sh / tests/extras/ta-121-extras-selection.sh（新規）/ tests/extras/ta-61-extra-contract.sh / tests/extras/README.md / evidence/test-yml-matrix.patch（test.yml は Human 適用）
