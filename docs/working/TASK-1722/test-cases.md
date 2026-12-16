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
| AC-4 | TC-09, TC-10, TC-17, TC-18, TC-20 |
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
| TC-07 | unit | 同上 | `.codex/hooks/a/b.sh` / `.cursor/hooks/a/b/c.sh` / `.claude/commands/a/x.md` / `.claude/agents/a/b/x.md` | `touches-HO`（サブディレクトリ。EH-3 の `*` と同じ範囲。後 2 件は Q-1 の追加行） |
| TC-08 | unit（negative） | 同上 | `.codex/agents/x.toml` / `.codex/config.toml` / `.codex/hooks/x.py` / `scripts/check-approval-token-write.sh.bak` / `scripts/ai-loop/arbiter.py` | `clean` |
| TC-09 | unit（AC-4・対応表モデル） | 上流 checkout（`scripts/hooks/check-plan-hash.sh` が実在） | EH-3 の `case "$_ho_key" in` 〜 `esac` の全 arm と plan.md D-3 の対応表・`KNOWN_GAPS` | (i) 抽出パターン集合 == 対応表キー集合 (ii) 写像先が ho-paths.md に実在 (iii) 代表パス（小文字化）が `fnmatchcase` でキーの EH-3 パターンに一致 (o) 各行の代表パスが 1〜3 件 (iv) 写像先パターン単体が代表パスに一致し、かつ `boundary_check` が `touches-HO`（返却パターン文字列には依存しない） (v) `KNOWN_GAPS` の各組のパスがそのキーの EH-3 範囲内かつ arbiter で `clean` (vi) `*` を含む各キーに深さ代表が代表パスか `KNOWN_GAPS` に 1 件以上。表は checkout の絶対パスで解決する。`case` 行の不在・複数一致・`esac` 不在・抽出 0 件・形の合わない行は FAIL |
| TC-10 | unit（AC-4 変異） | 抽出対象テキスト・対応表・`KNOWN_GAPS` を引数で渡す | (a) 写しに架空パターン `foo/bar.sh` を追加（対応表に無いキー） (b) 1 arm を 2 行に分ける (c) 行の形は正しいが未対応構文（`foo/[ab].sh`・`a\|\|b`・`$x/y.sh`・`a/../b`） (d) 写しから 1 パターンを消す（対応表の陳腐化） (e) 対応表の写像先を ho-paths.md に無い文字列にする (f) 代表パスを EH-3 の範囲外（例 `.codex/hooks/x.py`）にする (g) `KNOWN_GAPS` に arbiter で HO になるパス（例 `.claude/rules/x.md`）を足す（陳腐化） (h) `KNOWN_GAPS` に EH-3 の範囲外のパスを足す (i) 1 行の代表パスを空リストにする（R-020） (j) `KNOWN_GAPS` から `.claude/rules/*.md` の組を消す、または別キーのパスに差し替える（深さ代表の欠落 / R-021） | (a)〜(j) すべて FAIL。失敗リストに期待する種別と対象が含まれることを確認する（例: (a) は `keyset` に `foo/bar.sh`。組に帰属しない失敗も検出 / R-031） |
| TC-10b | unit（AC-4 正常系 / R-022・R-028） | 解決済みパターン集合で `.claude/settings.local.json` 行を `.claude/settings*.json` 行より前へ移したものを、検査関数に直接渡す | 検査関数 | PASS。かつ `.claude/settings.local.json` の first-match が実際に変わったことを同じテスト内で確認する |
| TC-10c | unit（AC-4 変異 / R-025・R-026） | 検査関数に直接渡す | (k) 代表パス `scripts/hooks/../x.sh`（unsafe-path） (l) 深さ代表 `scripts/hooks/./x.sh` (m) `KNOWN_GAPS` のパスを `.CLAUDE/rules/a/x.md` に差し替え (n) 代表パスに NUL のみを含める (n1) 代表パスに空白のみを含める (n2) `KNOWN_GAPS` の 1 パスに NUL のみを含める (n3) `KNOWN_GAPS` の 1 パスに空白のみを含める（(n)〜(n3) は各回、正常な深さ代表の `*` が吸収する位置に不正文字を 1 文字だけ挿入し、正常な入力から 1 パスだけ変える。例 `.claude/rules/a<NUL>b/x.md` / R-034・R-036・R-039・R-041）(o) 代表パス `.claude/settings.local.json` の写像先を `.claude/settings.example.json`（表に実在、単体では不一致）にする（R-040） | (k)(l) は `form` 失敗、(n)〜(n3) は各回で対象パスの `form` 失敗の理由が `charset` であることが必須、(m) は `form` または `gap`、(o) は `pair` の検査項目 `iv-a` のみ失敗（`ii`・`iii`・`iv-b` は成立） |、(m) は `form` または `gap` |
| TC-10d | unit（解決元 / R-027） | 一時 checkout の写しで `docs/ai/ai-loop/ho-paths.md` を別表への symlink にする | 解決関数 | FAIL（読む前に検出） |
| TC-20 | RED 証跡手順（テストとして追加しない / R-032） | 85a25c72 の ho-paths.md を `git show` で scratchpad に取り出してパース、対応表は plan.md D-3 のまま | 検査関数に直接渡す | `depth` の失敗キー集合が 6 キー（commands 2・agents 2・`.codex/hooks/*.sh`・`.cursor/hooks/*.sh`）と完全一致し、`pair`・`depth` 以外の失敗 0 件（R-035）。かつ、失敗した (EH-3 キー, 代表パス, 写像先) の組の集合が、新規 7 パターン（#1226 の 5 + `.claude/commands/**/*.md`・`.claude/agents/**/*.md`）を写像先に持つ 15 組（9 キー）と完全一致し、15 組それぞれの失敗検査項目の集合が `{ii, iv-b}` と完全一致する（R-029 / R-037 / R-040）。最初の失敗で打ち切らない |
| TC-11 | integration | `sh scripts/sync-plugin-plangate.sh` 実行後 | 同梱 `references/ho-paths.md` | 追加行が反映され、コミット済み生成物との差分 0（drift-check と同じ比較） |
| TC-12 | integration | 同梱の写しを、上流の `docs/ai/ai-loop/ho-paths.md` が無い cwd（scratchpad）で実行（R-004） | 同梱 `scripts/test_arbiter.py` | PASS（TC-09 は skip）。CLI の `ho_paths_source` が同梱 `references/ho-paths.md` を指す |
| TC-13 | RED | 変更前 ho-paths.md（85a25c72） | TC-01〜TC-07, TC-09 | FAIL（テスト名を evidence に記録） |
| TC-14 | RED（CLI） | 同上、入力は TC-06 と同条件 | Issue 再現手順（`changed_files=[".codex/hooks/eh-bridge.sh"]`、`allowed_paths` に同パス） | 変更前 `AUTO_APPROVED` / exit 0、変更後 `HUMAN_ESCALATED` / exit 2 |
| TC-15 | 変異 | 追加 5 行を 1 行ずつ消した ho-paths.md を `resolve_ho_patterns(cli_path)` で与える | TC-01〜05 | 消した行に対応するテストだけ FAIL（5/5）。各回の source と assertion を記録 |
| TC-16 | 回帰 | 変更後 | `python3 scripts/ai-loop/test_arbiter.py` / `sh tests/run-tests.sh` | 新規 FAIL 0、所要は S-0 比 +60 秒未満 |
| TC-17 | 変異（深さ / R-033） | `.codex/hooks/**/*.sh` を `.codex/hooks/*.sh` に縮めた表のパース結果（対応表の写像先も同じ文字列に合わせる） | TC-07 / 検査関数に直接渡す | TC-07 FAIL。検査関数の `pair` 失敗に `.codex/hooks/a/x.sh` の失敗検査項目が `{iv-a, iv-b}` で、同じ組に `ii` が無い |
| TC-18 | positive control | ta-125 を **`sh tests/run-tests.sh` 経由**で実行（変異は一時コピーで行い、作業ツリーを変えない） | (a) 正常 (b) AC-4 テストが skip する配置 (c) 対応表に無い EH-3 パターンを足した写しを与えた状態 (d) テスト名を誤って 0 件ロード (e) runner を checkout 外の cwd から起動（R-023: 表を checkout の絶対パスで解決し PASS、`ho_paths_source` が checkout の表） | (a)(e) 収集され PASS (b)(c)(d) runner の fail が加算され全体が非 0 |
| TC-19 | integration | ta-30 TC-08 を上流表の無い cwd で実行する形に変更した後（exec での変更） | 上流表の無い一時 cwd で展開先 arbiter を実行 | `ho_paths_source` を解決済みパスで比較して展開先 `references/ho-paths.md`、かつその実体が展開ツリー内（symlink で上流を指していない / R-019）。展開先の表を消すと fail-closed（全件 escalate）で TC-08 が FAIL |

## エッジケース

- `./.codex/hooks/eh-bridge.sh`: 正規化後に一致したパターンと分類（`.codex/hooks/**/*.sh` / `HO-hook`）まで確認する（boundary の値だけでは見ない / R-007）
- `.codex/hooks/../hooks/eh-bridge.sh`: `..` は正規化前に拒否され `unsafe-path` として touches-HO になる。新パターンの有無に関係なく通るので、AC-3 の証拠には使わない。直接呼び出しで `unsafe-path`、CLI で入力エラー・exit 1 を確認するに留める（R-007）
- 大文字小文字（`.Codex/hooks.json`）: arbiter は区別するため `clean` になる。plan.md K-2 の既知クラスとして記録し、テストは追加しない
- 複数ファイル混在（clean + HO）: 既存の「1 件でも該当すれば touches-HO」テストで担保済み

## 自動化

全 TC はコマンドで再実行可能。TC-13 / TC-15 は exec 中に一時ファイル（scratchpad）で行い、ログを `evidence/test-runs/` に残す。
