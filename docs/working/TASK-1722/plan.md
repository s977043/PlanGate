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
| `docs/ai/ai-loop/ho-paths.md` | HO パス一覧に 5 行（+ Q-1 で案 A のとき 2 行）を追加。「パターンマッチの例」に例を追加 |
| `scripts/ai-loop/test_arbiter.py` | 5 パターンの touches-HO テスト / arbitrate の HUMAN_ESCALATED テスト / EH-3 正本との差の検出テスト（AC-4）/ パース件数下限と docstring の件数を更新 |
| `plugin/plangate/skills/ai-loop-cycle/references/ho-paths.md` ほか | `sh scripts/sync-plugin-plangate.sh` の生成物（手編集しない） |
| `tests/extras/ta-125-ho-paths-parity.sh`（新規・**Q-2 案 A のときのみ**） | 上流の `test_arbiter.py` の AC-4 テストを実行し、skip を FAIL とする入口。番号は origin/main・open PR・リモートブランチで空きを確認済み（2026-12-16: ta-122 は #1672、ta-124 は #1721 が使用、ta-125 は未使用） |
| `tests/extras/README.md`（**Q-2 案 A のときのみ**） | ta-125 の 1 行 |
| `tests/extras/ta-30-install-skills.sh`（**Q-2 案 A のときのみ**） | TC-08 を上流表の無い cwd で実行し、解決元を照合（R-013） |

### Out of Scope

- `scripts/hooks/check-plan-hash.sh`・`.claude/rules/mode-classification.md`・`.github/workflows/` ほか HO パスの変更（今回は読むだけ）
- `scripts/ai-loop/arbiter.py` のロジック変更（パターン記法・照合の大文字小文字の扱いを含む）
- 変更パスの供給側（`scripts/ai-loop/collector.py` 等）の変更。改名元パスの扱いは残存脅威に記録（R-006）
- Q-1 で例外にした既存行の深さの差の是正。V2 候補として handoff に送る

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

### D-3: AC-4（EH-3 正本と ho-paths.md の差の検出）→ 今回入れる

- 入れる理由: 本 Issue は「EH-3 を拡張したが ho-paths.md への転記を忘れた」型であり、件数テスト（`>= 21`）も本文との突き合わせテスト（`test_ho_pattern_drift_against_source_of_truth`）も、**EH-3 側の正本を見ていない**ので検出できなかった。同じ穴は次の HO 拡張でも開く
- 実装（検出ロジックは `test_arbiter.py` に置き、arbiter 本体は変えない）:
  1. 抽出: `check-plan-hash.sh` で `_override=0` の直後に来る `case "$_ho_key" in` を一意に特定し、`esac` までの**コメント・空行を除く全行**を消費する。各行は `<pat>[|<pat>...]) _override=1 ;;` の形であること。この形でない行が 1 行でもあれば FAIL（一部の arm だけ形が変わって抽出から黙って落ちる事態を防ぐ / R-002）。`case` 行の不在・複数一致・`esac` 不在・抽出 0 件も FAIL。行番号に依存しない
     - `<pat>` の文法は**リテラル文字と `*` のみ**に限定する（現行 20 パターンはこの範囲）。`?`・`[`・`\`・引用符・空の選択肢（`a||b`）・候補を作れないパターンは明示 FAIL。EH-3 側で新しい構文を使い始めたら、検出テストを先に直す合図にする（R-010）
  2. 照合（各 EH-3 パターンについて、次のパスがすべて `arbiter.boundary_check` で touches-HO であること）:
     - 実在パス: `git ls-files` のうち、EH-3 と同じ意味（小文字化 + シェル `case` 相当。`*` は `/` をまたぐ）で一致するもの
     - 合成パス（実在の有無に関わらず常に作る / R-001・R-011）: `*` を含まないパターンはそのまま 1 件。`*` を含むパターンは、**各 `*` を独立に** `x`（1 セグメント）・`x/x`・`x/x/x` に置いた直積。前後のリテラル（例 `schemas/*.schema.json` の `.schema.json`）は保つ。空展開（`*`→空文字）は、結果が EH-3 で一致し、かつパスとして妥当（空セグメント・先頭 `.` だけのファイル名にならない）なときだけ候補に入れる
     - 照合では boundary の値だけでなく、**非空の一致パターン**が返ることを確かめる
  3. 例外（R-009）: 既存行の差（K-1 の深さ・K-2 の大文字小文字）は、**C-3 で承認した具体的な合成パスの集合**だけを例外表としてテストに持つ（パターンと深さの範囲で書かず、展開後のパスで固定する）。判定は「観測された差の集合 == 例外表」の**完全一致**:
     - 例外表に無い差がある → FAIL（新しい取りこぼし）
     - 例外表にあるのに差が観測されない → FAIL（例外の陳腐化。誰かが是正した、または EH-3 側が変わった。例外表から外す作業を強制する）
     - 今回追加する 5 パターンは例外 0 件
     - 差は `tracked`（実在パス由来）と `synthetic`（合成パス由来）を区別して持つ。完全一致は synthetic にだけ適用し、tracked の差は例外表に関係なく常に FAIL（承認済みの合成パスと同名のファイルが後から追跡対象に入っても素通りさせない / R-014）
  4. 実行量と入力の固定（R-017 / R-018）: 展開前にパターン単位・全体の候補数を見積もり、上限（パターン単位 27・全体 500）を超えたら対象 arm を示して即 FAIL。`git ls-files -z` はルートを固定し、`GIT_DIR` / `GIT_INDEX_FILE` / `GIT_WORK_TREE` / `GIT_CEILING_DIRECTORIES` 等を隔離した env で実行し、`git rev-parse --show-toplevel` が対象 root と一致することを確認する。git が使えない環境では skip ではなく FAIL（ta-125 側でも skip を FAIL とする）
  5. 文法の許可集合（R-015）: 各選択肢を `[a-z0-9_./*-]+` で全体一致させ、空・`.`・`..` セグメントも FAIL。`$` を含む arm の変異を TC-10 に足す
  4. 照合を実在パス + 合成パスで行い、パターン文字列どうしを比べない理由: EH-3 の `_ho_key` は小文字化済みで `agents.md|claude.md` と書かれているが、arbiter は大文字小文字を区別し `CLAUDE.md` / `AGENTS.md` で登録している。合成パスは EH-3 パターンを小文字のまま展開するため、この 2 パターンは実在パス（`CLAUDE.md` / `AGENTS.md`）での照合に限り、合成パスは大文字小文字の差（K-2）として例外表に入れる
  5. 実行経路: 上流の `test_arbiter.py` は CI で直接は走らない（`ta-30` TC-08 が plugin 同梱の写しを実行するのみで、写しには `check-plan-hash.sh` が無い）。そのため検出を **CI で回帰を止める層**にするには、上流で `test_arbiter.py` を走らせ、AC-4 テストの skip を FAIL として扱う入口が要る → **Q-2**（推奨: 新規 `tests/extras/ta-125-ho-paths-parity.sh`）。Q-2 で入口を足さない場合、AC-4 は**ローカル検査に留まり、CI での再発防止は未達**として handoff に明記する（PASS 扱いにしない / R-003）
- この検出で既に見えている差（85a25c72 で机上確認。exec の S-1 で実測して確定）:
  - `.claude/commands/*.md|*/*.md` / `.claude/agents/*.md|*/*.md`: EH-3 はシェルの `*` が `/` をまたぐので任意の深さ。ho-paths.md は 1 階層のみ → **Q-1**
  - `.claude/rules/*.md` / `.github/workflows/*.yml|*.yaml`: 同じく ho-paths.md は 1 階層のみ → **Q-1**
  - `agents.md|claude.md` の合成パス（小文字）: K-2 → 例外表

### D-4: 変更前のコードで新テストが FAIL することの実証

| 段 | 方法 | 期待 |
|---|---|---|
| RED-1 | 新テストを先に追加し、変更前の `ho-paths.md`（85a25c72）のまま `python3 scripts/ai-loop/test_arbiter.py` | 5 パターンのテスト・arbitrate テスト・AC-4 テストが FAIL（パターンごとに FAIL 名を記録） |
| RED-2 | Issue 再現と同条件で、**`allowed_paths` に対象パスを含めた**入力（priority 1.5 のスコープ違反で escalate しないようにする / R-005）を、変更前の `ho-paths.md` で arbiter CLI に与える | `AUTO_APPROVED` / exit 0 |
| GREEN | ho-paths.md 変更後に同じ 2 つを同一入力で再実行 | 全 PASS / `HUMAN_ESCALATED`・priority 1 touches-HO・exit 2 |
| 変異 | 追加 5 行を **1 行ずつ** 消した ho-paths.md を `resolve_ho_patterns(cli_path)` で与え、対応するテストだけが FAIL すること。各回の `ho_paths_source` と FAIL した assertion を記録 | 5/5 で対応テストが FAIL |
| 変異（深さ） | `.codex/hooks/**/*.sh` を `.codex/hooks/*.sh` に縮めた ho-paths.md で TC-07 と AC-4（1 階層・2 階層の合成パス）が FAIL すること（R-001） | FAIL |
| 変異（AC-4 抽出） | EH-3 `case` ブロックの写しに (a) 架空パターン `foo/bar.sh` を足す (b) 1 arm だけ形を崩す（`) _override=1 ;;` を 2 行に分ける）を与え、検出が FAIL すること。抽出対象テキストを引数で渡せる形にして、HO ファイルを書き換えずに行う（R-002） | (a)(b) とも FAIL |

ログは `evidence/test-runs/` に保存する。

## Work Breakdown

| Step | 内容 | Output | 🚩 |
|---|---|---|---|
| S-0 | ベースライン: 変更前で `test_arbiter.py` 全 PASS、RED-2、`sh tests/run-tests.sh` の所要時間を記録 | evidence/test-runs/baseline.log | 🚩 既存テストが緑であること |
| S-1 | 新テスト追加（TC-01〜TC-10, TC-17）→ RED-1。AC-4 が検出した差の一覧を実測で確定し、Q-1 の結論と照合 | test_arbiter.py / red.log | 🚩 期待どおり FAIL・差が Q-1 の範囲内 |
| S-2 | ho-paths.md に 5 行（+Q-1 の結論の行）と例を追加 → GREEN | ho-paths.md / green.log | 🚩 全 PASS |
| S-3 | 変異注入（D-4） | mutation.log | 🚩 5/5 + 深さ + AC-4 抽出 |
| S-4 | `sh scripts/sync-plugin-plangate.sh` → コミット済み生成物との差分 0 を確認（drift-check と同じ比較）。plugin 同梱の写しを、**上流の ho-paths.md が無い cwd** で実行し、`ho_paths_source` が同梱の表を指すことを確認（R-004） | plugin 差分 / plugin.log | 🚩 drift 0・PASS・source が同梱 |
| S-4b | （Q-2 案 A のとき）ta-125 を追加し、AC-4 を壊した状態で ta-125 が FAIL することを確認 | ta-125 / ta125.log | 🚩 positive control |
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
| AC-4 テストが既存行で追加の差を検出 | Q-1 で決めた範囲の外に 1 件以上 | 停止して Human に分類を問う |
| `sh tests/run-tests.sh` の所要 | S-0 のベースライン（同じマシン・同じ env）比 +60 秒以上 | 停止して原因を記録 |

## Risks & Mitigations

| ID | リスク | 対策 |
|---|---|---|
| RK-1 | `**/*.sh` の記法が想定どおり 0 階層に一致しない | TC-07 で 0 / 1 / 2 階層を実測 |
| RK-2 | 追加パターンが本来 clean のパス（例 `.codex/agents/*.toml`、`scripts/check-approval-token-write.sh.bak`）を巻き込む | TC-08 の negative control |
| RK-3 | AC-4 テストが上流 CI で走らず、実効がない | Q-2。V-1 で CI 上の実行経路を実測し、走っていなければ既知課題として明記（PASS 扱いにしない） |
| RK-4 | ho-paths.md 自身が HO-contract のため、変更 run は ai-loop では必ず escalate | 想定どおり。C-3 / C-4 は Human |
| RK-5 | plugin の写しを手編集してしまう | sync スクリプトのみで生成。drift-check job で確認 |

## 既知のクラスと残存脅威モデル（今回は直さない）

- K-1: EH-3 の `case` の `*` は `/` をまたぐが、ho-paths.md の既存行の一部は 1 セグメント（D-3 の差の一覧）。新規 5 行は D-2 で揃える。既存行は Q-1 の結論に従い、例外にしたものは AC-4 の例外表に展開後の合成パスで明記する（D-3 の 3）
- K-2: arbiter は大文字小文字を区別する（`claude.md` / `.CODEX/hooks.json` は HO と判定されない）。EH-3 は小文字化して判定する。**今回追加する 5 パターンにも及ぶ**（R-016）。arbiter 本体の変更が要るため V2。AC-4 は合成パスを小文字で作るので、この差は検出対象外と明記する（混在ケースの文字列テストは、arbiter を直す V2 PBI で RED として足す）
- K-3（R-006）: arbiter が守るのは「入力 `changed_files` に正規の Git パスとして載ったもの」だけ。次は守らない — (a) 改名の旧パス（供給側が新パスしか渡さない場合、HO からの移動を見落とす）(b) symlink の物理解決先（EH-3 は物理パスも照合するが arbiter は字句のみ）(c) 大文字小文字の別表記（K-2）。保証の主体は EH-3（編集時の物理判定）と C-4 の Human レビュー。arbiter は多層防御の 1 層
- 記載先: handoff.md の既知課題、および exec で ho-paths.md の「touches-HO 判定ルール」節に 1 段落（K-3 の (a)(b)(c) と保証の主体）を足す。コード側（arbiter.py の docstring）は Out of Scope のため handoff の V2 に送る

## Questions / Unknowns

- **Q-1（Human 判断）**: AC-4 が既存行で検出する深さの差（D-3 の一覧）をどう扱うか
  - 案 A（推奨）: `.claude/commands/` と `.claude/agents/` は `**/*.md` の行を足して EH-3 と揃える（分類 HO-rules、2 行。既存の 1 階層の行は残す）。`.claude/rules/*.md` と `.github/workflows/*.yml|*.yaml` は例外表に入れて V2 に送る（rules の入れ子は L0 正本の配置規約外、workflows の入れ子は GitHub が実行しない）
  - 案 B: 既存行の差はすべて例外表に入れ、本 PBI は 5 パターンだけに絞る。差は別 Issue
  - 案 C: 4 系統すべて `**` 系の行を足して揃える。例外表は K-2 のみになるが、ho-paths.md の既存の意味を変える範囲が最も広い
- **Q-2（Human 判断）**: AC-4 を CI で回帰を止める層にするか
  - 案 A（推奨）: CI 経路を 2 点直す。`tests/` は HO 外。`test.yml` は既に extras を全件 source するため workflow の変更は要らない
    - 新規 `tests/extras/ta-125-ho-paths-parity.sh`: checkout ルートを runner の既存変数（`FIXTURES_DIR` 等、README の隔離規約に従う）から解決し、上流の `test_arbiter.py` の AC-4 テストを**完全修飾名で 1 件だけ**ロードして実行する。`testsRun == 1`・skip 0・成功の 3 条件を Python 側で構造化して判定し（終了コードだけでは skip を判別できない）、満たさなければ runner の共有 `fail` カウンタを加算する。extras の bootstrap / finalize 規約に従う（R-012）
    - `tests/extras/ta-30-install-skills.sh` TC-08: 展開先の `test_arbiter.py` を、上流の表が無い一時 cwd からサブシェルで実行し、CLI が報告する `ho_paths_source` が展開先の `references/ho-paths.md` であることを照合する。現状は cwd の上流表が先に選ばれうるため、配布表の自立性を CI で保証していない（R-004 の CI 側 / R-013）
  - 案 B: 入れない。AC-4 はローカル検査に留め、CI での再発防止は未達として handoff の既知課題に書く
- **Q-3（Human 判断 / C-2 未収束を受けた設計モデルの見直し）**: C-2 は R1〜R3 の毎ラウンドで新しい失敗クラスが出た（R2: 例外の陳腐化、R3: 候補数の爆発・git index の差し替え）。いずれも AC-4 の「EH-3 のシェルパターンを合成パスに展開して arbiter に通す」モデルに由来する。§7-quater に従い、打ち切りではなくモデルを疑う時点と判断した
  - 案 S（推奨）: 展開をやめ、`test_arbiter.py` に**対応表**（EH-3 パターン → ho-paths.md のパターン + 代表パス 1〜3 件。代表パスは Human が C-3 で確認）を持つ。テストは (1) EH-3 から抽出したパターン集合 == 対応表のキー集合（EH-3 に増えた・消えたを検出）(2) 対応表の ho-paths.md パターンが表に実在 (3) 代表パスが arbiter で touches-HO、の 3 点。展開・候補数・例外表が不要になり、R-009/R-011/R-014/R-017 のクラスが構造的に消える。失うのは「対応表の代表パスが EH-3 の範囲を網羅しているか」の自動検査で、これは C-3/C-4 の Human レビューに置く
  - 案 K: 現行の展開モデル（R-009〜R-019 反映済み）で R4 以降を続ける
- U-1: plugin 同梱の ho-paths.md 冒頭に sync が前置する雛形注記と、追加行のリンク変換に副作用がないか → S-4 で差分を目視

## Mode判定

**モード**: high-risk

**判定根拠**:
- 変更ファイル数: 2〜5（Q-2 案 A で +3。+ sync 生成物 2〜3）→ standard
- 受入基準数: 5 → standard
- 変更種別: 承認境界（HO 判定の機械層）の定義変更 → mode-classification.md 例外ルール「承認境界周辺の変更 → 最低 high」
- リスク: 取りこぼすと Human を通らずに AUTO_APPROVED になる → 高
- **最終判定**: high-risk（例外ルールによる引き上げ。`lite_eligible=false`、C-3 同期・人間必須）
