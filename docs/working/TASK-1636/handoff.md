---
task_id: TASK-1636
artifact_type: handoff
schema_version: 1
status: final
issued_at: 2026-12-15
issued_at_commit: 625a2247
author: qa-reviewer
v1_release: ""
---

# TASK-1636 Handoff Package

## メタ情報

```yaml
task: TASK-1636
related_issue: https://github.com/s977043/PlanGate/issues/1636
related_pr: https://github.com/s977043/PlanGate/pull/1639
author: qa-reviewer
issued_at: 2026-12-15
issued_at_commit: 625a2247
v1_release: ""
```

本文の件数・状態は `625a2247` 時点の測定値。

## 1. 要件適合確認結果

V-1（acceptance-tester、`2cb60998`）の判定を転記。`14a66e92` 以降の変更（移行手順の文書と TC-14 の検証追加）の後も 41 件 OK を再確認した。

| 受入基準 | 判定 | 根拠 / コメント |
|---------|------|---------------|
| AC-01: symlink 祖先 / target 自身 | PASS | TC-01, TC-02, TC-E01。macOS 実機 `evidence/verification/t16-macos-real.md` |
| AC-02: root より下の symlink | PASS | TC-03, TC-04, TC-05 |
| AC-03: 表記と向け替え | PASS | TC-06, TC-07 |
| AC-04: 解決できない symlink | PASS | TC-08, TC-09 |
| AC-05: v1 のみの導入 / 共存 | PASS | TC-10, TC-11, TC-12, TC-E02, TC-E04 |
| AC-06: v1 を根拠にしない / 撤去 / 移行 | PASS | TC-13, TC-14, TC-22, TC-25 |
| AC-07: 結果表示と案内 | PASS | TC-15, TC-23, TC-24 |
| AC-08: テストの弱さ | PASS | TC-16, TC-17, TC-18 |
| AC-09: 残存脅威の明記 | PASS | TC-19 |
| AC-10: 検出力 | WARN | TC-21 PASS（MU-1〜19 全件検出）。TC-20 が WARN |

**総合**: `9/10 基準 PASS、1 WARN`（V-1 総合判定: 条件付き PASS）
**FAIL / WARN の扱い**: TC-20 の WARN は、旧実装 `e683fd4d` に対する RED が test-cases.md の RED 列（TC-09 / TC-23 は PASS 想定）と食い違い、実測は FAIL だったこと。テストが文言（`unresolved symlink in target path`、`summary:`）まで検証しているためで、挙動の退行ではない。2 件の検出力は MU-2 / MU-14 で確認済み。status.md「計画からの変更点」に記録。

**settings タスクロック**: worktree の `bin/plangate doctor --check-settings` は FAIL（worktree に `.claude/settings.json` がない）。主 checkout（main）の `bin/plangate` では PASS（target=user）。Human 判断（2026-12-15）で主 checkout の PASS を根拠とした。両方の結果を status.md に記録。

## 2. 既知課題一覧

| 課題 | Severity | 状態 | V2 候補か |
|------|---------|------|---------|
| 撤去で unlink に失敗すると所有記録だけが消え、再実行が rc=0（差分外） | major | open（#1705） | Yes |
| 配布元が欠けていても copied=0 で rc=0（差分外） | major | open（#1707） | Yes |
| `.claude/` だけの環境で自動検出の導入が rc=1（差分外） | minor | open（#1709） | Yes |
| 非ディレクトリの target で dry-run が成功を報告し、本実行は traceback で rc=1（R2-01） | minor | accepted | Yes |
| ASCII stdout で非 ASCII パスの印字コマンドがエスケープされ使えない（R2-02） | minor | accepted | Yes |
| `la/../x` を物理解決し、shell の `cd` と別の場所に導入する（R1） | minor | accepted | Yes |
| OSError が整形されず traceback で終わる（R1） | minor | accepted | Yes |
| 撤去の結果件数が出ない（R1） | info | accepted | Yes |
| `--version` が v1 manifest だけで `Installed` と表示する（差分外） | minor | open（未起票） | Yes |
| 判定から書き込み・unlink までの差し替え（TOCTOU）は防がない | — | accepted（残存脅威モデル） | No |

**Critical 課題の対応**: critical は 0 件。差分外の major 2 件は本 PR が変えていない経路で、別 Issue で扱う。

## 3. V2 候補

| V2 候補 | 理由 | 推定優先度 | 関連 Issue |
|--------|------|----------|-----------|
| 撤去の unlink 失敗時に所有記録を残す | 差分外 | High | #1705 |
| 配布元の欠落と走査エラーで rc≠0 | 差分外 | High | #1707 |
| 自動検出の終了コード | 差分外 | Medium | #1709 |
| 非ディレクトリ target の事前検査（dry-run でも止める） | R2 で検出、Human 判断で収束扱い | Medium | — |
| 出力エンコーディングで表せないパスの印字コマンド | 同上 | Low | — |
| OSError の整形、撤去の件数表示、`..` の解決方式 | R1 で検出 | Low | — |
| `--version` の v1 表示 | 差分外 | Low | — |

## 4. 妥協点

| 選択した実装 | 諦めた代替案 | 理由 |
|------------|-----------|------|
| target を 1 成分ずつ `realpath` で解決しながら dangling を検査 | 正規化せずにたどる | `missing/../dangling` のように存在しない成分の後の `..` を経る経路を検査できないため |
| v1 manifest は内容を読まず所有の根拠にしない | v1 の記録を v2 へ自動移行 | v1 は導入前からあったファイルも記録しうるため（Q-1 / Q-2 の Human 決定） |
| 移行は手順書による手作業（自動削除なし） | installer による自動移行 | 利用者ファイルを消す経路を作らないため |
| 敵対レビューを R2 で収束扱い | R3 以降を回す | 所有検査を回避する新クラスはなく、新クラスは表示・出力層のみ（Human 判断 2026-12-15） |
| V-2 は変更なし | テストの準備処理のヘルパー化など | 表示文言と変異検査の照合を崩すおそれに対して得るものが小さい |

## 5. 引き継ぎ文書

### 概要

`install.sh` が導入前からあったファイルを撤去で削除する #1636 について、PR #1639 の敵対レビューで出た major 2 件と minor 5 件を是正した。target の事前検査と `realpath` による正規化、`--force` の v1 ガード（E-1）、`--force` なし導入の警告（W-A）、撤去の rc≠0（E-2 / E-3）、v1 と v2 の共存時の案内（W-B）、移行手順（`docs/plangate-plugin-migration.md`）、件数表示を加えた。テストは `tests/test_installer_ownership.py` の 41 件。敵対レビュー 2 ラウンドと Codex の独立レビューを経て、PR は C-4 待ち。

### 触れないでほしいファイル

- `docs/working/TASK-1636/plan.md`: C-3 の `plan_hash`（`approvals/c3.json`）と一致している。編集すると承認が無効になる。
- `install.sh` の残存脅威モデルのコメント: 打ち切り時に実装側へ書く規約（`review-principles.md` §7-quater）で置いたもの。
- `docs/working/TASK-1636/evidence/verification/t13-mutate.py`: `install.sh` の文字列に変異を入れる。`install.sh` の書き方を変えると照合が崩れる。

### 次に手を入れるなら

- #1705 / #1707 から。どちらも失敗を成功に見せる経路。
- 撤去処理の順序（所有記録を消してから unlink）は意図的な設計なので、変えるときは #1705 のとおり「失敗時に記録を残す」形にする。
- 文言を検証するテストを足すときは、旧実装での RED 想定を実測で確かめる（TC-20 の WARN の原因）。

### 参照リンク

- 親 Issue: https://github.com/s977043/PlanGate/issues/1636
- PR: https://github.com/s977043/PlanGate/pull/1639
- plan.md: `docs/working/TASK-1636/plan.md`
- status.md: `docs/working/TASK-1636/status.md`
- レビュー台帳: `docs/working/TASK-1636/installer-ownership-review.md`

## 6. テスト結果サマリ

| レイヤー | 件数 | PASS | FAIL / SKIP | カバレッジ |
|---------|------|------|-----------|----------|
| Unit / Integration（`tests/test_installer_ownership.py`） | 41 | 41 | 0 / 0 | 計測なし |
| 変異検査（MU-1〜19） | 19 | 19 検出 | 0 生存 | — |
| macOS 実機 1 周（fixture） | 2 ケース | 2 | 0 | — |
| PR CI（`7418ec9b`、Test / CI / CodeQL / Check PR Issue Link） | 4 | 4 | 0 | — |

**FAIL / SKIP の詳細**: なし。macOS ローカルの `sh tests/run-tests.sh` 全体は installer と無関係な ta-10 / ta-100 で止まるため（D-004）、全体の確認は PR CI（Linux）で行った。markdownlint はローカル未導入で、PR CI で確認した。

## 7. Metrics summary

該当なし（未取得）。
