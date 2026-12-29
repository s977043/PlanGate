# EXECUTION PLAN: TASK-1733

> Issue #1733（提案 A・B・C・E）/ 入力: [`pbi-input.md`](./pbi-input.md) / C-2 の指摘と採否: [`review-external.md`](./review-external.md)

## Goal

ai-loop の 1 サイクルで、(1) PR 作成前の必須手順が最初から見え、飛ばすと機械チェックで分かり、(2) 根拠の無い申告では `AUTO_APPROVED` にならず、(3) W チェックが maker の要約に頼らないようにする。

## Constraints / Non-goals

- 維持する: arbiter の決定論、record の JSON 出力、`python3` と `git` だけで回ること（AC-7）
- 変えない: merge の責務（提案 D は対象外）、HO パス、`schemas/`、V2 runtime、`delivery.py` / `c3_contract.py` / `c3prime_verify.py`
- `plugin/plangate/` は手編集せず、`sh scripts/sync-plugin-plangate.sh` で同期する
- 社外非公開の利用者リポジトリ名・チケット・PR を書かない
- 判定基盤の変更のため ai-loop では回さない（`rollout-policy.md` の carve-out ①②③）。PlanGate 通常フロー、C-3 は Human

## Freeze 例外の申告（`phase0-migration.md` §2）

| 項目 | 内容 |
|---|---|
| 対象 Legacy 資産 | `scripts/ai-loop/arbiter.py`、`ai-loop-cycle` スキル、`docs/workflows/ai-loop/` の 3 文書、新規 `scripts/ai-loop/pre_pr_check.py` |
| 許可カテゴリ（提案） | **security fix**。自己申告だけで人の確認を飛ばせる穴を塞ぐ |
| V2 側で実装しない理由 | 実務で使われているのは配布中の V1 で、V2 は plugin 未配布。穴は V1 の利用者に今ある |
| 範囲 | `AUTO_APPROVED` を減らす変更と、既存の必須手順の前倒し表示・確認だけ。eligibility の拡張・新しい autonomy model・orchestration stage は足さない |
| 弱い点 | 「security fix」と言い切れるのは B だけ。PR-1 の A 手順・E は「新しい orchestration stage」、A の機械化は「新しい verifier」とも読める。両解釈可能なら不許可が既定なので、Q-1 で B / PR-1（A 手順・C・E）/ A の機械化を個別に裁定してもらう |
| 記録 | 承認された例外を `phase0-migration.md` §2 の実例表に 1 行足す（同 §2 の手順 3） |

## Approach Overview

### PR-1: 手順の見え方と独立性（A の手順・C・E）

対象: `.agents/skills/ai-loop-cycle/SKILL.md`（正本。`.codex` と plugin はここから生成）、`.claude/skills/ai-loop-cycle/SKILL.md`（別管理の手編集版）、`execution-runbook.md`、`phase0-migration.md`（例外の実例表）

1. **E**: Step 0 の前に「run 開始時の TODO」を置き、Step 0〜4 → exec → grader → 強化セルフレビュー → PR 作成前チェック → PR → CI・AI レビュー対応 → `MERGE_READY`（merge は Human）を並べる
2. **A**: Step 5.5 の後、Step 6 の前に「PR 作成前チェック」を置く。項目は grader pass、強化セルフレビュー PASS、宣言外の変更ゼロ、証跡を run 記録か PR 本文に残すこと。証跡の形式（`head_sha:` と `verdict:` の行を 1 つずつ。呼び出し側が grader の 3 行 raw に `head_sha:` を足す）もここに書く。定義は Step 5.5 と runbook §2 (6) を参照し、複製しない。「別のレビューで代用しない」と明記する。Step 5 の exit 0 の行は今 grader が抜けているので、「exec → grader（Step 5.5）→ 強化セルフレビュー → PR 作成前チェック → PR 作成」に直す
3. **C**: Model A / B の定型に 3 条件を足す（C / D は A / B の形式を踏襲するため同じ条件が及ぶと 1 行で書く）。未検証の主張は `理由:` 行に書かせ、3 行 raw の形式は変えない。runbook §2 (2) には参照だけを足す

### PR-2: 申告の根拠（B）

**B: arbiter の `declarations`**

```json
"declarations": {
  "no_new_design":   {"reason": "既存の分岐に条件を 1 つ足すだけ", "source": "docs/working/TASK-XXXX/plan.md"},
  "follows_pattern": {"reason": "...", "source": "..."},
  "reversible":      {"reason": "...", "source": "..."},
  "c1":              {"reason": "全項目 PASS", "source": "docs/working/TASK-XXXX/review-self.md"},
  "sensitive_change": false
}
```

- 有効の条件: 4 項目とも `reason` と `source` が空白でない文字列で、`sensitive_change` が厳密に `false`。`sensitive_change` は「本番の公開挙動・SEO・認証に触れるか」
- **判定の位置**: priority 1〜6 の結果が `AUTO_APPROVED` になるとき（priority 6 と、priority 5 の C / D 合意の 2 か所）だけ最後に確認し、有効でなければ `HUMAN_ESCALATED` にする。途中に割り込ませないので、他の裁定と理由は変わらない（AC-5）
- `declarations` の型や欠落は `validate_input` で拒否しない（`plan_package` と同じ規約）。dict でない値も exit 1 ではなく `HUMAN_ESCALATED` になる
- `source` の実在は arbiter では見ない（同じ入力なら同じ裁定、を保つため）。実在は `pre_pr_check.py` が見る
- 入力があれば record に `declarations` を刻み、省略時はキーを出さない（`run` / `gates` と同じ規約）
- record に、裁定した `changed_files` も刻む（追加だけ。PR-3 が使い、裁定の監査にも役立つ）
- `POLICY_REF` を `@v4` → `@v5` にする
- `decision-table.md` §5 の「再裁定・実装後は実装 commit」に、「PR 作成前の再裁定は base を指す」と足す（今のままだと `pre_pr_check.py` の条件 2 と矛盾する）

### PR-3: PR 作成前の機械チェック（A の機械）

新規 `scripts/ai-loop/pre_pr_check.py`。含めることは Human が決定済み（2026-12-22）。PR-1・PR-2 はこれに依存しない。

目的は、手順の飛ばし忘れと、古い証跡・別の裁定の取り違えを見つけること。maker による偽造を防ぐものではない。

- 使い方: `python3 pre_pr_check.py --record <record.json> --grader <証跡> --self-review <証跡> [--base origin/main] [--records <パス>]...`。リポジトリの直下で実行し、違えば exit 1
- HEAD・base との merge-base・変更ファイルは、配布済みの `gh_exec.run_git`（読み取りだけの allowlist）で自分で取得し、引数では受け取らない。環境変数 `GIT_CONFIG_COUNT` などで `diff.renames=false` と `core.quotePath=false` を渡す（rename の旧ファイルの見逃しと、日本語ファイル名の不一致を防ぐ。`gh_exec.py` は変えない）
- 裁定の内容は record だけを見る。裁定のやり直しはしない
- exit 0 の条件（すべて）:
  1. record が `AUTO_APPROVED` で、`policy_ref` が `@v5`
  2. `target_sha` が 7 桁以上で、merge-base の SHA の先頭と一致（裁定は exec 前なので base を指す）
  3. 追跡ファイルに未 commit の変更が無く、実差分が空でなく（除外前に判定）、record の `changed_files` に収まる。運用記録は、同じ PR に入れる運用があるので除く。既定は `docs/working/TASK-*/` と `docs/working/ai-loop-runs/` で、保存先が違う導入先は `--records` で足す。`approvals/` は除かない。除いたファイルは一覧で出力する
  4. 2 つの証跡に、`head_sha: <40 桁>` の行と `verdict:` の行が 1 つずつあり、値が grader は `pass`、セルフレビューは `PASS`。`head_sha` は HEAD か、HEAD との差分が運用記録だけの commit。再試行のたびに別のファイルにする
  5. `declarations` の `source` がリポジトリ内に実在
- 証跡は、今の手順（grader の出力を run 記録に残す）のとおり運用記録として commit してよい。commit しない場合は要点を PR 本文に載せ、C-4 で人が見られるようにする
- base を取り込んで merge-base が変わったら、裁定からやり直す
- 人が承認して進めた run（`HUMAN_ESCALATED` の後）は、この機械チェックの対象外。手順のチェックだけ行う
- 2 つの新規 `.py` の冒頭に、`check_exec_boundary.py` と同じ PG-SH-GUARD ヘッダを付ける（ta-70 がバイト一致で検査する）
- 条件を満たさなければ exit 2 で理由をすべて出す。入力が読めない、または git が失敗したら exit 1
- **守れないこと**: 実行しなければ止まらず、`gh pr create` は塞がない。record と証跡は maker も書け、`--base` も選べるので、偽造は見つけられない。根拠や証跡の中身の正しさも見ない。運用記録のディレクトリ自体が作業対象の run では、その中の宣言外の変更は一覧に出すだけで止めない。docstring と runbook の両方に書く

### Issue から変える点

| Issue の提案 | この計画 | 理由 |
|---|---|---|
| lite の全軸に根拠 | `size_ok` は対象外 | arbiter がファイル数で機械検証済み |
| `confirmed_by_human: {date}` を記録 | 入れない。`sensitive_change: true` は常に escalate | AI が自分で書けるため、裁定を緩める条件にすると新しい抜け道になる |
| arbiter record に `pre_pr` を持たせる | 証跡ファイル 2 つを引数で渡す | 裁定は exec 前、grader は exec 後。record を後から書き換えない |
| Step 4 の直後にゲートを置く | Step 5.5 の後に置く | チェックが grader の結果を使うため。開始時の TODO（E）で先に見せる |

## Work Breakdown

| Step | Output | Owner | Risk | 🚩 |
|---|---|---|---|---|
| 1. 変更前の記録: `test_arbiter.py` と、代表入力の裁定・理由を保存 | `evidence/verification/` | agent | 低 | 🚩 AC-5 の比較元 |
| 2. PR-1: SKILL.md 2 部・runbook・例外の実例表を編集し、`sh scripts/install-plangate-skills-to-codex.sh --force` と `sh scripts/sync-plugin-plangate.sh` で生成 | 差分 | agent | 低 | 🚩 rubric・(6) の複製なし。生成の差分が ai-loop-cycle だけ |
| 3. PR-1 の検証と V-3、PR 作成、CI | PR-1 | agent | 低 | 🚩 merge は Human |
| 4. PR-2: `declarations` のテストを先に書き、arbiter を変更。既存テストの `_base_input()` に有効な `declarations` を足し、record の期待値に `declarations` と `changed_files` を足し、`@v4` を `@v5` に更新 | 差分 | agent | 高 | 🚩 変更前は新テストが FAIL。期待する `decision` と理由は書き換えない |
| 5. PR-2: 文書（SKILL.md 2 部の入力例・`decision-table.md`・`lite-criteria.md`・runbook）を更新し、生成 | 差分 | agent | 中 | 🚩 drift なし |
| 6. PR-2: 敵対レビュー 2 ラウンド以上、V-1〜V-4、PR 作成、CI | PR-2 | agent | 中 | 🚩 新しい失敗クラスが出なくなる |
| 7. PR-3: `pre_pr_check.py` と unit、実 git で確かめる TA、SKILL.md 2 部と runbook の案内、同期対象の追加 | 差分 | agent | 中 | 🚩 各条件を 1 つ外すと exit 2 |
| 8. PR-3: 敵対レビュー 2 ラウンド以上、V-1〜V-4、handoff、PR 作成、CI | PR-3 | agent | 中 | 🚩 同上 |
| C-3 / C-4 | 承認 / merge | human | — | |

PR-2 は PR-1 の、PR-3 は PR-2 の merge 後に `origin/main` から作る（同じ SKILL.md を触るため）。

## Files / Components to Touch

- PR-1 手編集 4: `.agents/skills/ai-loop-cycle/SKILL.md` / `.claude/skills/ai-loop-cycle/SKILL.md` / `docs/workflows/ai-loop/execution-runbook.md` / `docs/ai/ai-loop-v2/phase0-migration.md`
- PR-2 手編集 7: SKILL.md 2 部と runbook、`docs/workflows/ai-loop/decision-table.md` / `docs/workflows/ai-loop/lite-criteria.md`、`scripts/ai-loop/arbiter.py` / `scripts/ai-loop/test_arbiter.py`
- PR-3 手編集 7: SKILL.md 2 部と runbook、`scripts/ai-loop/pre_pr_check.py` / `scripts/ai-loop/test_pre_pr_check.py`、`scripts/sync-plugin-plangate.sh`（新しい 2 ファイルを for ループと case の両方に足す。ta-57 / ta-60 が一致を検査）、新規 `tests/extras/ta-NNN-ai-loop-pre-pr-check.sh`（番号は exec 時に採番）
- 生成: `.codex/skills/ai-loop-cycle/SKILL.md`、`plugin/plangate/skills/ai-loop-cycle/**`
- 触らない: `docs/workflows/ai-loop/c3-prime-contract.md`。`@v4` は例示で、承認面の台帳（ta-77）に登録されているため。PR の本文で例示が古いことを伝える
- Human に伝える: `.claude/commands/ai-loop-workflow.md`（HO）は入力の作り方を SKILL.md の Step 1 に任せているので変更は不要の見込み。exec で確かめる

## Testing Strategy（Verifier）

| Verifier | 対象 | CI と同じか | 実行できないとき |
|---|---|---|---|
| `python3 scripts/ai-loop/test_arbiter.py` | 裁定の全経路、AC-4・5・7 | CI は TA-30 が配布コピーで実行 | 止める |
| `python3 scripts/ai-loop/test_pre_pr_check.py` | AC-6 | 新しい TA が CI で実行 | 止める |
| `sh tests/run-tests.sh`（CI の `test.yml` の 2 シャード） | 回帰全体 | 同じ | macOS では変更前の版でも ta-100 で止まるため、CI の結果で確かめる。CI が緑になるまで C-4 に渡さない |
| commit 後に `sh scripts/sync-plugin-plangate.sh` → `git diff --quiet -- plugin/plangate/` | AC-8 | 同じ（drift-check） | 止める |
| commit 後に `sh scripts/install-plangate-skills-to-codex.sh --force` → `.codex/skills/` に差分なし（`agents/openai.yaml` を除く） | AC-8 | 同じ（drift-check） | 止める |
| `PG_EXTRAS_INCLUDE` で ta-30 / ta-57 / ta-60 / ta-70 / ta-77 / ta-94 と新しい TA | この変更に関係する回帰 | 狭い | 止める |
| V-3（別エージェント） | 差分 | CI に無い | `unavailable` として記録 |

## Stop Condition

- PR-1 は AC-1〜3 と AC-8、PR-2 は AC-4・5・7・8、PR-3 は AC-6〜8 を満たし、必須 Verifier がすべて PASS

## Replan Triggers

- 裁定の変化が `AUTO_APPROVED` → `HUMAN_ESCALATED` 以外に 1 件でも出た
- HO パス、`schemas/`、または上の一覧に無い手編集ファイルが 1 つでも必要になった
- 敵対レビューの 3 ラウンド目でも新しい失敗クラスが出た
- Q-1 で (1) か (2) が不許可になった → その部分を外して plan を直し、再承認を受ける

## Risks & Mitigations

- **既存の入力がすべて escalate になる**: 意図した変化。CHANGELOG とスキルの入力例で知らせる。`@v2` で `gates` を必須にしたときと同じ扱い
- **根拠欄が形だけ埋まる**: 防げない。record に残るので後から人が照合できる、という範囲に留めて書く
- **`sensitive_change` も自己申告**: 欠落は escalate にするが、虚偽の `false` は検出できない。W チェックの Model A に申告の確認を求める
- **#1689 が `ai-loop/README.md` などを変更中**: 手編集するファイルは重ならないが、同期生成の差分が競合しうる。着手時に main と照合する

## Questions / Unknowns

- **Q-1（freeze 例外）**: (1) B、(2) PR-1（A 手順・C・E）、(3) A の機械化を、それぞれ例外と認めるか。(3) は **PR-3 として含める（Human 決定 2026-12-22）**。計画のレビューでは 3 回とも新しい種類の major が出ており、AI は見送りを推奨していた。そのため PR-3 では、敵対レビューで新しい種類の失敗が出なくなるまで直す（下の Replan Triggers）。(1) と (2) は、推奨どおり認めるかを C-3 で判断する
- **Q-2（lite 基準の改版）**: `lite-criteria.md` の改版は Human-owned（AI は draft まで）。推奨 = PR の差分を draft とし、Human の merge を発行とみなす。代案 = Human が別に適用する
- **Q-3（移行）**: `declarations` の必須化をすぐ有効にするか。推奨 = すぐ有効（任意にすると穴が残る）。代案 = 1 リリースは警告だけ

## Mode判定

**モード**: critical

**判定根拠**:
- 変更ファイル数: 手編集 12 + 生成で 16 以上 → critical
- 受入基準数: 8 → high-risk
- 変更種別: 裁定ロジックと配布スキルの変更 → high-risk
- リスク: 承認境界に隣接（escalate を増やす方向のみ）→ high-risk
- **最終判定**: critical。C-2 は複数観点、V-4 まで実施。autonomous APPROVE は使わない。`lite_eligible=false`
