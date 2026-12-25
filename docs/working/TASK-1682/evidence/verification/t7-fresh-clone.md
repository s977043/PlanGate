# T-7 実環境 1 周（新規 clone）

- 実施: 2026-12-09 / 主管
- clone: `git clone https://github.com/s977043/plangate.git`（scratch）→ `git fetch origin docs/TASK-1682-plan` → `git checkout --detach b5b4e5ce64efb4210268df8d074e76d053ac9ca1`
- 実行: `python3 -I -B <clone>/scripts/ai-loop-v2-preview/try_delivery.py`（Python 3.14.7）。cwd は clone の外（手順書は clone 直下での実行。スクリプトは自身の位置から runtime を解決するため cwd に依存しない）
- rc: 0（エラー出力なし）

## 出力

plan.md「利用者が試す手順」の期待出力と全行一致（バナー → 2 シナリオ各 11 イベントと `=>` 行 → `RESULT: OK (2/2 scenarios matched)` → `FEEDBACK:` URL → バナー）。

## 痕跡

`git status --porcelain --ignored --untracked-files=all` は実行前・実行後とも空。

## CI

PR #1690 head `b5b4e5ce` の全チェック pass。`plangate CLI tests (main)` で TA-123 22 件 PASS（`[extras] <<< ta-123-ai-loop-v2-preview-try.sh done in 2s (new failures: 0)`、run 48103273048）。
