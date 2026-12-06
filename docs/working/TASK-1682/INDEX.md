# TASK-1682 INDEX

- issued_at_commit: base `6378f57d`（測定値はこの SHA 時点）

## チケット概要（1-2文）

ai-loop v2 の P1 範囲（RunEvent / RunEvidence 等）を別スキル `ai-loop-v2-preview` として Plugin に preview 配布する。Issue #1682。

## 現在のフェーズ

BLOCKED（C-2 は R3 まで実施して未収束。Replan Trigger が発火）。C-1 総合判定: WARN、FAIL 0。Mode: high-risk。

## 次のアクション

Human: Q-7（設計モデルの見直し）と P1 範囲の決定、Q-5・Q-6 の回答（status.md「Human 判断待ち」）。決定後に計画本体へ反映し、簡易 C-1 をやり直す。

## ファイルマップ（読み込み優先度）

| L | ファイル |
|---|---|
| L0 | INDEX.md / current-state.md |
| L1 | plan.md / todo.md / test-cases.md / pbi-input.md |
| L1 | review-self.md（C-1） |
| L3 | status.md |

## 変更ファイル一覧（概要）

`scripts/sync-plugin-plangate.sh` / `.agents/skills/ai-loop-v2-preview/**` / `plugin/plangate/skills/ai-loop-v2-preview/**`（生成）/ `plugin/plangate/README.md` / `tests/extras/ta-26-plugin-sync.sh`。HO の CI path filter は Human 適用パッチ案のみ。
