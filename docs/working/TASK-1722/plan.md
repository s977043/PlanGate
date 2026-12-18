---
task_id: TASK-1722
artifact_type: plan
schema_version: 1
status: draft
mode: high-risk
related_issue: https://github.com/s977043/plangate/issues/1722
created_by: AI（C-3 前 draft）
---

# TASK-1722 Implementation Plan — ho-paths.md に #1226 の HO 5 パターンを追加し、EH-3 正本との差を検出する

## Goal

arbiter（`scripts/ai-loop/arbiter.py`）が読む `docs/ai/ai-loop/ho-paths.md` の「HO パス一覧」に、#1226 で EH-3 の Hardening Override 対象へ加えた 5 パターンを登録し、該当パスを含む run が `HUMAN_ESCALATED`（priority 1: touches-HO）になる状態にする。あわせて、EH-3 正本（`scripts/hooks/check-plan-hash.sh` の `_override=0` 直後の `case` ブロック）と `ho-paths.md` の差を test で検出し、同型の取りこぼしの再発を止める。

## Context

- 背景: pbi-input.md「Context / Why」。Issue #1722 の再現で `.codex/hooks/eh-bridge.sh` 単独の変更が `AUTO_APPROVED`（exit 0）
- 正本: `scripts/hooks/check-plan-hash.sh` の `_override=0` 直後の `case` ブロック（`esac` まで。行番号で参照しない）
- 関連: #1226（HO 対象の拡張）/ #809（ho-paths.md の実行時パース）/ #842（plugin 配下の HO 区分）
- Requirement refs: pbi-input.md AC-1〜AC-5

## Scope

### In Scope

| ファイル | 変更 |
|---|---|
| `docs/ai/ai-loop/ho-paths.md` | HO パス一覧の末尾に 7 行（#1226 の 5 行 + Q-1 の `.claude/commands/**/*.md`・`.claude/agents/**/*.md`）を追加。「パターンマッチの例」に例を追加 |
| `scripts/ai-loop/test_arbiter.py` | 5 パターンの touches-HO テスト / arbitrate の HUMAN_ESCALATED テスト / EH-3 正本との差の検出テスト（AC-4、対応表モデル）/ パース件数下限と docstring の件数を更新 |
| `plugin/plangate/skills/ai-loop-cycle/references/ho-paths.md` ほか | `sh scripts/sync-plugin-plangate.sh` の生成物（手編集しない） |
| `tests/extras/ta-125-ho-paths-parity.sh`（新規） | 上流の `test_arbiter.py` の AC-4 テストを実行し、skip を FAIL とする入口（Q-2 案 A）。番号は origin/main・open PR・リモートブランチで空きを確認済み（2026-12-16: ta-122 は #1672、ta-124 は #1721 が使用、ta-125 は未使用。exec 開始時に再確認） |
| `tests/extras/README.md` | ta-125 の 1 行 |
| `tests/extras/ta-30-install-skills.sh` | TC-08 を上流表の無い cwd で実行し、解決元を照合する形に変更（exec での変更 / Q-2 案 A / R-013） |

### Out of Scope

- `scripts/hooks/check-plan-hash.sh`・`.claude/rules/mode-classification.md`・`.github/workflows/` ほか HO パスの変更（今回は読むだけ）
- `scripts/ai-loop/arbiter.py` のロジック変更（パターン記法・照合の大文字小文字の扱いを含む）
- 変更パスの供給側（`scripts/ai-loop/collector.py` 等）の変更。改名元パスの扱いは残存脅威に記録（R-006）
- Q-1 で `KNOWN_GAPS` に入れた既存行の深さの差（`.claude/rules/` と `.github/workflows/` の入れ子）の是正。V2 候補として handoff に送る

> 実装中にスコープ外の不具合を見つけたら、その場で直さず handoff の既知課題・V2 候補へ分離する。

## 論点の結論

### D-1: 5 パターンの HO 分類（新分類は作らない）

| 追加パターン | 分類 | 理由 |
|---|---|---|
| `.codex/hooks.json` | HO-settings | Codex の hook 配線。`.claude/settings*.json` の hooks と同じ役割で、#1226 はこの非対称の解消が目的 |
| `.cursor/hooks.json` | HO-settings | 同上（Cursor） |
| `.codex/hooks/**/*.sh` | HO-hook | EH ブリッジ本体（`eh-bridge.sh`）。`scripts/hooks/**` と同じく安全装置の物理実装 |
| `.cursor/hooks/**/*.sh` | HO-hook | 同上（`plangate-eh1-plan.sh` / `plangate-eh2-c3.sh`） |
| `scripts/check-approval-token-write.sh` | HO-hook | EH-13 本体。`scripts/hooks/` の外にあるため既存行では拾えない |

分類定義表（「## 分類定義」）は変更しない。HO-settings の説明「Human-owned 設定ファイル（self-mod guard 対象）」は Provider 別の hook 配線にもそのまま当てはまる。

### D-2: `.codex/hooks/*.sh` は 1 セグメントで足りるか → `**/*.sh` を採る

- 実在ファイル（85a25c72）: `.codex/hooks/eh-bridge.sh`、`.cursor/hooks/plangate-eh1-plan.sh`、`.cursor/hooks/plangate-eh2-c3.sh`。いずれも 1 階層で、現状だけなら `*.sh` で足りる
- ただし EH-3 側はシェルの `case` パターンで、`*` は `/` もまたぐ（`.codex/hooks/a/b.sh` も HO）。arbiter の `*` は 1 セグメント（`_ho_pattern_to_regex`）なので、`*.sh` と書くと**サブディレクトリに置いたスクリプトだけ arbiter を素通りする**
- arbiter 記法では `**/*.sh` が「0 階層以上 + `.sh`」になる（`(?:[^/]+/)*[^/]*\.sh`）。EH-3 と同じ範囲を、拡張子を広げずに表せる。exec で `.codex/hooks/eh-bridge.sh`（0 階層）と `.codex/hooks/a/b.sh`（1 階層）の両方が一致することをテストで確かめる（TC-07）
- 既存行の同型の差（K-1）は今回直さない

### D-3: AC-4（EH-3 正本と ho-paths.md の差の検出）→ 今回入れる（対応表モデル / Q-3 案 S）

- 入れる理由: 本 Issue は「EH-3 を拡張したが ho-paths.md への転記を忘れた」型であり、件数テスト（`>= 21`）も本文との突き合わせテスト（`test_ho_pattern_drift_against_source_of_truth`）も、**EH-3 側の正本を見ていない**ので検出できなかった。同じ穴は次の HO 拡張でも開く
- モデル: C-2 R1〜R3 で採っていた「EH-3 のシェルパターンを合成パスに展開して arbiter に通す」方式は、毎ラウンド新しい失敗クラス（例外の陳腐化・候補数の爆発・git index の差し替え）を生んだため廃止した（Human 決定 2026-12-16 / Q-3 案 S）。代わりに `test_arbiter.py` に **対応表**（EH-3 パターン → ho-paths.md パターン + 代表パス）を持ち、Human が C-3 で対応表の中身を確認する
- 実装（検出ロジックは `test_arbiter.py` に置き、arbiter 本体は変えない。`git ls-files` も展開も使わない）:
  1. 抽出: `check-plan-hash.sh` で `_override=0` の直後に来る `case "$_ho_key" in` を一意に特定し、`esac` までの**コメント・空行を除く全行**を消費する。各行は `<pat>[|<pat>...]) _override=1 ;;` の形であること。この形でない行が 1 行でもあれば FAIL（R-002）。`case` 行の不在・複数一致・`esac` 不在・抽出 0 件も FAIL。行番号に依存しない
     - 各選択肢を `[a-z0-9_./*-]+` で全体一致させ、空の選択肢（`a||b`）・空・`.`・`..` セグメントも FAIL（R-010 / R-015）。EH-3 側で新しい構文を使い始めたら、検出テストを先に直す合図にする
  2. 対応表 `EH3_TO_HO_PATHS`（下表。キー = EH-3 パターン文字列、値 = ho-paths.md のパターン + 代表パス 1〜3 件）に対して次の 4 点を検査する:
     - (i) **キー集合の完全一致**: 抽出した EH-3 パターン集合 == 対応表のキー集合。EH-3 に増えた（転記漏れ）・消えた（対応表の陳腐化）の両方を FAIL にする。本 Issue の型はここで止まる
     - (ii) **写像先の実在**: 値の ho-paths.md パターンが、`resolve_ho_patterns` で読んだ上流の表に文字列として存在する
     - (p) **パスの正規形**（R-025 / R-034）: 代表パス・`KNOWN_GAPS` のパスはすべて文字集合 `[A-Za-z0-9_./-]` だけからなる正規の Git 相対パス（空・`.`・`..` セグメントなし、先頭 `/`・`./` なし、`//` なし。NUL・制御文字・空白は文字集合で拒否）であること。(iv) で `unsafe-path` 分類の一致は失敗扱い。代表パスと `KNOWN_GAPS` のパスは、キーのリテラル部分を**大文字小文字まで同じ表記**で含むこと（`fnmatchcase` を小文字化せずに当てる。例外は K-2 の `AGENTS.md` / `CLAUDE.md` の 2 キーのみ。R-026）
     - (o) **代表パスの件数**: 各行の代表パスが 1〜3 件であること。空リストで (iii)(iv) を 1 回も実行せずに通る経路を塞ぐ（R-020）
     - (iii) **代表パスが EH-3 の範囲内**: 各代表パスを小文字化し、Python `fnmatch.fnmatchcase`（`*` が `/` をまたぐ。抽出文法で `?`・`[` を禁止済みのためシェル `case` と同じ意味）でキーの EH-3 パターンに一致すること。代表パスが EH-3 の範囲外へずれて「通るが何も守らない」状態を防ぐ
     - (iv) **代表パスが arbiter で HO**: 次の 2 点を別々に検査する。first-match で返るパターン文字列には依存しない（表の並べ替えで正常な HO 判定が FAIL しないように / R-022）
       - `iv-a`: 写像先パターン単体（`_ho_pattern_to_regex` で変換）が代表パスに直接一致する
       - `iv-b`: 解決済みパターン集合での `boundary_check([代表パス])` が touches-HO を返し、一致エントリが非空
       - 失敗検査項目は `iv-a` / `iv-b` を区別して返す（R-040）
  3. 既知の差の明示（K-1 / R-009 の陳腐化対策を対応表モデルで引き継ぐ）: Q-1 で V2 に送った深さの差は `KNOWN_GAPS`（**EH-3 キーと具体パスの組**の集合）としてテストに持ち、次を検査する（R-021）:
     - (v) 各組のパスがそのキーの EH-3 パターンの範囲内（iii と同じ判定）かつ arbiter で clean。誰かが是正して HO になったら FAIL し、組を外す作業を強制する
     - (vi) **深さ代表の必須化**: `*` を含む EH-3 キーごとに、キーをリテラル部分と `*` に分けて照合したとき、いずれかの `*` の一致範囲が `/` を 1 つ以上含むパス（深さ代表。(p) を満たすもの）が、そのキーの代表パス（HO であること）か `KNOWN_GAPS` の組（clean であること）のどちらかに少なくとも 1 件あること。これにより `KNOWN_GAPS` の組を是正せずに消す・別キーのパスへ差し替える操作は、そのキーの深さ代表が欠けて FAIL する
     - 組の追加・削除は C-3 / C-4 の Human レビュー対象（テストは自身の書き換えを防げない。K-4）
  4. 表の解決元の固定（R-023 / R-027）: AC-4 は 2 つの関数に分ける
     - 解決: テストファイルの位置から checkout ルートを**物理解決**し、`<root>/docs/ai/ai-loop/ho-paths.md` の経路上に symlink が無いこと（`os.path.islink` を各要素で確認）を読む前に検査してから、その絶対パスを `resolve_ho_patterns(cli_path)` に渡し、`ho_paths_source` が同じ文字列であることを確認する
     - 検査: 解決済みのパターン集合・EH-3 テキスト・対応表・`KNOWN_GAPS` を引数で受けて (i)〜(vi) を行う。TC-09 は解決→検査、TC-10 / TC-10b の変異は検査関数に直接入力を渡す（正本固定と変異入力が衝突しない / R-028）
  5. 検査関数は最初の失敗で打ち切らず、失敗を**種別付き**で全件返す（R-029 / R-031）: `extract`（抽出・文法）/ `keyset`（(i) の過不足キー）/ `count`（(o)）/ `form`（(p)。理由 ∈ {`charset`, `segment`, `literal`} の閉じた値域で、1 パスに該当する理由を全件返す / R-044）/ `pair`（(EH-3 キー, 代表パス, 写像先) 単位の (ii)(iii)(iv)）/ `gap`（(v)）/ `depth`（(vi) のキー）。テストは「失敗リストが空」で PASS とし、変異テストは期待する種別と対象が含まれることを確認する
  - TC-20（変更前の表での RED）は `test_arbiter.py` に**テストとして追加しない**。exec の証跡手順として、85a25c72 の ho-paths.md を `git show` で scratchpad に取り出してパースし、検査関数に直接渡す。期待は「`pair` の失敗集合が新規 7 パターンを写像先に持つ組と完全一致し、`depth` の失敗キー集合が 6 キー（`.claude/commands/*.md`・`.claude/commands/*/*.md`・`.claude/agents/*.md`・`.claude/agents/*/*.md`・`.codex/hooks/*.sh`・`.cursor/hooks/*.sh`。旧表では深さ代表が clean になる）と完全一致し、それ以外の種別が 0 件」（R-035）。`pair` は 15 組（9 キー）で、各組の失敗検査項目が `{ii, iv-b}` と完全一致すること（R-037 / R-040。旧表でも写像先単体は代表パスに一致するため `iv-a` は失敗しない）。`form` の失敗は理由（`charset` / `segment` / `literal`）を持つ（R-041）。`pair` の各失敗は失敗した検査項目（`ii` / `iii` / `iv-a` / `iv-b` / R-043）を持つ（通常の全件実行と旧版入力が衝突しない / R-032）
  4. 照合でパターン文字列どうしを直接比べない理由: EH-3 の `_ho_key` は小文字化済み（`agents.md|claude.md`）、arbiter は大文字小文字を区別し `CLAUDE.md` / `AGENTS.md` で登録している（K-2）。対応表は代表パスを実在の表記（`CLAUDE.md`）で持ち、(iii) は小文字化して判定する
  6. 実行経路（Q-2 案 A / Human 決定）: 上流の `test_arbiter.py` は CI で直接は走らない（`ta-30` TC-08 が plugin 同梱の写しを実行するのみで、写しには `check-plan-hash.sh` が無い）。新規 `tests/extras/ta-125-ho-paths-parity.sh` で上流の AC-4 テストを実行し、skip を FAIL として扱う（R-003 / R-012）。`check-plan-hash.sh` が見つからないときテストは skip するが、ta-125 側が skip を FAIL にする
- 失うもの（Human が受け入れたトレードオフ）: 「代表パスが EH-3 の範囲を網羅しているか」の自動検査。これは対応表の C-3 / C-4 Human レビューに置く。残存脅威として handoff に記録する

#### 対応表（C-3 で Human が確認する内容）

| EH-3 パターン | ho-paths.md パターン | 代表パス |
|---|---|---|
| `.claude/rules/*.md` | `.claude/rules/*.md` | `.claude/rules/x.md` |
| `.claude/settings.json` | `.claude/settings*.json` | `.claude/settings.json` |
| `.claude/settings.local.json` | `.claude/settings*.json` | `.claude/settings.local.json` |
| `.claude/settings.example.json` | `.claude/settings*.json` | `.claude/settings.example.json` |
| `.claude/commands/*.md` | `.claude/commands/*.md` | `.claude/commands/x.md` / 深さ代表 `.claude/commands/a/x.md` → `.claude/commands/**/*.md` |
| `.claude/commands/*/*.md` | `.claude/commands/**/*.md`（新規 / Q-1） | `.claude/commands/a/x.md`、`.claude/commands/a/b/x.md` |
| `.claude/agents/*.md` | `.claude/agents/*.md` | `.claude/agents/x.md` / 深さ代表 `.claude/agents/a/x.md` → `.claude/agents/**/*.md` |
| `.claude/agents/*/*.md` | `.claude/agents/**/*.md`（新規 / Q-1） | `.claude/agents/a/x.md`、`.claude/agents/a/b/x.md` |
| `scripts/hooks/*.sh` | `scripts/hooks/**` | `scripts/hooks/x.sh`、`scripts/hooks/a/x.sh` |
| `bin/plangate` | `bin/plangate` | `bin/plangate` |
| `schemas/*.schema.json` | `schemas/**` | `schemas/x.schema.json`、`schemas/a/x.schema.json` |
| `.github/workflows/*.yml` | `.github/workflows/*.yml` | `.github/workflows/x.yml` |
| `.github/workflows/*.yaml` | `.github/workflows/*.yaml` | `.github/workflows/x.yaml` |
| `agents.md` | `AGENTS.md` | `AGENTS.md` |
| `claude.md` | `CLAUDE.md` | `CLAUDE.md` |
| `.codex/hooks.json` | `.codex/hooks.json`（新規） | `.codex/hooks.json` |
| `.cursor/hooks.json` | `.cursor/hooks.json`（新規） | `.cursor/hooks.json` |
| `.codex/hooks/*.sh` | `.codex/hooks/**/*.sh`（新規） | `.codex/hooks/eh-bridge.sh`、`.codex/hooks/a/x.sh`、`.codex/hooks/a/b/x.sh` |
| `.cursor/hooks/*.sh` | `.cursor/hooks/**/*.sh`（新規） | `.cursor/hooks/plangate-eh1-plan.sh`、`.cursor/hooks/a/x.sh`、`.cursor/hooks/a/b/x.sh` |
| `scripts/check-approval-token-write.sh` | `scripts/check-approval-token-write.sh`（新規） | `scripts/check-approval-token-write.sh` |

`KNOWN_GAPS`（Q-1 で V2 に送る深さの差。EH-3 キーとパスの組。arbiter で clean のままであることを検査する）: (`.claude/rules/*.md`, `.claude/rules/a/x.md`)、(`.github/workflows/*.yml`, `.github/workflows/a/x.yml`)、(`.github/workflows/*.yaml`, `.github/workflows/a/x.yaml`)

深さ代表（vi）の内訳: `*` を含むキー 11 件のうち、commands / agents の各 2 キー・`scripts/hooks/*.sh`・`schemas/*.schema.json`・`.codex/hooks/*.sh`・`.cursor/hooks/*.sh` は代表パス側（HO）、`.claude/rules/*.md`・`.github/workflows/*.yml`・`.github/workflows/*.yaml` は `KNOWN_GAPS` 側（clean）。`.claude/commands/*.md` と `.claude/agents/*.md` のキーにも深さ代表を置く（表の「→」。実装では代表パスごとに写像先パターンを持つ `{EH-3 キー: [(代表パス, ho-paths.md パターン), ...]}` の形にし、(ii)(iv) は組ごとに検査する）

- 既に見えている差の扱い（Human 決定 2026-12-16 / Q-1 案 A）:
  - `.claude/commands/` / `.claude/agents/`: `**/*.md` の行を足して EH-3 と揃える（分類 HO-rules、2 行。既存の 1 階層の行は残す）
  - `.claude/rules/*.md` / `.github/workflows/*.yml|*.yaml`: `KNOWN_GAPS` に入れて V2 へ（rules の入れ子は L0 正本の配置規約外、workflows の入れ子は GitHub が実行しない）
  - `agents.md|claude.md`（小文字）: K-2。対応表の代表パスを実在表記にして扱い、小文字表記は残存脅威（K-2）

### D-4: 変更前のコードで新テストが FAIL することの実証

| 段 | 方法 | 期待 |
|---|---|---|
| RED-1 | 新テストを先に追加し、変更前の `ho-paths.md`（85a25c72）のまま `python3 scripts/ai-loop/test_arbiter.py` | 5 パターンのテスト・arbitrate テスト・AC-4 テストが FAIL（パターンごとに FAIL 名を記録） |
| RED-2 | Issue 再現と同条件で、**`allowed_paths` に対象パスを含めた**入力（priority 1.5 のスコープ違反で escalate しないようにする / R-005）を、変更前の `ho-paths.md` で arbiter CLI に与える | `AUTO_APPROVED` / exit 0 |
| GREEN | ho-paths.md 変更後に同じ 2 つを同一入力で再実行 | 全 PASS / `HUMAN_ESCALATED`・priority 1 touches-HO・exit 2 |
| 変異 | 追加 5 行を **1 行ずつ** 消した ho-paths.md を `resolve_ho_patterns(cli_path)` で与え、対応するテストだけが FAIL すること。各回の `ho_paths_source` と FAIL した assertion を記録 | 5/5 で対応テストが FAIL |
| 変異（深さ） | `.codex/hooks/**/*.sh` を `.codex/hooks/*.sh` に縮めた ho-paths.md で TC-07 が FAIL し、縮めた表のパース結果と、写像先を同じ文字列に縮めた対応表を検査関数に直接渡したとき `pair` 失敗に代表パス `.codex/hooks/a/x.sh` の失敗検査項目が `{iv-a, iv-b}` で、同じ組に `ii` が出ないこと（写像先欠落だけで合格としない / R-001・R-033） | FAIL |
| 変異（AC-4） | 抽出対象テキスト・パターン集合・対応表・`KNOWN_GAPS` を検査関数に直接渡し、HO ファイルを書き換えずに TC-10 (a)〜(j)・TC-10b・TC-10c (k)〜(n3)・TC-10d・TC-17 を与える | 期待する種別・対象・検査項目で FAIL（TC-10b は PASS） |

ログは `evidence/test-runs/` に保存する。

## Work Breakdown

| Step | 内容 | Output | 🚩 |
|---|---|---|---|
| S-0 | ベースライン: 変更前で `test_arbiter.py` 全 PASS、RED-2、`sh tests/run-tests.sh` の所要時間を記録 | evidence/test-runs/baseline.log | 🚩 既存テストが緑であること |
| S-1 | 新テスト追加（TC-01〜TC-10d, TC-17。TC-20 は追加しない）→ RED-1。TC-20 の証跡手順で AC-4 の失敗集合が期待どおり（`pair` 組集合・`depth` 6 キー・他 0 件）であることを実測で確認 | test_arbiter.py / red.log | 🚩 期待どおり FAIL・差が対応表の新規行の範囲内 |
| S-2 | ho-paths.md の末尾に 7 行と例、「touches-HO 判定ルール」節の残存脅威（K-3）段落を追加し、最終形にしてから GREEN（以後に表・テストを再編集したら S-2〜S-4 の証跡を取り直す / R-030） | ho-paths.md / green.log | 🚩 全 PASS |
| S-3 | 変異注入（D-4） | mutation.log | 🚩 5/5 + 深さ + AC-4 |
| S-4 | `sh scripts/sync-plugin-plangate.sh` → コミット済み生成物との差分 0 を確認（drift-check と同じ比較）。plugin 同梱の写しを、**上流の ho-paths.md が無い cwd** で実行し、`ho_paths_source` が同梱の表を指すことを確認（R-004） | plugin 差分 / plugin.log | 🚩 drift 0・PASS・source が同梱 |
| S-4b | ta-125 を追加し、ta-30 TC-08 を上流表の無い cwd で実行する形に直す。AC-4 を壊した状態で ta-125 が FAIL することを確認（TC-18 / TC-19） | ta-125 / ta-30 / ta125.log | 🚩 positive control |
| S-5 | `sh tests/run-tests.sh`（CI の test.yml と同じ入口）で回帰確認 | run-tests.log | 🚩 新規 FAIL 0 |
| S-6 | V-3 外部レビュー（2 ラウンド以上、§7-quater） | review-external.md 追記 | 🚩 新クラスが出なくなるまで |

## Testing Strategy

- Unit: `scripts/ai-loop/test_arbiter.py`（`BoundaryCheckTests` に追加、`arbitrate` 経路は既存の priority 1 テストの形を踏襲）
- Integration: arbiter CLI に JSON 入力を与え、decision と exit code を確認（Issue の再現表と同形）
- 配布物: plugin 同梱の `scripts/test_arbiter.py` を同梱の `references/ho-paths.md` で実行（ta-30 TC-08 経路）
- 変異注入: D-4
- E2E: 該当なし（UI なし）
- 動作検証自動化: 上記はすべてコマンドで再実行できる

## 敵対レビューのラウンド設計（review-principles.md §7-quater）

本 PBI は Mode=high-risk かつ承認境界（HO 判定）に触れるため、**C-2・V-3 とも 2 ラウンド以上**を下限とする（上限は定めない）。

- R1: 設計妥当性（AC 網羅・分類・パターン記法）とコードベース整合（arbiter の照合意味論・sync・CI 経路）
- R2 以降: 前ラウンドの是正を疑う — (1) 追加したパターンを別表記で素通りできないか（`./` 接頭辞・`..` 畳み込み・大文字小文字・サブディレクトリ） (2) AC-4 検出テスト自体が素通りしないか（抽出 0 件・skip 経路が上流でも発火する等） (3) パターン追加で正常系（`clean` であるべきパス）を巻き込んでいないか
- 収束判定: 新しい回避クラスが出なくなったこと（指摘ゼロではない）。回避クラス台帳を review-external.md に置く

## Stop Condition

次をすべて満たしたら exec を終える: AC-1〜AC-5 の TC が PASS / D-4 の RED・変異がすべて記録済み / V-3 が 2 ラウンド以上で新クラスなし / plugin drift 0。

## Replan Triggers（機械値）

| トリガー | 閾値 | 動作 |
|---|---|---|
| 変更ファイル数 | plan の In Scope 外のファイルが 1 件でも要る | 停止して再計画 |
| arbiter 本体の変更が要る | 1 行でも | 停止（Out of Scope。Human 判断） |
| 既存テストの FAIL | S-0 で 1 件以上 / S-5 で新規 1 件以上 | 停止して原因を記録 |
| 同じ修正の再試行 | 同じ結果が 2 回 | 停止して別案を提示 |
| AC-4 テストが対応表・`KNOWN_GAPS` の外の差を検出 | 1 件以上（対応表・`KNOWN_GAPS` の変更は C-3 承認済みの内容から 1 件でも変わる場合を含む） | 停止して Human に分類を問う |
| `sh tests/run-tests.sh` の所要 | S-0 のベースライン（同じマシン・同じ env）比 +60 秒以上 | 停止して原因を記録 |

## Risks & Mitigations

| ID | リスク | 対策 |
|---|---|---|
| RK-1 | `**/*.sh` の記法が想定どおり 0 階層に一致しない | TC-07 で 0 / 1 / 2 階層を実測 |
| RK-2 | 追加パターンが本来 clean のパス（例 `.codex/agents/*.toml`、`scripts/check-approval-token-write.sh.bak`）を巻き込む | TC-08 の negative control |
| RK-3 | AC-4 テストが上流 CI で走らず、実効がない | ta-125（Q-2 案 A）。V-1 で CI 上の実行経路を実測し（ta-125 が runner に収集されたログ）、走っていなければ FAIL として扱う（PASS 扱いにしない） |
| RK-4 | ho-paths.md 自身が HO-contract のため、変更 run は ai-loop では必ず escalate | 想定どおり。C-3 / C-4 は Human |
| RK-5 | plugin の写しを手編集してしまう | sync スクリプトのみで生成。drift-check job で確認 |

## 既知のクラスと残存脅威モデル（今回は直さない）

- K-1: EH-3 の `case` の `*` は `/` をまたぐが、ho-paths.md の既存行の一部は 1 セグメント（D-3 の差の一覧）。新規 5 行は D-2 で揃え、commands / agents は Q-1 で `**/*.md` を足す。rules / workflows は `KNOWN_GAPS` に具体パスで明記し V2（D-3 の 3）
- K-4（Q-3 案 S のトレードオフ）: AC-4 が保証するのは「EH-3 のパターン集合と対応表のキー集合の一致」と「代表パスが EH-3 の範囲内かつ arbiter で HO」まで。代表パスが EH-3 パターンの範囲を網羅しているかは自動検査しない（例: 代表パスが 1 階層だけなら深い階層の取りこぼしは検出されない）。保証の主体は対応表の C-3 / C-4 Human レビュー
- K-2: arbiter は大文字小文字を区別する（`claude.md` / `.CODEX/hooks.json` は HO と判定されない）。EH-3 は小文字化して判定する。**今回追加する 5 パターンにも及ぶ**（R-016）。arbiter 本体の変更が要るため V2。AC-4 の (iii) は代表パスを小文字化して EH-3 と照合するが、(iv) は代表パスの実在表記で arbiter に通すので、この差は検出対象外と明記する（混在ケースの文字列テストは、arbiter を直す V2 PBI で RED として足す）
- K-3（R-006）: arbiter が守るのは「入力 `changed_files` に正規の Git パスとして載ったもの」だけ。次は守らない — (a) 改名の旧パス（供給側が新パスしか渡さない場合、HO からの移動を見落とす）(b) symlink の物理解決先（EH-3 は物理パスも照合するが arbiter は字句のみ）(c) 大文字小文字の別表記（K-2）。保証の主体は EH-3（編集時の物理判定）と C-4 の Human レビュー。arbiter は多層防御の 1 層
- 記載先: handoff.md の既知課題、および exec で ho-paths.md の「touches-HO 判定ルール」節に 1 段落（K-3 の (a)(b)(c) と保証の主体）を足す。コード側（arbiter.py の docstring）は Out of Scope のため handoff の V2 に送る

## Questions / Unknowns

Q-1〜Q-3 は Human 決定済み（2026-12-16、ユーザー原文「全部推奨案で」）。

- **Q-1 → 案 A**: `.claude/commands/` と `.claude/agents/` に `**/*.md` の行を足す（分類 HO-rules、既存の 1 階層の行は残す）。`.claude/rules/*.md` と `.github/workflows/*.yml|*.yaml` の入れ子は `KNOWN_GAPS` に入れて V2（D-3）
- **Q-2 → 案 A**: CI 経路を 2 点直す（exec での変更）。`tests/` は HO 外。`test.yml` は既に extras を全件 source するため workflow の変更は要らない
  - 新規 `tests/extras/ta-125-ho-paths-parity.sh`: checkout ルートを runner の既存変数（README の隔離規約に従う）から解決し、上流の `test_arbiter.py` の AC-4 テストを**完全修飾名で 1 件だけ**ロードして実行する。`testsRun == 1`・skip 0・成功の 3 条件を Python 側で構造化して判定し、満たさなければ runner の共有 `fail` カウンタを加算する。extras の bootstrap / finalize 規約に従う（R-012）
  - `tests/extras/ta-30-install-skills.sh` TC-08: 展開先の `test_arbiter.py` を、上流の表が無い一時 cwd からサブシェルで実行し、CLI が報告する `ho_paths_source` が展開先の `references/ho-paths.md` であることを照合する形に直す（R-004 の CI 側 / R-013 / R-019）
- **Q-3 → 案 S**: AC-4 を対応表モデルにする（D-3）。展開・候補数・git index・例外表の完全一致が不要になり、R-009（例外表側）/ R-011 / R-014 / R-017 / R-018 のクラスは前提ごと消える。失うものは K-4
- U-1: plugin 同梱の ho-paths.md 冒頭に sync が前置する雛形注記と、追加行のリンク変換に副作用がないか → S-4 で差分を目視

## Mode判定

**モード**: high-risk

**判定根拠**:
- 変更ファイル数: 5（ho-paths.md / test_arbiter.py / ta-125 / ta-30 / extras README。+ sync 生成物 2〜3）→ standard〜high-risk
- 受入基準数: 5 → standard
- 変更種別: 承認境界（HO 判定の機械層）の定義変更 → mode-classification.md 例外ルール「承認境界周辺の変更 → 最低 high」
- リスク: 取りこぼすと Human を通らずに AUTO_APPROVED になる → 高
- **最終判定**: high-risk（例外ルールによる引き上げ。`lite_eligible=false`、C-3 同期・人間必須）
