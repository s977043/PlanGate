---
task_id: TASK-1722
artifact_type: test-cases
schema_version: 1
status: draft
created_by: AI（C-3 前 draft）
---

# TASK-1722 Test Cases

## 受入基準 → テストケース

| AC | TC |
|---|---|
| AC-1 | TC-01〜TC-05, TC-07 |
| AC-2 | TC-11, TC-12, TC-19 |
| AC-3 | TC-01〜TC-06（変更前 FAIL は TC-13 / TC-14） |
| AC-4 | TC-09, TC-10, TC-17, TC-18 |
| AC-5 | TC-08, TC-16 |
| AC-3（変更前 FAIL の実証） | TC-13, TC-14, TC-15 |

## テストケース一覧

| TC | 種別 | 前提 | 入力 | 期待 |
|---|---|---|---|---|
| TC-01 | unit | 変更後 ho-paths.md | `boundary_check([".codex/hooks.json"])` | `touches-HO`、分類 `HO-settings` |
| TC-02 | unit | 同上 | `.cursor/hooks.json` | `touches-HO`、`HO-settings` |
| TC-03 | unit | 同上 | `.codex/hooks/eh-bridge.sh` | `touches-HO`、`HO-hook` |
| TC-04 | unit | 同上 | `.cursor/hooks/plangate-eh1-plan.sh` | `touches-HO`、`HO-hook` |
| TC-05 | unit | 同上 | `scripts/check-approval-token-write.sh` | `touches-HO`、`HO-hook` |
| TC-06 | unit | 同上、verdicts approve/approve・lite 4 軸 true・gates PASS（Issue 再現と同条件）。**`allowed_paths` に対象パスを含める**（priority 1.5 で escalate しないように / R-005） | TC-01〜05 の各パスを単独で `changed_files` に入れて `arbitrate` | 変更後: `HUMAN_ESCALATED`、priority 1 touches-HO。同一入力で変更前は `AUTO_APPROVED` |
| TC-07 | unit | 同上 | `.codex/hooks/a/b.sh` / `.cursor/hooks/a/b/c.sh` | `touches-HO`（サブディレクトリ。EH-3 の `*` と同じ範囲） |
| TC-08 | unit（negative） | 同上 | `.codex/agents/x.toml` / `.codex/config.toml` / `.codex/hooks/x.py` / `scripts/check-approval-token-write.sh.bak` / `scripts/ai-loop/arbiter.py` | `clean` |
| TC-09 | unit（AC-4） | 上流 checkout（`scripts/hooks/check-plan-hash.sh` が実在） | EH-3 の `case "$_ho_key" in` 〜 `esac` の全 arm | 各パターンの実在パスと合成パス（`*`→`x` / `x/x` / `x/x/x`）がすべて `touches-HO`。例外は C-3 承認済みの例外表のみ。`case` 行の不在・複数一致・`esac` 不在・抽出 0 件・形の合わない行は FAIL |
| TC-10 | unit（AC-4 変異） | 抽出対象テキスト・例外表を引数で渡す | (a) 写しに架空パターン `foo/bar.sh` を追加 (b) 1 arm を 2 行に分ける (c) 行の形は正しいが未対応構文（`foo/[ab].sh`・`a\|\|b`・`$x/y.sh`・`a/../b`） (c2) 同名の追跡パスを追加（tracked 差が例外表で吸収されないこと） (c3) 候補数上限超過(d) 例外表に、差が観測されない合成パスを 1 件足す（陳腐化） (e) 例外表から 1 件外す | (a)〜(e) すべて検出が FAIL（Q-3 案 S のときは対応表モデルに合わせて再定義する） |
| TC-11 | integration | `sh scripts/sync-plugin-plangate.sh` 実行後 | 同梱 `references/ho-paths.md` | 追加行が反映され、コミット済み生成物との差分 0（drift-check と同じ比較） |
| TC-12 | integration | 同梱の写しを、上流の `docs/ai/ai-loop/ho-paths.md` が無い cwd（scratchpad）で実行（R-004） | 同梱 `scripts/test_arbiter.py` | PASS（TC-09 は skip）。CLI の `ho_paths_source` が同梱 `references/ho-paths.md` を指す |
| TC-13 | RED | 変更前 ho-paths.md（85a25c72） | TC-01〜TC-07, TC-09 | FAIL（テスト名を evidence に記録） |
| TC-14 | RED（CLI） | 同上、入力は TC-06 と同条件 | Issue 再現手順（`changed_files=[".codex/hooks/eh-bridge.sh"]`、`allowed_paths` に同パス） | 変更前 `AUTO_APPROVED` / exit 0、変更後 `HUMAN_ESCALATED` / exit 2 |
| TC-15 | 変異 | 追加 5 行を 1 行ずつ消した ho-paths.md を `resolve_ho_patterns(cli_path)` で与える | TC-01〜05 | 消した行に対応するテストだけ FAIL（5/5）。各回の source と assertion を記録 |
| TC-16 | 回帰 | 変更後 | `python3 scripts/ai-loop/test_arbiter.py` / `sh tests/run-tests.sh` | 新規 FAIL 0、所要は S-0 比 +60 秒未満 |
| TC-17 | 変異（深さ） | `.codex/hooks/**/*.sh` を `.codex/hooks/*.sh` に縮めた ho-paths.md | TC-07 / TC-09 | FAIL |
| TC-18 | positive control（Q-2 案 A のみ） | ta-125 を **`sh tests/run-tests.sh` 経由**で実行（変異は一時コピーで行い、作業ツリーを変えない） | (a) 正常 (b) AC-4 テストが skip する配置 (c) 例外表外の差を作った状態 (d) テスト名を誤って 0 件ロード | (a) 収集され PASS (b)(c)(d) runner の fail が加算され全体が非 0 |
| TC-19 | integration（Q-2 案 A のみ） | ta-30 TC-08 を変更後 | 上流表の無い一時 cwd で展開先 arbiter を実行 | `ho_paths_source` を解決済みパスで比較して展開先 `references/ho-paths.md`、かつその実体が展開ツリー内（symlink で上流を指していない / R-019）。展開先の表を消すと fail-closed（全件 escalate）で TC-08 が FAIL |

## エッジケース

- `./.codex/hooks/eh-bridge.sh`: 正規化後に一致したパターンと分類（`.codex/hooks/**/*.sh` / `HO-hook`）まで確認する（boundary の値だけでは見ない / R-007）
- `.codex/hooks/../hooks/eh-bridge.sh`: `..` は正規化前に拒否され `unsafe-path` として touches-HO になる。新パターンの有無に関係なく通るので、AC-3 の証拠には使わない。直接呼び出しで `unsafe-path`、CLI で入力エラー・exit 1 を確認するに留める（R-007）
- 大文字小文字（`.Codex/hooks.json`）: arbiter は区別するため `clean` になる。plan.md K-2 の既知クラスとして記録し、テストは追加しない
- 複数ファイル混在（clean + HO）: 既存の「1 件でも該当すれば touches-HO」テストで担保済み

## 自動化

全 TC はコマンドで再実行可能。TC-13 / TC-15 は exec 中に一時ファイル（scratchpad）で行い、ログを `evidence/test-runs/` に残す。
