---
task_id: TASK-1733
artifact_type: handoff
schema_version: 1
status: final
issued_at: 2026-12-25
issued_at_commit: 94dc308ca3fc5c739258a07ff5e6a1df65562343
author: qa-reviewer
v1_release: ""
---

# Handoff: TASK-1733

## メタ情報

```yaml
task: TASK-1733
related_issue: https://github.com/s977043/PlanGate/issues/1733
author: qa-reviewer
issued_at: 2026-12-25
issued_at_commit: 94dc308ca3fc5c739258a07ff5e6a1df65562343
v1_release: 未定（PR-3 の merge 待ち）
```

作成したのは実装を担当した AI のセッション。件数は `issued_at_commit` の時点の測定値。

## 1. 要件適合確認結果

| 受入基準 | 判定 | 根拠 |
|---------|------|------|
| AC-1 開始時の TODO | PASS | PR-1（#1775、merge 済み） |
| AC-2 PR 作成前チェックの手順 | PASS | PR-1。PR-3 で機械チェックの実行方法を足した |
| AC-3 W チェックの独立性 | PASS | PR-1 |
| AC-4 根拠の無い申告を承認しない | PASS | PR-2（#1783、merge 済み）。`evidence/verification/pr2.md` |
| AC-5 変わるのは承認 → escalate だけ | PASS | PR-2。22 件の前後比較 |
| AC-6 `pre_pr_check.py` | PASS | TC-06・07・E03・E04。`evidence/verification/pr3.md` |
| AC-7 決定論・record・`python3` と `git` だけ | PASS | TC-08（PR-2）・TC-09 |
| AC-8 配布物への反映 | WARN | 手元の再生成では差分なし。CI の drift-check は PR 作成後に確かめる |

**総合**: 7/8 基準 PASS、1 件 WARN
**WARN の扱い**: CI が緑になるまで C-4 に渡さない。

**settings タスクロック**: worktree の `bin/plangate doctor --check-settings` は FAIL（`.claude/settings.json` が worktree に無い）、主 checkout では PASS（target=user）。TASK-1636 で Human が認めた扱いにならい、主 checkout の PASS を根拠とした。この TASK での可否は C-4 で確認してほしい。

## 2. 既知課題一覧

| 課題 | Severity | 状態 | V2 候補か |
|------|---------|------|---------|
| `pre_pr_check.py` は実行しなければ止まらない。`gh pr create` は塞がない | major | accepted | Yes |
| record と証跡は maker も書けるので、偽造は検出しない。中身の正しさも見ない | major | accepted | No |
| 渡された record が最後の裁定かは分からない | minor | accepted | Yes |
| 裁定の後、証跡より前に TASK 文書を書き換えても、一覧に出すだけで止めない | minor | accepted | No |
| `--base` が PR 先かは確かめない。40 桁の SHA で渡すと、ローカルの枝の SHA でも通る | minor | accepted | No |
| 枝の名前に `+` `#` `@` や日本語があると `--base` に渡せない。追跡枝の SHA を渡す（runbook §2 (6)） | minor | accepted | No |
| `.gitmodules` が作業ツリーに無い、または 1 行に節が 2 つあると、`ignore = all` の submodule の更新が見えない | minor | accepted | No |
| `decision-table.md` §5 の再裁定の説明に、TASK 文書を除くことが無い（R-097） | minor | open | Yes |
| `00_concept.md` §3.4 に、rename の元を見落とす古い差分コマンドと「機械化は未実装」の説明が残る（R-118） | minor | open | Yes |
| base と共通の祖先が無いとき、exit 1 の理由が空になる（R-119） | info | open | Yes |
| `c3-prime-contract.md` などに `@v4` の例示や、`declarations` の無い説明が残る（R-055） | minor | open | Yes |

**Critical 課題の対応**: なし。

## 3. V2 候補

| V2 候補 | 理由 | 推定優先度 | 関連 Issue |
|--------|------|----------|-----------|
| 古くなった文書の更新（R-097・R-118・R-055） | 計画の変更対象の外 | Medium | #1733 |
| PR 作成の直前に自動で実行する仕組み | hook は plugin で配布していない | Medium | — |
| 裁定 record に順番を持たせ、最後の裁定か確かめる | record の形を変える必要がある | Low | — |

## 4. 妥協点

| 選択した実装 | 諦めた代替案 | 理由 |
|------------|-----------|------|
| TASK 文書 4 つは宣言外でも止めず、別の一覧に出す | 止めて、4 文書を先に base へ merge しておく | 実装と同じ PR に入れる run が実際にある（R-013・R-080）。経緯は `status.md` |
| 除外の対象を拡張子の一覧で決める | 保存先のファイルをすべて除く | 保存先に置いたスクリプトの変更を見落とさないため |
| `core.quotePath=true` にして自分で戻す | 計画の `false` | 端末の文字コードによって日本語名が一致しなくなる（R-085） |
| `arbiter.py` の定数を写し、一致をテストで確かめる | `arbiter` を import する | import を `gh_exec` だけに限る TC-09 に合わせる（R-104） |

## 5. 引き継ぎ文書

### 概要

ai-loop（V1）で、必須手順の飛ばし・根拠の無い申告・maker の要約に頼った W チェックを減らす 3 本の PR。PR-1（手順）と PR-2（`declarations`）は merge 済み。PR-3 は、裁定 record・grader・強化セルフレビューの証跡と、実際の差分がそろっているかを PR 作成前に確かめる `pre_pr_check.py` を足す。PR は #1785。CI の失敗（R-117）の是正後の CI と、C-4 が残っている。

### 触れないでほしいファイル

- `plan.md`: `c3.json` の `plan_hash` が合わなくなる
- `plugin/plangate/`・`.codex/skills/`: 生成物。正本を直して再生成する

### 次に手を入れるなら

- `arbiter.py` の `POLICY_REF` や `DECLARATION_ITEMS` を変えたら、`pre_pr_check.py` の同じ値も直す（テストが知らせる）
- 運用記録や TASK 文書の定義を変えるときは、実装、SKILL.md 2 部の Step 1・Step 2・grader の定型・PR 作成前チェック、runbook §2 (1)(6) を同時に直す。レビューで最も多かったのは、この反映漏れ

### 参照リンク

- Issue: <https://github.com/s977043/PlanGate/issues/1733>
- `plan.md` / `status.md` / `review-external.md` / `evidence/verification/`

## 6. テスト結果サマリ

| レイヤー | 件数 | PASS | FAIL / SKIP | カバレッジ |
|---------|------|------|-----------|----------|
| Unit（`test_pre_pr_check.py`） | 52 | 52 | 0 | 測定なし（変異 76 種はすべて検出） |
| Unit（`test_arbiter.py`） | 288 | 288 | 0 | 測定なし |
| Integration（TA-126、実際の git） | 30 | 30 | 0 | 測定なし |
| E2E（実際の ai-loop の run） | 0 | 0 | 未実施 | — |

**FAIL / SKIP の詳細**: plugin 側の `test_arbiter.py` は skip 1。`tests/run-tests.sh` の全体は CI で確かめる。そのほかの未検証は `evidence/verification/pr3.md`。

## 7. Metrics summary

該当なし（取得していない）。
