# TEST CASES: TASK-1732

> TC-01〜06 は共有ノートの `TASK-1732-tc.py` で実行する（repo には入れない）。**変更前の版では 6 件とも FAIL、変更後は 6 件とも PASS** になること。片方でも満たさなければテストを直す。

## AC → TC マッピング

| AC | TC |
|----|----|
| AC-1 自分のタスクで試す節（できないこと・手で真似ること） | TC-01 |
| AC-2 Legacy README から上流 URL へのリンク（正本・plugin・drift なし） | TC-02, TC-03 |
| AC-3 Verifier 表テンプレート | TC-04 |
| AC-4 fixture を書いて流す案内と、その実行照合 | TC-05, TC-06 |
| 回帰（AC には対応させない） | TC-07 |

## テストケース

「節」は `## 自分のタスクで試す` から次の `## ` 見出しまで。見出しが 1 件でなければ TC-01・04・05・06 は FAIL。

| ID | 前提 | 操作 | 期待 | 変更前 |
|----|------|------|------|-------|
| TC-01 | T-3 | 節の中だけを語句ごとに検索 | `判定することはできません（#1395` / `NO_PROGRESS` / `VERIFIER_UNAVAILABLE` / `MERGE_READY` / `HUMAN_ESCALATED` / `BLOCKED` / `対象範囲` / `非公開` がすべてある | FAIL |
| TC-02 | T-5 | `https://github.com/s977043/plangate/blob/main/docs/ai/ai-loop-v2/preview-try.md` を正本と plugin の README で数える | 両方 1 件 | FAIL |
| TC-03 | T-5b（commit 後） | `sh scripts/sync-plugin-plangate.sh` → `git diff --quiet -- plugin/plangate/`（CI の drift-check と同じ判定）。続けて `git diff --name-only <実装前> HEAD -- plugin/plangate/` | rc=0。commit 済みの差分が `plugin/plangate/skills/ai-loop-cycle/references/README.md` の 1 件 | FAIL（0 件） |
| TC-04 | T-3 | 節の中の表を読む | plan A-3 の見出し行と一致し、次の行が 7 列の区切り行、全行 7 列（`\|` は区切りに数えない）。記入例 2 行以上、空の行 1 行以上 | FAIL |
| TC-05 | T-3 | 節の sh ブロック（1 つだけ）を取り出し、repo の直下で実行 | rc=0。出力の最後の `decision_made` 行と `=>` 行が、節の text ブロックの 2 行と一致し、`outcome=BLOCKED stop=['VERIFIER_UNAVAILABLE']` を含む | FAIL |
| TC-06 | T-3 | 節の語句を検索し、同梱 fixture 2 本から `decision_made` / `progress_assessed` を除いて実行 | 節に「`decision_made` と `progress_assessed` は省けます」と、`failure_recorded` / `pr_convergence_recorded` / `inconclusive` / `specification.plan` / `independent.review` / `no-progress-stop.json` がある。2 本とも出力が除く前と同じ | FAIL |
| TC-07 | T-5b | `env PG_EXTRAS_INCLUDE="ta-123-ai-loop-v2-preview-try.sh ta-54-ai-loop-link-selfcontained.sh ta-26-plugin-sync.sh ta-77-approval-surface-gate.sh" sh tests/run-tests.sh`（CI より狭い。全体は PR の CI で確かめる） | rc=0、`0 failed` | PASS（回帰テストのため） |

人が読んで確かめること（JUnit には入れない）: 自分のリポジトリでは回せないという説明が、節の他の文と食い違わない、説明が TC-06 と plan の実測表に矛盾しない、記入例が分かる。V-3 のレビューで見る。

## エッジケース

- 節の追加で TA-123 の期待出力ブロック照合が別ブロックを拾う: 新しい節に `TA-123:expected-output` マーカーを書かない。TC-07 で検出
- 節の中のコードブロックに `## ` で始まる行がある: 節の終わりと誤らないよう、コードブロックの中は数えない
- plugin 側のリンク変換: 絶対 URL は変換対象外。TC-02 の plugin 側 1 件で確認
- 同期で作業範囲外の未追跡 skill が生まれる: TC-03 は追跡ファイルだけを見る（CI と同じ）。commit は名指しの `git add` で行う
