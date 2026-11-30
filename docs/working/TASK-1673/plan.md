# TASK-1673 EXECUTION PLAN

> 生成日: 2026-11-30（C-2 R1/R2 指摘を 1 回確定反映済み。Refs: R-001〜R-027）
> 更新: 2026-11-30（Human 回答 Q-001〜Q-006 と C-2 R3 を 1 回確定反映。Refs: R-028〜R-035）
> PBI: 委託の派遣前 preflight 検査を追加する（並行セッション・作業ディレクトリ外参照の検知）
> チケットURL: https://github.com/s977043/plangate/issues/1673
> 基点: `origin/main` = `2ac20bc5`

## Goal

ターミナル派遣の直前に 1 コマンドで「派遣先 worktree の状態」「同 TASK の並行 open PR」「委託文中の作業ディレクトリ外の絶対パス」を検査し、1 つでも満たさない・検査できないときは非 0 で止める `scripts/check-dispatch-preflight.sh` を新設する。

## Constraints / Non-goals

- HO 対象パス（`scripts/hooks/*.sh` / `.claude/**` / `bin/plangate` / `.github/workflows/*` / `CLAUDE.md` / `AGENTS.md` 等 12 カテゴリ）には触れない。新規スクリプトは `scripts/` 直下（HO 外）
- hook への組み込み・settings 配線はしない / Agent ツールの `isolation: worktree` 派遣には適用しない / 派遣は自動化しない（Out of scope）
- スクリプトは副作用なし（書き込み・fetch・push をしない。検査して rc とメッセージを返すだけ）
- 既存の派遣手順は書き換えない。dispatch-template.md 要素 6 の制約表に 2 行を**追記**するだけ（ファイル名は変えない。`ta-63` TC-06 がパスを検査している / R-018）
- 並行セッション検知・パス検知の完全性は主張しない。残存脅威をスクリプト冒頭コメントと dispatch-template.md の追記行の両方に書く（§7-quater）
- AC は増減しない。AC の解釈が要る点は Q-NNN として C-3 で Human が決める
- 実装中に見つけたスコープ外の改善・不具合はその場で直さず、handoff の V2 候補 / 既知課題へ分離する
- **Non-goals（スコープ外）**: 上記 Out of scope 3 点 + 既存派遣手順の書き換え + 検知の完全性

## Approach Overview

### インターフェース（案 A）

```text
sh scripts/check-dispatch-preflight.sh \
  --worktree <abs-path> --branch <expected-branch> \
  --task TASK-NNNN [--allow-pr <n>]... \
  --prompt-file <path> [--allow-path <abs-path>]...
```

- 出力トークン: `[preflight:<reason>] <対象>` を 1 違反 1 行。全通過時のみ `[preflight:ok]`
- **Exit codes**（ヘッダに明記 / R-018）: 0 = 全検査が実行でき違反 0 件 / 1 = 違反あり / 2 = 引数エラー・検査不能。**1 と 2 が同時なら 2**（R-007）
- 全検査を最後まで実行して集約する（早期終了しない）。検査不能があっても他の検査は続行し rc=2（R-008）

### 検査 1: worktree（AC-1）

- `--worktree` は**字句正規化**（末尾 `/`・`//`・`/./`・`..` を畳む。symlink は解決しない）した値を以後の全検査で使う（R-011 → R-022 で字句に統一）
- `git -C <wt> rev-parse --abbrev-ref HEAD` が `--branch` と不一致 → `[preflight:branch-mismatch] <wt> expected=<b> actual=<a>`。detached は `actual=HEAD(detached)`（R-016）
- `git -C <wt> status --porcelain --untracked-files=no` が非空 → `[preflight:tracked-dirty] <wt> <相対パス>`（変更ファイルごと）。untracked は違反にしない
- worktree が存在しない / git 管理外 → `[preflight:worktree-unavailable] <wt>`（rc=2）

### 検査 2: 同 TASK の open PR（AC-2）

- `( cd <wt> && gh pr list --state open --limit 201 --json number,title,headRefName,isDraft --jq '...' ) </dev/null`（repo は worktree の remote で決まる / R-012。cd 失敗は rc=2）
- 照合: title / headRefName に `TASK-NNNN` を**大小無視・数字境界付き**で含む（`TASK-16730` は不一致。Q-002）。draft を含む。fork PR も headRefName で照合（owner を区別しない＝安全側）。body は対象外（R-004）
- `--allow-pr` 外のもの → `[preflight:peer-pr] #<n> <title>`
- `--allow-pr` に一覧に無い番号 → `[preflight:allow-pr-unmatched] #<n>` を警告として出す（rc は変えない / R-017）
- `gh` 不在・rc≠0・解析不能・**取得件数 > 200**（打ち切りの可能性 / R-004・R-026）→ `[preflight:pr-check-unavailable] <理由>`（rc=2）。通過扱いにしない

### 検査 3: 委託文の絶対パス（AC-3）

- 許可ルート: 正規化済み `--worktree`・各 `--allow-path`（scratchpad を渡す）・`/tmp`・`/private/tmp`（Q-001）。許可ルートが 1 つでも解決できない（空文字等）なら検査 3 全体を `[preflight:path-check-unavailable]`（rc=2）にする。空ルートで `/*` 相当の全許可にしない（R-019）
- 抽出の開始条件（正規一覧 / R-002・R-020）: 行頭・空白・`"` `'` `` ` ``・`=`・`(`・`[`・`](`・`「`・`（`・`<`・`>` の直後の `/`。**`:` 単独は開始条件にしない**。引用符・バッククォートは**開き**のときだけ開始条件にする（直前が行頭・空白・`=`・`(` のもの。`"$HOME"/x`・`'~'/x` の閉じ引用符直後は対象外 / R-032）
- スキーム: `file://` はスキームを剥がしてパスとして検査する。それ以外の `scheme://` は authority とパスごと除外（R-020）
- 終端: 空白・引用符・バッククォート・`)` `]` `」` `）` `>`。末尾の句読点（`。` `、` `,` `.` `;`）は**正規化の後に**、かつ `/.` `/..` の末尾は句読点扱いしない（R-023）
- 判定: 候補を字句正規化（`//`・`/./`・`..` を畳み、ルート超えの `..` は `/` に丸める）し、「許可ルートと一致」または「許可ルート + `/` で始まる」なら許可。それ以外 → `[preflight:outside-path] <正規化前のパス>`
- 許可ルート・候補とも字句正規化に統一し、symlink は解決しない（R-022）。**`/tmp` 配下の symlink 経由の外部参照は保証外**（残存脅威）
- `~/`・`$HOME/` は**検査しない**（AC-3 は「絶対パス」のみ。R-010 は R-025 で撤回。Q-004 で Human 確定）
- **判定順序**（R-028）: ①抽出 → ②`file://` を剥がす（他スキームは除外）→ ③字句正規化 → ④末尾句読点の除去（R-023）→ ⑤**コマンドパス除外と照合** → ⑥許可ルートと照合 → ⑦違反なら正規化前の文字列を報告。除外は必ず正規化**後**の値で判定する（`/usr/bin/../../Users/x` を除外しない）
- **コマンドパス除外**（Q-005 Human 決定「コマンドパスも除外」の AC-3 解釈。R-021・R-029・R-033）: 正規化済みパスが次に一致すれば違反にしない。除外一覧はスクリプト内の定数で、引数から拡張しない（拡張は `--allow-path`）。許可ルートとは別関数で判定し、空要素が全許可を生まないようにする（R-019 と同型の予防）
  - 完全一致: `/dev/null` `/dev/stdin` `/dev/stdout` `/dev/stderr` `/dev/tty` `/dev/zero` `/dev/random` `/dev/urandom`
  - 正規表現: `^/dev/fd/[0-9]+$`
  - 直下 1 セグメントのみ（`^<dir>/[^/]+$`）: `<dir>` = `/bin` `/sbin` `/usr/bin` `/usr/sbin`（例 `/usr/bin/env` は除外、`/usr/bin/a/b` は違反）。ディレクトリ自体（`/usr/bin`）は除外しない
  - 既定で除外**しない**: `/usr/local/bin`・`/opt/homebrew/bin`（ユーザー書き込み可能。Q-007）、`/usr/local/`・`/opt/homebrew/`・`/dev/` の丸ごと、`/usr/lib`・`/usr/share`・`/etc`・`/Library`・`/System`（実行ファイルのパスではなく Human 決定の範囲外）
  - 解釈の根拠: AC-3 の目的は作業ディレクトリ外の**参照**の検出であり、root 所有の OS ディレクトリ直下の実行ファイルとデバイスの名指しは、読ませる対象のリポジトリ・ファイルになりえない。ユーザー書き込み可能な場所を除外すると検出力を失うため除外しない（R-029）
- コマンドに続く引数のパス（`/usr/bin/env /Users/x/run.sh`・`/bin/sh -c "cat /Users/x/y"`）は別候補として抽出し検査する（R-035）

### 依存

sh / git / gh のみ。`jq` に依存しない（`gh --jq` で行形式に落とす）。

### 比較した案（B-2）

| 案 | 内容 | 採否 |
|----|------|------|
| **A: 単一 sh スクリプト + 引数で許可範囲を渡す** | 既存 `scripts/check-*.sh` と同型 | **採用**（既存パターン踏襲・テスト容易・HO 外） |
| B: Python スクリプト | パス抽出が書きやすい | 不採用（Issue の Suggested files と不一致） |
| C: 委託文を stdin で受ける | 一時ファイル不要 | 不採用（gh との stdin 相互作用の既知の罠） |

## Work Breakdown

### Step 1: テスト先行（RED）— `tests/extras/ta-120-dispatch-preflight.sh`

- **Output**: ta-119 と同型の extras 契約 bootstrap（standalone-capable）。`mktemp -d` の git sandbox。fake `gh`（ta-17 L131-162 型。応答を env で切替、渡された引数と cwd を記録）。trap 不使用・`register_cleanup`・開始時の冪等掃除（R-014）。rc≠0 を期待する TC は `rc=0; out=$(...) || rc=$?`（R-015）
- **Owner**: agent / **Risk**: 中
- **🚩 チェックポイント**: スクリプト不在で TC-01〜TC-24 が FAIL（RED の実測）

### Step 2: スクリプト実装（GREEN）— `scripts/check-dispatch-preflight.sh`

- **Output**: 上記 3 検査・集約・rc・`--help`・ヘッダ（Exit codes / 残存脅威モデル）
- **Owner**: agent / **Risk**: 中
- **🚩 チェックポイント**: `sh tests/run-tests.sh` の出力で TA-120 が実行され全 PASS・既存 TA に回帰なし。新規 2 ファイルに `shellcheck -S error`（テストは `-s sh`）で findings 0（R-005）

### Step 3: 変異注入（AC-5 / P-7）

- **Output**: `evidence/test-runs/mutation.md`。M1〜M12 を mktemp 複製に 1 つずつ入れ、対応 TC が FAIL し、戻すと全 PASS する実測ログ
- **Owner**: agent / **Risk**: 中
- **🚩 チェックポイント**: M1〜M12 すべてで対応 TC が FAIL

### Step 4: dispatch-template.md 追記（AC-6）

- **Output**: 要素 6 の制約表末尾に 2 行。(1)「作業ディレクトリ外を読ませない」(2)「派遣直前に `sh scripts/check-dispatch-preflight.sh ...` を実行し rc=0 を確認する。使い方は `--help`。検知は完全ではない（残存脅威）」
- **Owner**: agent / **Risk**: 低
- **🚩 チェックポイント**: `git diff` が追加 2 行のみ

### Step 5: 実環境 1 周と完了処理

- **Output**: 本 worktree に対し実 `gh` で 1 回実行（`evidence/verification/real-run.md`。`--jq` 式の正しさは fixture では検証できないため / R-013）。commit 後に `sh scripts/lint-shell.sh --list` で新規 2 ファイルが対象に入ったことを確認（R-005）。status.md / handoff.md 更新
- **Owner**: agent / **Risk**: 低
- **🚩 チェックポイント**: 変更が Files 表の 3 ファイル + `docs/working/TASK-1673/` 配下のみ

## Files / Components to Touch

| 種別 | ファイルパス | 変更内容 |
|------|------------|---------|
| 新規 | `scripts/check-dispatch-preflight.sh` | 派遣前検査スクリプト（HO 外） |
| 新規 | `tests/extras/ta-120-dispatch-preflight.sh` | TA-120（既存最大 `ta-119` の次） |
| 変更 | `docs/ai/subagent-delegation/dispatch-template.md` | 要素 6 制約表に 2 行追記（plugin ミラー対象外を確認済み） |
| 作業記録 | `docs/working/TASK-1673/**` | working context |

## Testing Strategy

- **Unit**: TA-120 の TC-01〜TC-24（test-cases.md）。rc と一意 reason トークンの連言（P-1 / P-3）、違反 TC には同じ入力軸の対照（P-4）
- **Integration**: `sh tests/run-tests.sh`（CI `test.yml` が実際に呼ぶコマンド）
- **E2E**: 実 `gh` で 1 周（Step 5）。fixture は実 API 形状を検出できない（§7-quater）
- **Edge cases**: test-cases.md の境界 TC（prefix 偽装・`..`・URL・`file://`・句読点・TASK 境界・limit 超過・空ルート・detached）
- **Verification Automation**: TA-120 + 変異注入 M1〜M12

## Risks & Mitigations

| リスク | 対策 |
|-------|------|
| 偽陽性で通常の委託文が止まる（URL・コマンドパス） | スキーム専用規則（R-020）。OS 所有のコマンドパス・デバイスを完全一致で除外（Q-005）。`--allow-path` で明示許可 |
| 除外一覧で検出力を失う（R-029） | 除外は正規化後・完全一致・直下 1 セグメント・root 所有ディレクトリのみ。変異 M11/M12（R-030） |
| 偽陰性（字句すり抜け・抽出漏れ） | 字句正規化・開始条件の正規一覧・境界 TC。symlink は保証外と明記 |
| 空ルートで全許可 | path-check-unavailable（R-019）+ 変異 M10 |
| fake gh と実 API のずれ | 引数・cwd の assert（R-013）+ 実環境 1 周 |
| テスト前提の崩れによる素通り | gh だけを除いた全コマンド symlink の bin（R-024）+ 同 TC で検査 3 の陽性コントロールを連言 |
| 未追跡ファイルが lint を素通り | 新規 2 ファイルへ shellcheck 直接実行（R-005） |

## Stop Condition / Replan Triggers

- **Stop**: HO 対象パスへの変更が必要と判明 / Files 表外の変更が必要 → 停止して報告
- **Replan**: 変異注入で検出できない検査が 1 つでも残る / TA-120 の所要が 60 秒超 / 抽出の除外規則がスキーム規則を除いて 5 種を超える（「種」は一致規則の種類で数える。コマンドパス除外は「`/dev` 固定一覧」「`/dev/fd/<数字>`」「OS bin ディレクトリ直下」の 3 種。一覧の要素数では数えない / R-031・Q-008）/ exec 中の自己レビューで新しい回避クラスが 2 件以上出る（設計モデルを疑う）

## C-2 収束状況と残存脅威モデル（§7-quater）

- **収束状況: 未収束**。R3 で新クラス 2 件（R-029 除外ルートがユーザー書き込み可能領域を含む / R-031 是正が計画自身の機械閾値と衝突する）。どちらも Q-005 の決定で新しくできた設計面に由来し、R1/R2 の是正そのものが効いていなかった指摘は 0 件（R-028・R-030・R-032・R-033 は既存クラスの同型）。除外層は 1 ラウンドしか見ていない。R4 は回さない（Q-009）
- **守るもの**: 委託文中に字句として現れる、作業ディレクトリ・`--allow-path`・`/tmp`・`/private/tmp` の外を指す絶対パス（`file://` 含む）。派遣先 worktree のブランチ不一致と tracked 変更。同 TASK の open PR（200 件以下）
- **守らないもの**: symlink 経由の外部参照（`/tmp` 配下・除外ディレクトリ直下を含む）/ `~/`・`$HOME/`・環境変数・相対パスで書かれた参照 / 委託文に字句として現れない参照（ワーカーが自分で探しにいく等）/ 除外一覧に完全一致する OS 所有パス / PR body のみに TASK 番号がある並行 PR / `TASK_1673`・`task1673`・番号だけのブランチ名（`fix/1673-x`）の並行 PR（Q-002 の決定どおり / R-034）/ 実行時点以降に開かれた PR
- **位置づけ**: 本検査は多層防御の 1 層。保証の主体は委託文の作成者のレビューと、ワーカー側の作業ディレクトリ外を読まない規範（dispatch-template.md 要素 6）。同じ内容をスクリプト冒頭コメントと dispatch-template.md の追記行に書く

## Questions / Unknowns

### Human 回答済み（2026-11-30）

- **Q-001**: `/private/tmp` を許可ルートに含める → 「推奨どおり」（含める）
- **Q-002**: `TASK-NNNN` を大小無視・数字境界付きで title / headRefName に照合、数字だけは対象外 → 「推奨どおり」
- **Q-003**: `--skip-pr-check` は設けない → 「推奨どおり」
- **Q-004**: `~/`・`$HOME/` は検査しない → 「推奨どおり」
- **Q-005**: → 「コマンドパスも除外」。除外範囲は検査 3 の「コマンドパス除外」のとおり（R3 で検討。AC-3 の解釈として C-3 記録に書く）
- **Q-006**: → 「approve 前に R3」。R3 実施済み（R-028〜R-035）

### 未回答（C-3 で Human が決める）

- **Q-007**: `/usr/local/bin/<名前>`・`/opt/homebrew/bin/<名前>`（直下 1 セグメント）も既定除外に含めるか。ユーザー書き込み可能な場所のため、含めると AC-3 の検出力が下がる（R-029）。推奨: 含めない（必要な委託は `--allow-path` で明示）。現行 plan は「含めない」で実装する
- **Q-008**: Replan 閾値「除外規則 5 種」の数え方（R-031）。推奨: 一致規則の種類で数える（現行 plan の定義。コマンドパス除外は 3 種）。閾値自体は変えない
- **Q-009**: C-2 は R3 でも新クラス 2 件で未収束（除外層由来）。R4 は回さず、exec 中の自己レビュー（Replan Trigger: 新クラス 2 件以上で停止）と V-3 で除外層を重点的に見ることで足りるか。R3 レビュアーの推奨は「除外規則だけに絞った短い R4」。推奨: 足りる（除外は定数の一致規則で表面積が小さく、変異 M11/M12 で固定するため）。R4 を選ぶ場合は approve 前に実施する

## Mode判定

> 判定基準の正本: `.claude/rules/mode-classification.md`

**モード**: high-risk

**判定根拠**:
- 変更ファイル数: 3 → standard
- 受入基準数: 6 → high-risk
- 変更種別: 小機能追加（検査スクリプト新設 + テスト + doc 追記）→ standard
- リスク: 中（委託運用のガード。HO 外・副作用なし）→ standard
- **最終判定**: high-risk（定量軸の受入基準数 6 の最大値を採用）
- 補足: HO 対象パスなし（AC-10 非該当）。high-risk のため C-3 autonomous APPROVE 不可（人間 C-3 必須）、C-2 必須、§7-quater により 2 ラウンド以上
