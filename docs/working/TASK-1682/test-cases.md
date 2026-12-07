# TASK-1682 TEST CASES

> 2026-12-07 に D-006 / D-007 で全面改訂。旧 TC-01〜09 / TC-E01〜E03（Plugin 配布）は廃止。

## 受入基準 → テストケース マッピング

| AC | 内容 | TC |
|---|---|---|
| AC-1 | clone した上流でコマンド 1 つで FAIL → Repair → PASS と NO_PROGRESS 停止の 2 シナリオが実行でき、期待どおりの outcome になる | TC-01, TC-02 |
| AC-2 | 暫定 runtime を使う部分が「非正式」と出力・手順書・テンプレートで明示される | TC-03 |
| AC-3 | 試用が clone に痕跡を残さない（やめ方 = clone 削除で完結） | TC-04 |
| AC-4 | 手順書の期待出力が実際の出力と一致し、変更前は一致しない | TC-05, TC-E01 |
| AC-5 | `feedback` ラベル付き issue で、§18 の 3 指標を記入できるテンプレートがある | TC-06 |

## テストケース

| TC | 前提 | 入力 | 期待出力 | 種別 |
|---|---|---|---|---|
| TC-01 | origin/main + 本 PR | `python3 -I -B scripts/ai-loop-v2-preview/try_delivery.py` | rc=0、`[repair-convergence]` に `deterministic.tests=fail` → `action=repair` → `deterministic.tests=pass` → `outcome=MERGE_READY`、`evidence_status=ready` | 自動（TA-121） |
| TC-02 | 同上 | 同上 | `[no-progress-stop]` に `outcome=HUMAN_ESCALATED stop=['NO_PROGRESS']`、`terminal_unready`、最終行 `RESULT: OK (2/2 scenarios matched)` | 自動（TA-121） |
| TC-03 | 同上 | 出力・preview-try.md・テンプレート | 出力の 1 行目と末尾、手順書冒頭、テンプレート説明に `NON-AUTHORITATIVE PREVIEW（非正式）` | 自動（TA-121 で出力と手順書、grep でテンプレート） |
| TC-04 | 実行前 porcelain 空 | TC-01 の実行 | 実行後 `git status --porcelain -- scripts/ai-loop-v2 scripts/ai-loop-v2-preview` が空（`__pycache__` 無し） | 自動（TA-121） |
| TC-05 | 本 PR | preview-try.md の期待出力ブロック | TA-121 の照合文字列と同一（手順書と実出力の乖離 0） | 自動（TA-121） |
| TC-06 | 本 PR | テンプレート yml | `labels` に feedback / ai-loop、Time to Learning（分）・手順外確認の回数・repair 回数と停止理由の設問がある。両ラベルが `gh label list` に実在 | 手動 + grep |

## エッジケース

| TC | 入力 | 期待 |
|---|---|---|
| TC-E01（RED） | try_delivery.py が無い状態で TA-121 | FAIL（変更前でも通る期待値ではないことの証拠） |
| TC-E02 | `--fixture` に存在しないパス | 非ゼロ終了、`ERROR:` 1 行、スタックトレース無し |
| TC-E03 | repair-convergence の写しで 2 回目の検証を `fail` に改変し既定照合経路で実行（TA-121 内の一時コピー） | 期待 outcome 不一致で非ゼロ終了（照合が素通りしない） |
| TC-E04 | `--fixture` に `authoritative: true` の写し | 暫定 runtime の拒否を `ERROR:` で表示し非ゼロ終了（非正式の境界が機械的に守られる） |

## 自動化可否

TC-01〜05 / TC-E01〜E04 は TA-121 で自動化。TC-06 のラベル実在は gh 依存のため手動（CI に gh 認証を持ち込まない）。実環境 1 周は todo T-7。
