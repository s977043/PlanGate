# 変更前の裁定（TC-05 の比較元）

- 測定時の HEAD: `14d796e135ca65b6855265abe63ed1a0c73426b7`（`origin/main` = `36889bbf` を取り込み済み）
- `scripts/ai-loop/arbiter.py` の sha256: `58a0dc27f9913984a0bf5345d7661f2fe45bc682ba6849a35a345ceec84175fd`
- `python3 scripts/ai-loop/test_arbiter.py`: `Ran 277 tests` / `OK`
- 代表入力 22 件を `--timestamp` 相当の値で固定して裁定した。`AUTO_APPROVED` は 4 件

比較用スクリプトと record の全文はリポジトリに入れていない。この run のセッションは `PLANGATE_HOOK_TASK` が無く、EH-3 が `.md` 以外の書き込みを止めるため。PR-2 で追加する。

| 入力 | 裁定 | 理由 |
|---|---|---|
| p0_ho_paths_unresolved | `HUMAN_ESCALATED` | priority 0: ho-paths unresolved (fail-closed)。探索パス: nonexistent/ho-paths.md |
| p1_touches_ho | `HUMAN_ESCALATED` | priority 1: boundary=touches-HO（絶対条件・固定）。一致パス: bin/plangate (bin/plangate / HO-core) |
| p1.5_scope_violation | `HUMAN_ESCALATED` | priority 1.5: boundary=clean だが scope_violation（allowed_paths 逸脱パス: docs/other/outside.md） |
| p1.6_production_without_package | `HUMAN_ESCALATED` | priority 1.6: production run だが plan_package が未指定（Plan-first 入口以外からの production run は不可 / AC-1・AC-4） |
| p1.65_source_sha_mismatch | `BLOCKED` | priority 1.65: plan_package 整合検証 NG（plan_package.source_sha (fff9999) と target_sha (abc1234) が不一致（R-011）） |
| p1.7_c1_fail | `HUMAN_ESCALATED` | priority 1.7: plan-quality gate 未充足（c1=FAIL breakdown=pass） |
| p1.7_gates_missing | `HUMAN_ESCALATED` | priority 1.7: plan-quality gate 未充足（gates が dict でない・型: NoneType） |
| p1.9_size_mismatch | `HUMAN_ESCALATED` | priority 1.9: size_ok 申告=true だが実ファイル数 3 が閾値 2 を超過（申告と blast-radius 不一致） |
| p1.95_cost_cap | `HUMAN_ESCALATED` | priority 1.95: run.round_index=3 が run.cost_cap=2 を超過（run 予算超過・単位=round 数） |
| p2_lite_false | `HUMAN_ESCALATED` | priority 2: boundary=clean だが lite=false（低リスク要件未充足） |
| p3_class_merge | `HUMAN_ESCALATED` | priority 3: class=merge（Human-owned 固定） |
| p4_reject_approve | `BLOCKED` | priority 4: verdict=reject-approve（A が設計妥当性で NG、または両者合意で NG） |
| p4_reject_reject | `BLOCKED` | priority 4: verdict=reject-reject（A が設計妥当性で NG、または両者合意で NG） |
| p5_critical | `HUMAN_ESCALATED` | priority 5: verdict=approve-reject, severity=critical（reject_category='security_break'）→ human escalate 固定 |
| p5_major | `HUMAN_ESCALATED` | priority 5: verdict=approve-reject, severity=major（reject_category='public_api'）→ human escalate 固定 |
| p5_minor_cd_missing | `HUMAN_ESCALATED` | priority 5: severity=low だが model_c/model_d のいずれかが欠落 → human escalate（安全側） |
| p5_minor_cd_approve | `AUTO_APPROVED` | priority 5: severity=low, C/D 裁定=approve-approve → AUTO_APPROVED |
| p5_minor_cd_split | `HUMAN_ESCALATED` | priority 5: severity=low, C/D 裁定=approve-reject → HUMAN_ESCALATED |
| p5_minor_cd_reject | `BLOCKED` | priority 5: severity=low, C/D 裁定=reject-reject → BLOCKED |
| p6_approve_approve | `AUTO_APPROVED` | priority 6: verdict=approve-approve（合意） |
| p6_with_run | `AUTO_APPROVED` | priority 6: verdict=approve-approve（合意） |
| p6_production | `AUTO_APPROVED` | priority 6: verdict=approve-approve（合意） |
