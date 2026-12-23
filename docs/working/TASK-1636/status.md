# TASK-1636 作業ステータス

> 最終更新: 2026-12-14 00:20
> 現在フェーズ: exec
> モード: high-risk
> 発行時点 SHA (issued_at_commit): 未発行（WF-05 で記入）

## フェーズ履歴

| 日時 (YYYY-MM-DD HH:mm) | フェーズ | 結果 / メモ |
|------------------------|---------|------------|
| 2026-12-04 10:00 | C-3 待ち | 計画一式を Human 決定 Q-1〜Q-6 に合わせて改訂（`2030b5e3`） |
| 2026-12-11 16:11 | C-3 Gate | APPROVED（`bin/plangate approve`、`plan_hash` sha256:86d27930…） |
| 2026-12-13 23:50 | exec | `plan_hash` 一致と `PLANGATE_HOOK_TASK=TASK-1636` を確認して開始（direct-implementer-mode） |
| 2026-12-14 00:20 | exec | T-01〜T-13 完了。41 件 GREEN、変異 19 件すべて検出 |
| 2026-12-15 05:40 | exec | T-01〜T-13 を `6ef6de63` に commit。R1（critical/major 0）、T-16 PASS |
| 2026-12-15 06:10 | exec | R2（critical/major 0、minor の新クラス 2 件）で T-15 停止条件に該当。Human 判断で収束扱い。T-14〜T-18 完了 |
| 2026-12-15 06:20 | verify（L-0 / V-1〜V-3） | L-0 PASS、V-1 条件付き PASS、V-2 PASS・変更なし、V-3 の差分内指摘を `14a66e92` で是正。origin/main を `7418ec9b` で merge、CI 4 本 success |
| 2026-12-15 07:00 | done | `approvals/c3.json` を内容を変えずに commit（`625a2247`）。WF-05 handoff を発行（`handoff.md`、`issued_at_commit: 625a2247`）。V-1 総合判定は条件付き PASS。C-4 待ち |

## settings タスクロック（WF-05 前提）

| 実行場所 | 結果 |
| --- | --- |
| worktree の `bin/plangate doctor --check-settings` | FAIL（worktree に `.claude/settings.json` がない） |
| 主 checkout（main）の `bin/plangate doctor --check-settings` | PASS（target=user） |

Human 判断（2026-12-15）: 主 checkout の PASS を根拠として handoff を発行する。

## C-3 Gate: APPROVED

`docs/working/TASK-1636/approvals/c3.json`（`source: cli`、2026-12-11T07:11:05Z）。exec 開始時に `plan.md` の SHA-256 が `plan_hash` と一致することを確認した。

## 全体構成（PR 一覧）

| PR | ブランチ | 状態 |
|----|---------|------|
| #1639 | fix/task-1636-installer-ownership | OPEN（draft） |

## 残タスク

- [x] T-14: 敵対レビュー R1（minor 3 / info 1。台帳に記録、是正なし）
- [x] T-15: 敵対レビュー R2 と収束判定（minor 2 は新クラス。2026-12-15 Human 判断「台帳に記録して収束扱い」、V2 候補）
- [x] T-16: macOS 実機 1 周（PASS。`evidence/verification/t16-macos-real.md`）
- [x] T-17: 差分範囲の確認（`e683fd4d...HEAD` は plan の Files と `docs/working/TASK-1636/` 内）
- [x] T-18: 完了記録の更新
- [ ] L-0 / V-1 / V-3、PR #1639 の更新（push は未実施）

## 計画からの変更点

- **小**: 事前検査（`plan.md` Task 2 Step 1）は「正規化せずにたどる」ではなく、1 成分ずつ `realpath` で解決しながら dangling を検査する形にした。未正規化のままでは `missing/../dangling` のように、存在しない成分の後の `..` を経て dangling に届く経路を検査できないため（kernel は存在しない成分で ENOENT を返し、`islink` が偽になる）。TC-08 の 4 形はどちらでも止まる。
- **小**: 移行手順 Step 3 の比較コマンドの前に `git cat-file -e` を足した。tag やファイルがないと `git show` は空を出すので、空のファイルを「一致」と誤判定する。TC-14 で空ファイルと存在しない tag の両方を固定した。
- **小**: TC-E03 の撤去の期待は rc=0 ではなく rc=1 + E-3 とした。TC-E03 は Q-2 の決定前に書かれており、配布元を target にした導入では v2 が作られないので、Q-2 の決定どおり何も消さずに rc=1 になる。
- **小**: TC-09 と TC-23 は RED 列では PASS だが、`e683fd4d` で FAIL した。TC-09 は新しい文言 `unresolved symlink in target path` を、TC-23 は `summary:` 行を検証に加えたため（変異 MU-2 / MU-14 の検出力は保たれている）。
- **小**: W-B は v1 と v2 が共存するときだけ出す。v1 だけのときは W-A / E-1 / E-2 が代わりに出る（`plan.md` の状態と挙動の一覧どおり）。

## 仮定と degrade

- **ローカル全体実行の degrade（D-004）**: macOS ローカルの `sh tests/run-tests.sh` は ta-10 TC-7（doctor JSON への `/Users/` の混入）と ta-100（出力先の symlink 検査で harness が rc=2 で終了）で失敗し、最後まで走らない。どちらも installer と無関係で、`e683fd4d` との差分が `docs/working/TASK-1636/` だけの `2030b5e3` の PR CI は全緑。ベースラインは CI とし、本変更の全体確認も PR CI（Linux）で行う。証跡: `evidence/test-runs/t02-baseline-local-macos.log`。

## V 系ステップ進捗

| ステップ | 結果 |
|---------|------|
| L-0 | PASS（`sh -n` / `py_compile` rc=0）。markdownlint はローカル未導入のため PR CI で確認 |
| V-1 | 条件付き PASS（`2cb60998`、FAIL 0 / WARN 1）。WARN は TC-20 の RED 列と実測のずれ（TC-09 / TC-23、上の「計画からの変更点」）。`14a66e92` で 41 件 OK を再確認 |
| V-2 | PASS・変更なし（`e5a84566`、2026-12-15。候補 5 件を検討して見送り。テストの定数はすべて使用済みと確認） |
| V-3 | 敵対レビュー R1・R2 と Codex 独立レビュー。Codex の差分内 4 件を `14a66e92` で是正し、差分外 3 件は別 Issue 候補（`installer-ownership-review.md`） |
| V-4 | 対象外（high-risk） |

## 検証結果（途中）

| 検証 | 結果 | Evidence |
| --- | --- | --- |
| RED（`e683fd4d`） | 30 FAIL / 41。理由は TC ごとの想定どおり | `evidence/test-runs/t06-red-e683fd4d.log` |
| GREEN（実パス TMPDIR / 既定 TMPDIR） | 41 OK / 41 OK | `evidence/test-runs/t12-green-*.log` |
| wrapper `ta-1636` | 1 passed | — |
| `sh -n` / `py_compile` | rc=0 / rc=0 | — |
| TC-17 / TC-18 / TC-19 | `ok=False` 0 件、`installer_tests.py` 0 件、TOCTOU 両ファイル、旧記述 0 件 | — |
| 変異 MU-1〜MU-19 | 全件 KILLED、未変異は GREEN | `evidence/verification/t13-mutation.log` |

## 次の作業（Claude Code プロンプト）

`/ai-dev-workflow TASK-1636 exec` を再開し、`todo.md` の T-14 から進める。敵対レビュー R1 は `review-principles.md` §7-quater に従い、差分だけを独立レビュアーに渡す。回避クラス台帳は `installer-ownership-review.md` に追記する。
