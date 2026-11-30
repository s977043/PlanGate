---
task_id: TASK-1673
artifact_type: review-external
schema_version: 1
status: draft
verdict: WARN
reviewer_tool: claude-subagent
created_by: orchestrator
---

# TASK-1673 外部AIレビュー結果（C-2）

> レビュー日時: 2026-11-30
> レビューア: orchestrator → R1 {設計妥当性レーン, コードベース整合レーン} / R2 {是正検証レーン} / R3 {是正検証 + Q-005 除外範囲レーン}
> 判定: **WARN** — R1〜R2: critical=0, major=9, minor=13, info=5（計 27 件）/ R3: critical=0, major=4, minor=3, info=1（計 8 件）/ R3 でも新クラス 2 件で未収束（Q-009）

## 外部レビュー実行可否（必須）

実行済み・finding は下記（同一モデル系のサブエージェントによる独立コンテキストのレビュー。別ベンダーモデルは未使用）。

## ラウンド設計（review-principles §7-quater）

Mode=high-risk のため 2 ラウンド以上。R1 = 2 レーン（設計妥当性 / コードベース整合、§7-bis）。R2 = R1 の是正案そのものを疑う（是正が効いていない経路 / 是正が生んだ穴 / fail-closed が正常系を壊さないか）。

## R1 指摘（追記専用）

| R-NNN | severity | レーン | 内容 | 是正案（反映予定） |
|-------|----------|-------|------|------------------|
| R-001 | major | 設計 | 許可ルート比較が文字列 prefix のみ。`<wt>/../other` や `/tmp/../Users/x`、symlink ですり抜ける | `.`/`..` を字句正規化してから比較。正規化後もルート外なら違反。symlink は解決しない（残存脅威に明記） |
| R-002 | major | 設計+整合 | 抽出の区切り規則が未確定。`file:///Users/x`・`--x=/Users/x`・`](/Users/x)`・全角括弧/「」直後・引用符内の空白入りパスが偽陰性 | パス開始条件を正規一覧化（行頭・空白・引用符・バッククォート・`=`・`:`・`(`・`[`・`「`・`（` の直後の `/`）。`file://` は除外せずパスとして検査。TC-14 に追加 |
| R-003 | major | 設計 | 変異注入が見逃し側だけ。偽陽性側の境界（TC-04/08/13）を守る変異がない | M7（`--untracked-files=no` を外す）/ M8（TASK 数字境界を外す）/ M9（URL 除外を外す）を追加 |
| R-004 | major | 設計+整合 | `--limit 200` の打ち切りに気づけない。draft / fork の扱いが未定義 | 取得件数 = limit なら `pr-check-unavailable`（rc=2）。draft は対象に含む。fork は headRefName で照合（owner 区別しない＝安全側）。body は対象外と明記 |
| R-005 | major | 整合 | `lint-shell.sh` は `git ls-files` 対象のみ。commit 前の lint では新規 2 ファイルが未検査のまま PASS | 新規 2 ファイルに `shellcheck -S error`（テストは `-s sh`）を直接実行。commit 後に `lint-shell.sh --list` で対象入りを確認 |
| R-006 | major | 整合 | gh 不在を `PATH=/nonexistent`（ta-23 型）で作ると git も消え `worktree-unavailable` で rc=2 になり素通り | git・sh・coreutils のみ symlink した bin を PATH にする。同 TC で worktree 系トークンが出ないことを連言で要求 |
| R-007 | minor | 設計 | 違反（1）と検査不能（2）の同時発生時の rc が未定義 | rc=2 優先。TC-15 に同時発生入力を追加 |
| R-008 | minor | 設計 | worktree 検査不能時に後続検査を続けるか未定義 | 続行し全結果を集約、rc=2 |
| R-009 | minor | 設計 | TC-17 の RED 手順が todo にない | T-08 に TC-17 を含める |
| R-010 | minor | 設計 | Q-004（`~/`）未決のままだと作業ディレクトリ外参照が素通り | Human 判断まで既定は検査する（fail-closed）。C-3 で確定 |
| R-011 | minor | 設計 | worktree パスの正規化（symlink・末尾 `/`）が TC なし、検査 3 の許可ルートとずれる | `pwd -P` で実体化し検査 3 の許可ルートにも同じ値を使う。TC 追加 |
| R-012 | minor | 整合 | `gh pr list` は cwd の remote で repo を決める。cwd 次第で別 repo を見る | gh を `--worktree` を cwd にして実行（サブシェル内 `cd`）。fake gh で cwd を assert |
| R-013 | minor | 整合 | fake gh は整形済み行を返すだけで `--json`/`--jq` 式が未検証 | fake gh に渡った引数を記録し `--json number,title,headRefName,isDraft` と `--state open` を assert。式の正しさは実環境 1 周（T-18）で補い、残存脅威に明記 |
| R-014 | minor | 整合 | extras の trap 禁止・`register_cleanup` 規約が todo に未記載 | T-04 に「trap 不使用・`register_cleanup`・開始時の冪等掃除」を明記 |
| R-015 | minor | 整合 | rc≠0 を期待する TC で `out=$(...)` が set -e でハーネスを止める | `rc=0; out=$(...) \|\| rc=$?` を必須と test-cases に明記 |
| R-016 | info | 設計 | detached HEAD 時の表示が分かりにくい | `actual=HEAD(detached)` と表示 |
| R-017 | info | 設計 | `--allow-pr` に実在しない / open でない番号を渡しても気づけない | 警告のみ（rc 不変）を出す。追加の gh 呼び出しは不要（取得済み一覧との突合） |
| R-018 | info | 整合 | rc 0/1/2 の割当は `check-pr-issue-link.sh` と同型。ヘッダに Exit codes を明記。`ta-63` TC-06 が `docs/ai/subagent-delegation/` へのリンクを検査するのでファイル名を変えない | ヘッダに Exit codes 節。dispatch-template.md は追記のみ |

## R2 指摘（追記専用）

| R-NNN | severity | 対象 | 内容 | 是正（確定反映） | クラス区分 |
|-------|----------|------|------|----------------|-----------|
| R-019 | major | R-008×R-011 | worktree 不在で `pwd -P` が空 → 許可ルート空 → `"$root"/*` が `/*` で全許可 | 許可ルートが 1 つでも解決できなければ検査 3 を `path-check-unavailable`（rc=2）。TC-19 / M10 | 新クラス |
| R-020 | major | R-002 | `:` 直後を開始条件にすると `https://host/x` が `/host/x` で必ず止まる | `scheme://` 専用規則（`file://` は剥がして検査、他は authority ごと除外）。`:` 単独は開始条件から外す | 新クラス |
| R-021 | major | 検査 3 | `</dev/null`・`/bin/sh` 等で典型の委託文が止まる | Q-005 として C-3 で Human 決定。決定前は文言どおり違反で TC 固定 | 新クラス |
| R-022 | minor | R-001×R-011 | 許可ルートは `pwd -P`、候補は字句正規化で層が違う | 両方字句正規化に統一。symlink は解決せず保証外と明記 | 新クラス |
| R-023 | minor | R-001 | 末尾 `.` を先に剥がすと `/tmp/..` → `/tmp` で許可 | 句読点除去は正規化の後・`/.` `/..` 末尾は対象外。TC-15 に `//`・`/./`・ルート超え `..` | R1 同型（パス字句のすり抜け） |
| R-024 | minor | R-006 | git・sh・coreutils のみの bin では sed 等が欠け 127 → TC が素通り | gh だけ除いた全コマンド symlink bin。同 TC で検査 3 の陽性コントロールを連言 | 新クラス |
| R-025 | minor | R-010 | `~/` 既定検査は AC-3 の拡張 | R-010 を撤回し既定は検査しない。Q-004 に残す | AC 拡張（クラス外） |
| R-026 | info | R-004 | `= limit` 判定は安全側だが誤読しやすい | `--limit 201` で取得し `> 200` で判定 | 是正の補強 |
| R-027 | info | R-012・R-017 | cd 失敗は rc=2 に写像すれば足りる。R-017 の rc 不変は妥当 | plan に cd 失敗 = rc=2 を明記 | 指摘なし |

### 収束判定

R2 で新しい回避クラスが 5 件（R-019〜R-022・R-024）出た。§7-quater の収束条件（新しいクラスが出なくなる）を**満たしていない**。是正は確定反映したが、是正後の plan に対する R3 は未実施。exec 前に R3 を回すかは Q-006 で Human が決める。完全性は主張しない。

## R3 指摘（追記専用）

> 実施: 2026-11-30。前提: Human 回答 Q-001〜Q-004「推奨どおり」/ Q-005「コマンドパスも除外」/ Q-006「approve 前に R3」。焦点: R1/R2 の是正そのものと、Q-005 で導入するコマンドパス除外の範囲。
> 記録: サブエージェントは中間報告（5 件）と最終報告（7 件）の 2 つを返した。**最終報告を正本**とし、中間報告にしかない指摘（コマンド引数の TC・`/dev/zero` 等）は R-033 / R-035 に取り込んだ。最終報告のレビュアーは plan.md と review-external.md だけを読み、test-cases.md / todo.md は読んでいない（R-030 の TC 照合は orchestrator が補った）。

| R-NNN | severity | 対象 | 内容 | 是正（確定反映） | クラス区分 |
|-------|----------|------|------|----------------|-----------|
| R-028 | major | Q-005 × R-001/R-023 | 除外を正規化前に判定すると `/usr/bin/../../Users/x/secret` が除外で素通り | 判定順序を固定（抽出 → `file://` → 正規化 → 句読点 → 除外 → 許可ルート → 違反）。TC-23(b) | 「パス字句のすり抜け」同型 |
| R-029 | major | Q-005 範囲 | 配下全部除外や `/usr/local/`・`/opt/homebrew/` の除外は、ユーザー書き込み可能領域に置いた他 repo を検出できなくする | 直下 1 セグメント（`^<dir>/[^/]+$`）・root 所有の `/bin` `/sbin` `/usr/bin` `/usr/sbin` のみ。`/usr/local/bin`・`/opt/homebrew/bin` は Q-007 | **新クラス** |
| R-030 | major | 変異注入 × Q-005 | 除外規則を守る変異がない | M11（配下全部へ拡大）・M12（正規化前に照合）。TC-23(b) | 「偽陽性側を守る変異の欠落」（R-003）同型 |
| R-031 | major | Replan Trigger × Q-005 | 除外を要素数で数えると exec 前に「除外規則 5 種超」を満たす | 「種」を一致規則の種類で数えると定義（コマンドパス除外 = 3 種）。Q-008 | **新クラス** |
| R-032 | minor | Q-004 × R-002 | `"$HOME"/x`・`'~'/x` の閉じ引用符直後の `/x` が開始条件に一致し誤検出 | 引用符は開きのときだけ開始条件（直前が行頭・空白・`=`・`(`）。TC-24(b) | 「開始条件の偽陽性」（R-020）同型 |
| R-033 | minor | Q-005 `/dev` | `/dev/tty`・`/dev/fd/N`・`/dev/zero` 等の扱いが未定で典型委託文が止まる | 完全一致の固定一覧 + `^/dev/fd/[0-9]+$`。`/dev/` 丸ごとは除外しない | 「典型コマンドパスの偽陽性」（R-021）同型 |
| R-034 | info | Q-002 | `TASK_1673`・`task1673`・`fix/1673-x` の並行 PR は検出されない（Q-002 の決定どおり） | 残存脅威に明記（plan・スクリプト冒頭・dispatch-template 追記行） | 指摘なし（残存脅威） |
| R-035 | minor | R-020 × Q-005 | コマンドの後続引数のパス（`/usr/bin/env /Users/x/run.sh`・`/bin/sh -c "cat /Users/x/y"`）が拾われることを TC で固定していない（中間報告由来） | TC-24(a) | 是正の補強 |

### 収束判定（R3）

新クラス 2 件（R-029・R-031）。どちらも Q-005 の決定で新しくできた設計面（除外一覧）に由来し、R1/R2 の是正そのものが効いていなかった指摘は 0 件。§7-quater の収束条件は**満たしていない**。指示により R4 は回さず、扱いを Q-009 で Human に残す（R3 レビュアーの推奨は除外規則だけに絞った短い R4）。完全性は主張しない。残存脅威モデルは plan.md「C-2 収束状況と残存脅威モデル」。

## 回避クラス台帳（追記専用）

| クラス | 代表例（最小再現） | 検出ラウンド | 是正 | 前ラウンドが見つけられなかった理由 |
|-------|------------------|------------|------|--------------------------------|
| パス字句のすり抜け | `/tmp/../Users/x` | R1 | R-001 | （R1 が初回） |
| 抽出開始条件の漏れ | `](/Users/x)` / `--x=/Users/x` | R1 | R-002 | （R1 が初回） |
| 一覧取得の打ち切り | open PR > limit | R1 | R-004 | （R1 が初回） |
| テスト前提の崩れによる素通り | `PATH=/nonexistent` で git ごと消える | R1 | R-006 | （R1 が初回） |
| 空ルートによる全許可 | 不在 `--worktree` で検査 3 が全許可 | R2 | R-019 | R1 は是正同士の組み合わせを検査しなかった |
| 開始条件の偽陽性 | `https://host/x` → `/host/x` | R2 | R-020 | R1 は偽陰性側だけを列挙した |
| 典型コマンドパスの偽陽性 | `</dev/null` で違反 | R2 | R-021（Q-005） | R1 は実際の委託文を入力にしなかった |
| 正規化層の不一致 | ルートは `pwd -P`、候補は字句 | R2 | R-022 | R1 は R-001 と R-011 を別々に是正した |
| 検査不能トークンによる素通り | 検査 3 が 127 でも TC PASS | R2 | R-024 | R1 は「git が消える」1 例から是正を作った |
| 除外ルートがユーザー書き込み可能領域を含む | `/opt/homebrew/bin/x/clone/secret.env` が除外で素通り | R3 | R-029（Q-007） | R1/R2 の時点では除外一覧が存在しなかった（Q-005 の Human 決定で初めて設計対象になった） |
| 是正が計画自身の機械閾値と衝突する | 除外が約 10 件で Replan「除外規則 5 種超」を exec 前に満たす | R3 | R-031（Q-008） | R1/R2 はパス抽出・判定ロジックだけを見て、plan の Stop / Replan 閾値を是正後の設計と照らさなかった |

## 監査表（指摘 → 反映）

反映は 1 回確定（本 PR の計画パッケージ commit。`Refs: R-001〜R-027`）。

| R-NNN | status | reflected_in(commit) | notes |
|-------|--------|---------------------|-------|
| R-001〜R-009 | reflected | 計画パッケージ commit | plan 検査 3 / rc 規則 / test-cases / todo |
| R-010 | superseded | — | R-025 で撤回（AC 拡張のため） |
| R-011 | reflected（R-022 で修正） | 計画パッケージ commit | `pwd -P` ではなく字句正規化 |
| R-012〜R-018 | reflected | 計画パッケージ commit | |
| R-019〜R-020・R-022〜R-027 | reflected | 計画パッケージ commit | |
| R-021 | reflected | R3 反映 commit | Q-005 Human 回答「コマンドパスも除外」で確定 |
| R-028〜R-030・R-032〜R-035 | reflected | R3 反映 commit | plan 検査 3 / test-cases TC-23・TC-24・M11・M12 / todo T-07・T-12・T-17 |
| R-031 | reflected（Q-008 で Human 確認） | R3 反映 commit | Replan 閾値の数え方を定義 |
| R-029 の一部 | open（Human） | — | Q-007（`/usr/local/bin`・`/opt/homebrew/bin`） |
