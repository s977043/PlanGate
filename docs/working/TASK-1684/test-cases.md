# TASK-1684 TEST CASES

## 受入基準 → テストケース マッピング

| AC | テストケース | 種別 |
|---|---|---|
| AC-1 未指定で件数一致 | TC-01（sandbox）, TC-I1a / TC-I1b（実 runner） | 自動 / 実測 |
| AC-2 指定した extras だけ source | TC-02, TC-03, TC-04, TC-07, TC-08 | 自動 |
| AC-3 shard 合計 − 基本テスト 1 回分 = 全件 | TC-I2 | 実測（Q-1 案 A） |
| AC-4 matrix 差分 | TC-I3 | 自動（`git apply --check`） |
| AC-5 適用後の実測 | TC-H1 | Human 適用後に実測 |
| 非機能（fail-closed / 漏れ止め / 既存契約） | TC-05, TC-06, TC-09, TC-10, TC-11, TC-C1〜C6, TC-R1〜R3 | 自動 |

## テストケース一覧（ta-121 / sandbox）

前提（共通）: ta-72（:95-99）の sandbox パターンを踏襲する。mktemp 配下に runner を cp、`bin/plangate` は `exit 1` スタブ、`tests/fixtures` は symlink、`extras/` にダミー `ta-901-a.sh` / `ta-902-b.sh` / `ta-903-c.sh`（各自 `pass` を 1 増やし固有マーカーを出す）を置く。実 repo には書き込まない。base の合否は判定に使わず、`[extras] >>> <name>` マーカーの集合と選択由来の `[FAIL]` 行で判定する。**全 TC の sandbox 起動で `PG_EXTRAS_INCLUDE` / `PG_EXTRAS_EXCLUDE` を明示値（未指定ケースは空）で与え、`GITHUB_STEP_SUMMARY` は sandbox 内ファイルに向ける**（CI の shard env 継承と実 Summary 汚染の防止 / R-007・R-010）。

| TC | 入力 | 期待出力 |
|---|---|---|
| TC-01 | env 未指定 | 3 本すべて source、selection 行なし |
| TC-02 | `PG_EXTRAS_INCLUDE=ta-902-b.sh` | `ta-902-b.sh` のみ source、selection 行に `1 of 3` |
| TC-03 | `PG_EXTRAS_EXCLUDE=ta-902-b.sh` | `ta-901-a.sh` / `ta-903-c.sh` のみ |
| TC-04 | INCLUDE=`ta-901-a.sh ta-902-b.sh`、EXCLUDE=`ta-901-a.sh` | `ta-902-b.sh` のみ |
| TC-05 | `PG_EXTRAS_INCLUDE=ta-999-nope.sh` | `[FAIL] extras selection: unknown name: ta-999-nope.sh` がちょうど 1 行、`Results:` の fail が env 未指定時（TC-01）より +1（sandbox の base は常に FAIL するため rc は判定に使わない / R-013） |
| TC-06 | `PG_EXTRAS_EXCLUDE="ta-901-a.sh ta-902-b.sh ta-903-c.sh"` | `[FAIL] extras selection: no extras selected` がちょうど 1 行、fail が TC-01 より +1 |
| TC-07 | `PG_EXTRAS_INCLUDE=ta-90`（前方一致を狙う） | `unknown name: ta-90` の固定文言行が 1 行（完全一致のみ） |
| TC-08 | (a) `PG_EXTRAS_INCLUDE=""` / `PG_EXTRAS_EXCLUDE=""` (b) `PG_EXTRAS_EXCLUDE=' '` (c) INCLUDE にタブ 1 文字だけ（`$(printf '\t')`）(d) INCLUDE に改行 1 文字だけ（コマンド置換は末尾の改行を落とすため、クォートしたリテラルの改行で渡す / R-045）(e) INCLUDE に空白だけ | (a) TC-01 と同じ（空文字は未指定、selection 行なし）(b) `empty value: EXCLUDE` がちょうど 1 行、fail が TC-01 より +1、**3 本とも source**（EXCLUDE のトークン 0 個は何も引かない）、selection 行は `3 of 3` (c)(d)(e) `empty value: INCLUDE` がちょうど 1 行、fail が +1、**source 0 本**（INCLUDE のトークン 0 個は積が空）、selection 行は `0 of 3`、`no extras selected` は出ない、Summary に `selection failures: 1`（R-034 / R-039） |
| TC-09 | 実 repo の静的検査: (1) runner に選択 env の空代入があり `unset PG_EXTRAS_` が 0 件 (2) ta-61 の子起動 4 箇所（runner を起動する nested 2 箇所 = `sh "$_T61_RUNNER"` を含む行、per-file worker 2 箇所 = `sh "$_w_f"` を含む行）に前置がある（`VAR= ... sh` 形と `env ... VAR= ... sh` 形の両方を受理。ただし前置の位置は「行頭から `_w_to` / `sh` より前」または「`env` と `sh` の間」に限り、`_w_to VAR= sh` のような壊れた位置は不受理 / R-020）。判定は `sh "$_T61_RUNNER"` / `sh "$_w_f"` を含む**非コメント行**の集合で行い、件数が 2 / 2 でなければ FAIL（集合の変化を検出 / R-015）。ta-72・ta-121 は層 1・層 3 で守るため対象外（ta-83 の heredoc 内 YAML は判定パターンに一致しない） | (1)(2) とも成立。列挙件数をログに出す |
| TC-11 | sandbox runner の子として、env を出力するダミー extras を置き、INCLUDE を指定して起動 | ダミーが見た `PG_EXTRAS_INCLUDE` が空（層 1 の空代入が子に効く）。sandbox の `bin/plangate` スタブにも env を記録させ、base テストの子が見た両 env も空（R-038） |
| TC-10 | `GITHUB_STEP_SUMMARY` を sandbox のファイルに向け TC-02 を実行 | summary の `### plangate test suite` 見出しの後に selection 行が 1 行と `selection failures: 0` が出る（手順 0 の初期化 / R-040）。TC-05 の入力でも selection 行と `selection failures: 1` が出る（R-019 / R-021） |

## 実測・回帰（exec 中に実行、evidence に保存）

| TC | 手順 | 期待 |
|---|---|---|
| TC-I1a | S-0 と**同じ複製手順**（本 worktree を `cp -R` で scratchpad に複製し、ta-121 を置かず、変更後 runner / ta-61 / README のみ上書き）で env 未指定の全件実行を行い S-0 と比較（EXCLUDE では ta-61 の per-file ループから外れないため、ファイル自体を置かない。両端の条件を揃える / R-016） | pass / fail が S-0 と完全一致（AC-1 / R-008） |
| TC-I1b | 変更後の全件実行 | 増分 = ta-121 の pass + ta-61 側の ta-121 起因の増分（内訳を実測でログに出す）。fail = 0 |
| TC-I2 | shard main（EXCLUDE=ta-61）と shard ta-61（INCLUDE=ta-61）を、それぞれ shard env を設定したシェルで実行 | stdout の両 shard の `[base]` 行が一致 / `pass(main)+pass(ta61)−pass(base) = pass(全件)`（`pass(base)` は `[base]` 行の値）/ fail 合計 = 0（Q-1 案 A） |
| TC-I3 | `git apply --check evidence/test-yml-matrix.patch` | rc=0、作業ツリー変更なし |
| TC-R1 | `ta-61` standalone | TC-14 / TC-15 / TC-28 PASS |
| TC-R2 | `ta-26` standalone | TC-33 PASS |
| TC-R3 | `ta-72` を standalone と harness（全件）の両方で実行 | PASS（D-3 の追加行と出力検査が干渉しない / R-004） |
| TC-H1 | Human 適用後の main の Test workflow | 両 job のログに `[extras] selection:` 行があること（runner 未改修で env が無視される事故の検出 / RK-8）、2 job の所要と遅い方を handoff に記録（10 分未満であることを確認、超えたら別 Issue） |

## Edge Cases

- TC-E2: INCLUDE にパス付き（`tests/extras/ta-901-a.sh`）→ 未知名として FAIL（basename のみ受理）
- TC-E3: 改行区切りの有効な 2 名（`ta-901-a.sh` と `ta-902-b.sh`）→ 空白区切りと同じ選択結果。stdout と Summary の selection 行がそれぞれ 1 行で、`2 of 3` を含む（R-029）
- TC-E4: cwd を sandbox の `extras/` にして `PG_EXTRAS_INCLUDE='ta-90*'` → `unknown name: ta-90*` の固定文言行が 1 行、ダミー extras は source されない（パス名展開しない / R-027）。同じ条件で `ta-90?-a.sh` と `ta-90[1]-a.sh` も未知名 1 行・source 0 本（`?` と `[` のパス名展開・パターン一致もしない / R-041）
- TC-E5: cwd を sandbox の `extras/` にして `PG_EXTRAS_EXCLUDE='ta-*.sh'` → 未知名 FAIL 1 行、全件が除外されない（R-027）
- TC-E6: sandbox の `extras/` に `ta-904-dir.sh` という名前のディレクトリを置き `PG_EXTRAS_INCLUDE=ta-904-dir.sh` → 未知名 FAIL 1 行、`no extras selected` は出ない（候補集合は `[ -f ]` を満たすもののみ / R-031・R-018）
- TC-E7: `PG_EXTRAS_INCLUDE=ta-901-a.sh` と `PG_EXTRAS_EXCLUDE=' '` → `empty value: EXCLUDE` の FAIL 1 行。INCLUDE 側は正常に `ta-901-a.sh` だけを source する（片側の入力エラーがもう片側の選択を壊さない / R-034）
- TC-E8: 通常の `sh` 起動で INCLUDE を指定したとき、分割の後も手順 4 と extras ループの glob が展開され、指定した 1 本が source される（分割をサブシェルに閉じ、親シェルの `-f` 状態が変わらないことの回帰 / R-035）。`sh -f` 起動は Out of Scope のため検査しない
- TC-E9: `PG_EXTRAS_INCLUDE="$(printf 'ta-901-a.sh\r')"`、`PG_EXTRAS_INCLUDE='ta-%s\x'`、`PG_EXTRAS_INCLUDE='<b>ta-9</b>'` → それぞれ未知名 FAIL 1 行。stdout の未知名行と selection 行で `\r` は `?` に置換され、`%s` `\x` は文字どおり出る。Summary では表示文字列がインラインコードで囲まれる（R-037）。さらに `` PG_EXTRAS_INCLUDE='a`<b>x</b>`' `` → 表示文字列ではバッククォートが `?` になり、Summary のコードスパンが途中で閉じない（R-042）
- TC-E10: `PG_EXTRAS_INCLUDE='ta-901-a.sh  ta-902-b.sh'`（空白 2 個）と `' ta-901-a.sh ta-902-b.sh '`（先頭・末尾の空白）→ どちらも 2 本 source、FAIL 0、表示は `ta-901-a.sh ta-902-b.sh`
- TC-E11: `PG_EXTRAS_INCLUDE='ta-901-a.sh ta-999-nope.sh'` → `ta-901-a.sh` だけ source、`unknown name: ta-999-nope.sh` が 1 行、fail +1、`no extras selected` は出ない
- TC-E12: `PG_EXTRAS_INCLUDE='ta-901-a.sh ta-901-a.sh'` → 1 本を 1 回 source、FAIL 0、`1 of 3`。`'ta-999-nope.sh ta-999-nope.sh'` → 未知名 1 行、fail +1（重複は 1 つにまとめる / R-043）
- TC-E13: INCLUDE=`ta-901-a.sh ta-902-b.sh`、EXCLUDE=`ta-903-c.sh`（重なりなし）→ 2 本 source、FAIL 0
- TC-E14: INCLUDE=`ta-901-a.sh ta-902-b.sh`、EXCLUDE=`ta-901-a.sh ta-902-b.sh`（EXCLUDE が全部消す）→ source 0 本、`no extras selected` が 1 行、fail +1
- TC-E15: 環境変数を設定しない（`env -u PG_EXTRAS_INCLUDE -u PG_EXTRAS_EXCLUDE` で起動）→ TC-01 と同じ。`set -u` で中断しない（R-040）
- TC-E16: runner 側の静的検査: 選択の処理で `fail` / `_PG_SEL_FAIL` に加算する行がパイプラインの `while` の中に無く、トークンを `for … in $` で再展開する行が無い（R-041）
- TC-E17（親子間プロトコル / R-051）: sandbox に複製した runner の子処理だけを書き換えた mutant を 3 種作り、それぞれ INCLUDE=`ta-901-a.sh` で起動する。(a) 子が `F` 行を出さない (b) 子が `S` 行を出した後に `exit 3` する (c) 子が規定外のタグ `X foo` を出す → いずれも `[FAIL] extras selection: internal protocol error` がちょうど 1 行、fail が TC-02 より +1、**source 0 本**、`Results:` 行と Summary は出る（runner が `set -e` で中断しない）
- TC-E18: sandbox の `extras/` に改行を含む名前のダミー（`ta-905-` 改行 `x.sh`）を置き、EXCLUDE=`ta-903-c.sh` で起動 → `candidate name contains newline` が 1 行、fail +1、そのファイルは source されない、ほかの 2 本は source（R-055）
- TC-E19: 正常指定（TC-02）の後、runner の位置パラメータ `$#` が起動時と同じであることを、ダミー extras が `$#` を出力して確認する（R-052）

## クラス別の実測（exec の最初の工程 / C-2 打ち切り時の Human 決定 2026-12-03）

C-2 は R9 時点で未収束のまま打ち切った。静的レビューで確定できなかった挙動は、ここでの実測で確定する。手順は次の 3 段で、todo.md の T-03 / T-03a / T-03c に対応する。

1. **RED**: ta-121 を runner の変更より先に書き、変更前 runner で下表のケースが落ちることを確認する
2. **bash と dash の両方で実行**: ta-121 は下表のケースで sandbox runner を `bash` と `dash` のそれぞれで起動し、シェル名を付けて結果を出す（例 `[PASS] TC-E17(a) [dash]`）。どちらかのシェルが見つからないときは `[INFO] skipped: dash not found` を出し、**PASS として数えない**。T-05 後に両シェルで GREEN、かつ両シェルの結果が一致すること
3. **変異注入**: 下の「変異注入」表の全行を runner 複製に 1 つずつ入れ、対応するケースが両シェルで落ちることを確認する

| クラス | 内容 | 対応するケース | シェル差で確かめる点 |
|---|---|---|---|
| C11 | 値の展開時のシェル変換（パス名展開・パターン一致） | TC-E4（`*` `?` `[`）/ TC-E5 / TC-E16 | `set -f` の区間、`[ "$t" = "$c" ]` での glob 文字 |
| C12 | 有効な複数行入力・特殊文字の表示 | TC-E3 / TC-E9 | `printf '%s'`、制御文字とバッククォートの置換 |
| C13 | 空かどうかの判定基準と照合の基準のずれ | TC-08 (b)〜(e) / TC-E7 | 空白・タブ・改行だけの値の単語分割 |
| C14 | サブシェル境界を越える値の受け取り | TC-E4（`?` / `[` 版）/ TC-E16 / TC-E18 / TC-E19 | ヒアドキュメント経由の `while` で加算が親に残るか、コマンド置換の末尾改行、位置パラメータ |
| C15 | 新設した状態変数の未初期化（`set -u`） | TC-E15 / TC-10（`selection failures: 0`） | `set -u` 下の未代入変数の参照 |
| C16 | 子処理の終了状態と出力の完全性 | TC-E17 (a)(b)(c) | コマンド置換のサブシェルが `set -e` を継承するか、`if v=$(...)` での終了コードの捕捉 |

## ta-121 自身の extras 契約（R-003 / ta-61・ta-26 の既存検査）

| TC | 契約 | 検査元 |
|---|---|---|
| TC-C1 | 先頭 20 行に capability marker がちょうど 1 つ | ta-61 TC-09 |
| TC-C2 | トップレベルに `pg_extra_contract_init ta-121-extras-selection <capability>`（marker と一致） | ta-61 TC-10 |
| TC-C3 | test-id 番号 121 が一意 | ta-61 TC-20 |
| TC-C4 | standalone 分岐の unset が runner の unset 集合を包含、trap 不使用・`register_cleanup` 使用 | ta-26 TC-33 / README 規約 |
| TC-C5 | 書込先は mktemp 配下のみ（ROOT 由来の変数を書込先にしない） | ta-61 TC-34 |
| TC-C6 | standalone clean 実行で rc=0・`[FAIL]` 0 件、汚染 env 実行で pass 件数が clean と一致 | ta-61 TC-12 / TC-13 / TC-15(loop) |

## 変異注入（素通り検出）

| 変異 | 落ちるべき TC |
|---|---|
| フィルタを無効化（常に source） | TC-02 / TC-03 / TC-04 |
| ゼロ件 fail-closed を除去 | TC-06 |
| 未知名検査を除去 | TC-05 / TC-07 |
| 完全一致を前方一致に | TC-07 |
| ta-61 の前置を除去 | TC-09 |
| runner の空代入を除去 | TC-09 / TC-11 |
| 未知名とゼロ件の重なりで両方計上 | TC-05 / TC-07（fail +2 になる） |
| 選択由来 FAIL の Summary 出力を除去 | TC-10 |
| 選択由来 FAIL で `fail` を増やさない（`_PG_SEL_FAIL` のみ加算） | TC-05 / TC-06（`Results:` の fail 差分が 0 になる） |
| `set -f` を外す | TC-E4 / TC-E5 |
| 表示文字列を退避値そのままにする | TC-E3 |
| 「指定あり」をトークン数で判定する（空白のみを未指定扱いにする） | TC-08 (b)(c) / TC-E7 |
| 比較を `case "$c" in $t)` のクォートなしパターンにする | TC-E4 / TC-E5 |
| 値を `printf` の書式文字列に埋め込む | TC-E9 |
| 親でトークンを `for t in $tokens` で再展開する | TC-E4（`?` / `[` 版）/ TC-E16 |
| 加算をパイプラインの `while` の中で行う | TC-05 / TC-06（fail 差分が 0 になる）/ TC-E16 |
| 状態変数の初期化を外す | TC-E15 / TC-10（`selection failures: 0`） |
| INCLUDE のトークン 0 個を「全件」として扱う | TC-08 (c)(d)(e)（source 3 本になる） |
| 重複トークンをまとめない | TC-E12（未知名 2 行になる） |
| 表示文字列でバッククォートを置換しない | TC-E9 |
| 退避・空代入を base テストの後に置く | TC-11（スタブが値を見る） |
| コマンド置換の終了コードを捕まえない（`set -e` で中断）/ 捕まえても無視する | TC-E17 (b)（`Results:` が出ない / source 1 本になる） |
| `F` 行の欠落を加算 0 として通す | TC-E17 (a) |
| 規定外タグを読み飛ばす | TC-E17 (c) |
| 改行を含む候補を検査しない | TC-E18 |
| glob の展開を親で `set --` して行う | TC-E19 |

## 自動化可否

TC-01〜TC-11 / TC-E2〜E19 は ta-121 で自動化。「クラス別の実測」の表のケースは bash と dash の両方で実行する（片方のシェルだけの結果で GREEN としない）。TC-C1〜C6 は既存の ta-61 / ta-26 が検査。TC-I1a〜I3 / TC-R1〜R3 は exec の実測（ログを evidence に保存）。TC-H1 は Human 適用後。
