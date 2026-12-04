# TASK-1682 INDEX

- issued_at_commit: base `6378f57d`（測定値はこの SHA 時点）

## チケット概要（1-2文）

ai-loop v2 の P1 範囲（RunEvent / RunEvidence 等）を別スキル `ai-loop-v2-preview` として Plugin に preview 配布する。Issue #1682。

## 現在のフェーズ

C-3 待ち（C-1 総合判定: WARN、FAIL 0）。Mode: high-risk。C-2 は未実施（2 ラウンド以上を予定）。

## 次のアクション

Human: C-3 と Q-1〜Q-4 の回答（plan.md「Human Approval Boundary」）。

## ファイルマップ（読み込み優先度）

| L | ファイル |
|---|---|
| L0 | INDEX.md / current-state.md |
| L1 | plan.md / todo.md / test-cases.md / pbi-input.md |
| L1 | review-self.md（C-1） |
| L3 | status.md |

## 変更ファイル一覧（概要）

`scripts/sync-plugin-plangate.sh` / `.agents/skills/ai-loop-v2-preview/**` / `plugin/plangate/skills/ai-loop-v2-preview/**`（生成）/ `plugin/plangate/README.md` / `tests/extras/ta-26-plugin-sync.sh`。HO の CI path filter は Human 適用パッチ案のみ。
