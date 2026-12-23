# I4 evidence: PR-1 の canon 変更

> 要件: [`phase0-migration.md`](../../../../ai/ai-loop-v2/phase0-migration.md) §7「以後の I4 の最低要件」

- `reviewed_at_sha`: `8d8bda06b6bb604dfc8de777440fb534dba6f1f0`
- 対象: `docs/ai/ai-loop-v2/phase0-migration.md` §2 の「実例: #1733」（10 行の追加、削除なし）
- 独立レビュー: I1（作成者と別の context、同じモデル）。critical 0 / major 0 / minor 1。minor は「freeze 例外の明示の確認を PR 本文で名指しして求める」で、PR 本文に反映。経過は [`review-external.md`](../../review-external.md) の R-043〜R-048
- 規定変更かどうか: 未判定。Human が C-4 で決める
- 未充足: Human C-4

## 機械証跡（レビュアーが再実行した出力）

```text
$ git rev-parse HEAD origin/main
8d8bda06b6bb604dfc8de777440fb534dba6f1f0
36889bbf5e4b20491c29ce9cc93643cb63cbd1d9

$ git diff --numstat origin/main...8d8bda06 -- docs/ai/ai-loop-v2/README.md docs/ai/ai-loop-v2/north-star.md docs/ai/ai-loop-v2/phase0-migration.md docs/ai/ai-loop-v2/taxonomy.md docs/ai/ai-loop-v2/harness-manifest.md docs/ai/ai-loop-v2/evaluation-trust-boundary.md docs/ai/ai-loop-v2/artifact-responsibilities.md
10	0	docs/ai/ai-loop-v2/phase0-migration.md

$ git show 8d8bda06:docs/working/TASK-1733/plan.md | shasum -a 256
58efdd24b2e0e4957242baa8fd1bee271dc4b62e19afb93a896be13d6a2542a7  -

$ git show 8d8bda06:docs/working/TASK-1733/approvals/c3.json | grep -E 'plan_hash|c3_status'
  "c3_status": "APPROVED",
  "plan_hash": "sha256:58efdd24b2e0e4957242baa8fd1bee271dc4b62e19afb93a896be13d6a2542a7",

$ for p in approvals/c3.json plan.md status.md; do git cat-file -e "8d8bda06:docs/working/TASK-1733/$p"; echo "$p rc=$?"; done
approvals/c3.json rc=0
plan.md rc=0
status.md rc=0
```

レビュー後に canon 7 本が変わっていないことは、`git diff --stat 8d8bda06 <PR の head> -- docs/ai/ai-loop-v2/` が空であることで確かめる。
