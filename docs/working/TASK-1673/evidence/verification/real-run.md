# TASK-1673 実環境 1 周（plan Step 5 / T-18）

実 `gh`（認証済み）で本 worktree に対して実行。委託文は本タスク自身の委託文（別セッションの scratchpad。`--allow-path` で渡す）。

- worktree: `/Users/user/Documents/GitHub/plangate/.claude/worktrees/plan-1673`（ブランチ `docs/TASK-1673-plan`）
- 委託文: `/private/tmp/claude-502/-Users-user-Documents-GitHub-plangate--claude-worktrees-suspicious-mccarthy-c02a78/ce22014d-3dc0-4c9e-ade8-3e2df7e717ba/scratchpad/exec-1673-prompt.txt`

## Run 1（HEAD `15339133`、`--allow-pr` なし）

```text
$ sh scripts/check-dispatch-preflight.sh --worktree <wt> --branch docs/TASK-1673-plan --task TASK-1673 \
    --prompt-file <prompt> --allow-path <prompt の scratchpad>
[preflight:peer-pr] #1674 docs(TASK-1673): 派遣前 preflight 検査の計画パッケージ
[preflight:outside-path] /Users/user/Documents/GitHub/plangate/.claude/worktrees/plan-1673、ブランチ
rc=1
```

- `peer-pr #1674`: 実 API の `--jq` 出力（`number / title / headRefName / isDraft` の TSV）が解析でき、同 TASK の open PR を検出した（fixture では検証できない部分 / R-013）。#1674 は本タスク自身の PR なので次回は `--allow-pr 1674`
- `outside-path …plan-1673、ブランチ`: **偽陽性**。全角読点の直後に空白が無いと終端せず、許可ルート（worktree）と一致しない 1 トークンになった。fixture の TC-18 は末尾の `、` しか見ておらず検出できなかった型（§7-quater の役割分担どおり）。`、` `。` を終端に加えて是正（commit `503adeeb`、TC-18 に `、and` / `。次` の変種を追加）

## Run 2（是正後・未 commit 時、`--allow-pr 1674`）

```text
[preflight:tracked-dirty] <wt> scripts/check-dispatch-preflight.sh
[preflight:tracked-dirty] <wt> tests/extras/ta-120-dispatch-preflight.sh
rc=1
```

未 commit の是正が tracked 変更として検出された（検査 1 の実環境確認）。outside-path は消えた。

## Run 3（HEAD `503adeeb`、`--allow-pr 1674`）

```text
[preflight:ok]
rc=0
```

## `--help`

`sh scripts/check-dispatch-preflight.sh --help` → rc=0。Usage / 検査 / Output / Exit codes / 残存脅威モデルを表示。

## 未検証

- 実 API で 200 件超・gh 認証切れ・fork PR の挙動は実走していない（fixture の TC-11 / TC-09b のみ）
