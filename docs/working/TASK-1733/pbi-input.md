# PBI INPUT PACKAGE: TASK-1733

> Issue: [#1733](https://github.com/s977043/PlanGate/issues/1733)（提案 A・B・C・E）。作成: AI（Issue 本文と 2026-12-18 の追記コメントから）。

## Context / Why

`ai-loop-cycle` を 1 件の実タスクに使ったところ、次の 3 つが起きた。原因は運用者の注意ではなく仕組みの側にある。

1. PR 作成前に必須の rubric grader と強化セルフレビューを飛ばした。手順が Step 5.5 と runbook §2 (5b)(6) にあり、止める関門が無い
2. lite 4 軸のうち 3 軸と `gates.c1` は値だけの申告で、根拠が無くても `AUTO_APPROVED` になる。公開挙動を変える変更を、maker が `no_new_design: true` と決めて通した
3. W チェックに maker が要約した検証結果を渡し、レビュアーは再実行しなかった

## What

### In scope

- **A**: PR 作成前チェックの手順化と、それを機械で判定する `pre_pr_check.py`
- **B**: 申告値の根拠（`declarations`）を必須にし、欠けたら `AUTO_APPROVED` にしない
- **C**: W チェックの委託定型に独立性の条件を足す
- **E**: run 開始時に `MERGE_READY` までの TODO を出す

### Out of scope

- **D**（AI によるマージ）。merge は Human-owned のまま変えない
- `bin/plangate`・`schemas/`・hook・`.claude/commands/` などの HO パス
- V2 runtime（`scripts/ai-loop-v2/**`）と `delivery.py` の判定
- 根拠の内容が正しいかの機械判定（形式と実在だけを見る）

## 受入基準

- **AC-1（E）**: スキルの冒頭（Step 0 より前）に、Step 0 から `MERGE_READY` までの TODO があり、grader と強化セルフレビューが PR 作成より前に並ぶ
- **AC-2（A 手順）**: grader（Step 5.5）の後に「PR 作成前チェック」があり、Step 5 の exit 0 の手順からも案内され、全項目が済むまで PR を作らないと書かれている。rubric と (6) の定義は複製しない
- **AC-3（C）**: Model A / B の委託定型（C / D にも適用）に「maker の検証結果の要約を渡さない」「主張は自分で再実行する」「再実行しなかった主張は未検証と書く」がある。3 行 raw の出力形式は変えない
- **AC-4（B）**: `declarations` が無い・形が不正・`sensitive_change` が `false` でない入力は `AUTO_APPROVED` にならず `HUMAN_ESCALATED` になり、理由が 1 行で出る
- **AC-5（B 安全側）**: AC-4 で変わるのは `AUTO_APPROVED` → `HUMAN_ESCALATED` だけ。従来 `HUMAN_ESCALATED` / `BLOCKED` だった入力の裁定と理由は変わらない
- **AC-6（A 機械）**: `pre_pr_check.py` は、`AUTO_APPROVED` の record・対象 SHA と base の一致・実差分が裁定時の `changed_files` に収まること（運用記録を除く）・HEAD を指す grader pass とセルフレビュー PASS の証跡・根拠ファイルの実在がそろったときだけ exit 0 を返す。飛ばし忘れと取り違えの検出が目的で、偽造は対象外と明記する。A の機械化は含める（Human 決定 2026-12-22）
- **AC-7（残す点）**: arbiter の決定論、record の JSON 出力、`python3` と `git` だけで 1 サイクル回ることを維持する
- **AC-8（配布）**: plugin 同梱物と `.codex/skills/` に変更が反映され、CI の drift-check が通る

## Notes from Refinement

- 「残してほしい点」（決定論・record・CLI なし）は、利用者の要望として AC-7 に入れた
- Issue の `confirmed_by_human` は、AI が書けてしまうため**裁定を緩める条件には使わない**（plan の「Issue から変える点」）
- V1 の ai-loop は freeze 中。例外は Human が C-3 で裁定する（`docs/ai/ai-loop-v2/phase0-migration.md` §2）

## Estimation Evidence

- **Risks**: 既存の入力は `declarations` が無いため、更新後は必ず escalate する / 判定基盤の変更なので ai-loop 自身では回せない（`rollout-policy.md` の carve-out）
- **Unknowns**: freeze 例外と認められるか（Q-1）
- **Assumptions**: フィードバックは 1 件の PR に基づく。効果の大きさは測っていない
