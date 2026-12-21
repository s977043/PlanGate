---
task_id: TASK-1684
artifact_type: plan
schema_version: 1
status: draft
mode: high-risk
related_issue: https://github.com/s977043/plangate/issues/1684
created_by: AI（C-3 前 draft）
---

# TASK-1684 Implementation Plan — extras 選択 env と CI の 2 shard 化

## Goal

`tests/run-tests.sh` に source 対象の extras を選ぶ環境変数を足し（未指定は現行どおり全件）、`test.yml` を `ta-61` 以外 / `ta-61` のみの 2 job に分ける差分案を Human に渡して、CLI tests の 10 分 timeout 超過を回避できる状態にする。

## Context

- 背景: pbi-input.md「Context / Why」（run `46832434227` で extras wall 551 秒、うち `ta-61` 215 秒）
- 関連 Issue: #1684（Related: #1666 / #1674）
- 関連 artifact: `pbi-input.md` / `todo.md` / `test-cases.md`
- Requirement refs: pbi-input.md AC-1〜AC-5

## Scope

### In Scope

- `tests/run-tests.sh`: extras 選択 env の追加、該当ゼロ時の fail-closed、選択状態のログ出力
- `tests/extras/ta-121-extras-selection.sh`（新規）: 選択の仕組みのテスト
- `tests/extras/ta-61-extra-contract.sh`: 子起動 4 箇所で選択 env を空にする前置（漏れ止め。下記 D-4 層 2）
- `tests/extras/README.md`: 選択 env の説明と「`run-tests.sh` の unset 集合には足さない」旨
- `docs/working/TASK-1684/evidence/test-yml-matrix.patch`: test.yml の matrix 化差分案（**適用しない**）

### Out of Scope

- `.github/workflows/test.yml` への適用（HO パス。Human が適用）
- 各テストの高速化・`PG_T61_PARALLEL` 既定値の変更・timeout 値の変更・ruleset 変更
- テストの削除・スキップ
- `sh -f tests/run-tests.sh` のようにパス名展開を止めて runner を起動する使い方への対応（現行 runner も :297 の glob を前提にしており、変更前から extras が 1 本も source されない。本 PBI が持ち込む挙動ではない / R-035）

> 実装中にスコープ外の改善・不具合を見つけたら、その場で直さず handoff の V2 候補・既知課題へ分離する。

## Global Constraints

- `for extra in "$EXTRAS_DIR"/ta-*.sh; do` の行は**文字どおり残す**（`ta-61` TC-28 が `"$EXTRAS_DIR"/ta-*.sh` の固定文字列で runner の glob を検査している）。選択はループ内の `continue` フィルタで実装する
- runner の**どこにも** `unset PG_EXTRAS_*` を書かない（冒頭に限らない。`ta-26` TC-33（:975-991）と `ta-62`（:93）は runner の**全** unset 行を走査し「各 extras の standalone unset ⊇ runner の unset 集合」を静的検査している。README 隔離規約 7 / 8）。無害化は空代入で行う（D-4 / R-002）
- 新 env 名は `PLANGATE_` 接頭辞を使わない（`PLANGATE_*` は hook 用で、規約 7 の無害化対象と紛れる）
- extras は source 実行で共有カウンタを更新するため、サブシェル隔離・per-file `timeout` は採らない（runner 既存コメント :229-233 の方針を維持）
- 重要な設計判断は `decision-log.jsonl` に記録する

## 設計

### D-1: env の形

| env | 意味 | 値の形 |
|---|---|---|
| `PG_EXTRAS_INCLUDE` | 指定があれば、列挙した basename の extras だけを source | 空白区切りの basename（例: `ta-61-extra-contract.sh`） |
| `PG_EXTRAS_EXCLUDE` | 列挙した basename の extras を source しない | 同上 |

- 一致は basename の**完全一致**（glob / 前方一致は採らない。`ta-6` が `ta-61` に当たる類の誤選択を防ぐ）
- 両方指定時: INCLUDE で絞った後に EXCLUDE を引く
- 未指定・空文字: 現行どおり全件（AC-1）
- 「指定あり」の定義は**生の値が空文字でないこと**（INCLUDE / EXCLUDE それぞれ）。D-2・D-3・D-6 の「指定あり／退避変数が非空」はすべてこの 1 つの基準（D-6 手順 0 の `_PG_SEL_GIVEN`）を参照する（R-034）
- 指定ありなのに分割後のトークンが 0 個（空白・タブ・改行だけの値）は**入力エラー**として fail-closed にする（選択由来の FAIL を 1 件計上）。source する対象は D-6 手順 6 に従う（INCLUDE 側は 0 件、EXCLUDE 側は何も引かない / R-034・R-039・R-053）
- 区切りは空白・タブ・改行。それ以外の制御文字（`\r` など）はトークンの一部として残し、照合では一致しないので未知名になる

### D-2: 該当ゼロと未知名の扱い（fail-closed）

- INCLUDE / EXCLUDE に**実在しない basename**が含まれる → `[FAIL]` を 1 件計上し、名前をログに出す（typo で shard が黙って縮むのを防ぐ）
- 選択の結果 source 件数が 0 → `[FAIL]` を 1 件計上（「0 件 source・0 failed」で緑になる素通りを防ぐ）
- いずれも `fail` カウンタ経由で最終 `exit 1` に至る（既存の終了経路を使う）
- 未知名が 1 件以上あるときはゼロ件 FAIL を出さない（同じ原因の二重計上を避ける / R-018）
- 判定条件の参照先: D-2 / D-3 の「選択 env が設定／非空」はすべて、層 1 で空代入する**前に退避した内部変数**（`_PG_SEL_INCLUDE` / `_PG_SEL_EXCLUDE`）で判定する。空代入後の env を参照しない（R-023）
- 置き場所: 未知名検査は `_PG_RUN_BASE_FAIL=$fail`（:247）の**後**・ループの前。ゼロ件判定は `if [ -d "$EXTRAS_DIR" ]` ブロックの `fi`（:329）の後・`Results:` 出力の前に `_PG_RUN_COUNT` で行い（extras ディレクトリが無い場合も判定を通す / R-024）。フィルタ条件の実装は D-6 の「選択済みリスト」1 本だけにし、ループ内で再計算しない（R-025）。選択由来の FAIL 件数は `_PG_SEL_FAIL` として別に数える（base failures / failing extras のどちらにも混ぜない / R-019）

### D-3: 可視化

- `_PG_SEL_GIVEN=1`（D-1 の「指定あり」/ R-026・R-034）のとき、extras ループ前に `[extras] selection: include=<...> exclude=<...> → N of M files` を出す。N はループ前に 1 回だけ作る「選択済みリスト」の件数（下の D-6 / R-025）
- `_PG_SEL_GIVEN=1` のときだけ、既存の Summary ブロック内（`### plangate test suite` 見出しの後）に selection 行と `selection failures: N` を書く。fail 時も書く（shard の取り違えや typo を CI 画面で判別できるように / R-019・R-021）。sandbox runner には層 1 で空が渡るため書かれない（R-012）
- `[base] pass=N fail=M` を **stdout のみ**に 1 行出す。値は `_PG_RUN_BASE_FAIL` 取得（:247）の直後・未知名検査より前の `pass` / `fail`（選択由来 FAIL を base に混ぜない / R-022）（Q-1 案 A の差引基準値 / R-009）。Summary には出さない（ta-72 の sandbox が base 全滅の偽行を実 Summary に混ぜるため / R-012）。既存行の書式は変えない（R-004）
- 選択由来の FAIL は固定文言 `[FAIL] extras selection: unknown name: <name>` / `[FAIL] extras selection: no extras selected` で出す（R-013）
- 既存の `extras: N files, Ws wall` はそのまま（N は source した件数）

### D-6: runner 内の処理順（順序の正本 / R-025。各規定の内容は D-1〜D-4 と併せて読み、D-6 に書かれていない規定を無効にしない / R-028）

0. runner 冒頭（既存 :20 の `unset` 行の直後。`unset` には足さない）で `_PG_SEL_INCLUDE="${PG_EXTRAS_INCLUDE:-}"` / `_PG_SEL_EXCLUDE="${PG_EXTRAS_EXCLUDE:-}"` に退避し（runner は `set -eu`）、直後に `PG_EXTRAS_INCLUDE=` / `PG_EXTRAS_EXCLUDE=` と空代入（層 1。base テストの子 `bin/plangate` にも渡さない / R-038）。新設の状態変数は**すべてここで無条件に初期化**する: `_PG_SEL_GIVEN=0` / `_PG_SEL_FAIL=0` / `_PG_SEL_LIST=` / `_PG_SEL_DISP_IN=` / `_PG_SEL_DISP_EX=`（`set -u` 下で、代入されない分岐の変数を後から参照して中断しないように / R-040）。続けて退避値のどちらかが空文字でなければ `_PG_SEL_GIVEN=1`（D-1 の「指定あり」/ R-034）
1. base テスト（既存、変更なし）
2. `_PG_RUN_BASE_FAIL=$fail`（既存 :247）の直後に `[base] pass=$pass fail=$fail` を stdout へ
3〜6 は `_PG_SEL_GIVEN=1` のときだけ行い、**1 つのサブシェル `$(set -f; ...)` の中で分割・照合・選択済みリスト作成まで完結させる**（R-041）。親シェルの `-f` / `+f` 状態には触れない（R-027 / R-035）。サブシェルが親に返すのは、改行区切りの**固定形式の行**だけとする: `F <件数>`（選択由来 FAIL の件数）/ `M <表示行>`（出力する FAIL 行・selection 行）/ `S <basename>`（選択済みリストの要素）/ `D <INCLUDE 表示文字列>` `E <EXCLUDE 表示文字列>`。親はこれを `while IFS= read -r` で読み、ループはヒアドキュメント `<<EOF` で与える（パイプラインの `while` は使わない。dash ではパイプラインの右側がサブシェルになり、加算が親に戻らないため）。親で `for t in $tokens` のようにトークンを再展開しない（パス名展開が再発するため）。`fail` と `_PG_SEL_FAIL` への加算は、親が `F` 行の件数で 1 回行う

**親子間プロトコルの検証（R-051）**: 子の失敗や出力の欠落が緑で抜けないように、次を固定する。
- 呼び出しは `if _PG_SEL_OUT=$(set -- "$EXTRAS_DIR"/ta-*.sh; set -f; ...); then _pg_sel_rc=0; else _pg_sel_rc=$?; fi` の形で受ける。`set -e` で runner ごと中断させず、終了コードを明示的に捕まえる。glob の展開はサブシェル内の `set -f` より前に `set --` で行い、runner 自身の位置パラメータには触れない（R-052）
- 子は処理の最後で `F <件数>` をちょうど 1 回出す
- 親は `_PG_SEL_OUT` を変数展開だけを本文にしたヒアドキュメントで読む（値の中の `$` やバッククォートは再評価されない）。各行は先頭のタグ 1 文字と直後の空白 1 個だけで区切る。`D ` / `E ` の値は空でもよい。空行は読み飛ばす（R-050）
- 次のいずれかなら `[FAIL] extras selection: internal protocol error` を出し、`fail` と `_PG_SEL_FAIL` の両方を +1 し、**選択結果を反映せず extras を 1 本も source しない**: 子の終了コードが 0 以外 / `F` 行が 0 行または 2 行以上 / `F` の件数が数字でない / 規定外のタグの行がある / `D` または `E` が 2 行以上。この場合 `M` 行も表示しない（部分出力を信用しない）
- 親は `D` を `_PG_SEL_DISP_IN`、`E` を `_PG_SEL_DISP_EX` に入れ、`S` を `_PG_SEL_LIST` に改行区切りで追記する（R-054）
- 候補集合に改行を含む basename があるときは、子が `M [FAIL] extras selection: candidate name contains newline` を返して件数に +1 し、その候補は選択済みリストに入れない（行形式のレコード境界を壊さないため / R-055）

3. 退避値を空白・タブ・改行で単語分割してトークン列を作る。**重複したトークンは 1 つにまとめる**（未知名の行数・件数も 1 回 / R-043）。表示文字列を側ごとに 1 回だけ作る: 空白 1 個で連結し、制御文字と `` ` `` は `?` に置換する（照合には置換前のトークンを使う / R-029・R-037・R-042）。指定ありの側でトークンが 0 個なら `M [FAIL] extras selection: empty value: INCLUDE`（または `EXCLUDE`）を返し、件数に +1（R-034）
4. 候補集合を作る: 既存と同じ `"$EXTRAS_DIR"/ta-*.sh` の glob のうち `[ -f ]` を満たすものの basename。M = 候補集合の件数（R-031）。glob の展開はサブシェルの中で `set -f` より前に `set -- "$EXTRAS_DIR"/ta-*.sh` で行う（コマンド置換には引数を渡す口が無いため。親の位置パラメータを書き換えると、以降に source される全 extras に残る / R-052）
5. 未知名検査: トークンが候補集合のどれとも `[ "$t" = "$c" ]` で一致しなければ `M [FAIL] extras selection: unknown name: <表示用トークン>` を返し、件数に +1（R-028）。比較は `[ "$t" = "$c" ]` の文字列比較に限り、`case` パターン・`[[ ]]`・`grep` 正規表現は使わない（R-036）。glob 文字を含むトークンは一致しないので未知名になる
6. 候補集合から**選択済みリストを 1 回だけ作る**（フィルタの唯一の実装。比較方法は手順 5 と同じ）。側ごとの扱いを固定する（R-039）:
   - INCLUDE が指定あり: 候補集合とトークン集合の積を取る。トークンが 0 個なら積は空（0 件）
   - INCLUDE が指定なし: 候補集合全体
   - EXCLUDE が指定あり: 上の結果からトークン集合を引く。トークンが 0 個なら何も引かない
   
   `M [extras] selection: include=<表示文字列> exclude=<表示文字列> → N of M files`（N = リスト件数）を返す。親は返された表示行を常に `printf '%s\n'` の引数で出し、書式文字列に埋め込まない（R-037）
7. extras ループ: 既存の `for extra in "$EXTRAS_DIR"/ta-*.sh` 行は残し（TC-28）、`[ -f ]` の直後・進行マーカー・watchdog 状態更新・計時より前で「選択済みリストに無ければ `continue`」とする。`_PG_SEL_GIVEN=0` のときは判定自体を行わない。リストとの照合は `_PG_SEL_LIST` をヒアドキュメントで `while IFS= read -r` に与え、`[ "$name" = "$e" ]` の完全一致に限る（`case "$list" in *"$name"*` のような部分一致は使わない / R-044）。リストが空のときヒアドキュメントから読む空行は読み飛ばす（R-050）。フィルタ条件は再計算しない
8. `fi`（既存 :329）の後: `_PG_SEL_GIVEN=1`・選択由来の FAIL（手順 3・5・プロトコル検証）が 0 件・`_PG_RUN_COUNT` = 0 なら `[FAIL] extras selection: no extras selected` を出し、**`fail` と `_PG_SEL_FAIL` の両方を +1**（同じ原因の二重計上を避ける / R-018）
9. Summary ブロック内（見出しの後）に手順 6 と同じ表示文字列による selection 行と `selection failures: $_PG_SEL_FAIL`（`_PG_SEL_GIVEN=1` のときのみ）。表示文字列はインラインコードで囲み、Markdown・HTML として解釈させない（R-037）。表示文字列からは手順 3 で `` ` `` を除いてあるので、コードスパンが途中で閉じない（R-042）。`selection failures` は手順 0 で 0 に初期化済みなので、正常指定時は `selection failures: 0` と出る（R-040）

### D-4: 子プロセスへの漏れ止め（R-001 / R-007 反映）

CI の step `env:` で渡した値は runner の子すべてに継承される。runner を起動する子は ta-61 の nested 呼び出し（:1214 TC-14 / :1224 TC-15）だけでなく、**sandbox に runner を複製して起動する extras（ta-72、新規 ta-121）**がある。ta-61 の per-file standalone ループ経由でもこれらは起動される。漏れると sandbox 側で未知名 / 0 件 FAIL になる。

- 層 1（主）: runner は冒頭（D-6 手順 0、base テストより前）で選択 env を内部変数に読み取った**直後に** `PG_EXTRAS_INCLUDE=` / `PG_EXTRAS_EXCLUDE=` と空代入する。子には空が渡り D-1 で未指定扱いになる。`unset` は使わない（Global Constraints）
- 層 2: ta-61 の子起動 4 箇所（nested :1214 / :1224、per-file worker :438 / :445）に `PG_EXTRAS_INCLUDE= PG_EXTRAS_EXCLUDE=` を前置（ta-61 を standalone で直接起動したときは runner を経ないため層 1 が効かず、per-file 子の ta-72 の sandbox に漏れる / R-014）。`env $(...) ... sh` 形の箇所は `env` の引数側に置く
- 層 3: ta-121 の sandbox 起動は全 TC で両 env と `GITHUB_STEP_SUMMARY` を明示指定する（R-010）
- 検査: TC-09 で `tests/extras/` 内の runner 起動箇所を全数列挙し、層 1 の空代入が runner にあることと層 2 の前置を静的に確認する

### D-5: test.yml の matrix 案（適用は Human）

```yaml
jobs:
  plangate-cli:
    name: plangate CLI tests (${{ matrix.shard.name }})
    runs-on: ubuntu-latest
    timeout-minutes: 10
    strategy:
      fail-fast: false
      matrix:
        shard:
          - name: main
            extras_exclude: ta-61-extra-contract.sh
            extras_include: ""
          - name: ta-61
            extras_exclude: ""
            extras_include: ta-61-extra-contract.sh
    steps:
      - name: Checkout
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false

      - name: Run CLI tests
        env:
          PG_EXTRAS_INCLUDE: ${{ matrix.shard.extras_include }}
          PG_EXTRAS_EXCLUDE: ${{ matrix.shard.extras_exclude }}
        run: sh tests/run-tests.sh
```

- `fail-fast: false`: 片方の失敗で他方を cancel しない（失敗の属性化を保つ）
- job 名が `plangate CLI tests (main)` / `plangate CLI tests (ta-61)` に変わる。必須チェックは `Markdown lint` のみのため影響なし（Issue 記載。C-3 前に Human が ruleset を再確認: todo H-1）
- `timeout-minutes` は据え置き（Non-goal）
- 実体は `evidence/test-yml-matrix.patch` に unified diff で置く

### 見込み所要時間（Issue の実測からの推定。exec で実測しない値）

| shard | 中身 | 推定 |
|---|---|---|
| main | base + extras 116 files | 約 336 秒 + base + checkout |
| ta-61 | base + ta-61 | 約 215 秒 + base + checkout |

## 前提の実測検証（#786）

| ID | 前提 | 検証コマンド | 実測結果 | 判定 |
|---|---|---|---|---|
| P-1 | runner の extras ループは `"$EXTRAS_DIR"/ta-*.sh` を直接 glob する | `grep -n 'for extra in' tests/run-tests.sh` | `:297 for extra in "$EXTRAS_DIR"/ta-*.sh; do` | ✅ |
| P-2 | `ta-61` TC-28 は runner に固定文字列 `"$EXTRAS_DIR"/ta-*.sh` があることを検査する | `sed -n 197,202p tests/extras/ta-61-extra-contract.sh` | `grep -Fq '"$EXTRAS_DIR"/'"$_T61_GLOB"` | ✅ |
| P-3 | `ta-26` TC-33 は standalone unset ⊇ runner unset 集合を静的検査する | `grep -n 'TC-33' tests/extras/ta-26*.sh` | :952 / :1179「standalone unset が run-tests.sh の unset 集合を包含」 | ✅ |
| P-4 | `ta-61` は harness から source されたとき、自前で全 `ta-*.sh` を列挙して per-file 実行ループを持つ（shard 1 で source しない extras も契約検査される） | `sed -n 186,195p;598,612p tests/extras/ta-61-extra-contract.sh` | discovery は `ls $_T61_GLOB`、ループ所有は nested 以外 | ✅ |
| P-5 | `ta-61` の nested full-suite 呼び出しは env を継承する | `sed -n 1207,1230p tests/extras/ta-61-extra-contract.sh` | `PG_T61_NO_RECURSE=1 sh "$_T61_RUNNER"`（env 非クリア） | ✅ |
| P-6 | 選択 env 名が既存と衝突しない | `grep -rn 'PG_EXTRAS_' tests scripts .github` | 0 件 | ✅ |
| P-7 | base テストは extras ループの前で無条件に走る | `sed -n 74,225p tests/run-tests.sh` | assert 10 件 + 個別 PASS/FAIL 判定。選択の影響外 | ✅ |
| P-8 | 必須チェックは `Markdown lint` のみ | Issue 記載のみ。AI は ruleset を参照していない | — | N/A → H-1 |

## Questions / Unknowns

- ~~Q-1~~（**解決済み: 案 A、Human 決定 2026-12-03**）AC-3 の数え方: base テストは両 shard で走るので、`pass(main) + pass(ta-61) = pass(全件) + pass(base)` になる。決定: AC-3 は「2 つの shard の pass 件数の合計から、両 shard で重複して走る基本テスト（extras より前の部分）の pass 件数を 1 回分引いた値が、全件実行の pass 件数と一致する」とし、検証は `pass(main) + pass(ta-61) − pass(base) = pass(全件)` で行う。`pass(base)` は D-3 の `[base]` 行（stdout のみ）から取り、両 shard の `[base]` 行が一致することも照合条件に含める（R-009）。base スキップ env（旧案 B）は足さない。Issue #1684 の AC-3 は Human が同文に更新済み
- ~~U-1~~（closed / R-004）: ta-121 の sandbox は ta-72（:95-99）のパターンを踏襲する（`bin/plangate` は `exit 1` スタブ、`tests/fixtures` は symlink、runner は cp、base の合否は判定に使わず `[extras] >>>` マーカーと選択由来の `[FAIL]` 行で判定）
- **U-2**: CI の `ta-61` shard の実時間は ta-61 が base 後の負荷の下で何秒か。AC-5 で Human 適用後に実測する

## Approach Overview

1. runner に D-6 の処理順で D-1〜D-4 層 1 を実装する（未知名検査はループ前、ゼロ件判定は `fi` の後）
2. ta-121 を TDD で先に書き、変更前 runner で FAIL することを確認してから runner を変える
3. ta-61 の子起動 4 箇所に D-4 層 2 を入れる
4. README に env と規約上の制約を書く
5. matrix 差分案を evidence に置く
6. 全件・shard 1・shard 2 をローカルで実測し、AC-1 / AC-3 を照合する

## Work Breakdown

| Step | 内容 | Output | Owner | Risk | 🚩 |
|---|---|---|---|---|---|
| S-0 | 変更前ベースライン採取: TC-I1a と同じ複製手順の作業ツリーで `sh tests/run-tests.sh` 全件の `Results:` 行・base pass・extras 件数・ta-61 所要（R-016） | `evidence/test-runs/baseline.log` | agent | 低 | 🚩 Results 行を記録 |
| S-1 | ta-121 作成（todo T-03 の一覧どおり: TC-01〜TC-11 / TC-E2〜E19）。変更前 runner で FAIL を確認 | `tests/extras/ta-121-extras-selection.sh` | agent | 中 | 🚩 RED 確認 |
| S-2 | runner 改修（D-6 の処理順で D-1〜D-4 層 1。Q-1 案 A のため `[base]` 行を出し、base スキップ env は足さない） | `tests/run-tests.sh` | agent | 高 | 🚩 ta-121 GREEN・TC-28 PASS |
| S-3 | ta-61 の子起動 4 箇所（:438 / :445 / :1214 / :1224）に D-4 層 2 | `tests/extras/ta-61-extra-contract.sh` | agent | 中 | 🚩 ta-61 standalone PASS |
| S-4 | README 追記 | `tests/extras/README.md` | agent | 低 | — |
| S-5 | matrix 差分案 | `evidence/test-yml-matrix.patch` | agent | 低 | 🚩 `git apply --check` が通る |
| S-6 | 全件・2 shard の実測と照合（AC-1 / AC-3） | `evidence/test-runs/{full,shard-main,shard-ta61}.log` | agent | 中 | 🚩 件数一致 |
| S-7 | C-4 後、Human が patch 適用 → main で 2 job の遅い方を記録（AC-5） | handoff 追記 | human → agent | 低 | — |

## Files / Components to Touch

| ファイル | 種別 | HO |
|---|---|---|
| `tests/run-tests.sh` | 変更 | 対象外 |
| `tests/extras/ta-121-extras-selection.sh` | 新規 | 対象外 |
| `tests/extras/ta-61-extra-contract.sh` | 変更（4 箇所の前置） | 対象外 |
| `tests/extras/README.md` | 変更 | 対象外 |
| `docs/working/TASK-1684/**` | 新規 | 対象外 |
| `.github/workflows/test.yml` | **変更しない**（patch 案のみ） | **HO** |

## Testing Strategy

- Unit（ta-121）: sandbox 複製した runner + ダミー extras で、未指定 / INCLUDE / EXCLUDE / 両方 / 未知名 / ゼロ件 / 空文字 を検査（test-cases.md）。実 repo には書き込まない（README 隔離規約 3）
- Integration: 実 runner で全件 / shard main / shard ta-61 を実行し `Results:` を照合（AC-1 / AC-3）
- 回帰: `ta-61` TC-28（glob 固定文字列）、`ta-26` TC-33（unset 包含）、`ta-61` standalone TC-14 / TC-15
- 変異注入: ta-121 が「フィルタを無効化した runner」「ゼロ件 fail-closed を外した runner」で FAIL することを確認（素通り検出）
- CI 経路: lint / test は CI と同じ `sh tests/run-tests.sh` で回す
- Verification Automation: S-6 の照合は `evidence/test-runs/compare.sh`（`Results:` 行の算術照合）で機械化

## Risks & Mitigations

| ID | リスク | 対策 |
|---|---|---|
| RK-1 | 選択 env が子プロセス（ta-61 nested / sandbox runner を起動する ta-72・ta-121）に漏れる | D-4 層 1〜3 + TC-09 + TC-I2（shard env 下で全 extras が 0 failed） |
| RK-7 | shard 固有経路（ta-61 per-file ループ）でしか出ない FAIL をローカル全件実行で見逃す | S-6 で 2 shard とも shard env を設定した実行を必須にする |
| RK-2 | TC-28 が落ちる（glob 行の改変） | Global Constraints で glob 行を固定。S-2 🚩 |
| RK-3 | TC-33 が落ちる（unset 集合の拡張） | unset に足さない。S-2 で ta-26 を回す |
| RK-4 | shard の typo / 0 件で緑 | D-2 fail-closed + TC-05 / TC-06 |
| RK-5 | ta-121 が ta-61 shard の per-file ループで clean + 汚染の 2 回走り、各回 sandbox runner を複数起動して時間が倍化する（R-017） | ダミー extras は 3 本・TC ごとの runner 起動を最小化。S-6 で ta-61 shard の wall 増分を測る |
| RK-8 | matrix だけが runner 改修より先に当たると env が無視され、ta-61 shard も全件を回して timeout 問題が無言で再発 | H-4 ← H-3 の順序に加え、TC-H1 で両 job のログに selection 行があることを確認 |
| RK-6 | Human が patch を当てる前に main の test.yml が変わる | patch は exec 完了時点の main で `git apply --check` を再実行して添付 |

## 残存脅威モデル（C-2 打ち切り時点 / Human 決定 2026-12-03）

C-2 は R9 時点で未収束のまま Human の決定で打ち切った（review-external.md「C-2 の打ち切り」）。本計画と C-2 レビューは**完全性を主張しない**。

### 守るもの

- 選択 env の意味: 未指定・空文字は現行どおり全件、指定ありは basename の完全一致で絞る（D-1）
- fail-closed: 未知名・空白だけの値・0 件・親子間プロトコルの異常・改行を含む候補は、いずれも選択由来の FAIL として `fail` に計上され、`exit 1` に至る（D-2・D-6）。黙って全件や 0 件で緑にならない
- 子プロセスへの漏れ止め: shard の値は runner 冒頭で空にされ、base の子・extras・sandbox runner・ta-61 の子に渡らない（D-4）
- 既存の静的契約との非衝突: ta-61 TC-28（glob 行の固定）、ta-26 TC-33 と ta-62（unset 集合）、ta-72 の出力検査
- CI Summary の正確さ: shard の識別と選択由来の FAIL 件数が Summary に出る。sandbox の偽の行は混ざらない（D-3）
- AC-1 / AC-3 の件数照合（全件実行は変更前と一致、2 shard の合計から基本テスト 1 回分を引くと全件と一致）

### 守らないもの

- CI 上の実際の所要時間と 10 分 timeout の回避そのもの（AC-5 で Human 適用後に実測する。本計画は分割の仕組みまで）
- `sh -f` でパス名展開を止めて runner を起動する使い方（現行 runner でも動かない既存挙動 / R-035）
- 選択 env の値として、制御文字・バッククォートの見た目の完全な再現（表示では `?` に置換する。照合は置換前の値）
- 同一モデル系以外のレビューによる網羅（C-2 は R6 以降 Codex を入れたが、2 系統で見つけた範囲に限る）
- R9 以降に出たかもしれない未知の新クラス（C-2 は未収束で打ち切った）

### 本検査の位置づけと保証の主体

本 C-2 レビューは**多層防御の 1 層**であり、単独では正しさを保証しない。保証の主体は次のとおり:

| 層 | 主体 | 何を保証するか |
|---|---|---|
| 実測 | ta-121（exec で最初に書き、RED → GREEN を確認） | D-1〜D-6 の挙動。C11〜C16 の各クラスに対応するケース |
| シェル実装差 | ta-121 を **bash と dash の両方**で実行 | C16（サブシェルの `set -e` 継承）など、文書レビューで確定できなかった挙動 |
| 素通り検出 | 変異注入（test-cases.md の変異表の全行） | 各ケースが実装を外すと実際に落ちること |
| CI | GitHub Actions（ubuntu の `sh` = dash）で 2 shard と全件 | 実環境での件数照合と所要時間 |
| 最終判断 | C-4 Human レビュー | 上記の証跡と差分の妥当性 |

## Stop Condition

- S-6 で AC-1（全件の pass / fail が S-0 と一致）と AC-3（`pass(main) + pass(ta-61) − pass(base) = pass(全件)`、両 shard の `[base]` 行が一致）が成立し、ta-121 / ta-61 / ta-26 が全 PASS、patch が `git apply --check` を通った時点で exec を止め PR（Draft→Ready）に進む
- AC-5 は Human 適用後の作業のため exec の停止条件に含めない

## Replan Triggers（機械値）

- S-0 のベースラインが 2 回連続で同一 `Results:` にならない（flake）→ 停止し報告
- ta-121 単独の所要が 30 秒超、または ta-61 shard（`PG_EXTRAS_INCLUDE=ta-61-extra-contract.sh`）の wall が S-0 の ta-61 所要比 +60 秒超
- 全件実行の wall が S-0 比 +60 秒超
- TC-28 / TC-33 を通すために runner の glob 行か unset 集合を変える必要が出た
- HO パス（test.yml 含む）への書き込みが必要になった
- ta-121 のクラス別ケース（C11〜C16）が bash と dash で異なる結果になり、D-6 の規定どおりでは両方を満たせない
- D-6 の規定どおりに書けない、または書いても期待どおりに動かない箇所が見つかった（その場で規定を変えず停止し報告する）

## Mode判定

**モード**: high-risk

**判定根拠**:
- 変更ファイル数: 4（+ working docs） → standard
- 受入基準数: 5 → standard
- 変更種別: テスト基盤（全 extras の実行経路）の変更 → high-risk
- 例外ルール: 承認境界周辺（HO パス `.github/workflows/test.yml` の差分案を含む） → 最低 high
- **最終判定**: high-risk。C-2 は 2 ラウンド以上（review-principles §7-quater）、C-3 は Human 同期、autonomous APPROVE 不可
