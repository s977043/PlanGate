# TASK-1682 INDEX

- issued_at_commit: base `b2f63fa0`（2026-12-07 改訂。測定値はこの SHA 時点）

## チケット概要（1-2文）

上流 clone で ai-loop v2 の Verify FAIL → Repair → PASS（と NO_PROGRESS 停止）をコマンド 1 つで試し、feedback issue で意見を返せる最小の縦切り。Plugin 配布は P2 以降（D-007）。Issue #1682。

## 現在のフェーズ

C-3 待ち。C-2: R5 で収束（新クラスなし）。簡易 C-1 総合判定: WARN（FAIL 0）。Mode: standard。

## 次のアクション

Human: C-3、Q-8・Q-5 の回答。

## ファイルマップ（読み込み優先度）

| L | ファイル |
|---|---|
| L0 | INDEX.md / current-state.md |
| L1 | plan.md / todo.md / test-cases.md / pbi-input.md |
| L1 | review-self.md（C-1） |
| L3 | status.md |

## 変更ファイル一覧（概要）

`scripts/ai-loop-v2-preview/try_delivery.py` / `docs/ai/ai-loop-v2/preview-try.md` / `docs/ai/ai-loop-v2/README.md` / `.github/ISSUE_TEMPLATE/ai-loop-v2-preview-feedback.yml` / `tests/extras/ta-123-ai-loop-v2-preview-try.sh`。すべて非 HO。`ho-patch-sync-paths.md` は P1 不要（P2 の入力）。
