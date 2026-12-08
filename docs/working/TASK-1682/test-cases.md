# TASK-1682 TEST CASES

> 2026-12-07 に D-006 / D-007 で全面改訂。旧 TC-01〜09 / TC-E01〜E03（Plugin 配布）は廃止。C-2 R4（R-032〜R-041）を反映。

## 受入基準 → テストケース マッピング

| AC | 内容 | TC |
|---|---|---|
| AC-1 | clone した上流でコマンド 1 つで FAIL → Repair → PASS と NO_PROGRESS 停止の 2 シナリオが実行でき、イベント列全体と outcome が期待どおり | TC-01, TC-02, TC-E05 |
| AC-2 | 暫定 runtime を使う部分が「非正式」と出力・手順書・テンプレートで明示され、非正式の入力境界が機械的に守られる | TC-03, TC-E04 |
| AC-3 | 試用が clone に痕跡を残さない（やめ方 = clone 削除で完結） | TC-04 |
| AC-4 | 手順書の期待出力が実際の出力と一致し、変更前・偽実装では一致しない | TC-05, TC-E01, TC-E05 |
| AC-5 | `feedback` ラベル付き issue で §18 の 3 指標を記入でき、集計クエリで拾える | TC-06 |

## テストケース

| TC | 前提 | 入力 | 期待出力 | 種別 |
|---|---|---|---|---|
| TC-01 | origin/main + 本 PR | `python3 -I -B scripts/ai-loop-v2-preview/try_delivery.py` | rc=0。`[repair-convergence]` のイベント 1〜11 が plan「期待出力」と番号・種別・順序まで一致、`=> outcome=MERGE_READY evidence_status=ready` | 自動（TA-123） |
| TC-02 | 同上 | 同上 | `[no-progress-stop]` のイベント 1〜11 が一致（`progress_assessed` が終端 `decision_made` より前）、`=> outcome=HUMAN_ESCALATED evidence_status=terminal_unready`、`RESULT: OK (2/2 scenarios matched)` | 自動（TA-123） |
| TC-03 | 同上 | 出力・preview-try.md・テンプレート | 出力の 1 行目と最終行、手順書冒頭、テンプレート説明に `NON-AUTHORITATIVE PREVIEW（非正式）`。出力順はバナー → イベント → RESULT → FEEDBACK → バナー | 自動（TA-123、テンプレートは grep） |
| TC-04 | 実行前の `git status --porcelain --ignored --untracked-files=all` を記録 | TC-01 の実行、`--fixture` での正常終了（TC-E05）、および runtime が結果を返した後に照合で落ちる TC-E03（R-050） | いずれの後も clone 全体の同コマンド出力が実行前と同一（`__pycache__`・state / events / lock 無し。R-047 / R-048） | 自動（TA-123） |
| TC-05 | 本 PR | preview-try.md の期待出力ブロックと FEEDBACK URL | TA-123 の照合文字列と同一 | 自動（TA-123） |
| TC-06 | 本 PR | テンプレート yml | `labels` に feedback / ai-loop、タイトル既定値 `[ai-loop-v2-preview] `、Time to Learning（分）・手順外確認の回数と自由記述・repair 回数と停止理由の設問が必須。ファイル名が CLI と手順書の URL と一致。両ラベルが実在 | grep + 手動（gh）。送信・集計は H-3 |

## エッジケース

| TC | 入力 | 期待 |
|---|---|---|
| TC-E01（RED） | try_delivery.py が無い状態で TA-123 | FAIL |
| TC-E02 | `--fixture` に存在しないパス | 非ゼロ終了、`ERROR:` 1 行、スタックトレース無し |
| TC-E03 | 一時ディレクトリの隔離コピーで同梱 repair-convergence の修復後検証 `v3` を `unavailable` に改変し、引数なしで実行（`fail` にすると runtime が FailureRecord 欠落で例外になり照合に届かないことを主管が実測） | runtime は `BLOCKED ['VERIFIER_UNAVAILABLE']` を返す（実測）。CLI は `expected=MERGE_READY actual=BLOCKED` を含む診断行で非ゼロ終了。非ゼロは `if` で捕捉（R-036 / R-042 / R-047） |
| TC-E04 | `--fixture` に (a) `authoritative: true` (b) `kind` 違い (c) `schema_version` 違い (d) 1 イベントだけ harness 参照が違う (e) `run_binding.harness_manifest_ref` だけ違う (f) 終端後に `merge_executed` を足した写し (g) 終端後に通常イベント（`worker_completed`）を足した写し | それぞれ `ERROR:` で非ゼロ終了（R-037 / R-043 / R-044） |
| TC-E05 | (a) fixture 内の `decision_made` の outcome と `expected_projection` を書き換えた写し (b) TC-E03 の `v3=unavailable` の写し を `--fixture` で実行 | (a) 表示は runtime の再計算値（書き換えた値が出ない）(b) 表示が `outcome=BLOCKED` に変わる。固定出力を返す偽実装は (b) で落ちる（R-035 / R-045） |
| TC-E06 | `TMPDIR` を clone 内のディレクトリに向けて実行 | 実行 root が clone 内のため `ERROR:` で非ゼロ終了（R-048） |

## 自動化可否

TC-01〜05 / TC-E01〜E06 は TA-123 で自動化（`tests/run-tests.sh` 経由と standalone `</dev/null` の両方）。TC-06 のラベル実在は gh 依存のため手動。実環境 1 周は todo T-7。
