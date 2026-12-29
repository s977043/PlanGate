# PR-2 の検証記録

## TC-05 の比較元（変更前）

- commit: `4dfecc6727f4227fa4ade5bb3af5dd8ba5a4f77f`
- `scripts/ai-loop/arbiter.py` の sha256: `58a0dc27f9913984a0bf5345d7661f2fe45bc682ba6849a35a345ceec84175fd`
- 入力: `tc05_inputs.py` の 22 件（`--timestamp` は `2026-12-25T00:00:00Z` で固定）
- `python3 scripts/ai-loop/test_arbiter.py`: `Ran 277 tests` / `OK`

| 入力 | 終了値 | 裁定 | 理由 |
|---|---|---|---|
| p0_ho_paths_unresolved | 2 | HUMAN_ESCALATED | priority 0: ho-paths unresolved (fail-closed)。探索パス: nonexistent/ho-paths.md |
| p1.5_scope_violation | 2 | HUMAN_ESCALATED | priority 1.5: boundary=clean だが scope_violation（allowed_paths 逸脱パス: docs/other/outside.md） |
| p1.65_source_sha_mismatch | 3 | BLOCKED | priority 1.65: plan_package 整合検証 NG（plan_package.source_sha (fff9999) と target_sha (abc1234) が不一致（R-011）） |
| p1.6_production_without_package | 2 | HUMAN_ESCALATED | priority 1.6: production run だが plan_package が未指定（Plan-first 入口以外からの production run は不可 / AC-1・AC-4） |
| p1.7_c1_fail | 2 | HUMAN_ESCALATED | priority 1.7: plan-quality gate 未充足（c1=FAIL breakdown=pass） |
| p1.7_gates_missing | 2 | HUMAN_ESCALATED | priority 1.7: plan-quality gate 未充足（gates が dict でない・型: NoneType） |
| p1.95_cost_cap | 2 | HUMAN_ESCALATED | priority 1.95: run.round_index=3 が run.cost_cap=2 を超過（run 予算超過・単位=round 数） |
| p1.9_size_mismatch | 2 | HUMAN_ESCALATED | priority 1.9: size_ok 申告=true だが実ファイル数 3 が閾値 2 を超過（申告と blast-radius 不一致） |
| p1_touches_ho | 2 | HUMAN_ESCALATED | priority 1: boundary=touches-HO（絶対条件・固定）。一致パス: bin/plangate (bin/plangate / HO-core) |
| p2_lite_false | 2 | HUMAN_ESCALATED | priority 2: boundary=clean だが lite=false（低リスク要件未充足） |
| p3_class_merge | 2 | HUMAN_ESCALATED | priority 3: class=merge（Human-owned 固定） |
| p4_reject_approve | 3 | BLOCKED | priority 4: verdict=reject-approve（A が設計妥当性で NG、または両者合意で NG） |
| p4_reject_reject | 3 | BLOCKED | priority 4: verdict=reject-reject（A が設計妥当性で NG、または両者合意で NG） |
| p5_critical | 2 | HUMAN_ESCALATED | priority 5: verdict=approve-reject, severity=critical（reject_category='security_break'）→ human escalate 固定 |
| p5_major | 2 | HUMAN_ESCALATED | priority 5: verdict=approve-reject, severity=major（reject_category='public_api'）→ human escalate 固定 |
| p5_minor_cd_approve | 0 | AUTO_APPROVED | priority 5: severity=low, C/D 裁定=approve-approve → AUTO_APPROVED |
| p5_minor_cd_missing | 2 | HUMAN_ESCALATED | priority 5: severity=low だが model_c/model_d のいずれかが欠落 → human escalate（安全側） |
| p5_minor_cd_reject | 3 | BLOCKED | priority 5: severity=low, C/D 裁定=reject-reject → BLOCKED |
| p5_minor_cd_split | 2 | HUMAN_ESCALATED | priority 5: severity=low, C/D 裁定=approve-reject → HUMAN_ESCALATED |
| p6_approve_approve | 0 | AUTO_APPROVED | priority 6: verdict=approve-approve（合意） |
| p6_production | 0 | AUTO_APPROVED | priority 6: verdict=approve-approve（合意） |
| p6_with_run | 0 | AUTO_APPROVED | priority 6: verdict=approve-approve（合意） |

裁定と理由は、PR-1 の `baseline.md` の表と 22 件すべて一致した。

## T-7: 実装前の FAIL

`DeclarationsGateTests` の 8 件（TC-04a〜e・TC-08・TC-E01・TC-E02）を変更前の `arbiter.py`（`4dfecc67`）で
実行すると、8 件すべてが FAIL した。TC-E02 は裁定と理由は変更前でも同じで、
`changed_files` が record に無いために FAIL する。

## 影響を受けた既存テスト（数え直し）

実装だけを入れて fixture を直す前に失敗した既存テストは **43 件**（subTest は親でまとめて 1 件）。

| 区分 | 件数 | 直し方 |
|---|---|---|
| record の全体を照合する characterization | 15 | 期待値に `@v5`・`changed_files`・`declarations` を足した |
| `AUTO_APPROVED` を期待する、または `policy_ref` を見るもの | 28（うち `@v5` だけが原因は 5） | 既定の入力に有効な `declarations` を足した。`@v4` を `@v5` にした |

期待する `decision` と理由は 1 件も変えていない。直した後は `Ran 285 tests` / `OK`。

## TC-05: 前後比較

| 入力 | 結果 |
|---|---|
| `declarations` なし | 変更前に `AUTO_APPROVED` だった 4 件（`p5_minor_cd_approve` / `p6_approve_approve` / `p6_production` / `p6_with_run`）だけが `HUMAN_ESCALATED` になった。残り 18 件は裁定も理由も一致 |
| 有効な `declarations` あり | 22 件とも裁定と理由が一致 |

## 変異確認

判定を 1 つずつ外した写し 25 種で `test_arbiter.py`（ラウンド 2 の是正後の 288 件）を実行し、すべて FAIL した。変異なしの対照は PASS。

| 外したもの | FAIL した新テスト |
|---|---|
| dict でない `declarations` の検査 | TC-04a・b、TC-E01 |
| object でない項目の検査 | TC-04c |
| 文字列以外 / 空白だけの検査、`reason`、`source` | TC-04d |
| 4 項目のそれぞれ | TC-04a〜d |
| `sensitive_change` の検査（全体 / 欠落と `0` / `0` だけ） | TC-04e |
| priority 6 での確認 | TC-04a〜e |
| C/D 合意での確認 | TC-E01 |
| `AUTO_APPROVED` に限る条件 | TC-E02 |
| record の `declarations` / `changed_files` / `@v5` | TC-08 |
| 入力エラーにしない扱い | TC-04a・b、TC-E01・E02 |
| `BLOCKED` を変えない条件 | `test_blocked_is_unchanged_without_declarations` |
| stdout の UTF-8 固定 / サロゲートの扱い | `test_record_is_utf8_regardless_of_stdout_encoding` |
| stdin の UTF-8 固定 / 復号エラーの扱い | `test_stdin_is_utf8_regardless_of_terminal_encoding` |

## 最終の検証

`arbiter.py`・`test_arbiter.py`・`docs/workflows/` は `53feee5d` と `359d18ff` で同じ。

| 検査 | 対象 commit | 終了値 | 結果 |
|---|---|---|---|
| `python3 scripts/ai-loop/test_arbiter.py`（TC-04・08・E01・E02 を含む） | `53feee5d` | 0 | OK |
| TC-05（2 通り） | `53feee5d` | 0 | 上の表と同じ。想定外の変化 0 件 |
| 変異確認 | `53feee5d` と同じ内容 | 0 | 25 種と変更前の版がすべて FAIL、対照は PASS |
| `markdownlint-cli2@0.24.2`（変更した `docs/workflows/` の 3 文書） | `53feee5d` と同じ内容 | 0 | 0 件 |
| TC-10: plugin の再生成 | `359d18ff` | 0 | 差分なし |
| TC-11: plugin 側の `test_arbiter.py` | `359d18ff` | 0 | 288 件 OK（skip 1）。`test_pre_pr_check.py` は PR-3 で作る |
| TC-12: `.codex/skills/` の再生成 | `359d18ff` | 0 | 差分なし |
| extras ta-30・57・125 | `359d18ff` | 0 | 57 passed, 0 failed |
| extras ta-54・60・77 | `359d18ff` | 0 | 52 passed, 0 failed |
| extras ta-70・84・94 | `359d18ff` | 0 | 48 passed, 0 failed |

### 仕上げの修正（R-076〜R-079）の後

`359d18ff` からの変更は文書と記録だけで、`arbiter.py`・`test_arbiter.py` は同じ。対象はすべて `e0792a65`。

| 検査 | 終了値 | 結果 |
|---|---|---|
| `python3 scripts/ai-loop/test_arbiter.py` | 0 | 288 件 OK |
| TC-11: plugin 側の `test_arbiter.py` | 0 | 288 件 OK（skip 1） |
| TC-10: plugin の再生成 | 0 | 差分なし |
| TC-12: `.codex/skills/` の再生成 | 0 | 差分なし |
| extras ta-30 / ta-54 / ta-77（別々に実行。件数は共通の base テスト 14 件を含む） | 0 / 0 / 0 | 25 / 23 / 34 passed、0 failed |
| `markdownlint-cli2@0.24.2`（`docs/workflows/` の 3 文書） | 0 | 0 件 |

TC-05・変異確認と ta-57・60・70・84・94・125 はやり直していない（上の表の commit の結果）。

未検証: `tests/run-tests.sh` の全体と Pages のリンク検査（CI で確かめる）、Windows の実機、別のモデル系列によるレビュー。
