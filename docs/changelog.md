# Changelog

> このページは [CHANGELOG.md](https://github.com/s977043/PlanGate/blob/main/CHANGELOG.md) を
> リリース時に自動同期したものです（手動編集しない）。生成: scripts/sync-release-docs.sh


PlanGate の主要リリース履歴。

このファイルは各リリース時点の内容を記録するものであり、この pull request の差分一覧ではない。

## Unreleased

## v8.26.0 - 2026-12-15

feat: ai-loop v2 を上流 clone で試せる preview と、意見を受ける Issue テンプレートを追加する

v8.25.0 タグ以降、main へ蓄積した変更を `0e6a0564`（#1690 の merge commit）まで反映する。
主題は **ai-loop v2 を早く試してもらい、意見を受け取れるようにすること**（Human 決定 2026-12-02「早く出して、早くフィードバックを得る」）。

- 収録範囲は **v8.25.0..`0e6a0564` の first-parent 18 件**（PR 17 件と release-docs-sync の merge 1 件。実測: `git log --first-parent v8.25.0..0e6a0564`）
- **配布物（`plugin/`）の変更は 0 行**（実測: `git diff --shortstat v8.25.0..0e6a0564 -- plugin/` が空）。今回の preview は Plugin では配布しない。`plugin.json` の version だけを本リリース準備で 8.26.0 に bump する
- **`bin/plangate`・`schemas/`・`scripts/hooks/` の変更は 0 行**（実測: `git diff --numstat v8.25.0..0e6a0564 -- bin/plangate schemas/ scripts/hooks/` が空）
- 破壊的変更を宣言した commit は **0 件**（実測: 件名 `type!:` と本文 `BREAKING CHANGE` の検索）

（数値はいずれも **終端 `0e6a0564` 時点の測定値**であり、本リリース準備 PR 自身の commit は含まない）
**PlanGate 本番フロー WF-00〜07 は不変・NO MERGE BY AI／C-4・merge は Human-owned 固定**。

### ai-loop v2 preview（非正式）

- **上流 clone で試す縦切り**（#1690 / TASK-1682）: `python3 -I -B scripts/ai-loop-v2-preview/try_delivery.py` で、暫定 runtime の Verify FAIL → Repair → PASS（`MERGE_READY`）と NO_PROGRESS 停止（`HUMAN_ESCALATED`）を非正式の表示つきで見られる。手順は `docs/ai/ai-loop-v2/preview-try.md`。試せるのは同梱 2 シナリオとその写しの変種のみ。Production runtime / Decision Engine ではない
- **意見の受け皿**: `.github/ISSUE_TEMPLATE/ai-loop-v2-preview-feedback.yml`（ラベル `feedback` / `ai-loop`）。Time to Learning・手順外確認の回数・出力の読み取り結果を記入する
- **`feedback` ラベルを source 軸として定義**（#1683）
- **V2 RunEvent / RunEvidence Phase 1B**（#1667 / TASK-1391）と **イベントのバイト上限・算定 fixture**（#1669 / TASK-1623）
- 実行計画を早期 preview リリースに切り替え（#1679 ほか #1666 / #1675）

### 開発基盤

- **派遣前 preflight 検査スクリプトと TA-120**（#1674 / TASK-1673）
- **CLI tests を 2 shard の matrix で実行**（#1685 / #1694 / TASK-1684）。遅い方の shard は 6 分 25 秒（分割前 7 分 47 秒）
- 図解アーキテクチャ解説と日本語リファレンス（#1692）
- GitHub Actions の更新（#1671 / #1693 / #1702）

## v8.25.0 - 2026-11-26

feat: EH-3 の no-task セッションで未承認 TASK の plan.md 初回作成を許可し、plugin skill の検証規約（CI と同じ経路・変更前でも成立する期待値の無効化）と plugin README の導入・成功確認・撤去手順を整える

v8.24.0 タグ以降、main へ蓄積した変更を `071198ba`（#1663 の merge commit）まで反映する。
主題は **no-task セッションで ai-loop の入口（plan.md の初回作成）を塞がないこと**、
**「通った」の根拠を CI と同じ経路と変更前後の差に置くこと**、
**plugin の試し方・成功確認・やめ方を導入経路ごとに分けること**。

- 収録範囲は **v8.24.0..`071198ba` の 64 commit・PR 64 件**
  （実測: `git rev-list --count v8.24.0..071198ba`。PR は first-parent の件名末尾の `(#NNNN)` を全数抽出して一意 64 件、番号の無い commit は 0 件）
- 配布物（`plugin/`）の変更は **12 ファイル・追加 246 行・削除 53 行**、触れた commit は 11 件
  （実測: `git diff --shortstat v8.24.0..071198ba -- plugin/` / `git rev-list --count v8.24.0..071198ba -- plugin/`）。
  11 ファイルは Markdown（README / rules / agents / skills）、残る 1 ファイル `skills/ai-loop-cycle/scripts/gh_exec.py` は docstring の 1 行のみ。
  `plugin.json` は本リリース準備で 8.25.0 に bump する
- **`bin/plangate` と `schemas/` の変更は 0 行**（実測: `git diff --numstat v8.24.0..071198ba -- bin/plangate schemas/` が空）。
  `scripts/hooks/` は `check-plan-hash.sh`（EH-3）の追加 139 行・削除 0 行のみ（#1649）。`CLAUDE.md` は最新リリース節のみ本リリース準備で更新する
- 破壊的変更を宣言した commit は **0 件**（実測: `v8.24.0..071198ba` の件名 `type!:` と本文 `BREAKING CHANGE` の検索）
- **semver は minor**（Human 決定 2026-11-25）

（数値はいずれも **終端 `071198ba` 時点の測定値**であり、本リリース準備 PR 自身の commit は含まない）
**PlanGate 本番フロー WF-00〜07 は不変・NO MERGE BY AI／C-4・merge は Human-owned 固定**。

### ⚠️ 更新前に必ずお読みください

> **対象: `scripts/hooks/check-plan-hash.sh`（EH-3）を settings に配線している利用者**（1.）、**`plangate` プラグインを導入している利用者**（2. / 3.）、
> **`scripts/templates/pre-push.sample` を `.git/hooks/pre-push` に入れている利用者**（4.）。
> `bin/plangate` の挙動と schema は変えていません。

#### 1. EH-3 が no-task セッションで plan.md の初回作成を許可します（#1649 / #1197 案 B）

`PLANGATE_HOOK_TASK` を設定していない（no-task）セッションでも、次の条件を**すべて**満たす `Write` だけは
EH-3 が rc=0 で通します（`PLAN_CREATE_ALLOW`。`hook-events.log` と `skip-decision-log.jsonl` の両方に記録）。
従来はこの場合も block していたため、**block の範囲が狭まる変更**です。

- stdin payload の `tool_name` が `"Write"`（Edit / MultiEdit、env や引数で対象を渡す経路は対象外）
- 絶対パスで、worktree root からの相対パスが `docs/working/TASK-<id>/plan.md` に厳密一致し、root より下に symlink が無い
- 対象が存在しない。全 worktree に `approvals/` が無い。git 履歴（`--all --reflog --full-history`）に plan.md も approvals も無い。shallow clone でない
- STRICT でない。maintenance.json が無い

既存 plan.md の改変は従来どおり block されます。**残存脅威**（完全性は主張しません）: Bash 経路（#1104 open）、TOCTOU、
untracked な approvals の発見はベストエフォート、兄弟 worktree の untracked plan.md、reflog 失効後の履歴、
file_path に孤立サロゲートを含む場合（#1647 open）。詳細は `docs/ai/hook-enforcement.md` の EH-3 節。

- **plugin 経由の導入には影響しません**（plugin 配布物に `scripts/hooks/` は含まれない）。plugin の `ai-loop-cycle` skill には、
  no-task セッションの 3 分岐（plan 作成の入口の案内 / 続行 / `PLANGATE_HOOK_TASK` を設定した再起動の案内と escalate）と、
  迂回の禁止（CLI での直接書き込み・Bash 経路・`PLANGATE_BYPASS_HOOK`・削除して再作成）の記述が加わります（#1649 / #1652）

#### 2. plugin skill の検証規約が厳しくなります（#1631 / #1638）

`/plugin update` で届くのは文面ですが、**V-1 や handoff の判定結果が変わりえます**。

- **変更前のコードでも満たされる期待値は、変更の証拠として無効**（#1631 / #1599）。`acceptance-review` は WARN とし、
  期待値の置換（変更前後の差分比較など）をフォローアップとして必須記録する。置換できない場合は FAIL。
  `ai-dev-plan` の test-cases / C-1 の参照（C1-TEST-14）にも同じ確認を加えた（C-1 の ID の追加・改番は無い）
- **lint / typecheck / test / build は CI が実際に呼ぶコマンド経由で実行する**（#1631 / #1598）。`diff-audit` の Phase 11 と
  `acceptance-review` の根拠ログが対象。ツールを直接実行した場合は CI 経路との差を記録し、差を説明できない結果は PASS にしない
- **`ai-dev-verify` の導入先での settings タスクロックの扱い**（#1638）。従来の「`N/A（hook 非配布）` と handoff に明記」を廃し、
  上流リポジトリの clone が必要な旨を告げて停止する。clone しない場合は status.md に **degrade（doctor 未検証）** を記録し、
  PASS 扱いにしない。完了扱いにするかは Human が判断する

#### 3. Codex での導入手順に `codex plugin add` が加わります（#1637）

plugin README の Codex 方法 A は、従来「`marketplace add` で登録が完了する」と案内していましたが、
**`codex plugin marketplace add s977043/PlanGate` の後に `codex plugin add plangate@plangate` で導入する**手順に改めました。
導入状態は `codex plugin list --json` の `installed` / `enabled` で確認します。

- plugin README の Claude Code 節は Marketplace を推奨経路に一本化し、`install.sh` は代替経路としました（#1625 / #1628）。
  Marketplace 版と `install.sh` を同じプロジェクトで併用すると、agents / skills / commands / rules が二重に配置されます
- 撤去手順（「やめ方と残るもの」）を追加しました（#1637）。**`install.sh --uninstall` は、導入前からあったファイルを削除対象に含めうる
  既知の問題があります（#1636 open）**。必ず `--dry-run` で削除候補を確認し、導入前からあるファイルや編集済みファイルが含まれる場合は実行しないでください

#### 4. opt-in の pre-push ガードの helper に stdin を渡しません（#1570 / #1558）

`scripts/templates/pre-push.sample` は `while read` のループ内で `scripts/check-branch-not-merged.sh` を stdin を閉じずに呼んでいたため、
helper が stdin を読むと後続の ref 行が消費され、保護ブランチへの push が検査されずに通りうる状態でした。helper の呼び出しを `</dev/null` にしました。

- **インストール済みの `.git/hooks/pre-push` は自動では更新されません**。是正を使うには再インストールが要ります
  （手順: `docs/ai/direct-push-prevention.md`）

### EH-3 と ai-loop

- **EH-3 の no-task 経路での plan.md 初回作成許可**（#1649）。patch 文書 `docs/working/_reports/1197-eh3-plan-create-patch.md` を
  適用スクリプト `scripts/apply-eh3-plan-create-1197.sh` で HO として適用した（同 PR の HO 適用 commit）。回帰網 `ta-119`（変異注入つき）を追加し、許可分岐の入口に plan.md の字句判定を置いて
  plan.md 以外の Write で追加の子プロセスを起動しないようにした。`docs/ai/hook-enforcement.md` と rollout-policy の記述を適用後の状態に同期した（#1652）
- **ai-loop V2 の canon I1 例外の失効を記録し、I4 へ移行**（#1650 / #1653 / #1662。TASK-1408）。
  `.github/PULL_REQUEST_TEMPLATE.md` に、canon 7 ファイルを変える PR は `phase0-migration.md` §7 の最小要件を満たす I4 evidence を添付する旨のチェック項目を加えた
- **ai-loop V2 の `limits.py`**（#1622 / #1393）。`MAX_INPUT_REFS=256` / `MAX_REQUIRED_VERIFIERS=16` / `MAX_REF_CHARS=71` の 3 定数を
  葉 module に置き、`test_limits.py` を CI の `ta-118` として実行する（#1624）
- `gh_exec.py` のトークン権限の注記を GitHub 公式に合わせた（#1630。docstring のみ）
- docs: 日次 Runtime Evidence トリアージの Gap Analysis（#1621 / #1620）、Delivery First Release のクリティカルパスと Human 判断材料（#1617 / #1656 / #1663）、
  AIDLE の task-nature routing と既存ゲートの対照（#1589）、ai-loop V2 運用の仮説-1（#1596）

### plugin の案内文（skills / rules / agents / README）

- 検証規約の強化（#1631 / #1638。上記 ⚠️ 2.）
- 導入経路・成功確認・撤去手順の整理（#1625 / #1628 / #1637。上記 ⚠️ 3.）。初回の体験を「計画の確認まで」で止め、
  exec は C-3 の Human 承認後の別操作であること、導入先には `bin/plangate` が配布されず exec の機械的な停止が働かないことを明記した
- **C-3 の外部レビュー Decision の対応づけの範囲を限定**（#1567）。「未知値・欠落は人間 C-3 強制」を外部レビューを実施した場合に限り、
  C-2 を省いた場合は対象外と明記した。受け皿の `review_decision` は schema / CLI とも未接続（#1562）で `c3.json` には書かない。
  `workflow-conductor` agent に「degrade を status.md に記録し、CLI で検証済みとは記録しない」を戻した（HO として Human が適用）。
  `docs/ai/review-gate-decision-mapping.md` の Status を「規範のみ・受け皿は未接続」に直した（#1566）
- `ho-apply-script` skill を feature ブランチ前提に直し、`origin` を fetch してから base を検証する雛形にした。
  落とし穴 12（workflow patch の適用順序のデッドロック）を追加（#1614 / #1616）

### 配布・リリースのスクリプト

- **`scripts/sync-plugin-plangate.sh` の fail-open の是正**: 経路 2 の mass-delete guard の基準を構築時のカウントにする（#1582 / #1009。
  スペース / glob 文字を含む正本名で基準が過大になり guard が効かなかった）、stale 参照を TSV の basename と完全一致で照合する（#1584 / #1583）、
  TAB / 改行を含む名前を ref map に書く前に拒否する（#1610 / #1609）。`ta-26` に回帰を追加
- **`release-prep.sh --check` が作業ツリーに書き込まないようにした**（#1580 / #1496）。`sync-release-docs.sh` に書き込みなしの `--check`
  （同期済み rc=0 / 未同期 rc=2）を加え、`docs/changelog.md` が未同期なら NG と同期コマンドを表示するだけにした。回帰は `ta-117`
- **growth harness の seed → digest 差分の読み取り専用インベントリ**（#1574 / #1545）と、その構造判定をブロック状態機械へ置き換える
  TASK-1608 の計画と実装（#1611）。いずれも fail-closed のテストつき（`ta-116`）

### テストと CI

- `ta-61` の並列ループで、実 repo の固定パスへ書き込む子を排他実行にした（#1571 / #1557）
- Interactive Review Browser E2E の Chromium の cold start を待機予算の外で済ませた（#1569 / #1556。CDP port の待機上限は 60 秒、
  `PLANGATE_CDP_PORT_TIMEOUT_MS` で上書き可）
- `ta-62` の leak / clean ドライバを同時に起動する（#1577 / #1293）。ratchet の git fixture で自動 gc / maintenance を止める（#1579 / #1578）
- Plan Deliberation schema の回帰で、required キーの欠落と誤った invalid 理由を検出する（#1554 / #1505）
- GitHub Actions の更新: `github/codeql-action` v4.38.2 → v4.39.3、`actions/upload-artifact` v4.6.2 / v7.0.1 → v7.0.2、
  `actions/setup-python` v7.0.0 → v7.1.0、`DavidAnson/markdownlint-cli2-action` v24.2.0 → v25.0.0、
  `ossf/scorecard-action` v2.4.4 → v2.6.0（#1568 / #1590 / #1613 / #1629 / #1645 / #1661）

### 設計・方針・運用（docs のみ）

- Verification-First と River Review の適応方針（#1644）、E2E の探索と検証の権限の整理（#1587）、
  WF-06 Retro の L1 を opt-in・Human 確認つきの下書きとして明示（#1573 / #1544）、
  サブエージェント委譲の定型に連番テストの番号割当と closing keyword の照合を追加（#1581）
- 保守コスト削減調査レポートと HO 適用手順（#1591 / #1586）、`apply-*` スクリプト 41 本の適用状態の棚卸し（#1632）
- working context の計画・状態同期: TASK-1391（#1602）、TASK-1392（#1597 / #1606 / #1607）、TASK-1393（#1595 / #1605 / #1619 / #1635）、
  TASK-1391〜1393 の事実合わせ（#1626）、TASK-1544（#1612）、TASK-1550（#1634）、TASK-1651（#1654）
- `docs/working/_reports/` の判定材料の下書きと相互参照（#1657 / #1658 / #1659 / #1660）、2026-05 レポートの相対リンクの修正（#1603）

### 既知の課題

- **#1636**: `install.sh --uninstall` が、導入時にスキップした既存ファイルまで manifest に含めて削除しうる（修正 PR #1639 は open）
- **#1646**: `bin/plangate exec` が plan_hash の欠落・接頭辞不正・plan.md 不在の `c3.json` を受理し、task_id も照合しない
- **#1647**: EH-3 で file_path に孤立サロゲートを含むと jq が parse error になり、`OUTSIDE_REPO_SKIP` で素通りする
- **#1641**: EH-3 で TASK 文脈ありのとき、別 TASK の承認済み plan を編集でき、hash 不一致が tool を止めない
- **#1104**: ファイル書き込みガードは Edit / Write にのみ配線され、Bash 経由の書き込みは解析されない（#1649 の許可分岐も Bash 経路は対象外）
- **#1562**: v8.24.0 で `release-prep.sh --check` を NOT READY のまま tag した原因の適用待ち apply 3 本は open のまま

## v8.24.0 - 2026-10-12

feat: 計画レビューに答えられる対話 HTML とその検証器（opt-in）を追加し、ai-loop V2 の Ratchet を決定論的な scope observer へ移し、導入先 project root の案内・pre-push ガードの push 先判定・Test job の高速化（ta-61 並列化）を入れる

v8.23.0 タグ以降、main へ蓄積した変更を `1f091e97`（#1565 の merge commit）まで反映する。
主題は **計画レビューの回答を機械可読に受け取る経路（opt-in）**、**ai-loop V2 の Ratchet を repository の実差分で判定すること**、
**導入先 repo での `bin/plangate` の使い方（#1497 の project root）に Skill / Agent / Command の案内を合わせること**、
**CI の Test job の短縮（ta-61 の並列化）**。

- 収録範囲は **v8.23.0..`1f091e97` の 36 commit・PR 36 件**
  （実測: `git rev-list --count v8.23.0..1f091e97`。PR は件名末尾の `(#NNNN)` を全数抽出して一意 36 件、番号の無い commit は 0 件。
  36 件のうち #1504 は v8.23.0 の release note 保存 PR）
- 配布物（`plugin/`）の変更は **13 ファイル・追加 287 行・削除 284 行**
  （実測: `git diff --shortstat v8.23.0..1f091e97 -- plugin/`）。すべて Markdown（rules / agents / commands / skills）で、
  実行コード・schema・hook は含まない。`plugin.json` は本リリース準備で 8.24.0 に bump する
- **`bin/plangate` と `schemas/` の変更は 0 行**（実測: `git diff --numstat v8.23.0..1f091e97 -- bin/plangate schemas/` が空）。
  CLI の挙動・schema は v8.23.0 と同じ。`scripts/hooks/` の差分も 0 行。`CLAUDE.md` は最新リリース節のみ本リリース準備で更新する
- 破壊的変更を宣言した commit は **0 件**（実測: `v8.23.0..1f091e97` の件名 `type!:` と本文 `BREAKING CHANGE` の検索）
- **semver は minor**（Human 決定 2026-10-11）。新機能（opt-in の対話フィードバック HTML と検証器）を含み、既存の入出力は変えないため

（数値はいずれも **終端 `1f091e97` 時点の測定値**であり、本リリース準備 PR 自身の commit は含まない）
**PlanGate 本番フロー WF-00〜07 は不変・NO MERGE BY AI／C-4・merge は Human-owned 固定**。

### ⚠️ 更新前に必ずお読みください

> **対象: `plangate` プラグインを導入している利用者**（1.）、**`.github/workflows/ci.yml` や `tests/extras/ta-61` を
> 取り込んでいる fork / 派生 repo**（2.）、**`scripts/templates/pre-push.sample` を `.git/hooks/pre-push` に入れている利用者**（3.）。
> hook・schema の必須項目、`bin/plangate` の挙動は変えていません。

#### 1. plugin の案内文（rules / agents / commands / skills 13 ファイル）が変わります（#1512 / #1518 / #1538 / #1539 / #1561 / #1563）

`/plugin update` で届くのは**文面の変更のみ**で、実行される挙動は変わりません。**version bump がないと
`/plugin update` は no-op になり 1 件も届きません**（本リリースで bump する理由）。

- **対象 project root の案内を #1497 に合わせた**（#1512）。`plangate-setup` command / skill、`setup-coordinator` /
  `workflow-conductor` agent、`intent-classifier` / `ai-dev-*` / `local-exec-handoff` / `plan-review-gate` skill が、
  従来の「`<TASK>` は CLI 本体の位置を基準に解決される」から、**`--project-root` → `PLANGATE_PROJECT_ROOT` →
  cwd の git root → CLI root の順で決まる**記述に変わる。導入先 repo の cwd から `render` / `approve` / read-only `doctor` を
  実行すればその導入先が対象になる。**導入先での `doctor --fix` は引き続き rc=2・書き込みなし**（#1144）。
  `verify` 全体を導入先で安全と扱わない（EH hook / `eval` / metrics は script-relative root のまま）旨も明記した
- **retained memory の読み込み境界**（#1518）。`working-context` rule に「外部 retained memory は L0 / L1 の canonical input
  ではない」を追加（canonical state と衝突したら canonical を優先、memory 上の完了 claim は根拠を確認するまで未検証）。
  承認ゲートは変わらない
- **#1512 が入れた Markdown の崩れを修復**（#1539）。`ai-dev-exec` のコピー可能な実行例と `ai-dev-plan` の見出しの重複を直した
- **Context Lifecycle の `local-exec-handoff` 規則を canonical と同期**（#1538）
- **`workflow-conductor` agent の見出し重複を解消**（#1561）。#1512 で同じ見出しの節が 2 つ並んでいたため、旧い節（#1245 由来）を削除した
- **`working-context` / `mode-classification` rule に、長く適用待ちだった追記を反映**（#1563。Human が HO として適用）。
  C-1 の Plan チェックに C1-LOOP-01 / 02（Stop Condition と Replan Triggers の記入。未記入は WARN、high-risk / critical は FAIL）を、
  C-3 ゲートに「外部レビューの Decision（`go` / `revise_plan` / `human_approval_required` / `no_go`）→ c3_status」の対応と
  「未知値・欠落は人間 C-3 強制」への参照を加えた（#543）。UI 変更時の V-1 evidence 規約（#797）へのクロスリファレンスも 1 行加えた

C-3 ゲートの記述には上記の対応づけが加わりますが、`bin/plangate` の承認判定・plan binding・Human-owned の権限は変わりません。

#### 2. CI の Test job で `ta-61` の子プロセスが並列度 2 で走ります（#1555）

`tests/extras/ta-61-extra-contract.sh` が per-file の子プロセスを `xargs -P` で並行起動します（既定 `PG_T61_PARALLEL=2`、
範囲 1〜4、数値以外は 1）。各子の出力・rc は子ごとのファイルに分け、assert と加算は元の順序で逐次に行います。
子へ渡す env・stdin・timeout（180 秒）は変更前と同一です。

- **直列に戻す kill-switch: `PG_T61_PARALLEL=1`**（恒久は `git revert`）
- 手元の実測は ta-61 単体で直列平均 776.59 秒 → P=2 平均 422.87 秒。merge 後の main の CI 5 run
  （Test job の所要・ta-62 / ta-71 / ta-65 の timeout・ta-61 の FAIL）はすべて閾値内だった。並列ループ内の書き込み競合の可能性は
  既知の課題 #1557 を参照
- 自分の環境の `tests/run-tests.sh` で timeout が増えた場合は、まず `PG_T61_PARALLEL=1` で切り分けてください

#### 3. opt-in の pre-push ガードが push 先 ref で判定します（#1552 / #937）

`scripts/templates/pre-push.sample` は、`origin` への**新規 remote ブランチ作成**（remote SHA がゼロ）のときだけ、
pre-push の stdin から得た**push 先**のブランチ名を `scripts/check-branch-not-merged.sh` に渡します（従来は checkout 中の HEAD を見ていた）。
`check-branch-not-merged.sh` は同名ブランチの MERGED 履歴の有無を `gh pr list --state merged --limit 1` で確認するように変わり、
従来の `state=all` 先頭 1 件依存による見逃しを直しました。1 つでも危険な ref があれば push 全体を中止します。

**利用者への影響**: 新しい hook を入れた環境では、**merge 済みで remote から削除された destination ref の再作成**
（例: `git push origin HEAD:refs/heads/<merge 済みのブランチ名>` や、同名ブランチでの作業の再 push）が block されます。
従来は checkout 中の HEAD の名前で判定していたため、refspec で別名を指定した push は素通りしていました。
意図して同名ブランチを作り直す場合は、別のブランチ名で push してください。

- **インストール済みの `.git/hooks/pre-push` は自動では更新されません**。新しい判定を使うには再インストールが要ります
  （手順: `docs/ai/direct-push-prevention.md`）
- local opt-in の hook であり、GitHub の branch protection の代替ではありません。既存ブランチへの push・tag・削除・他 remote は対象外です

### 計画レビューの対話フィードバック（opt-in）

- **`plangate render` が任意の `review-questions.json` から自己完結の対話 HTML を生成**（#1527 / #1521）。
  回答・保留・未回答を plan / questions の SHA-256 つきで JSON にエクスポートする。**フィードバック専用で、承認ではない**
  （C-3 の判定・既存の承認・run-gate は変えない）。質問を渡さない従来の出力は byte 同一
- **エクスポートした JSON の fail-closed 検証器 `scripts/validate_plan_feedback.py`**（#1534 / #1533）。
  schema・source SHA-256・現在の質問定義と照合し、古い / 偽造 / 不正な feedback を拒否する。
  読み取り専用で、承認・gate・verdict・exec には影響しない。検証は鮮度の確認であって本人性の署名ではない
- **実 Chromium での検証**（#1536 / #1542 / #1551）。実際の生成 HTML を headless Chrome/Chromium で動かし、Blob エクスポート、
  実ファイルのダウンロードと検証器の往復、Tab フォーカス、50 問の `file://` 表示（ラベル・aria・レイアウト・
  XSS 文字列の無害化・外部ネットワーク無し）を確認する。CI に `interactive-feedback-tests` と
  `interactive-browser-e2e` の 2 job を追加（#1527 / #1536 / #1551）
- 利用者側の変更は不要（opt-in）。CI の browser job は GitHub-hosted runner 前提で、Chrome の namespace sandbox 無効化
  （`PLANGATE_CHROME_NO_SANDBOX`）は隔離 runner 専用

### ai-loop V2

- **Ratchet の delta を deterministic scope observer へ移した**（#1516 / #1515）。新規 `scripts/ai-loop-v2/scope_observer.py` が
  repository の実差分（full commit ID・repo-root・UTF-8 path の検査つき）から scope を観測する。
  `ratchet.py` から `decision_core._canonical_path` の private import を削除し、commit binding と delta の整合を fail-closed にした
- **Ratchet の expected prevention claim を束縛**（#1495 / #1376）。`expected_prevention` の欠落・不正な mode・
  `pattern_refs` の空 / 重複 / 現 pattern の未参照・`expected_effect` の空を `INCONCLUSIVE / EXPECTED_PREVENTION_BINDING` にする。
  **claim は prevention evidence ではない**（効果の証拠は別）
- **外部 verifier P1 を P0 preflight の背後に置いた**（#1511）。read-only の構造 preflight
  （`runtime_evidence_external_verifier_p0_preflight.py`・`ta-114`）。bootstrap package のバイト列は変えない（#1484 / #1493 の identity を保つ）。
  現在の ADR-007 は Proposed / NOT_MADE のまま
- **#1422 の binding owner と adversarial RED oracle の提案**（#1541）。non-authoritative な提案文書 1 本で、
  Human の ownership 裁定でも owner runtime の実装でもない。#1422 は Human の裁定まで open のまま
- docs: Execution Strategy と Graph topology の分離（#1509）、persistent harness state と failure ratchet の対応づけ（#1510）、
  #1393 の blocked Decision 依存と AC-6 の引き継ぎの整合（#1520 / #1543）

### 設計・方針・運用（docs のみ）

- **PR テンプレートに `## Rollback / Detection` 節を追加**（#1547）。Kill-switch / 検出シグナル / 観測窓の 3 行を `TODO` で示す。
  既存の節は変えない。docs のみの PR は「この PR を revert」と `N/A（理由）` で埋められる
- **実践の進化方針と Decision-Ready な継続方針**（#1549。`docs/ai/practice-evolution-policy.md` /
  `docs/ai/decision-ready-continuation-policy.md`）。アジャイル宣言の 4 価値の PlanGate での適用解釈、
  Local Evidence × External Knowledge、`Adopt / Adapt / Transform / Defer` の 4 択を記す。
  新しい Gate・schema・権限状態は追加しない。README / CONTRIBUTING / philosophy から導線を張った
- **Issue 棚卸しの Living Playbook**（#1548）。3〜5 件の小バッチで回す Issue Triage と、2 バッチごとの Process Evolution の 2 ループ。
  `docs/ai/issue-governance.md` には参照 1 行のみを追加し、既存ルールは変えない。bot・label・データ台帳は追加しない
- **自律的に成長するハーネスの設計**（#1506。`docs/ai/growth-harness.md`）。HO 対象の `working-context.md` への差分**案**
  （`docs/working/_reports/growth-harness-ho-patch.md`）は適用していない。L2 の起動しきい値 N=5・L4 の打ち切り M=3 run は仮の初期値
- **Repository-backed agent memory を既存の境界へ対応づけた**（#1514 / #1518）。新しい SSoT は作らない
- **search-first の context 取得方針と品質を含む評価**（#1532 / #1531）。Dynamic Context Engine の動的 working set 方針に追記。新しい CLI・実行時収集は無い
- **#811 の C-3 提案と残作業を準備**（#1522）。実行可能な Gate・HO 変更・自動昇格は無く、#811 は open のまま
- `#1495` merge 後の状態に growth harness と #1393 の依存照合を合わせた（#1530）
- **README に承認の担い手を明記**（#1559）。C-3 は Human、C-3' は Human が定めた rollout 範囲の eligible run に限った AI 裁定
  （範囲外は Human C-3 へ escalate）、C-4 / merge は Human。Issue Triage の履歴を `docs/ai/issue-triage-playbook.md` へ向けた
- **#1550（evidence-led な PR 本文の採用）の計画一式を準備**（#1553。`docs/working/TASK-1550/`）。C-1 は FAIL（未解決の Unknown 起因）で、
  現在フェーズは BLOCKED。実装は含まない

### テストと検査

- `ta-17` に pre-push ガードの隔離検証 TC-10〜21 を追加（#1552。fake git / gh を使い、本物の push はしない）
- `ta-90` が Context Lifecycle の規範の要所を**完全一致**で固定し、補助のヒューリスティックと残存脅威を明記（#1538）
- `ta-114` の ID 重複を解消し、project root 案内の検査を `ta-115` へ改番（#1526 / #1525）。`ta-115` は #1539 で拡張
- `AGENT_LEARNINGS.md` に学びを追記（#1501 / #1528）
- v8.23.0 の release note を `docs/working/_reports/v8.23.0-release-note.md` に保存（#1504）
- **適用待ちだった apply スクリプトを棚卸し**（#1563 / #1565）。v8.23.0 でも残っていた 8 本を読み取りで分類し、2 本を Human が適用（#1563）、
  実装済みで不要な `apply-task-0146-ehs23-wiring.sh`（と `_apply_task_0146_patches.py`）と、挿入位置・schema 整合に欠陥のある
  `apply-reviewer-silence-gate.sh` を削除した（#1565。作り直しは #1564）

### 既知の課題

- **`release-prep.sh --check` は NOT READY のまま tag する**（Human 決定 2026-10-11）。残る NG は次の 2 つで、いずれも v8.23.0 から持ち越している:
  - 適用待ち apply 3 本: `apply-ai-loop-workflow-command.sh`（適用済みの内容を古い版に戻すため適用しない。#1114 の方針で保持）、
    `apply-task-0123-patches.sh` と `apply-quality-command-gate.sh`（設計判断が要るため保留。#1562）。
    **`apply-task-0123-patches.sh` は現状のまま適用しないこと**（挿入位置がずれて EH-3 が fail-open になる。#1562）
  - plugin のインストール済みキャッシュの未同期（この端末の状態であり、repo の内容ではない）
- **#1562**: `apply-task-0129-schema.sh` も未適用だが、`[dry-run]` を stderr に出すため `release-prep.sh` の検出器に出ない（偽陰性）
- **#1557（P1）**: `ta-61` の並列ループ（#1555）に、実 repo の固定パスへ書き込むテスト（`ta-44` / `ta-45` / `ta-76` / `ta-12`）が含まれ、
  互いに競合しうる。merge 後の main の CI 5 run はすべて閾値内だった。切り戻しは `PG_T61_PARALLEL=1`
- **#1558（P2）**: pre-push ガード（#1552）の helper が stdin を閉じずに呼ばれ、後続の ref 行を読んでしまいうる。
  現在の `gh` / `git ls-remote` は stdin を消費しないため、潜在リスクにとどまる
- **#1556**: CI の Interactive Review Browser E2E（#1536 / #1551）が CDP port の timeout で断続的に FAIL する（flake）

## v8.23.0 - 2026-10-07

feat: Intent Context Package v1 と Context Lifecycle を導入し、ai-loop V2 の Delivery runtime・Ratchet・Runtime Evidence を縦切りで実装し、`bin/plangate` の C-3 判定を共通化して既定の対象 repo を cwd の git root にする

v8.22.0 タグ以降、main へ蓄積した変更を `61d3f14b`（#1499 の merge commit）まで反映する。
収録範囲は当初 `4f81588f`（#1494）で締めたが、tag は main の先頭（tag-main parity）に打つため、
その後に merge された #1493（`13bb8875`）・#1498（`1b5dcdea`、本節の作り直し）・#1497（`3c34d2f6`）・
そして #1499（`61d3f14b`）も本リリースに入る。**2026-10-07 以降、tag まで main への merge は凍結する**（Human 決定）。
なお #1495 は次リリース。
主題は **Context の受け渡しを「会話の持ち越し」から「正本 artifact の参照」へ移すこと**、
**ai-loop V2 の runtime / Runtime Evidence を最初に動かすこと**、
**`bin/plangate` の C-3 判定を status / validate / exec で 1 本に共通化すること**、
**`bin/plangate` が導入先の repo を対象にできるようにすること**（#1497）。

- 収録範囲は **v8.22.0..`61d3f14b` の 198 commit・PR 64 件**
  （実測: `git rev-list --count v8.22.0..61d3f14b`。PR は件名の `(#NNNN)` / `Merge pull request #NNNN` を全数抽出し、
  件名に番号の無い #1419 / #1397 を `gh api repos/s977043/plangate/commits/<sha>/pulls` で補った。
  64 件のうち #1432 / #1433 / #1434 / #1498 はリリース準備の PR）
- 配布物（`plugin/`）の変更は **24 ファイル・追加 11314 行・削除 24 行**
  （実測: `git diff --shortstat v8.22.0..61d3f14b -- plugin/`。`13bb8875` 以降の 3 PR は `plugin/` に触れていない）。
  `plugin.json` は 8.23.0 に bump 済み
- **`bin/plangate` は +279 / −106 行**（実測: `git diff --numstat v8.22.0..61d3f14b -- bin/plangate`。
  うち #1497 が +127 / −31）。C-3 判定の共通化と `exec` の復旧ガイダンス追加（下記 ⚠️ 4.）、
  対象 repo の解決（下記 ⚠️ 5.）
- `schemas/` は**追加と任意フィールド・enum 値の追加のみ**（削除行 0）: `context-manifest.schema.json` に任意フィールド
  `intent_context`、**新規** `intent-context-package.schema.json`、`model-profile.schema.json` に任意フィールド
  `model_id` と enum 値 `gpt-6-*`、**新規** `plan-contract.schema.json`、**新規** `plan-deliberation.schema.json`
  （実測: `git diff --numstat v8.22.0..61d3f14b -- schemas/` → 26/0・328/0・11/0・54/0・737/0。
  `--name-status` は M・A・M・A・A）
- 破壊的変更を宣言した commit は **0 件**（実測: `v8.22.0..61d3f14b` の件名 `type!:` と本文 `BREAKING CHANGE` の検索）
- **semver は minor**（Human 決定 2026-10-05。#1497 を含めても minor とする決定は 2026-10-07）。
  `validate-schemas` の検証対象拡大と C-3 判定の fail-closed 化は**従来通っていた入力が止まりうる挙動変更**であり、
  patch ではなく minor で告知する。#1497 の既定の対象 repo の変更は major 候補だったが、minor とした根拠は ⚠️ 5. に書く

（数値はいずれも **基点 `61d3f14b` 時点の測定値**であり、tag 時点の総数を約束する契約値ではない）
**PlanGate 本番フロー WF-00〜07 は不変・NO MERGE BY AI／C-4・merge は Human-owned 固定**。

### ⚠️ 更新前に必ずお読みください

> **対象: `plangate` プラグインを導入している利用者**（1.）、**ai-loop（`ai-loop-cycle` skill）を
> 使っている利用者**（2.）、**`plangate validate-schemas` を CI 等で使っている利用者**（3.）、
> **`bin/plangate` の status / validate / exec を使っている利用者**（4.）、
> **上流 clone の `bin/plangate` を PATH に通し、clone の外から実行している利用者**（5.）。
> hook・schema の必須項目は変えていません。

#### 1. `working-context` skill に「checkpoint してから fresh context で再開する」規則が加わります（#1411）

worker / agent / model / runtime を切り替えるとき、独立レビューを始めるとき、worker 間で引き継ぐとき、
外部待ちや使用量上限で意図的に中断するときは、**会話履歴を持ち越さず**、正本の state
（`plan.md` / `decision-log.jsonl` / `INDEX.md` / `current-state.md` / evidence）を checkpoint してから
新しい context で再開します。**standard 以上では必須、ultra-light / light では任意**です。
あわせて `context-packager` skill は、raw な会話・hidden chain-of-thought・raw tool stream を
package に入れないことを明記しました。

承認ゲート（C-3 / C-4）・plan binding・Human-owned の権限は変わりません。

#### 2. ai-loop の C-3' AUTO_APPROVED が、正本どうしの矛盾を残したままでは出なくなります（#1405 / `e808c413`）

`plan.md` に `Intent-Context-ID` / `Intent-Context-Ref` を持たせ、既存の `plan_hash` で意味上の Context を
C-3 / C-3' より前に束縛します。**authoritative な情報源が 2 つ以上で矛盾したまま解消されていない場合、
C-3' は AUTO_APPROVED を出さずに fail-closed で止まります**。同梱の
`plugin/plangate/skills/ai-loop-cycle/` の scripts / references / schemas と、`ai-dev-exec` / `ai-dev-verify` の
`references/c3-prime-contract.md` も変わります。

#### 3. `plangate validate-schemas` の検証対象が増え、従来 SKIP だったファイルが検証されます（#1396 / #1405 / #1494）

検証対象のファイル名に **`intent-context.json` / `plan-contract.json` / `plan-deliberation.json`** が加わりました
（`scripts/schema_mapping.py`。`plan-deliberation.json` の登録は #1494）。従来は schema マッピングが無く **SKIP（exit 0）** だったものが、
**schema に照らして検証され、違反があれば FAIL（exit 1）**になります。`intent-context.json` は schema に加えて
参照・provenance の意味検証（`scripts/intent_context_contract.py`）も通ります。
**これらと同名で別の目的のファイルを `docs/working/` 等に置いている場合、更新後に新たに FAIL しうる**ため、
CI で `validate-schemas` を実行している場合は更新前に `plangate validate-schemas --dir <path>` で確認してください。

#### 4. `status` / `validate` / `exec` の C-3 判定が共通化され、不正な承認記録は fail-closed で止まります（#1481 / #1492）

C-3 の read-only 評価を 1 つの関数（`_plangate_c3_evaluate`）に集約し、3 コマンドで同じ判定を使います。
`exec` は v8.22.0 でも、legacy の `c3_status` が `APPROVED` 以外の場合と `plan_hash` 不一致の場合を止めていました
（#1481 は gate 判定ロジックを変えず、#1492 は legacy の APPROVED / plan_hash の意味を保存します）。
**`exec` で新たに止まるのは次の 2 点だけ**です（fail-closed）。

- c3-prime の dispatch が想定外の戻り値（0 でも 1 でも 10 でもない）を返した場合。v8.22.0 では受理側へ素通りしていました
- JSON として読めない legacy `c3.json`。v8.22.0 では `grep` で `APPROVED` と判定され、`plan_hash` の検証も飛んでいました

`status` は従来 `c3.json` の**存在**だけでフェーズを導出していましたが、実際の決定・検証結果（APPROVED 以外・
`plan_hash` 不一致を含む）から導出します。読めない承認記録は `plangate validate` へ誘導します。
`exec` が止まったときは stderr に次の一手（read-only）を出します（終了コードと承認権限は不変。#1481）。
minor の理由: 入出力のインターフェースは変えないが、従来通っていた壊れた承認記録が停止側に倒れる**挙動変更**を含むため。

#### 5. `bin/plangate` の既定の対象 repo が「CLI 本体の置き場所」から「cwd の git root」に変わります（#1497 / #962）

v8.22.0 までの `bin/plangate` は、cwd に関係なく **CLI 本体が置かれた clone の `docs/working/` だけ**を対象にしていました。
本リリースから、対象 repo を次の順で 1 回だけ決め、すべてのサブコマンドで使います（`bin/plangate` の
`plangate_resolve_project_root`）。

1. グローバルオプション `--project-root <dir>`（`--project-root=<dir>` も可。サブコマンドより前に置く）
2. 環境変数 `PLANGATE_PROJECT_ROOT`
3. cwd の git root（`git rev-parse --show-toplevel`）
4. CLI 本体の root（cwd が git 管理下にない、または `git` が無い場合）

`--project-root` / `PLANGATE_PROJECT_ROOT` に存在しないディレクトリを渡すと、下位の候補へ落ちずに **rc=2** で止まります。
検証器・schema・scripts は従来どおり CLI 本体の root から読み、TASK・承認記録・settings など
**プロジェクトの状態**を対象 repo から読みます。

- **clone の外の git repo で実行すると、対象が変わります**。`status` / `validate` / `approve` / `exec` / `doctor` に加え、
  `init` / `resume` / `abort` / `handoff` / `plan-check` / `review` / `timeline` / `render` /
  `validate-schemas <TASK>` / `maintenance` も、その repo の `docs/working/`（と `.plangate.yml` 等）を対象にします。
  clone の中、または git 管理外のディレクトリで実行する場合の対象は従来と同じです。ただし linked worktree の中で
  **別の checkout の** `bin/plangate` を実行すると、対象はその worktree になります
- **clone の外を対象にした `doctor --fix` は rc=2 で止まり、何も書き込みません**（#1144。enforcement scripts が
  導入先に配布されていないため、settings だけを書くと存在しない `scripts/...` を指す hook ができてしまう）。
  対象が CLI 本体の root と同じ場合の `--fix` は従来どおりです
- `doctor` は先頭に `PlanGate Doctor target: <dir> (source=<flag|env|cwd-git|cli-root>)` を出し
  （`--check-settings` では stderr）、`doctor --json` は `project_root` / `project_root_source` を追加で返します（既存キーは不変）
- **従来の挙動に戻すには `--project-root <clone>`**（または `PLANGATE_PROJECT_ROOT=<clone>`）を付けてください
- `brainstorm` / `plan` / `gate` / `verify`（`scripts/ai-dev-workflow` 経由）と `eval` / `report` / `context` /
  `keep-rate`、`metrics`（`--validate` の既定ログを除く）は、それぞれのスクリプト基準の root を使い続けます
  （#1497 は #962 の最初の実装単位。#962 は open のまま）

semver の扱い: [`docs/ai/versioning-stability-policy.md`](docs/ai/versioning-stability-policy.md) §2.4 の
「引数・フラグの削除 / 意味変更 → major」に当たる候補でした（`doctor` は §3.1 で Stable）。それでも **minor** とした根拠
（Human 決定 2026-10-07）は次のとおりです。

- #962 の不具合修正として扱う。導入先で作った TASK を CLI が対象にできず、`plangate-setup` skill が単一検証源とする
  `doctor` も、C-3 承認記録を発行する `approve` も導入先では機能していなかった
- clone の中・git 管理外での実行という従来の使い方では、対象 repo は変わらない
- 既存のフラグ・サブコマンド・終了コードの意味は変えていない（追加はグローバルオプション 1 つと環境変数 1 つ）

### Context（Intent Context / Dynamic Context Engine / Context Lifecycle）

- **Intent Context Package v1 の契約を実装**（#1396。ownership は #1390 で確定）。
  新規 schema `intent-context-package.schema.json` と `scripts/intent_context_contract.py`
- **Dynamic Context Engine から Intent Context を参照**（#1404）。`context-manifest.schema.json` に
  任意フィールド `intent_context` を追加（package の中身は複製せず、参照と digest だけを持つ）
- **Context Lifecycle の fresh-context 方針**（#1411）。正本 `docs/ai/context-lifecycle.md`。
  配布物を含む（上記 ⚠️ 1.）
- **Plan Contract と Intent Context の意味上の束縛**（#1405 / `e808c413`）。ADR-002（Plan Contract の正本境界）・
  新規 schema `plan-contract.schema.json`・`scripts/ai-loop/plan_contract.py`（上記 ⚠️ 2.）

### ai-loop V2

- **Delivery の E2E 実行可能仕様**（#1383 / PR #1387 / `ta-87`）と、**owner-backed Delivery runtime**（#1402 / `ta-93`）
- **verification-skipped Ratchet の縦切り**（#1409 / `ta-92`）。**検出力の保護**（#1488）と、
  Ratchet の source failure を RunEvent へ束縛（#1491）
- **Runtime Graph の境界と選択規則**を canon に明記（#1379）。loop-graph-harness に partition 許可と
  保守担当を記載（#1438）、harness の構成と health lens（#1445）、scaffolding の再評価（#1487）
- **Runtime Evidence スタックを main へ正規化**（#1466）。Certification View の shadow 実行可能仕様（#1462 / `ta-102`）、
  evidence certification とリスクに応じたレビュー経路の設計（#1459）、Runtime Evidence RFC と Production Feedback
  ガイドの収束（#1447）
- **R1 の独立した attestation verifier**（#1470）。外部 verifier の receipt candidate 境界（#1471）、
  external admin の境界 admission candidate（#1475。URI の正規化 #1478 / provenance 契約の強化 #1479）、
  external verifier の bootstrap handoff package（#1483。content-address 化 #1484 / provenance candidate の復元 #1485）、
  verifier provenance を bootstrap package の identity へ束縛（#1493）。**candidate として扱い、
  repo 内からの自己昇格を許さない設計**（テストで固定）
- **外部 runtime verifier の境界を決める Human 判断の P0 decision packet**（#1499 / `ta-113`）。
  `docs/decisions/adr-007-external-runtime-verifier-boundary.md` を **Proposed** で追加した（決定ではない）。
  選択肢・評価表・Human Decision Record の 8 項目と状態遷移を定め、AI / 自動化が Human に代わって決定・記入しないことを
  ADR に明記した。`ta-113` は `Status` と Decision Record の記入状態の組み合わせ（Proposed なら 8 項目すべて
  `UNDECIDED`、Accepted なら `UNDECIDED` 0 件）が整合することを構造として検査する
- **shadow PBI materializer**（#1443）: feedback と RunEvidence から PBI 候補を shadow で生成する
- **bounded requirement discovery** を Delivery 前段へ統合（#1441）
- plan の確定（exec 前）: RunEvent / RunEvidence（#1391 / PR #1397）・RunState CAS / atomic snapshot（#1392 / PR #1406）・
  Verification / Failure / Decision core（#1393 / PR #1407）・Work Item Graph の field ownership（#1385 / PR #1386）・
  AI Execution Readiness（#1416 / PR #1417）

### レビューとモデル

- **外部レビュー結果の正規化境界**を決定論的に実装（#1413 / `ta-91`）。`scripts/reviewer_normalize.py`
- **GPT-6 のモデルプロファイルを実行経路へ接続**（`e5587226`）。`scripts/ai-dev-workflow` に
  opt-in の `--profile=` / `--mode=` を追加（**指定しなければ従来どおり**）
- **Plan Deliberation schema を追加**（#1412 / `ta-89`）。schema 本体は HO パスのため bootstrap 用の generator と
  apply スクリプトで Human が tag の前に適用した（PR #1433 / `db91ed16`）。**適用後の #1494 で、その bootstrap 用の
  `scripts/generate-plan-deliberation-schema.py` と `scripts/apply-task-1353-plan-deliberation-schema.sh` を削除した**
  （削除前に generator 出力と main の schema の byte 一致を確認済み）。`ta-89` は `schemas/plan-deliberation.schema.json`
  を直接検証する。`plan-deliberation.json` は #1494 で `validate-schemas` の対象になった（上記 ⚠️ 3.）
- **`bin/plangate` の C-3 判定の共通化と `exec` の復旧ガイダンス**（#1481 / #1492 / `ta-111`。上記 ⚠️ 4.）
- **`bin/plangate` の対象 repo を CLI 本体の root から分離**（#1497 / `ta-112`。上記 ⚠️ 5.）。グローバルオプション
  `--project-root` と環境変数 `PLANGATE_PROJECT_ROOT` を追加し、`scripts/check-settings-wiring.sh` /
  `scripts/doctor_check.py` も選ばれた対象 repo を検査する。`ta-10` は sandbox を `--project-root` で明示するよう変更

### 承認境界の運用（文面）

- **AI 運用 4 原則を平易な「何を・なぜ」の文面へ**（#1414）。正本 `docs/ai/project-rules.md` を更新。
  **承認が必要な範囲は変えていない**。`CLAUDE.md` の `<law>` は HO のため
  `scripts/apply-claude-md-law-tone.sh` で Human が tag の前に適用した（PR #1433 / `db91ed16`）
- EH-3 の環境変数は**起動時に設定する**と明記（#1415）。HO 適用スクリプトは委託先で `--dry-run` /
  `--verify` までとする制約を追記（#1420）

### CI・評価

- **Claude subscription の read-only canary** を追加し（#1375）、restricted mode・隔離 state・
  fail-closed の証跡で強化（#1400）
- `#1337` の読み取り隔離 preflight を具体化（#1371）し、TASK-1359 への runtime handoff を用意（#1418）。
  TASK-1359 の計画を確定（#1360）
- `chore(deps)`: github-actions グループの 4 件の更新（#1425。SHA ピンは維持）
- 採用 UX とエコシステム成長の境界を整理（#1477）。リリース準備 PR の merge タイミングと open PR 間の衝突検出の
  方法を `AGENT_LEARNINGS.md` に追記（#1489）。TASK-1359 のフェーズ履歴を原文に戻した（#1436）
- `sync-plugin-plangate` workflow の `paths:` に `scripts/intent_context_contract.py` を追加（#1405 の HO patch を
  PR #1433 で Human が適用。main の `Test` で FAIL していた `ta-71` TC-20 / TC-22・`ta-61` TC-12 の原因）

### テストと検査

- `ta-61` TC-14 の到達判定を runner の完了マーカーで行う（#1424。standalone 実行で必ず FAIL していた）
- `pr-watch` skill に CI 未実行と**テスト ID の横断重複**の検知を追加（#1421）し、main との照合を加えた（#1426）
- **`ta-88` の二重化を解消**（#1427 / `4eb6e320`。#1409 が改番前のファイルを main に戻していた）と、
  `pr-watch` の重複検出が黙って打ち切られる問題の是正（#1427）
- 改番の digest 波及・stack PR の旧ファイル復活・レビュー委託の stall 対策を
  `AGENT_LEARNINGS.md` に追記（#1428 / `781d0bde`）
- **`ta-61` TC-20 を番号の重複検査に変更**（#1431 / `8d1bf694`）。従来はファイル名の一意性しか見ておらず、
  原理的に FAIL しなかった（`ta-88` の二重化が CI を通った原因）。ta-7 と ta-07 を同じ番号として扱い、
  既知の ta-14 の 2 本はファイル名で固定して除外する。`pr-watch` skill の main 重複コマンドも同じ規則にそろえた
- **`scripts/ai-loop-v2/run_state.py` の import 元を固定**（#1431）。冒頭に暫定（#1402 由来・fixture 専用・
  #1392 への移行後に削除）と明記し、`ta-93` に import 元が `delivery_runtime.py` と `test_delivery_v2.py` の
  2 ファイルだけであることの検査を追加した。`ta-92` に残っていた改番前の変数名も直した

## v8.22.0 - 2026-09-23

fix: 承認境界のガードを「文字列で近似する」実装から「トークン列で判定する」実装へ作り直し、EH-3 の worktree 素通りと EH-12 の誤検知を実測で塞ぐ

v8.21.0 タグ以降に main へ蓄積した **102 コミット**（実測: `git rev-list --count v8.21.0..319d6121`）を反映する。
主題は **承認境界ガードの判定精度**。配布物（`plugin/`）の変更は **76 ファイル**
（実測: `git diff --name-only v8.21.0..319d6121 -- plugin/ | wc -l`）。
**`bin/plangate` は変更ゼロ**、`schemas/` は `review-result.schema.json` の説明文 1 行のみ
（実測: `git diff --numstat v8.21.0..319d6121 -- bin/plangate schemas/`）→ CLI / Schema の挙動は不変。
（数値はいずれも **基点 `319d6121` 時点の測定値**であり、tag 時点の総数を約束する契約値ではない）
**PlanGate 本番フロー WF-00〜07 は不変・NO MERGE BY AI／C-4・merge は Human-owned 固定**。

### ⚠️ 更新前に必ずお読みください

> **対象: 本リポジトリを clone して `scripts/hooks/` / `scripts/check-git-destructive.sh` を
> `.claude/settings.json` へ配線している利用者。** これらは **plugin 配布物に含まれません**。
> `plangate` プラグインを marketplace 経由で導入しているだけの場合、下記 1. と 2. は影響しません。

#### 1. EH-3 が linked worktree 配下の Hardening Override を block するようになります（#1277）

`.claude/worktrees/<name>/` のような **REPO_ROOT 配下の linked worktree**、および REPO_ROOT 外の
worktree で、HO 12 カテゴリのファイルが **block されず素通りしていました**。本リポジトリでは
linked worktree が 60 本以上あり、エージェントが日常的にその中で作業するため、
**承認境界が最も使われる経路で外れていた**ことになります。

worktree 内で `.claude/rules/*.md` 等を編集していた運用がある場合、**その編集は block されます**。

#### 2. EH-12 が破壊的でない git コマンドを block しなくなります（#1326）

`git push` の**トークン列に属さない** `--force` / `+` を拾っていたため、次のような
**破壊的でないコマンドが block** されていました。

```text
git push -q origin docs/x && git worktree remove --force /tmp/w
git push origin HEAD && echo a + b
echo "use git push --force only on branches"      # 実行されない文字列
git commit -m "do not push --force to main"       # コミットメッセージ
```

**block 対象は一切緩めていません。** 実 hook を PreToolUse payload で起動した 44 ケースの対照で、
**本物の破壊的操作 32 件は是正前後とも 32/32 BLOCK**、非破壊 12 件が **6 件の誤 block → 0 件**。

### 承認境界ガードの是正

- **EH-3 — linked worktree 配下の HO 素通り**（#1277 / PR #1317・#1320）。containment 判定が
  worktree root からの相対パスを返すようにし、`_phys_key` 経由で HO 12 カテゴリ判定へ載せた。
  回帰網 `ta-80` は 40 → **52 TC**（TC-R05〜R08 が**実 hook**に対して assert）
- **EH-3 — 残存欠陥 3 件**（#1278 / #1234 / #1226 / PR #1304）。`log_event` の fail-open 化、
  repo 外パスの `OUTSIDE_REPO_SKIP`、承認サーフェス台帳の新設
- **EH-3 — Bash レーン配線と HO パス正規化**（#1104 / #1101 / PR #1271）。
  `bin/../bin/plangate` のような別表記による迂回を塞いだ
- **EH-12 — 判定を同一コマンドのトークン列へ限定**（#1326 / PR #1328・#1330）。
  `;` `&&` `||` `|` `&` と**物理改行**でセグメント分割し、先頭語が `git` そのもののときだけ
  精密解析へ入る。それ以外は**従来の部分文字列判定へ落とす fail-closed**。
  回帰網 `ta-86` を **56 TC** で新設
- **EH-13 — 配線の回帰防止**（#1259）。`check-settings-wiring.sh` へ `EH-13-EDIT` / `-WRITE` を
  `TRACKED_FAIL` として登録し、`ta-83` で gate の liveness を固定

### 承認境界の運用

- **承認の適用順を明示**（#1318 / PR #1323）。`CLAUDE.md` の `<law>` 直後に 5 段の適用順を追加。
  **各層を弱めず順序だけを定める**。HO → 不可逆・対外操作 → 自己設置 Gate → サブコマンド承認 → y/n
- `orchestrator-mode.md` に**適用条件**を明記（親 PBI 分解時のみ読む / 機械強制は未実装）。
  194 行が常時ロードされていた状態を解消
- `working-context.md` に **「PR 作成は完了ではない」** を追加

### 配布とリリース

- **version bump ゲート**をリリース時に配線（#1257）。`plugin/` に差分があるのに version が
  据え置きなら `release-prep --check` が NOT READY を返す。**bump しないと `/plugin update` は
  no-op で consumer に 1 件も届かない**
- **ai-dev ワークフローの実行資材を plugin へ同梱**（#1232）。`ai-dev-plan` / `exec` / `verify` /
  `brainstorm` が各 2 ファイルだった状態を 14 / 6 / 7 / 5 へ
- **`.codex/skills` の drift 検査を push レーンへ拡張**（#1288 / PR #1322）。従来は
  `pull_request` でしか走らず、**main に drift が入っても main の CI は緑のまま**だった。
  あわせて bot PR 向けに installer 非依存の byte 照合を追加
- 配布物の手順が**導入先に無い `bin/plangate` の実行を前提**にしていた箇所を是正（#1144 / #1245）

### ai-loop V2

- **Phase 0 / 0.1 の canon を確立**（#1273 / #1276 / #1300 / #1301 / #1302）。North Star・
  4 軸 taxonomy・HarnessManifest・Evaluation Trust Boundary・artifact 責務分離
- **Phase 0.1 完了**（#1275）。AC 16/16・DoD 7/7 を実体で充足。canon docs 自身に要求する
  Independence Level は **I1 を明示的な例外**とし、**失効条件 M-1 / M-2 / M-3** を判定コマンド + baseline
  つきで定義した（#1327）。失効の follow-up は #1329
- **Loop / Graph / Harness の責務モデル**を解釈ガイドとして明文化（#1321）。canon ではなく従属文書
- **corpus_hash に enforcement 層を含める**（#1299）。producer 自身が生成する `.pyc` を
  corpus へ取り込んで値が非決定になっていた問題も解消

### テストと検査

- `ta-86`（EH-12 / 56 TC）・`ta-85`（末尾 `&&` による rc 漏れ）・`ta-84`（corpus hash）・
  `ta-83`（EH-13 gate liveness）・`ta-81`（version bump）を新設
- `ta-70` の guard 判定を**正典テンプレートとのバイト列一致**へ作り直し（#1250 / #1178）
- `ta-69` TC-C6 の fixture を是正し検出力を回復（#1180）
- `ta-71` の被覆判定を **GitHub Actions `paths:` 公式仕様の逐語**へ外部化（#1249）
- extras の一時状態を「射程宣言 → 先頭 prune → `register_cleanup`」へ統一（#1209 / #1210 / #947）

### スキル

- **`ho-apply-script`** を新設（#1316）。HO 対象パスへの patch を Human が安全に適用するための型。
  **実際に踏んだ落とし穴 11 件**を収録（`grep -F` / 前提 assert の偽陽性 / `$( )` はサブシェル /
  適用スクリプトの連結実行 ほか）
- **`instruction-debt-audit`** を新設。指示系を変更せずに監査する
- `test-cases` テンプレートに**期待値の出所**欄と `Convention Evidence` 節を追加（#934）

### 基点 `319d6121` 以降に main へ入った変更

> 上記の測定値（102 コミット / plugin 76 ファイル）は**基点 `319d6121` 時点**のもので、
> この節はその後 tag 前に main へ入った分である（実測: `git log --oneline 319d6121..9b9107f4` = 4 件）。
> 上の数値は再測定していない（運用で増える値を契約値にしないため）。

- **Plan Design Principles を `ai-dev-plan` へ導入**（#1335 / PR #1336）。plan 作成時の設計判断を
  レビュー側の checklist から**上流（plan 生成）へ移し**、`docs/ai/plan-design-principles.md` を
  正本化した。6 Core Principles（Evidence Before Design / Minimum Sufficient Design /
  Explicit Responsibility & Boundary / Abstraction Requires Evidence / Extension Is Conditional /
  Design for Verification）、原則衝突時の優先順、Review → Guidance Promotion Policy、
  **変更種別に応じた TDD**（new behavior / bug fix / behavior-preserving refactor /
  docs・config・generated）を定義。Contract / Invariant は AC・既存挙動・ドメイン規則・
  アーキ制約・実測証跡のいずれかへ **trace できる場合のみ採用**する（発明を禁止）。
  `plan.md` / `test-cases.md` テンプレートに Minimum Sufficient Design / Current-Need Trace /
  Change Type / Verification Trace を追加。**配布物を含む**
  （`plugin/plangate/skills/ai-dev-plan/` の 3 ファイル + `.codex/skills/` / `.agents/skills/`）
- **`chore(deps)`: github-actions group 4 件の更新 × 2**（PR #1332・#1339）。
  `codeql-action` 4.37.9 → 4.38.0 → 4.38.1（`init` / `autobuild` / `analyze` / `upload-sarif`）。
  対象は `.github/workflows/codeql.yml` / `scorecard.yml` のみで SHA ピンは維持
- リリース準備そのものの PR: #1331（CHANGELOG / version bump 8.21.0 → 8.22.0 / README 同期 /
  `CLAUDE.md` の apply スクリプト）

## v8.21.0 (2026-08-19)

fix: 参照解決順の「構造上空振りする段」を配布物から除去し、EH-3 / EH-13 のガード迂回を封鎖。さらに `sh` 誤起動から `gh pr merge` へ到達する経路（NO MERGE BY AI の迂回）を配布物ごと塞ぐ

v8.20.0 タグ以降に main へ蓄積した **62 コミット**（実測: `git rev-list --count v8.20.0..375c791`）を反映する。
主題は **「参照はあるが解決されない」「ガードはあるが迂回できる」構造の実測是正**。
配布物（`plugin/`）の変更は **79 ファイル**（実測: `git diff --name-only v8.20.0..375c791 -- plugin/ | wc -l`）で、
内訳は skill の参照解決順・正本参照の是正と、`ai-loop-cycle` 同梱スクリプト 30 本への `sh` 誤起動ガードの同期。
**`schemas/*.json` と `bin/plangate` は変更ゼロ**
（実測: `git diff --stat v8.20.0..375c791 -- schemas/ bin/` が空）→ Schema / CLI の挙動は不変。
（数値はいずれも **基点 `375c791` 時点の測定値**であり、tag 時点の総数を約束する契約値ではない。基点の考え方は
[`docs/working/_merge/v8.21.0-release-runbook.md`](docs/working/_merge/v8.21.0-release-runbook.md) §0 を参照）
**PlanGate 本番フロー WF-00〜07 は不変・NO MERGE BY AI／C-4・merge は Human-owned 固定**。

### ⚠️ 更新前に必ずお読みください（block / 停止 挙動が 3 箇所で強化されます）

> **1. と 2. の対象: 本リポジトリを clone して `scripts/hooks/` / `scripts/check-approval-token-write.sh` を
> `.claude/settings.json` へ配線している利用者。** これらは **plugin 配布物に含まれません**。
> `plangate` プラグインを `plugin marketplace` 経由で導入しているだけの場合、1. と 2. は影響しません。
>
> **3. の対象はより広く、`plangate` プラグイン経由の導入も含みます**（`ai-loop-cycle` skill 同梱の
> `scripts/*.py` が配布物に入るため）。**NO MERGE BY AI（Iron Law）に直接関わる是正**のため、
> 本リリースで最も重要な告知です。

1. **EH-3: Hardening Override の block が TASK 文脈でも発火するようになりました**（#1089 / PR #1097）。
   v8.20.0 で「既知の未解消ギャップ」として出荷した迂回（`PLANGATE_HOOK_TASK` を設定していると HO 判定が
   一度も評価されず、9 カテゴリすべてで `rc=2` → `rc=0` になる）が解消されています。
   **`PLANGATE_HOOK_TASK` を設定した状態で HO 対象パス（`.claude/rules/*.md` / `.claude/settings*.json` /
   `.claude/commands/*.md` / `.claude/agents/*.md` / `scripts/hooks/*.sh` / `bin/plangate` /
   `schemas/*.schema.json` / `.github/workflows/*.yml|yaml` / `AGENTS.md` / `CLAUDE.md`）を編集していた
   フローは block されます**（これが本来の期待挙動です）。適用済みのため、gap を受理していた
   `tests/fixtures/eh3-known-gap-1089.flag` は削除されています（`scripts/apply-eh3-ho-always.sh`
   は適用後も repo に残りますが、再実行は不要です）。
2. **EH-13: 承認トークン書き込みガードの迂回 2 クラスを封鎖しました**（#1115 / PR #1148、#1110 / PR #1121）。
   外側ゲートがコマンド文字列を**リテラル照合**していたため、保護対象のファイル名にワイルドカードを
   混ぜると照合が外れ、**実測で 21 コマンド（`cp` / `mv` / `tee` / `sed -i` / `git restore` /
   python・node・ruby の書き込みを含む）が `rc=0` で素通り**していました。照合方向を反転し、
   (A) approvals 配下でファイル名が glob (B) basename が先頭 glob でなく保護 basename にパターン一致、
   の 2 条件に絞って block します（**無条件 block は日常の glob コマンドまで落とすため**）。
   **この 2 条件で塞がるのは実測 21 件中 18 件**で、`node -e "…writeFileSync(…)"` /
   `ruby -e "File.write(…)"` / `python3 -c "open(…,'w')"` の 3 件は**是正後も `rc=0` のまま残存します**
   （実測: `docs/working/TASK-1115/evidence/lane-scan.txt` の `v2` 列）。残存クラスと follow-up 候補は
   `docs/working/TASK-1115/plan.md` §残存クラス を参照してください。あわせてリダイレクト判定を「先と保護パスの相関」で行うようにし、
   コミットメッセージにパス名を書きつつ無関係な出力を `/tmp` へ流すだけのコマンドが block される
   誤検出（#1110）を解消しました。**判定不能なケースは従来どおり block 側に倒します**（fail-closed 不変）。

3. **`sh` 誤起動で `gh pr merge` / `gh pr review --approve` が実際に走る経路を封鎖しました**（#1169 / PR #1187）。
   `sh scripts/ai-loop/gh_exec.py` のように `python3` 以外のシェルで `.py` を起動すると、`sh` が module
   docstring 全体を二重引用符文字列として読むため **docstring 内のバッククォートがコマンド置換として評価**され、
   中身のコマンドが実行されていました。`scripts/ai-loop/` には gh / git を実行する唯一の境界（`gh_exec.py`）が
   含まれるため、**隔離した stub サンドボックス（PATH に記録用 stub のみ・空 cwd）で 30 本を `sh` 起動した実測で
   `gh` 12 回 + `git` 3 回が発火し、その中に `gh pr merge` / `gh pr review --approve` / `gh pr close` が
   含まれていました**（`gh_exec.py` 単体で `gh` 6 回）。v8.20.0 以前の配布物にはこの経路が残っています。
   **是正後は同じ実測で発火 0 件**。`scripts/ai-loop/` 30 本と、その配布ミラー
   `plugin/plangate/skills/ai-loop-cycle/scripts/` 30 本に polyglot ガード（`PG-SH-GUARD`）を入れ、
   `sh` / `bash` / `zsh` 起動時は**何も評価する前に**診断メッセージ + `exit 2` で停止します。
   `python3` 起動時の挙動は不変です（no-args / `--help` の rc と出力を全数比較して確認済み）。
   **更新後、これらの `.py` を `sh`（または `bash` / `zsh`）で起動していたスクリプト・手順は `exit 2` で止まります。**
   `python3 <path>` へ書き換えてください（元から `python3` 起動なら影響ありません）。

**semver 裁定**: 規約 [`docs/ai/versioning-stability-policy.md`](docs/ai/versioning-stability-policy.md) §2.2
「既定挙動の変更（SKIP → BLOCK）」は上記 2 件を **major** と示すが、本リリースは Human 裁定により **minor**。
影響が plugin 配布物に含まれない hook 配線利用者に限定されること、および v8.19.0（EH-13 の
`exit 1` → `exit 2` fail-closed 化）で同型を minor と裁定した前例に揃えた。判定者・判定日・残る不整合と
follow-up は [`docs/working/_merge/v8.21.0-release-runbook.md`](docs/working/_merge/v8.21.0-release-runbook.md) §1 に記録した。

### Added

- **`diff-audit` skill に検証観点を追加**（#1152 / #1137）— シェルオプションの意味論・実行文脈・多配置先追従の 4 観点、およびテスト検証の検出力 3 観点と自己宣言制約の Rationalization。配布物に含まれる
- **`check-skill-name-collisions.py` に「同一 root 内の重複」検出を追加**（#1087 / PR #1149）— 従来は「2 定義以上」を見ておらず原理的に検出できなかったクラス。repo-local と plugin export のミラーは 4 条件の合接に限って除外し、握り潰さず INFO として印字する

### Fixed

- **skill の参照解決順から、構造上必ず空振りする plugin root 段を除去**（#954 / PR #1139・#1146・#1154・#1158。**PR #1158 単体で 41 ファイル**、4 PR のユニーク和は 73 ファイル）— `docs/**` は `sync-plugin-plangate.sh` の設計上 plugin の配布対象外のため、`docs/**` 専用の解決順に置かれた plugin root 段は**常に解決されない**手順だった。`rules/*.md`（クラス A）の解決順は plugin root 配下が実在するため不変
- **不在 rules 6 件への参照を現行正本へ張り替え、後継なしは明記**（#1125）／**クラス A' の rules 参照を正本 root で壊れない形へ是正**（#1123・#1127）／**`intent-classifier` / `skill-policy-router` の正本宣言を実態へ是正し 4 root を新版で統一**（#1126）
- **クラス A（`rules/*.md` 参照）の解決梯子を 4 skill に追加**（#1159 / PR #1164）— `design-gate` / `intent-classifier` / `plan-review-gate` / `skill-policy-router` で、**plugin 経由の導入だと判定の正本（`mode-classification.md` 等）が引けない**状態だった。配布物 4 ファイルを含む
- **skill の CLI 呼び出し表記を PATH 解決名へ統一し、CLI 不在時の degrade を明記**（#1122）
- **`ai-loop` の run 指定に関する CLI 誤読を解消**（#982 / PR #1160）— 入口は `/ai-loop-workflow` の引数仕様であることを `ai-loop-cycle` skill と runbook / loopspec で明示（配布物を含む 3 root = `.agents` / `.claude` / `plugin/plangate` と `docs/workflows/ai-loop`。**`.codex/skills/ai-loop-cycle/SKILL.md` は未追従のまま**）
- **C-1 セルフレビューの項目数を実体（全 25 項目）へ是正**（#960 / PR #1118。非 HO 分 24 ファイル）。PR #1122 が「17 項目」表記を再導入した退行も是正した（PR #1138）
- **EH-3 の Hardening Override を `task_id` 文脈に依存せず評価**（#1089 / PR #1097）— HO 判定が `task_id` 未設定分岐の内側にあったため、**`PLANGATE_HOOK_TASK` が設定されたセッションでは HO 9 カテゴリすべてが block されなかった**（`PLANGATE_HOOK_TASK` は `plan.md` 編集の正規経路であり、**PlanGate 作業中のセッションこそ HO 保護が外れる**状態だった）。判定を `task_id` 分岐より前へ移動し、TASK 文脈の有無に依らず block する。回帰は `tests/extras/ta-65-eh3-ho-task-context.sh`。適用済みのため `tests/fixtures/eh3-known-gap-1089.flag` は削除されている（`scripts/apply-eh3-ho-always.sh` は repo に残るが再実行不要）
- **EH-13 の外側ゲート迂回とリダイレクト誤検出**（#1115 / PR #1148、#1110 / PR #1121）— 上記「⚠️ 更新前に必ずお読みください」2. を参照
- **plugin skill spec 検査の silently skip**（#1109 / PR #1120）— 宣言した検査対象が不在でも緑になっていた状態を解消し、`.codex/skills/` の 8 件の `agents/openai.yaml` を是正
- **配布物検査 2 本の判定を実態へ是正**（#1087 / PR #1149）— `check-skill-name-collisions.py` / `check-stale-skill-refs.py` は rc=1 のまま放置され CI にも未配線だった。全件を実測分類した結果 rc=1 の中身はいずれも検査側の誤りだったため rc=0 化した（CI 配線は patch 提示まで）
- **`ta-62` TC-D の timeout を誤診断せず切り分け**（#1062 / PR #1142）— 実行回数 7 回の実測調査つき
- **skill 名衝突検出のミラー判定に plugin 名と内容同一性を要求**（#1153 / PR #1174）— #1149 が入れたミラー除外は `startswith("plugin:")` しか見ていなかったため、consumer の `.claude/skills/<name>` と**第三者 plugin** の `plugin/<other>/skills/<name>` という**真の名前衝突を「正常なミラー」として `rc=0` で通していた**。除外条件に (3) 自リポジトリの export 先 plugin 名であること（既定 `plangate`。`--mirror-plugin` で**置換**指定。判定不能なら衝突＝安全側）と (5) 内容同一性（description 一致、または drift が構造的に説明できる `skill` kind のみ許容し、`agent` / `command` の drift は衝突）を追加した。回帰は `tests/extras/ta-69-distribution-checks.sh` の TC-C10〜C14。`scripts/check-skill-name-collisions.py` は **plugin 配布物には含まれない**
- **`sh` で `.py` を起動すると repo が書き換わる経路を封鎖**（#1169 / PR #1175）— `sh scripts/check-skill-frontmatter.py` のように誤ったインタプリタで起動すると、`sh` が module docstring 全体を二重引用符文字列として読むため **docstring 内のバッククォートがコマンド置換として評価**され、`scripts/install-plangate-skills-to-codex.sh` が**実際に起動して `.codex/skills/**` が書き換わっていた**（本リリース準備のレビュー中に実害として発生。shebang と実行権限は既に付いており、それだけでは塞がらない）。`scripts/` 直下の `*.py` **27 本すべて**の先頭に、`python3` 以外で起動された場合に何も評価する前に診断メッセージ + `exit 2` で停止する polyglot ガード（`PG-SH-GUARD`）を追加した。`__doc__` を argparse の description 等で消費するスクリプトのため、元の docstring は `__doc__ = """..."""` として保持している。回帰は `tests/extras/ta-70-py-sh-misinvocation-guard.sh`。PR #1175 の適用範囲は `scripts/` 直下 27 本のみだったが、**PR #1187 で `scripts/ai-loop/` 30 本と配布ミラー `plugin/plangate/skills/ai-loop-cycle/scripts/` 30 本へ拡張し、3 群すべてを適用済みにした**（実測: `git grep -l PG-SH-GUARD 375c791 -- 'scripts/*.py'` = 57 = 直下 27 + ai-loop 30、同 `-- 'plugin/plangate/skills/ai-loop-cycle/scripts/*.py'` = 30。母数は `git ls-tree` で同数）。**`scripts/ai-loop/` を残したままにできなかった理由は「⚠️ 更新前に必ずお読みください」3. のとおり `gh pr merge` / `gh pr review --approve` へ実際に到達していたため**。`ta-70` も 3 群走査へ拡張し、glob が丸ごと空振りした状態で緑になる false green を `GLOB-EMPTY` 検出で機械検査するようにした（件数は契約値にしない）。**follow-up issue [#1177](https://github.com/s977043/plangate/issues/1177) / [#1178](https://github.com/s977043/plangate/issues/1178) はタグ時点で OPEN のまま**（実体は本リリースで解消済みだが、close 判断は未実施）
- **plugin 配布 allowlist を `scripts/ai-loop/` の実体と照合するようにし、配布漏れ 2 件を是正**（#1173 / PR #1185）— `ta-57` の TC-E8 は `sync-plugin-plangate.sh` の **for 側 / case 側の相互一致**しか見ていなかったため、**両方に載っていないファイルは検査をすり抜け、plugin 導入先だけ壊れるのに CI は緑**になっていた。TC-E9 を追加して allowlist を `scripts/ai-loop/*.py` の実体と突き合わせ、`UNDECLARED` / `REASON_MISSING` / `STALE_IN_ALLOWLIST` / `STALE_MISSING` を FAIL にする（総件数は契約にせず集合差分のみで判定 / #1162）。非配布は `<basename> reason: <#NNNN を含む理由>` の明示宣言でのみ許容し、CI 層では該当 issue が OPEN であることを要求する。実測された配布漏れ **`discovery.py` / `test_discovery.py`** を allowlist に追加した（同梱の `test_check_exec_boundary.py` が両ファイルを実読みするため、**導入先で 2 件が `FileNotFoundError` になっていた**）
- **クラス A（`rules/*.md` 参照）の解決梯子を ai-loop 正本 5 本と plugin 生成物へ追加**（#954 / PR #1184）— PR #1164 が 4 skill に対して行った是正の取り残し分。`docs/workflows/ai-loop/` + `docs/ai/ai-loop/` の 5 本と、その sync 生成物である `plugin/plangate/skills/ai-loop-cycle/references/` 5 本（`scripts/_ai_loop_link_rewrite.py` と同じ変換を適用し、sync 後も一致することを機械照合済み）

### Changed

- **plugin ドキュメントの絶対件数を再現コマンド + 集合スナップショットへ置換**（#863 / PR #1182・#1183）— `plugin/plangate/README.md` の CLI 依存節と Contents 節が、運用で増減するディレクトリの件数を固定値で書いていたため、無関係な PR で陳腐化していた。件数は契約値にせず、再現コマンドを正・件数は測定日つきスナップショットとして扱う形に変えた
- **`mode-classification.md` の Hardening Override 参照を行番号アンカーから記号アンカーへ**（#1089）— `check-plan-hash.sh` の `_override=0` 直後の `case` ブロックを指す形に変更。行番号アンカーは実装の移動で黙って別ブロックを指すため
- **hook 配線の前提（`jq` / `sed`）を導入導線へ明記**（#1079 / PR #1099）
- **EH-3 の HO 注記を退役し、no-task 経路の正規手順を明文化**（#1095 / #1089 / PR #1100）
- **ファイル書き込みガードが `Edit|Write` matcher 限定である事実を明記**（PR #1106）
- **`chore(deps)`: github-actions group 4 件の更新**（PR #1113）

### Notes

- 本リリースには **適用が Human-owned の patch 設計 docs が多数含まれる**（#937 / #960 HO 分 / #984 / #990 / #997 / #1011 / #1018 / #1021 / #1101 / #1102 / #1104 / #1135 / #1144 など）。これらは **設計と patch の提示のみで、適用は含まれない**（適用は `sh scripts/apply-*.sh --apply` 相当の Human オペレーション）。**hook / 承認境界ガード本体への適用**は EH-3（#1089）と EH-13（#1115 / #1110）の 2 件のみで、それ以外の実行系変更は検査スクリプト側（#1109 の `check-codex-skill-spec.sh` / #1087・#1153 の `check-skill-name-collisions.py`・`check-stale-skill-refs.py`）、`sh` 誤起動ガード（#1169 / PR #1175 = `scripts/` 直下 27 本、PR #1187 = `scripts/ai-loop/` 30 本 + 配布ミラー 30 本）、plugin 配布 allowlist の実体照合（#1173 / PR #1185）、および CI actions の bump（#1113）
- `.codex/skills` と `.agents/skills` の二重 root 登録（#1086 / PR #1112）は**調査と是正案の提示まで**で、実装は #956 の判断待ち
- improvement-seeds の読み出し導線（#1157 / PR #1161）は **patch 設計書のみ**（`docs/working/_reports/1157-seeds-read-path-patch.md`）。適用は含まない
- `sh` 誤起動問題（#1169）の **patch 設計書**（PR #1176 / `docs/working/_reports/1169-sh-invocation-patch.md`）も同梱している（設計書自体は `scripts/**/*.py` 全 59 件を実測して 45 件を影響ありと分類したもの）。**実装は PR #1175（`scripts/` 直下 27 本）と PR #1187（`scripts/ai-loop/` 30 本 + 配布ミラー 30 本）の 2 段で本リリースに入っている**
- **open bug 40 件の棚卸し**（PR #1181 / `docs/working/_reports/bug-backlog-triage-2026-08-20.md`）— `origin/main` 実体に対して全件を再実測した結果 **RESOLVED は 0 件**で、滞留の実体は「修正済みだが適用が Human-owned で待ちになっている」ものだった。**調査記録のみで挙動変更は含まない**
- `AGENT_LEARNINGS.md` に測定時の ref 明示（共有 checkout は stale になりうる）と extras 判定パターンのスイート別導出を追記（PR #1186）
- 本リリース準備そのものの追従 PR: #1179（1 つ前の基点への追従）と #1188（`.claude/` → `plugin/plangate/` の自動同期。#1185 が追加した `discovery.py` / `test_discovery.py` へ #1187 のガードを反映）
- skill 参照解決順の機械ゲートの**検出器設計書**（#1163 / PR #1172、`docs/working/_reports/1163-ref-resolution-ci-design.md`）も **設計のみ**で、CI 配線は含まない

## v8.20.0 (2026-08-14)

fix: 配布経路（Codex plugin / skill frontmatter）の false green を実測で潰し、Codex CLI parity の誇大記述を「強制力 0/11」へ是正

v8.19.0 タグ以降 main に蓄積した **8 コミット**（実測: `git log --oneline v8.19.0..0559781 | wc -l`。
squash merge 運用のため `--merges` は 0 件。うち `0e9ee8f` は v8.19.0 のリリース後 changelog
同期であり、本リリースの実質的な変更は 7 件）を反映する小規模リリース。主題は
**「緑を出していた検出器が、実際には別のものを測っていた」箇所を実測で潰す**こと —
Codex plugin の `registered: YES` false green（cache ディレクトリの存在だけで緑）・
skill frontmatter 破損の 4 root 同時是正・Codex CLI parity 記述の再是正。
**`schemas/*.json` / `bin/plangate` / `scripts/hooks/*.sh` / `.github/workflows/*` は本リリースで変更ゼロ**
（実測: `git diff v8.19.0..0559781 --stat -- schemas/ bin/ scripts/hooks/ .github/workflows/` が空）
→ Schema / CLI / Hook の挙動は不変。承認境界も不変（NO MERGE BY AI・C-4 / merge は Human-owned 固定）。

### ⚠️ 既知の未解消ギャップ（EH-3 / #1089）

> **対象: 本リポジトリを clone して `scripts/hooks/` を `.claude/settings.json` へ配線している利用者。**
> `scripts/hooks/check-plan-hash.sh`（EH-3 本体）と `scripts/apply-eh3-ho-always.sh` /
> `tests/fixtures/eh3-known-gap-1089.flag` は **plugin 配布物に含まれません**。
> `plangate` プラグインを `plugin marketplace` 経由で導入しているだけの場合、本節は影響しません。

**`PLANGATE_HOOK_TASK` を設定した状態では、EH-3 の Hardening Override block が
9 カテゴリすべてで発火しません**（実測 9/9 で `rc=2` → `rc=0`）。HO 判定が
`if [ -z "$task_id" ]` 分岐の内側にあり、TASK 文脈では plan_hash 検証パスへ抜けて
一度も評価されないためです。`check-forbidden-files.sh` は HO パスを守らないため、
EH-3 が唯一の HO ガードです。

本リリースには **patch と回帰テストのみが含まれ、hook 本体の修正は含まれません**
（`scripts/hooks/*.sh` は HO パスのため適用は Human-owned）。解消するには:

```sh
sh scripts/apply-eh3-ho-always.sh --dry-run   # 差分確認
sh scripts/apply-eh3-ho-always.sh --apply     # 適用（Human-owned）
```

`tests/fixtures/eh3-known-gap-1089.flag` の削除は **apply スクリプトが同時に行います**
（手動作業は不要）。このフラグが存在する間だけ `ta-65` が gap を受理し、削除後は
「TASK 文脈でも block」が既定の期待値になるため、元構造へ戻すと CI が RED になります。

### Added

- **Codex 用 plugin マニフェスト `plugin/plangate/.codex-plugin/plugin.json`**（#1085）— Claude 用 `.claude-plugin/plugin.json` との name / version / skills 一致を `scripts/check-plugin-manifest-parity.sh` で機械検出。`sync-plugin-plangate.sh` の同期と `release-prep.sh --check` の readiness 検査の双方へ配線した。従来は `.claude-plugin` 側しか見ておらず、Codex 用マニフェストだけ古い状態でも「plugin version 一致」で緑になっていた
- **`scripts/check-skill-frontmatter.py` と `tests/extras/ta-64-skill-frontmatter.sh`**（#1084）— SKILL.md の YAML frontmatter を実際にパースして検査する。破損しても誰も気づかない状態を CI 経路で塞いだ
- **EH-3 HO 迂回（#1089）の apply スクリプトと回帰検知テスト**（#1091）— `scripts/apply-eh3-ho-always.sh`（HO パス外）+ `tests/extras/ta-65-eh3-ho-task-context.sh`。期待値の既定は **fixed**（TASK 文脈でも block）で、gap の受理は tracked な明示 opt-in（`tests/fixtures/eh3-known-gap-1089.flag`）に限定した。HO カテゴリは hook の `case` 文と正本 `mode-classification.md` の双方から導出し、絶対件数は assert しない

### Fixed

- **skill frontmatter 破損を 4 root で同時是正**（#1084）— `plangate-setup` の SKILL.md frontmatter が `.agents/` / `.claude/` / `.codex/` / `plugin/plangate/` の 4 root で破損しており、**導入先で skill が読み込まれない状態**だった。配布物（`plugin/plangate/skills/plangate-setup/SKILL.md`）を含むため導入側に影響する
- **`scripts/check-codex-plugin-status.sh` の `registered:` false green**（#1085 / #1090）— 判定を「marketplace cache ディレクトリの存在」から「plugin が install されているか（`config.toml` の `enabled` 宣言 + `plugins/cache` 実体）」へ差し替えた。従来は `codex plugin add` 未実行の環境でも `registered: YES` を返していた

### Changed

- **`docs/ai/settings-wiring-contract.md` §Codex CLI parity を実測へ再是正**（#1078 / #1080 / #1083）— Codex CLI 側の hook 強制力は **0 / 11**（parity なし）であることを実走スパイクで確認し、記述を 2 度にわたり実測へ寄せた。証跡は #1082（U-1/U-2/U-3 実走）と #1088（hook payload 形状の実測）
- **README / `docs/plangate-plugin-migration.md` の Codex 導入導線を 2 段階に修正**（#1085 / #1090）— `codex plugin marketplace add` → `codex plugin add plangate@plangate`。`marketplace add` だけで導入完了と読める記述が #1085 の誤起票の原因だった

### Notes（既知課題）

- **EH-3 HO 迂回（#1089）は hook 本体未適用のまま出荷**。上記「⚠️ 既知の未解消ギャップ」を参照
- **`release-prep.sh --check` の「適用待ち apply」判定は現状 fail-open**。各 `scripts/apply-*.sh` の `--dry-run` 標準出力に `[dry-run]` が含まれるかだけで判定するため、(a) スクリプトが ERROR 終了すると「適用待ちなし」に落ちる（`2>/dev/null || true` で握り潰される）、(b) 無条件にヘッダで `[dry-run]` を印字するスクリプトは適用済みでも「適用待ち」に出る、(c) `.claude/settings.json` を読むスクリプトは worktree（settings 未配置）と通常 checkout で結果が変わる、(d) リテラル `[dry-run]` を印字しないスクリプト（`apply-eh3-ho-always.sh`）は**本当に未適用でもリストに現れない**。検出器側の是正は follow-up（分析は `docs/working/_merge/v8.20.0-release-runbook.md` §6）

## v8.19.0 (2026-08-13)

feat: 承認境界ガードの fail-closed 化（EH-13）+ protected branch 上の破壊的 git 操作ガード（EH-12）+ テスト「静かに通る失敗」の封鎖（#921 Slice 1）+ plugin skill の参照解決是正

v8.18.0 タグ以降 main に蓄積した 65 マージ（+65.5k 行。うち `docs/working/` の PBI 作業成果物が +47.3k 行）を反映するリリース。主題は **「これまで黙って素通りしていた失敗を、止まる形に変える」** — 承認トークン直書きガード EH-13 の fail-closed 化 / テスト extras の共有 exit 契約 / protected branch 上の `git reset --hard` `git push --force` の block（EH-12）。承認境界は不変（NO MERGE BY AI・C-4 / merge は Human-owned 固定）。`schemas/*.json` と `bin/plangate` は本リリースで変更なし（Schema / CLI の互換性は不変）。

### ⚠️ 更新前に必ずお読みください（EH-13 の挙動変更）

**`jq` が実質的な必須依存になりました。** EH-13（`scripts/check-approval-token-write.sh`）は従来、判定できない入力を**素通り**させていましたが、本リリースから **fail-closed（block）** に変わります。具体的には以下がすべて block（`exit 2`）になります:

- **`jq` が PATH に無い**
- stdin に PreToolUse の JSON payload が来ていない（TTY 直実行 / 空 stdin / 読み取り失敗）
- payload が malformed、または `tool_name` が `Edit` / `Write` / `MultiEdit` / `Bash` 以外

EH-13 は `.claude/settings.example.json` の **PreToolUse（層 A・常時発火）** に配線済みです。したがって **`jq` を導入していない環境でこの設定を取り込んでいると、Edit / Write / MultiEdit / Bash の呼び出しがすべて止まります。**

**対応（推奨順）:**

1. **`jq` を導入する**（推奨。例: `brew install jq` / `apt-get install -y jq`）。EH-13 が閉じている穴（承認トークンの AI 直書き）は残したまま、誤 block だけを解消できます。
2. EH-13 の配線を `.claude/settings.json` から外す。**非推奨** — 承認境界の技術層ガードが無くなり、規範層（`responsibility-classes.md`）だけに戻ります。
3. `PLANGATE_SKIP_TOKEN_GUARD=1` で全スキップ。**緊急・診断専用（Human-owned）**。恒常運用に使わないでください。

あわせて block の終了コードが `exit 1` → **`exit 2`** に変わりました（PreToolUse で block として扱われるのは `2`。従来の `1` は非 block だったため、**検出していたが止めていなかった**）。書き込み意図の検出範囲も `ed` / `ex` / `git checkout|restore|checkout-index|update-index` / `perl -i` / `patch` / `apply_patch` / node / ruby へ拡大しています。

> **semver の注記**: [`versioning-stability-policy.md`](docs/ai/versioning-stability-policy.md) §2.2 は「EH-x の既定挙動の変更（SKIP → BLOCK 等）」を major と定めています。本リリースは Human 裁定により **minor（8.19.0）** としました。裁定の経緯と残る不整合は [`docs/working/_merge/v8.19.0-release-runbook.md`](docs/working/_merge/v8.19.0-release-runbook.md) §semver 裁定の記録に記録しています。

### Added

- **EH-12: protected branch 上の破壊的 git 操作ガード**（#967、#985）— current branch が `main` / `master` のときに限り `git reset --hard` / `git push --force`（`-f` / `--force-with-lease` / `--force-if-includes` / `+<refspec>`）を block。それ以外のブランチ・detached HEAD・非 git では常に allow（誤検出ゼロ優先）。`PLANGATE_BYPASS_HOOK=1` で pass。pre-push hook（#360）が捕捉できない**ローカル完結の `reset --hard`** の隙間を埋める（2026-08-02 に他セッションの未コミット変更が失われた実害が出自）
  - **配線は opt-in**: `.claude/settings.example.json` には同梱済みだが、実環境への適用は `sh scripts/apply-eh-git-destructive-guard.sh --apply`（**Human-owned**）の実行後に有効化される
- **RunEvidence 契約の producer / 受理器 / fixture**（#874 exec、#989）— `run_evidence.py` / `run_evidence_verify.py` + fixture 10 件 + `run-evidence.schema.json` + 契約 doc。**plugin bundle（`skills/ai-loop-cycle/`）にも同梱**され、plugin 単体で契約検証できる
- **tests/extras の共有 exit 契約**（#921 Slice 1、#1046）— `_extra-contract.sh` を新設し、層 A 12 本と `|| true` 型 4 件（#1026 由来）が **失敗しても exit 0 で通っていた**問題を封鎖。回帰テスト `ta-61`（契約自体の検証）/ `ta-58`（EH-12）/ `ta-59`（settings merge）/ `ta-60`（RunEvidence）/ `ta-62`（`PG_T26_NO_RECURSE`）を追加
- **`scripts/run-tests-safe.sh`**（#968）— `tests/run-tests.sh` の安全実行ラッパ

### Fixed

- `[MIGRATION REQUIRED]` **EH-13 承認トークン書き込みガードの二重無効化を封鎖**（#1023、#1042）— block を `exit 1` → `exit 2` / stdin を env target の有無に関係なく常時・独立に評価（env 供給時の stdin bypass を封鎖）/ jq 不在・malformed・空・TTY・read error を parse-unknown として fail-closed。採番を EH-13 に確定（旧記載の EH-10 は #760 / #762 と衝突していた）。**導入側の対応は上記「⚠️ 更新前に必ずお読みください」を参照**
- **EH-13 の読み取り誤 block を解消**（#1045）— `2>/dev/null` / `2>&1` / `>&2` / `N>&-` は fd 複製・クローズ・破棄であってファイルへの書き込みではないため、書き込み意図の判定から除外した。従来は `>` を 1 文字でも含めば書き込みと判定していたため、承認トークンのパス名を含む**純粋な読み取りコマンドが block されていた**（`grep -c '<token path>' .gitignore 2>/dev/null` / `cat <token path> 2>/dev/null` が `exit 2`）。実ファイルへのリダイレクト（`> <token path>` / `>> <token path>`）の block は維持。除外は列挙的な allowlist であり `>` 判定の一般的な緩和ではないため、**`&>` / `&>>` を伴う読み取りと、文字列リテラル中に `>` を含むコマンド（例: `python3 -c "print('a -> b')"`）は引き続き block される**（完全なシェル構文解析は新たな bypass 面になるため採らない）。あわせて block メッセージに `rule=<id>`（例: `rule=file-redirect`）を付与し、どの判定で止まったかを追えるようにした
- **mass-delete safety guard を src 駆動の無ガード削除 2 経路へ適用**（#914、#986）+ harness 判別規約の統一。v8.18.0 で残課題としていた 2 経路をこれで塞いだ
- **`#970` 経路 1 guard の集計と削除の厳密一致**（#1014）— 集計値と実削除対象がずれる余地を解消
- **plugin skill の参照解決を導入先で成立させる**（#954、#964、#965、#955、#959）— 13 の SKILL.md で `.claude/rules/*.md` への相対リンクが「skills と rules が同一 root 直下」の配置でしか解決せず、**Codex 経由導入（`.codex/skills/`）では常に解決不能**だった。3 段フォールバック（導入先 rules → `${CLAUDE_PLUGIN_ROOT}/rules/`（Bash で実展開）→ 参照不可を明示）を各 skill に明記し、**正本を読めないときに推測で補うことを禁止**した
- **plugin README の CLI 依存列挙を実測へ是正**（#958）— `bin/plangate` を要するのは 7 件ではなく **12 件**（コマンド 1 + スキル 9 + エージェント 2）。カウント対象 / 対象外の定義と再現 grep コマンドを併記
- **plugin pin 手順の glob 依存を除去**（#953）— 取得失敗時に silent failure していた手順を修正
- **`apply-claude-settings.sh` を example hooks の冪等 merge へ拡張**（#976）— `doctor` ブロッカーを解消（#928 AC-1 の前提）

### Changed

- **リリース手順に「リリース後の workflow run 結果確認」を常設**（#950、#952）— `release-docs-sync` は release published 起点で**失敗しても通知されず**、v8.17.0 / v8.17.1 / v8.18.0 の 3 連続失敗で `docs/changelog.md` が 2 世代欠落した。失敗時のリカバリ（push 済み同期ブランチからの手動 PR 作成）も runbook 化
- **製品説明ドキュメントの刷新**（#951）— overview / positioning / value-proposition-canvas / elevator-pitch / demo script / glossary / FAQ
- **GitHub Actions 依存の更新**（#972、#1027、計 10 件）
- **plugin version を 8.19.0 に更新**（marketplace.json / plugin.json。`claude plugin update` での追従を可能にする）

### Notes（既知課題）

- **#1012 AC-5 未達**（#1039）— ta-26 の実行時間短縮は目標に届かず **14.22%**（AC-5 の目標値未達）。**Human が受入裁定済み**でマージされている。継続改善は #1036 系で追跡

## v8.18.0 (2026-07-31)

feat: 実 PR 収束（`MERGE_READY`）の一気通貫 — delivery 判定エンジン + GitHub Collector / Action Executor / Reconciler + Plan-first C-3' 束縛

v8.17.1 タグ以降 main に蓄積した 46 マージ（+49k 行）を反映するリリース。EPIC #870 の close blocker だった「PR 作成後の CI / review repair → `MERGE_READY` 実収束」が実 PR 実走証跡付きで完成し、ai-loop の Delivery 層が動く状態になった。承認境界は不変（NO MERGE BY AI・C-4 / merge は Human-owned 固定）。

### Added

- **MERGE_READY 状態機械 `delivery.py`** — 決定論判定エンジン（純判定器・外部作用ゼロをソース走査で固定・7 状態 + EXITS・`PRIORITY_ORDER`・intent / receipt 2 段・contract ブロックの byte 一致検証）（#873、#905）
- **実 PR 収束 — GitHub Collector / Action Executor / Reconciler**（#917、#941）— head SHA 束縛 snapshot 取得（stale check 排除・旧 head の APPROVED 不採用）/ `required_checks[]` ⊇ 照合で部分登録 green を fail-closed 拒否 / raw check evidence の自己照合 / intent → 実行 → receipt → reconcile の冪等系 / **実 PR 1 周の実走証跡**（probe PR #940・`evidence/e2e/` に完全保存）
- **実行境界検査器 + gh / git 実行ラッパ** — 許可サブコマンド allowlist 方式（禁止は補集合として自動成立: `gh pr merge` / `gh pr review --approve` / close / force-push / branch 削除 / 非 GET api。実走 spawn ledger で違反 0 件を実証）（#917 AC-5、#941）
- **`ci_failure_taxonomy` 供給主体 `ci_taxonomy.py`** — manual entry 優先・`code` を機械が断定しない・未該当は既存 fail-closed に委ねる（#941）
- **c3-prime 受理器 + Plan-first 束縛** — `c3prime_verify.py`（非 HO 受理器）+ HO patch 群の Human 適用（`ai-loop run TASK-XXXX` の Plan Package 束縛・schema 配置）（#872、#889、#895）
- **`c3_contract.py` 共通契約層化** — `canonical_hash` 等の検証ロジックを arbiter / c3prime / delivery が共用（#896、#902）
- **rollout-policy §2 の本体拡張** — plangate 本体の lite / clean / reversible 帯へ適用ドメインを拡張 + **判定基盤 carve-out**（自己改変防止 glob・規範層。機械層強制は #916 で追跡）（#907、#912）
- **ai-loop 正本定義統合** — `00_concept.md` の正本昇格 + rollout-policy 分離（5 責務・terminal state・C-3' 経路の単一正本化）（#871、#879〜#883）

### Fixed

- **mass-delete safety guard の fail-closed 化** — `guard_fired` → 終端 exit 3 + `PLANGATE_ALLOW_MASS_DELETE=1` override + stale ベース判定で dry-run / 実行の判定一致（#877、#915）。残る 2 経路への適用は #914（plan C-3 待ち）
- **orphan SKILL.md 7 件の正本移設** — `.agents/skills/` 正本へ移設し sync / drift check の担保下へ（plugin 配布正確性）（#862、#865）
- **ta-26 の実リポジトリ非破壊化 + sync safety guard**（#861、#875）/ **HO リスト二重管理の整合 + sync CI trigger 拡張**（#842、#860）
- probe PR #940 マージ後の記述実態訂正・ta-13 の worktree SKIP 差異等は handoff 既知課題として記録

### Changed

- **ai-dev / ai-loop 境界の重心決定を正本化** — 「重心を Delivery へ移す」（C-3' は eligible run 限定の入口最適化に格下げして維持。本体価値 = PR 後の収束 + Evolution）を議論 doc として記録（#926）
- **schema 配置の横断裁定（案 2 段階方式）** — Phase 1 は `docs/schemas/`（非 HO）で 4 PBI（#894/#874/#869/#908）同側に統一 → 本番接続の C-3 で `schemas/` へ 1 回の HO patch 昇格（#930、#932）
- **pbi / plan の整備**（多くは 2 レーンレビュー済み）: #914（plan・C-3 待ち）/ #913 / #916 / #921 / #923 / #894 / #874 / #869 / #908 / #867 / #863 / #866 / #868 / #917（plan → exec 完了）
- **plugin version を 8.18.0 に更新**（marketplace.json / plugin.json。`claude plugin update` での追従を可能にする）

## v8.17.1 (2026-07-13)

fix: plugin bundle の同期漏れを追従（v8.17.0 tag に未収載だった `.claude/` → `plugin/plangate/` 差分の取り込み）

### Fixed

- **plugin bundle 同期** — `arbiter.py`（+37行）/ `decision-table.md`（+20行）/ `test_arbiter.py`（+196行）/ `test_metrics.py` / rules 2 ファイル / README を `.claude/` 正本と同期（plugin-sync 自動検出 run-29216958418 由来）
- **plugin version を 8.17.1 に更新**（patch。機能追加なし・bundle 完全性の追従のみ）

## v8.17.0 (2026-07-13)

feat: ai-loop Phase 1 移行（導入先実リポジトリ検証の正式化）+ 安全前提の機械層配線 + 計測基盤の実データ稼働 + HOTL 境界正本化

v8.16.0 タグ以降 main に蓄積した ai-loop / HOTL / スキル群の変更を plugin 配布に反映するリリース。plugin bundle（`plugin/plangate/skills/ai-loop-cycle/`）は references 全面更新 + `metrics.py` / `test_metrics.py` / `agentic-six-stage-loop.md` / `stop-rollback.md` を新規同梱する。

### Added

- **ai-loop Phase 1 移行 — 導入先実リポジトリでの検証を正式化**（#807 / #808）
- **ai-loop 計測基盤** — decision record 集計 `metrics.py`（#780 Slice D 前半、#812）+ arbiter が record に run メタを刻印（Slice D 後半、#815）+ HOTL 健全性メトリクス（escalate / human_intervention / reversal rate、#822 項目3、#831）
- **ai-loop plan 品質ゲート priority 1.7** — C-1 / breakdown を auto-approve 必要条件に（#780 Slice B、#817）+ gates を provenance に刻む（#819）
- **size_ok の機械検証** — changed_files 実数で判定 + POLICY_REF @v3（#780 Slice C、#820）
- **LoopSpec cost_cap** — round 予算超過を arbiter が escalate（#749 C案(2)層、#840）
- **ai-loop discovery** — D-2 read-only 候補提示 CLI（#824）/ D-3 recommended_next 構造化 + `--emit-next-command`（#826）/ A-1 HO 事前判定強化（HO-plugin 語彙追加、#841）
- **HOTL 不変条件の回帰テスト**（merge / HO / fail-closed / escalate 自己解決禁止、#822、#830）
- **スキル新設・改名**: `breakdown-gate`（#802）/ `ref-integrity-scan`（#801）/ `self-review` → `diff-audit` 改名 + Iron Law 8 / Phase 13 正本化（#796）/ `setup-team` → `subagent-team-design` 改名 + 命名ポリシー正本化（#806）
- **review-gate 拡張** — growth-core 由来 4 観点レーン追加（#795）+ UI/UX パック（レーン5 + UI 専用 V-1、#805）
- **workflow-conductor plan 再実行ガード**（#676、#845）

### Fixed

- **ai-loop Phase 1 安全前提の機械層配線** — fail-closed + allowed_paths + パス正規化（#809、#813）
- **plugin bundle の dead link ゼロ自己完結化**（#790、#793）+ `test_metrics.py` の bundle 追加（#821）
- **check-tag-main-parity をリモート tag 実体照合に変更**（偽 PASS 解消、#787）

### Changed

- **HOTL 境界の正本化** — 非ブロック化部分と Human 固定部分の対応表（#822 項目1、#827）+ stop 条件と巻き戻しの正本化（#832）+ W check = C-3' 命名接続（#828）
- **ai-loop arbiter の分岐テーブル化 + 責務抽出**（動作不変、#814、#816）
- **plugin version を 8.17.0 に更新**（marketplace.json / plugin.json。`claude plugin update` での追従を可能にする）

## v8.16.0 (2026-07-08)

feat: ai-loop 初回実運用 Run-001〜021 の摩擦是正閉ループ + plangate プラグインへの ai-loop 同梱 + Hook Enforcement 物理配線 6/12 → 11/12 + サブエージェント委譲プロトコル正本

次世代ワークフロー「ai-loop」（旧 Arbiter）を Phase 0〜4 の仕様策定に続いて**初めて実運用に投入**し、Run-001〜021 で摩擦（friction）検出 → W チェック（3R 合議）→ loopspec.md / execution-runbook.md への正本化を反復するセルフチューニング閉ループ（F-1〜F-41）を確立した。`ai-loop-cycle` スキルは Agent Skills bundled resources 方式で plangate プラグインへ同梱し、他プロジェクトでの低リスク帯検証を可能にした（#771/#773）。Hook Enforcement は CLI 層 5 件（EH-4/5/EHS-1/2/3）の物理配線を追加して 6/12 → 11/12 に到達（TASK-0141/0143〜0147）。サブエージェント委譲プロトコル正本、doctor 3 チェック追加、review-gate skill 正本化、PostToolUse/Stop 軽量 hook（EH-10/EH-11 候補）、improvement-seeds hygiene 仕様、PreCompact memory guard、plangate-working-discipline skill（v1/v2）も追加。

### Added

- **Hook Enforcement 物理配線 6/12 → 11/12（TASK-0141 / 0143〜0147）**（#625 / #627〜#639 / #642〜#643 / #645〜#647）
  — CLI 層 5 件（EH-4 / EH-5 / EHS-1 / EHS-2 / EHS-3）の hook 物理配線を追加し **6/12 → 11/12** に到達。
  `bin/plangate` / `scripts/hooks/*.sh` / `schemas/*.schema.json` への実適用が **コミット済みで main に
  反映済み**（apply-script の `--apply` 実行結果を含む、仕様のみではない）。
  - **実装は 12/12（既存）／物理配線は 11/12**。EH-7（2 段階レビューなしマージ block）は `bin/plangate doctor`
    可視化のみ・GitHub branch protection 依存で **未配線**（#500 後続）。正本: `docs/ai/hook-enforcement.md`。
  - 追加配線した EH-4/5/EHS-1/2/3 は **CLI 層**で `bin/plangate verify` / `handoff --verify` 実行時に発火。
    完全手動・AI 任せ運用では休眠する（**常時強制は層 A/B の EH-1/2/3/6/8/9**）。
  - TASK-0143: plan（#627）→ 群A hook 配線 EH-4/5/7・C-3 APPROVED（#628）→ EH-4/5/7 CLI 配線 +
    ta-44 テスト + EHS-1〜3 設計（#625）→ bin/plangate EH-4/5 CLI 配線（#629）→ 重複成果物除去（#633）
  - TASK-0141: EH-2 strict JSON 化 + EH-1/2 stdin fallback（#630）
  - TASK-0144: C-3 approval mode（cli/conversation）設計（#631）→ **HO パス実適用**
    （`apply-task-0144-c3-mode.sh --apply` 結果、#632）
  - TASK-0145: EHS-1 strict 発火配線 増分1（#634）→ handoff.md 発行 + 配線状態更新（#636）
  - TASK-0146: EHS-2/3 配線 増分2/3（#637）→ Gemini medium 対応・BLOCK コメント追加（#638）
  - TASK-0145/0146 合流: EHS-1/2/3 bin/plangate 実適用（apply-script 結果、359 PASS、#639）
  - TASK-0141/0143/0144: handoff.md 発行（WF-05 完了資産、#635）
  - 配線実態ドキュメント同期: 6/12→11/12（#642）→ 運用モード別強制実態（CLI 依存度）追記（#647）
  - TASK-0147: validation_bias conductor export 配線 follow-up plan（#643）→ 配線実装
    （apply-script 方式、#645）→ bin/plangate / conductor 実適用（apply-script 結果、#646）

- **ai-loop（旧 Arbiter）Phase 0〜4 + L2 裁定エンジン PoC**（#660〜#662 / #665 / #668〜#669 /
  #671 / #673 / #675 / #678 / #680 / #682 / #696）
  — ai-loop ワークフロー仕様の Phase 0〜4 策定と L2 裁定エンジン PoC。**現状は仕様策定・PoC
  検証段階であり、ai-loop への本番運用切り替えや既存 plan→exec フローの置換は未実施**（既存
  ワークフローと並存、#687 の共存ガイド参照）。
  - Phase 0: コンセプト固定・資産棚卸し・検証スコープ定義（#660）
  - Phase 1/2a: arbiter-policy 正本化 + W チェック拡張フロー（#661）
  - Phase 2b: decision-table.md（二分ルール Decision table・provenance schema・CB）（#662）
  - Phase 2 follow-up: provenance 正本一元化・安全側 severity 既定・責務範囲明記（#665）
  - Phase 1 改訂: lite 判定基準（可逆性要件）+ severity 分類主体確定（#675）
  - Phase 2: L2 裁定エンジン PoC `scripts/ai-loop/arbiter.py` + 59 テスト + runbook（#678）
  - Phase 3: phase3-impact-report.md（影響評価・分岐判断基準・未解決リスク）（#669）
  - L4 PoC: review-feedback-loop.md（レビュー指摘の事前チェック還元閉ループ）（#668）
  - 改称: Arbiter-workflow → ai-loop-workflow（#673）
  - 概念改定: C-2 まで PlanGate 共通化・C-3 を AI 裁定ゲート「C-3'」に置換・merge-ready 責務明記（#680）
  - 3 系統振り返りレビュー指摘 7 件の修正（severity 別軸・class 軸・セクション番号ほか）（#671）
  - 3 レーン監査の還元: §7 欠番解消・D-6/C-6 新設・suppression 初登録・コンフリクト対応手順（#682）
  - 初回実走: runbook に実行スキル 2 件を追記 + provenance 刻印（#696）

- **Plan Review Readiness Gate**（#653 / #663）
  — C-1 self-review 前に `pass / needs_revision / blocked` を判定する計画実行準備ゲートを
  追加。WF-03 完了条件・plangate-insertion-map・plan.md テンプレートを更新（#653）。ドキュメント
  仕様変更向けのレビュー観点を追加（#663）。

- **exploratory intent 追加（8 分類化）・hypothesis-logger スキル実装・WF-07 接続**（#651）
  — intent-classifier に `exploratory` を 8 番目の intent として追加。仮説採番・記録スキル
  `hypothesis-logger` を新規実装。WF-00 に exploratory 判定時の WF-07 推奨 advisory を追加。

- **新規スキル: ai-loop-cycle / pr-watch**（#694 / #695）
  — `ai-loop-cycle`（ai-loop 1 サイクル実行手順 + Model A/B/C/D 委託プロンプト定型、#694）、
  `pr-watch`（PR 監視・状態把握手順、#695）を新設。`subagent-driven-development` に worktree
  委託の安全ルールを追加（#695）。

- **self-review スキル拡張**（#666）
  — シェル/ドキュメント品質観点 + 文章品質チェックを追加。

- **repo-owned 整合性検出スクリプト 2 種**（#700 / #703）
  — stale パス参照検出 `scripts/check-stale-skill-refs.py`（#700）、plugin/repo-local スキル名
  多重定義検出 `scripts/check-skill-name-collisions.py` + 優先順位ガイド（#703）。

- **gh account ドリフト検証の pre-push opt-in 拡張**（#702）
  — 既存 #360 pre-push hook に gh アクティブアカウントのドリフト検証を opt-in 拡張。

- **段階的導入ドキュメント 3 種**（#697〜#699）
  — plugin-only 環境の動作境界と CLI 非依存の最小導入パス（#699）、既存 plan→exec ワークフロー
  との共存・部分導入ガイド（#698）、改称移行（arbiter→ai-loop 等）の grep チェックリスト
  正本（#697）。

- **ai-loop（旧 Arbiter）初回実運用 Run-001〜021 + 摩擦是正閉ループ F-1〜F-41**
  （#734 / #738 / #740 / #743 / #745 / #747〜#748 / #750 / #752 /
  #755 / #757 / #759 / #761 / #763〜#770）
  — Phase 0〜4 の仕様策定に続き、**初めて実運用（本番セッション）に投入**。
  `HUMAN_ESCALATED → 人間判断 → AUTO_APPROVED` のフル経路を完走（Run-001/002、
  #738）した後、Run-003〜021 で摩擦（friction）検出 → W チェック（3R 合議）→
  loopspec.md / execution-runbook.md への正本化、を反復するセルフチューニング
  閉ループを確立した。
  - intake batch1: LoopSpec / loop-safety / Unknown Discovery / HOTL 入口基準
    （#726/#728/#729/#733-A、#734）
  - Run-003: provenance に `reject_category` 追加（初のコード run、#740）
  - Run-004: enum verbatim 強制 + 検証コマンド実機事前検証（#743）
  - Run-005: 検証申告への証跡要求（#745）
  - Run-006: `deterministic` 欄の構造化（cmd/expect_exit/note、#747）
  - Run-007〜010: `#746`/`#749`/`#751`/`#753` intake（loop 4 型の語彙吸収、
    `scope.allowed_paths` 追加、Managed Agents trust boundary 語彙、memory
    trust boundary 宣言機構、#748/#750/#752/#755）
  - doctor に W-6 検知 / skill 名衝突 / pre-push ガード検査を追加
    （#720/#721/#722、#757）
  - Run-012: F-27/F-28 正本化 + **auto-merge 廃止**を運用へ反映（#759、
    以降は merge-ready 運用に一本化）
  - review-gate skill を `.agents/skills` へ正本化（#737、#758）
  - Run-013: improvement-seeds hygiene 仕様正本化 + digest サンプル #001
    （#754、#761）
  - PostToolUse/Stop 軽量品質 hook（EH-10/EH-11 候補）を配線（#760、#762）
  - Run-014〜016: F-29/F-30 正本化（#763）、PR #762 レビュー対応の run 記録
    （#764）、run 採番 2 点照合 + AC 転記規律（F-34/F-35、#765）
  - Run-016（続）: exec 差分への **rubric grader 再試行ループ**を Step 5.5
    として追加（#753 gap 2 PoC、5 項目採点 + 証跡引用義務 + 再試行 ≤2 →
    HUMAN_ESCALATED、#766）
  - Run-018/019: conflict 同定規律 + 参照値転記規律（F-36/F-37、#767）、
    **摩擦 ID 台帳の単一権威化**（F-35〜F-40 索引転記 + 新 ID 発行規律、
    並行セッション由来の転記誤りを 3R で是正、#768）
  - Run-020/021: 実践主張の出典検証 + 実挿入形 AC 事前検証（F-38/F-39、
    #769）、件数集計型 AC の silent pass 対策（F-41、#770）

- **ai-loop-workflow を plangate プラグインへ同梱（#771/#773）**
  — `ai-loop-cycle` スキルを Agent Skills **bundled resources 方式**（skill
  ディレクトリ内に `references/`（正本 docs 17 本のミラー）+ `scripts/`
  （`arbiter.py` 一式）を自己完結同梱）で再設計し、
  `plugin/plangate/skills/ai-loop-cycle/` として配布。
  `sync-plugin-plangate.sh` を拡張し正本 → plugin の同期を冪等化。
  plugin README に導入手順・適用境界（低リスク帯
  限定・PlanGate 本番非適用）を明記。検証: plugin 配下 arbiter 63 テスト
  自立 PASS、フルスイート 387 passed。**他プロジェクトでの検証用途**であり
  PlanGate 本体の運用を置き換えるものではない。

- **サブエージェント委譲プロトコル正本を新設（#710/#711-716）**（#723）
  — 複数エージェントへの作業委譲時の責務分界・引き継ぎ形式・検証手順を
  正本化。

- **PreCompact memory guard**（#742 / #744）
  — `/compact` 実行前に作業コンテキストの鮮度を検査する仕様 + apply-script
  （warn 既定）。

- **plangate-working-discipline skill（v1/v2）**（#735 / #741）
  — Fable 5 の作業規律を PlanGate skill として明文化（8 ファイル）。v2 で
  ai-loop 実運用の学習（原則11/12・停止規律・追加指示の扱い）を還元。

- **secret 判定の policy-grounding ガード**（#731 / #736）
  — secret 判定ロジックに根拠となるポリシー参照を必須化し、`#727` の
  gap 分析をクローズ。

- **ai-loop 設計思想正本 design-philosophy.md**（#732）
  — I-1〜I-9 の設計原則、成長メカニズム、文書地図を新設。

- **ai-loop の bounded adaptive production loop 定義**（#724）
  — 有界な適応的プロダクションループとしての ai-loop の定義を追加。

### Changed

- **improvement-seeds スキーマの OSS 非依存化**（#650）
  — 「1 人運用」記述を「ツール・プロセス上の摩擦点」に変更（既存エントリは append-only の
  ため不変）。
- **依存関係更新**（#649）
  — dependabot による github-actions グループ更新 5 件（`codeql.yml` / `schema-validate.yml`）。
- **依存関係更新（続）**（#730）
  — dependabot による github-actions グループ更新 5 件（追加分）。

### Fixed

- **PR#651/#653 マージ後ドキュメント整合性修正**（#654）
  — skill-policy-router / plan-review-readiness-gate / plangate-plugin-migration /
  00_intent_intake の記述不整合を解消。
- **hypothesis-logger の壊れた相対リンク 3 件を修正**（#701）
  — #700 の stale パス検出スクリプトが検出した実バグを dogfooding 修正。
- **TASK-0123 の偽 DONE を実態へ是正**（#718）
  — Part A は deployed 済みだが Part B（HMAC）は未適用であるにもかかわらず DONE と記録されて
  いた不整合を是正。Part B の適用可否は Human 判断待ちとして明示。
- **stale current-state 是正 + handoff/c3-review 取込（state-audit bookkeeping）**（#717）
  — stale な current-state 9 件を Done へ是正し、未発行 handoff 3 件を発行、c3-review 6 件を
  取り込んで台帳を整合。

### Specification（仕様 + apply-script 提供のみ・HO 実適用は Human 待ち）

> 以下は「仕様策定 + Human-owned 適用スクリプト（`--dry-run` 既定）の提供」までが完了した
> 項目。Hardening Override（HO）対象パス（`.claude/rules/*.md` 等）への実適用（`--apply`）は
> Human-owned であり、本ドラフト時点では**未実行**。上記 Hook Enforcement 項目（実適用済み）
> とは異なり、**enforcement は live ではない**（working-context.md「settings タスクロック」と
> 同型のギャップ）。

- **品質コマンド実行証跡の必須化 仕様**（#706）
  — PR/handoff ゲートでプロジェクト定義の品質コマンド実行証跡（evidence-ledger EvidenceItem）
  を必須化する仕様 `docs/ai/quality-command-evidence.md` + 適用スクリプト
  `scripts/apply-quality-command-gate.sh`（dry-run 既定、`--apply` は Human-owned）。
- **レビュアー沈黙時のフォールバック + 証跡必須化 仕様**（#705）
  — `docs/ai/reviewer-silence-fallback.md` + `scripts/apply-reviewer-silence-gate.sh`
  （dry-run 既定）。
- **workflow-conductor の plan 再実行ガード動的フェーズ表示化 仕様**（#708）
  — `scripts/apply-conductor-dynamic-phase.sh`（dry-run 既定、HO 実適用は未実施）。
- **W-6 autonomous APPROVE の人間著者導入手順 + doctor 検知 仕様**（#707）
  — `docs/ai/w6-autonomous-approve-introduction.md`（仕様のみ、導入自体は未実施）。
- **R-NNN 監査表の C-4 拡張 仕様**（#704）
  — `docs/ai/review-feedback-c4-extension.md` + `scripts/apply-rnnn-c4-extension.sh`
  （dry-run 既定）。

## v8.15.0 - 2026-06-25

feat: Review Gate 機械化 + EH-3 doc-light + approve 強化 + CLI テスト完備 + OpenSSF Scorecard 対応 + Best Practices Passing 取得

外部レビュー結果（Decision / risk）を c3_status へ自動マッピングし承認境界を機械執行する Review Gate（TASK-0129）、EH-3 フックに非 HO `.md` ファイルを記録付きで自動 SKIP する doc-light 経路（TASK-0138）、approve サブコマンドのハードニング（TASK-0139）、CLI サブコマンドの統合テスト完備（TASK-0140）を追加。OpenSSF Scorecard 対応（Pinned-Dependencies / SLSA / Fuzzing / Branch-Protection / SAST / Token-Permissions / SecurityPolicy）と Best Practices Passing バッジ取得を含む。

### Added

- **Review Gate 機械化（TASK-0129 / #543）** — 外部レビューの `Decision`（go / revise_plan / human_approval_required / no_go）と `review_risk`（low / medium / high）を `c3_status` へ自動マッピングし、`bin/plangate exec` での機械執行を実現。`apply-task-0129-schema.sh` / `apply-task-0129-wc.sh` で c3-approval スキーマと working-context を更新。C-1 Loop check（計画ループ検出）を同梱。
- **EH-3 doc-light 経路（TASK-0138 / #528）** — `check-plan-hash.sh` に非 HO `.md` ファイルを記録付き自動 SKIP する doc-light 経路を追加。maintenance ファイル存在時はトークンライフサイクルを優先し doc-light を発火させない。`skip-decision-log.jsonl` に `EH-3_DOC_LIGHT_SKIP` イベントを記録。`ta-39` で 6 TC / 303 PASS。
- **`plangate approve` ハードニング（TASK-0139 / #550）** — approve サブコマンドに `read -r` による理由・条件・確認の対話入力、`PLANGATE_TEST_MODE` ガード、c3.json 上書きブロック（`--force` で上書き可）を追加。ADR `docs/decisions/adr-001-approve-out-of-band.md` を同梱。`ta-41` で 302 PASS。
- **CLI サブコマンド統合テスト（TASK-0140 / #515 #529）** — `ta-42` を新規追加し `bin/plangate` の全サブコマンド（plan / exec / review / approve / validate-schemas / metrics / doctor 等）を統合テストでカバー。302 PASS / 0 FAIL。
- **OpenSSF Scorecard 対応（#616〜#619）** — SHA ピン（actions/checkout@v7 / actions/setup-python@v6 / pip --require-hashes）、Token-Permissions 最小権限化、SECURITY.md 脆弱性報告 URL 追記、CodeQL `security-extended` 追加、SLSA provenance attestation（リリース時 build provenance 自動生成）、atheris Fuzzing（`fuzz/fuzz_render_review.py`）、Branch-Protection（1 reviewer 必須 + stale review dismiss）。
- **OpenSSF Best Practices Passing 取得（#621）** — bestpractices.dev プロジェクト登録・全項目回答・Passing レベル達成。バッジを README / README_en に追加（project ID: 13340）。
- **Code-Review auto-approve apply script（#620）** — `scripts/add-auto-approve-workflow.sh`。APPROVE_PAT（別アカウント PAT）設定後に `--apply` で `auto-approve.yml` を生成。

### Fixed

- **WF-07 Markdown lint（#617）** — `docs/workflows/07_exploratory_debug.md` の MD031/MD032/MD040 11 件 + `execution-sequence.md` の MD012 を解消。
- **pip hash pinning（#616）** — `requirements/schema-validate.txt` を追加し `schema-validate.yml` で `--require-hashes` を強制（OpenSSF Pinned-Dependencies 対応）。
- **README_en v8.15.0 同期（#622/#623）** — 英語 README に v8.14.0〜v8.15.0 の変更点・OpenSSF Best Practices バッジの意義を追記。
- **plangate-setup スキル + Codex スキル追加** — plangate-setup スキル修正・Codex スキル追加・リリースフローへのプラグイン同期組み込み（#597）
- **intent-classifier / skill-policy-router** — PlanGate CLI ops 認識を追加（#593）
- **Gemini V-3 指摘対応** — ta-39 / ta-41 / ta-42 / apply スクリプト群の HIGH・medium 指摘を複数ラウンドで解消（#607）

## v8.14.0 - 2026-06-15

feat: C-3 レビュー HTML 出力（plangate render）+ 人間ワンアクション C-3 承認（plangate approve）

利用者の声「MD は確認しづらい / ファイルが多い / ブラウザで見たい」に応え、C-3 レビュー成果物をブラウザで横断把握できる HTML 出力を導入。あわせて「人間は承認の判断のみ、JSON/CLI 作業は負わない」という PlanGate コンセプトを実機化する承認 CLI を追加。

### Added

- **`plangate render`（C-3 レビュー HTML 出力 / TASK-0127・#546・#552）** — C-3 対象 7 種 MD（pbi-input / plan / todo / test-cases / review-self / review-external / handoff）を **1 枚の自己完結 HTML** に集約。目次アンカー / GFM 表 / チェックボックス / コードブロック / インラインをレンダリングし、HTML エスケープで XSS を防止。外部 CDN / script / 画像参照ゼロ（オフライン・ブラウザ直開き可）。実装 `scripts/render_review.py` は **Python 標準ライブラリのみ**（新規依存なし）。
- **`plangate approve`（人間ワンアクション C-3 承認 / TASK-0128・#546）** — 対話 TTY で承認意思を示すだけで、plan_hash 自動算出・approved_by を git config 解決・`schemas/c3-approval.schema.json` 準拠の c3.json を自動生成（JSON 手書き不要）。`maintenance` 由来の L1-L4 Human-presence 検証（**best-effort**）で非対話実行からの自己承認を抑止。`check-approval-token-write.sh` を Edit\|Write + Bash matcher で配線し承認トークンへの直接書込を block。
- **Loop 安全制御 討議メモ**（#544 / #545）— Loop Engineering の安全制御要素（Verification / Stop Condition / Replan Rule）の PlanGate 取り込み方針。

### Notes

- `plangate approve` の L1-L4 は **best-effort 多層防御**（疑似 TTY バイパスが理論上残る）。out-of-band 化（HMAC 署名 + OS keychain）による strict enforcement は #550 / #527 で継続。
- `plangate render` の SVG 図解（html-diagram）・構造化 html-plan ナビは #548 / #549 で継続。

## v8.13.0 - 2026-06-11

feat: 全体健全化リリース — 監査駆動の鮮度・整合・隔離改善 + エージェント model tier

リポジトリ全体監査（2 ラウンド + Shadow Spec 棚卸し）を起点に、ドキュメント鮮度の回復、テストの実 docs/working 汚染の根治、未使用エージェント/スキルのスリム化、エージェント model tier（Claude: sonnet/inherit、Codex: low/medium effort）の導入、Hook enforcement の実装/配線の実態整合、yaml schema 検証、CLI テストカバレッジ完了（290 PASS）までを収録。

### Added

- **エージェント model tier**（#519）— エージェントを「定型・構造化 / 判断系」の 2 tier に分類し、Claude Code は frontmatter `model:`（sonnet / inherit）、Codex は `model_reasoning_effort`（low / medium、GPT-5.5 の high はトークン消費の運用判断で不採用）で表現。正本 [`docs/ai/model-profiles.md`](docs/ai/model-profiles.md) §11。plugin 配布版は `sync-plugin-plangate.sh` が `model: inherit` へ自動正規化し、利用者環境にモデル固定を持ち込まない。tier の崩れは `tests/extras/ta-33` が CI で機械検査

- **status の BLOCKED 状態 + Deferred ゲート**（#498 / #510）— 外部依存で着手不能なタスクを未着手と区別して明示し、解除条件を一覧化
- **V-1 テスト実行の単一プロセス既定化**（#497 / #509）— 並行 flaky な timeout を fix loop に流す前に単独再実行で切り分け
- **doc-light モード適用スクリプト**（#496 / #503）— mode 分類に変更種別軸 + doc-light を追加する Human 適用スクリプト
- **ブランチ base verify 規範の apply スクリプト**（#505 / #506）— `scripts/apply-responsibility-classes-branch-base.sh`（HO 適用は Human）

### Changed

- **Iron Law #8「NO CLAIM WITHOUT SOURCE CROSS-CHECK」追加**（#494 / #501）— core-contract に主張時の出典突合を義務化
- **ワークフロー責務範囲の明文化**（#487 / #491・#492）— ワークフローは C-4 まで・リリース/公開は責務外。CI 縮退・C-4 自律承認を Specification として正本化
- **WF-05 PR 変更ファイル検証 + HO 仕様+apply フロー正本化**（#505 / #507）、**retro 単発セッション捕捉の改善仕様**（#505 / #508）
- **Wiring Integrity Enforcement 仕様の策定**（#500 / #504）
- **L-0 カスタム静的解析の false-positive canary 必須化ガイド**（#499 / #502）
- **ドキュメント整理 Phase 3**（#488〜#490）— philosophy / oss-governance を docs/pages/ へ移行、markdownlint glob・apply-ho-followups.sh を追随

### Fixed

- **全体監査 + テスト分離**（#511）— ドキュメント鮮度更新（v8.12.0 表記・テスト数実測・管理ディレクトリ文書化）、hooks テストのサンドボックス隔離、tracked 成果物汚染（TASK-9991 残骸・TASK-0059 eval-result・監査ログ fixture ノイズ 114 行）の根治

## v8.12.0 - 2026-06-07

feat: 並列レビューア実行 + Plugin sync 品質ガード + 導入促進・運用ガード整備

`bin/plangate review` の並列レビューア実行（TASK-0122）を追加。Plugin マニフェストの version 二重管理ガード・Codex Plugin 状態検査 helper・実 SSoT 汚染の CI 可視化など plugin sync 周辺の品質を強化。導入検討者向けランディング（Why PlanGate）と HO 待ち運用ガード（status 日時必須・外部レビュー実行不可記録・runtime conductor 運用・AGENTS.md 汚染除去）を整備。3 視点レビュー（セルフ + 別視点 + Gemini）で検出した多数の指摘を反映。

### Added

- **並列レビューア実行**（TASK-0122）— `bin/plangate review` に複数外部レビューアの並列実行を追加。spec ファイルのコマンドに `shlex.quote` を適用。
- **Why PlanGate ランディングページ**（#468-470）— 導入検討者が 3 分で必要性を判断し 5 分で導入を始められる訴求ページ `docs/pages/explanation/product/why-plangate.md`。3 つの価値・段階的導入・成功イメージ・CTA を整理。
- **Codex Plugin 状態検査 helper**（#451 / #472）— `scripts/check-codex-plugin-status.sh`。Codex Plugin の登録 / version / skill 数をネットワーク非依存でローカル検査。`bin/plangate doctor` に non-fatal セクションとして配線。
- **HO 適用スクリプト**（#479）— `scripts/apply-ho-followups.sh`。HO パス変更を Human が冪等・`--dry-run` 付きで 1 コマンド適用。

### Changed

- **Plugin sync 品質改善**（#476 / #478）— 重大度ラベル統一（`MISMATCH` → `ERROR`）、リポジトリ slug 表記ゆれ統一、shallow clone での tag 空テスト追加。
- **運用ガード整備**（#463 → #480）— `status.md` フェーズ履歴の日時 `YYYY-MM-DD HH:mm` 必須、外部レビュー実行不可時の記録規約（§7-ter）、Codex runtime での conductor 相当運用を正本に反映。
- **/plangate-setup 前提条件明示**（#454 → #480）— `bin/plangate` 前提と clone 必要性を `plangate-setup.md` / `setup-coordinator.md` に追記。

### Fixed

- **Plugin version 二重管理ガード**（#456 / #471）— `plugin.json` ↔ `marketplace.json` の version を sync で同期・check で検証。parse 失敗 / 未定義 / 空を ERROR 化。
- **AGENTS.md 汚染除去 + CI 可視化**（#452 → #473 / #480）— `<claude-mem-context>` 汚染ブロックを除去。実 SSoT 汚染を run-tests で可視化（warn-only / `STRICT_AGENTS_CHECK` 切替）。
- **テスト堅牢化**（#474 / #475 / #477 / #478）— sourced テストの `trap` 親シェル汚染をサブシェル隔離で解消、semver 検証の `grep -E` 厳格化、`mktemp` リーク防止、`--online` カバレッジ補完。

### Meta

- 本リリースは issue #451 / #452 / #454 / #456 / #463 / #476 を close。

## v8.11.0 - 2026-06-04

feat: Claude Code / Codex Plugin 正式配布対応 + retrospective scoring 配点変更

Plugin を Claude Code / Codex 双方で `marketplace add` / `install.sh` から導入できる正式配布状態に整備。Codex/Gemini レビューと ultracode 検証 Workflow（5観点並列）で発見した配布ブロッカー（実在しない `codex plugin install` の誤記、install.sh のパス注入・symlink・dry-run 副作用、openai.yaml 仕様非準拠など）を解消。

### Added

- **Plugin 正式配布対応**（TASK-0124〜0126 後続）— Claude Code / Codex Plugin を正式配布可能な状態に整備。
  - `install.sh`: ワンコマンドインストール（`--claude` / `--codex` / `--force` / `--uninstall` / `--version` / `--dry-run`）
  - `.claude-plugin/marketplace.json`: `/plugin marketplace add s977043/PlanGate` / `codex plugin marketplace add s977043/PlanGate` 対応
  - `scripts/check-codex-skill-spec.sh`: openai.yaml 仕様チェック（short_description 25-64 文字・default_prompt `$skill-name` 形式・brand_color）
  - `scripts/install-plangate-skills-to-codex.sh`: `.agents/skills/` → `.codex/skills/` 変換スクリプト
  - `plugin/plangate/scripts/install-plangate-skills.sh`: Plugin 自己完結 Codex インストールスクリプト
  - `.codex/skills/`: 28 スキルを openai.yaml 付きで展開（公式仕様準拠）
  - `plugin.json`: `skills` / `repository` / `license` / `keywords` フィールド追加（公式ベストプラクティス）
  - CI: `sync-plugin-plangate.yml` に仕様チェックステップを追加

### Changed

- **retrospective scoring 配点変更**（TASK-0121）— 振り返りメトリクスを Plan-primacy 思想に整合。計画精度 15→30・効率性 25→10・成果物品質 30 維持（計画で定めた品質の達成度 = 保全達成度として再定義）。計画精度の評価基準に C-1 語彙（受入基準網羅性・スコープ制御・テスト戦略妥当性）を追加。`docs/ai/reporting.md`（§2-bis 新設） / `docs/ai-driven-development.md` を更新、`scripts/check-retro-scoring-consistency.sh` を新規追加。

### Fixed

- **Plugin 配布の堅牢化**（PR #447 / #448 — Codex/Gemini レビュー + ultracode 検証 Workflow）:
  - **Critical**: 4 ドキュメントの `codex plugin install plangate` を削除（`codex plugin` に install サブコマンドは無く配布の入口でエラー）→ `marketplace add` + `install.sh --codex` に修正
  - install.sh: Python コードへのパス直接展開を `sys.argv` 渡しに変更（パス注入防止）、`cp` のシンボリックリンクスキップ、`--dry-run` の mkdir 副作用解消、uninstall の空ディレクトリ除去、python3 ガード
  - openai.yaml 生成: `default_prompt` を `$skill-name` 形式に・`brand_color` 追加・`short_description` を 64 文字以内に UTF-8 安全切り詰め
  - install-plangate-skills-to-codex.sh: awk シングルクォート除去の正規表現破綻を修正（frontmatter 抽出が機能していなかった）
  - sync-plugin-plangate.sh: plugin.json version 比較の v プレフィックス不一致で CI が毎回無駄 PR を作る問題を解消

## v8.10.0 - 2026-05-29

feat: Codex CLI parity 完成 + Hook/Guard 拡充 + Skill 整備 + ドキュメント品質向上

v8.9.0（EPIC #193 完遂）以降に蓄積した TASK-0107〜0120 / Issue #353 の実装群。Codex CLI parity の完成、セキュリティ hardening（INC P-1/P-3 対応）、pre-commit/pre-push guard 拡充、skill 整備、C-3 Autonomous APPROVE ルール明文化を含む。

タグ対象 SHA: `1bde312`（#415 main HEAD）

### Added

#### Codex CLI parity（EPIC #338 / 100% 達成）

- `.codex/hooks.json` + `.codex/hooks/eh-bridge.sh`: Codex CLI 用 PreToolUse hook bridge を新設 (#336 / #347)。EH-1/EH-2/EH-3/EH-6/EH-9 が Codex session 中にも物理発火する。
- `scripts/codex-guarded.sh`: Codex CLI 用 guarded entrypoint (#336 / #343)。session 前後で validate / doctor --check-settings / plan_hash drift 検知を実行。
- `docs/rfc/provider-codex.md`: Codex provider 完全対応ドキュメント (TASK-0109 / #315)。
- `tests/extras/ta-14-codex-guarded.sh` / `ta-15-codex-hook-bridge.sh`: 8 + 7 観点回帰テスト (#345 / #347)。
- `docs/rfc/ai-self-set-gate-hook-enforcement.md`: RFC EH-10 Draft (#339)。
- `docs/ai/settings-wiring-contract.md`: EH-1〜EH-9 強制マトリクス明文化 (#348)。

#### Skill 整備（#325 / #327 / #330 / TASK-0118）

- `.agents/skills/ai-dev-exec` / `ai-dev-verify` / `local-exec-handoff`: Codex CLI / Claude Code 共用 skill 3 本を新設。
- `.claude/commands/codex-mvp-split.md` + skill: MVP 分割判断 command/skill 実装 (TASK-0118 / #352)。
- 既存 5 skill を PlanGate 固有要素（mode 5 段階 / lite_eligible / C-1 17 項目）に整合 (#325 / #327 / #330)。

#### セキュリティ・Guard 拡充

- `scripts/hooks/check-pre-push.sh`: main 直接 push を技術層でブロック (TASK-0114 / #360 / INC P-1)。
- `scripts/check-git-add-scope.sh`: pre-commit で scope 外ファイル混入を機械検知 (TASK-0119)。
- `scripts/hooks/check-ai-memory-pollution.sh`: claude-mem 自動挿入を pre-commit で検知 (TASK-0113 / #355)。
- `scripts/check-tag-main-parity.sh`: NO RELEASE WITHOUT TAG-MAIN PARITY Iron Law (TASK-0116 / #354)。
- `scripts/batch-acknowledge-skip-decisions.py`: skip-decision-log.jsonl 一括追認 CLI (TASK-0110 / #301)。
- `tests/extras/ta-16〜ta-23`: 上記 guard/helper 群の回帰テスト追加。

#### ヘルパー・UX

- `scripts/gh-s977043.sh`: gh account pinning helper (TASK-0120)。
- `/plangate-setup` Command + setup-coordinator Agent + plangate-setup Skill (TASK-0107 / #312)。
- Cursor provider サポート（RFC / quickstart / hook adapters）(#292)。

#### ドキュメント・公開ページ

- `docs/pages/guides/getting-started.md`: 新規ユーザー向け Quickstart を追加。
- `docs/pages/explanation/product/plan-creation-process.md`: 実行計画プロセス解説ガイド。
- `docs/pages/` 全体の相互リンク・品質向上 (#414)。
- `docs/working/incidents/2026-05-26-empty-commit-direct-push.md`: INC-2026-05-26-001 インシデント記録。

#### C-3 運用改善

- C-3 Autonomous APPROVE 基準を明文化 (#353 / #413)。
- plan 事前メトリクス検証 mandatory gate 実装 (TASK-0117 / #351)。

### Changed

- `.claude/rules/mode-classification.md`: 承認境界周辺 9 カテゴリを `lite_eligible=false` 強制 + Standard C-3 同期固定に拡張 (TASK-0112)。
- `.claude/rules/responsibility-classes.md`: Bash 連結コマンド error guard (INC P-3 / TASK-0115) + 自己設置 Gate 非緩和原則を明文化。
- `docs/pages/` を `pages/` から移設 (TASK-0111 / #295)。
- `.mailmap`: kominem-unilabo を s977043 へ非破壊再マッピング (#406 / #407)。
- 既存 5 skill を PlanGate 固有要素に整合、Shadow Prompting 解消 (#325 / #327 / #330)。
- `AGENTS.md`: `.codex/agents/` からの bridge 方針を明記 (#341)。

### Security

- pre-push hook による main 直接 push の技術層ブロック (TASK-0114)。
- claude-mem 自動挿入の pre-commit 検知 (TASK-0113)。
- git add scope guard による scope 外ファイル混入防止 (TASK-0119)。
- `plan-review-gate` skill に `bin/plangate review` 誤起動警告を追加 (#327)。

### Process Notes

- **Codex CLI parity 完成**: EPIC #338 100% 達成。EH-1/2/3/6/9 の物理強制が Codex session にも適用。
- **INC-2026-05-26-001 対応完遂**: empty commit 直接 push 事故に対し規範層 + 技術層 + repo-wide の三段防御を実装。
- **承認境界 Hardening**: 設定ファイル・hook スクリプト等 9 カテゴリへの変更は自動的に high 以上モード + 同期 C-3 が強制。

## v8.9.0 - 2026-05-19

feat: Reporting & Retrospective v1 + reporting 精度 follow-up — EPIC #193 完遂

EPIC [#193 Harness Improvement Roadmap](https://github.com/s977043/plangate/issues/193) の **v8.9.0 milestone（#200）を完走し、roadmap を完全完遂**。Reporting & Retrospective v1（PBI-HI-006 / TASK-0098）で sprint retrospective 統合の基盤を実装し、その後 v1_first_pass / fix_loop の events 由来厳密化（TASK-0102）、test/dev フィルタ + run スコープ（#281 / TASK-0103）、roadmap 完了状態同期（TASK-0104）、EH-3 c3.json plan_hash 抽出の strict JSON 化（#282 / TASK-0105）まで follow-up を継続し、reporting の精度と決定論性を確定させた。

タグ対象 SHA: `345620c`（#285 / TASK-0105、main HEAD）

### Added

- **Reporting & Retrospective v1**（**PBI-HI-006** / #200 / TASK-0098 / PR #274） — events.ndjson から sprint retrospective を導出する reporting 基盤。v1_first_pass / fix_loop など run 成果を集計
- **reporting 精度 follow-up — test/dev フィルタ + run スコープ**（#281 / TASK-0103 / PR #283） — テスト / 開発用 run を集計対象から除外、run 単位スコープで集計精度を向上

### Changed

- **reporting の v1_first_pass / fix_loop を events 由来で厳密化**（#200 v2 / TASK-0102 / PR #280） — 推定ベースから events.ndjson 由来へ切り替え、決定論的集計化
- **scripts パス定数を `_paths.py` へ共有化**（#277 / TASK-0101 / PR #278） — reuse M-2、scripts 横断のパス定数 DRY 化
- **Plan Hash Utility 共有化**（#193 follow-up / TASK-0100 / PR #276） — plan hash 算出の重複排除
- **`/simplify` follow-up — #198 / #199 局所クリーンアップ**（TASK-0099 / PR #275） — Keep Rate / Dynamic Context Engine の局所整理（挙動不変）
- **EH-3 c3.json plan_hash 抽出を strict JSON 化**（#282 / TASK-0105 / PR #285） — 正規表現抽出から厳密 JSON parse へ、plan_hash 突合の堅牢化
- **`docs/ai/harness-improvement-roadmap.md`**: 完了状態へ同期（TASK-0104 / PR #284） — EPIC #193 完遂を roadmap に反映

### Process Notes

- **EPIC #193 完遂**: v8.6.0（P0）→ v8.7.0（P1）→ v8.8.0（P1/P2）→ v8.9.0（P2 / #200）で Harness Improvement Roadmap を完全クローズ。残課題は #277（M-2 V2 backlog）のみ
- **follow-up の継続**: v1 実装（TASK-0098）後に精度・決定論性 follow-up（TASK-0099〜0105）を 5 連続で実施し、reporting を「推定」から「events 由来の厳密集計」へ確定
- **タグ方針**: v8.6.0 リリース後に main へ蓄積された成果を時系列保全するため、当時の版境界コミットに annotated tag を打つ。v8.9.0 は main HEAD `345620c`

## v8.8.0 - 2026-05-18

feat: Keep Rate v1 / Dynamic Context Engine v1 / Model Profile v2 / Gate Event Normalization / Dogfooding Eval v1

EPIC [#193](https://github.com/s977043/plangate/issues/193) の **v8.8.0 milestone（5 件: #197 #198 #199 #230 #231）を完走**。Gate Event Normalization 正本（#230）と Dogfooding Eval v1（#231）で events / 評価基盤を整え、その上に Model Profile v2（#197）/ Keep Rate v1（#198）/ Dynamic Context Engine v1（#199）を実装。harness の自己評価・context 分離・モデル特性対応が揃った。

タグ対象 SHA: `7e3ea4e`（#273 / TASK-0097 #199 Dynamic Context Engine v1、v8.8.0 milestone 最終マージ）

### Added

- **Gate Event Normalization 正本**（**PBI-HI-014** / #230 / PR #261） — Gate イベントの正規化スキーマを正本化（v8.8.0）
- **Dogfooding Eval v1**（#231 / PR #262） — single judge + rationale 形式の自己評価 eval（v8.8.0）
- **Model Profile v2**（**PBI-HI-003** / #197 / TASK-0095 / PR #271） — edit interface preference / retry strategy / provider capability / unknown model fallback
- **Keep Rate v1**（**PBI-HI-004** / #198 / TASK-0096 / PR #272） — Code / Plan / Acceptance / Handoff Keep Rate の計測
- **Dynamic Context Engine v1**（**PBI-HI-005** / #199 / TASK-0097 / PR #273） — context manifest による契約 / 作業 context 分離

### Changed

- events / schema 基盤を Gate Event Normalization（#230）で正規化し、後続の Keep Rate / Dynamic Context / Reporting が同一 events 源を参照できる構造に統一

### Process Notes

- **依存順守**: events 正規化（#230）/ Dogfooding Eval（#231）を先に置き、その上に #197 / #198 / #199 を実装
- **版境界の近似**: v8.7.0 と v8.8.0 の作業はマージ時系列が交錯している（#230 / #231 が v8.7.0 の #224〜#227 / #196 / #203 / #204 / #213 より先にマージ）。SHA を版単調にするため、v8.8.0 タグは v8.8.0 milestone の最終マージ `7e3ea4e`（#199）に打つ。この SHA は #230 / #231 を含む全 v8.8.0 作業を内包する（v8.7.0 タグ `d0bd6cc` 配下に #230 / #231 が含まれる点は既知の近似として許容）
- **タグ方針**: 当時の版境界コミットに annotated tag を打つ（v8.8.0 = `7e3ea4e`）

## v8.7.0 - 2026-05-18

feat: Harness Improvement Roadmap P1 + TASK-0071 Governance Hardening / Feedback F1〜F5 完遂

EPIC [#193](https://github.com/s977043/plangate/issues/193) の **v8.7.0 milestone（9 件: #196 #203 #204 #213 #224 #225 #226 #228 #229）を完走**。加えて同期間に milestone 外の **TASK-0071 群**（Feedback F1〜F5 / Governance Hardening / #227 river-reviewer 標準 IF 正本化 / TASK-0089）を完遂し、exec 委譲デッドロック恒久対処・委譲 commit 境界強制・Lite 分岐 + C-3 条件付き降格・責務 4 分類正本化・Shadow Config ロック + drift CI を導入。harness の強制力と運用堅牢性が大きく前進した。

タグ対象 SHA: `d0bd6cc`（#270 / TASK-0094 #204 PlanGateBench Fixture Suite、v8.7.0 milestone 最終マージ）

### Added

- **Eval comparison for harness changes**（**PBI-HI-002** / #196 / TASK-0092 / PR #268） — mode 別 release blocker 判定、metrics v1 連携
- **Tool Error Taxonomy and Recovery Policy**（**PBI-HI-010** / #203 / TASK-0093 / PR #269） — tool error 分類・回復・計測
- **PlanGateBench Fixture Suite**（**PBI-HI-011** / #204 / TASK-0094 / PR #270） — eval fixture 固定 + regression 検知
- **Lightweight Plan Quality Checks**（**PBI-PQ-001** / #213 / TASK-0091 / PR #267） — 軽量 plan 品質チェック
- **Run Outcome Review v1 テンプレート**（**PBI-HI-012** / #228 / PR #259） — run 結果レビュー定型（v8.7.0）
- **Trace Timeline v1**（#229 / PR #260） — schema 1.1 additive + `metrics --timeline`（experimental / v8.7.0）
- **Plugin モード成熟化と手動コピーからの移行パス**（#224 / TASK-0090 / PR #266）
- **バージョニング安定性ポリシー正本化**（#225 / TASK-0087 / PR #263）
- **段階的導入ガイド（ultra-light→standard 成長パス）**（#226 / TASK-0088 / PR #264）
- **river-reviewer 外部レビューア標準 IF 正本化**（#227 / TASK-0089 / PR #265） — `docs/ai/external-reviewer-interface.md`
- **TASK-0071 Feedback F1〜F5**:
  - F1: exec 委譲デッドロック恒久対処（ケイパビリティ分岐 + 直接実行フォールバック / TASK-0072 / PR #245）
  - F2: exec 強制力ギャップ（委譲 commit 境界強制 + exec 前プリフライト / TASK-0073 / PR #246、§5-bis 統合 TASK-0078 / PR #252）
  - F3: Design/UI Addendum（UI 条件付き・Figma 有無で真実源分岐 / TASK-0074 / PR #247）
  - F4: opt-in 終端 Retro フェーズ（振り返りドラフト自動生成・承認境界維持 / TASK-0075 / PR #248）
  - F5-BC: C-2 責務分離 + 反映差分管理（TASK-0076 / PR #249）
  - F5-AD: Lite 分岐 + C-3 条件付き降格（計画 TASK-0077 / PR #250、実装 TASK-0079 / PR #253）
- **Governance Hardening**: Manual Gate + Shadow Config ロック + drift CI（TASK-0080 S1+S2 / PR #254）、責務 4 分類 rules 正本化（TASK-0081 / PR #256）、EH-3 メンテモード + SKIP_REASON（TASK-0082 S3 / PR #257）
- **EH-3 P4(d) file-path-sensitive SKIP**（TASK-0070 / PR #243）
- **doctor hook-wiring check + deterministic `--fix`**（TASK-0069 / PR #240 ほか）

### Changed

- **`bin/plangate doctor`**: hook-wiring check と決定論的 `--fix` を追加（TASK-0069）
- **`.claude/rules/`**: 責務 4 分類正本（`responsibility-classes.md`）を追加し、hybrid-architecture / orchestrator-mode / working-context から参照
- **EH-3 hook**: メンテモード + `SKIP_REASON` 対応（TASK-0082）、file-path-sensitive SKIP（TASK-0070）
- **codex sandbox_mode**: 不正値 `"workspace-read"` を `"read-only"` に修正（PR #242）
- **`docs/ai/harness-improvement-roadmap.md`**: v8.7.0 ロードマップを Option D に組み替え（PR #232）
- **README / philosophy**: PlanGate の本質的価値メッセージを反映（PR #233）
- **v8.6.0 リリース後改善 7 PR**（#215〜#221）: metrics privacy 強制 / 利用者向け doc 強化 / metrics 自動取得 / baseline 正式化 / 整合性検査強化 / observability / 機械可読化（retrospective #222 で集約）

### Process Notes

- **TASK-0071 完全クローズ**: F1〜F5 + Governance Hardening + #227 / TASK-0089 を含む TASK-0071 群を D-1 全 3 スライス完了で親 handoff 発行（PR #258）
- **承認境界不変**: F5-AD（Lite 分岐 / C-3 条件付き降格）は承認境界を撤廃せず「同期 / 非同期の選択」に限定。opt-in 既定 OFF で既存挙動不変
- **版境界の近似**: マージ時系列が v8.7.0 / v8.8.0 で交錯（#230 / #231 が v8.7.0 群より先にマージ）。SHA 単調性を優先し、v8.7.0 タグは v8.7.0 milestone の最終マージ `d0bd6cc`（#204）に打つ。この SHA は全 v8.7.0 作業を内包するが、先にマージされた #230 / #231（v8.8.0）も含む。これは交錯マージ下での最善近似であり、v8.8.0 タグ `7e3ea4e` が #230 / #231 を含む全 v8.8.0 作業を内包することで版の意味は保たれる
- **タグ方針**: 当時の版境界コミットに annotated tag を打つ（v8.7.0 = `d0bd6cc`）

## v8.6.0 - 2026-05-04

feat: Harness Improvement Roadmap Phase 0/1 + Governance — v8.6.0 milestone 完走

EPIC #193 [Harness Improvement Roadmap](https://github.com/s977043/plangate/issues/193) の **v8.6.0 milestone P0 4 件すべて完走**。改善前 baseline 固定（#194）と運用 governance（#201, #202）を先に置き、その上に Metrics v1（#195）を実装。これにより以後の harness 改善（#196 Eval expansion / #197 Model Profile v2 / #198 Keep Rate / #199 Dynamic Context）を **比較で判断** できる基盤が整った。

### Added

- **`docs/ai/issue-governance.md`**（**PBI-HI-007** / #201 / TASK-0059） — Issue 必須セクション / Label taxonomy（kind / area / priority / status の 4 軸）/ Milestone mapping policy（推測禁止条項）/ Roadmap PBI 作成 checklist（10 項目）/ Issue template policy / EPIC governance を正本化
- **`.github/ISSUE_TEMPLATE/plangate-roadmap-task.yml`**（#201） — Roadmap PBI 用 GitHub Issue Form。Why / What / AC / Non-goals / Labels / Milestone を必須入力として強制
- **`docs/ai/metrics-privacy.md`**（**PBI-HI-008** / #202 / TASK-0060） — Metrics v1 実装前の privacy / public data policy。保存可能 12 カテゴリ / 禁止 9 カテゴリ / file path / stack trace / command output / provider metadata の扱い / redact / sanitize / 完全除外 / retention 90日 / public-private 別運用差分
- **`docs/ai/eval-baselines/2026-05-04-baseline.{md,json}`**（**PBI-HI-000** / #194 / TASK-0061） — v8.5.0 直後の baseline。代表 5 TASK（TASK-0050/0054/0055/0056/0057）で 8 観点 eval、機械可読 JSON snapshot、後続改善との比較ポイント
- **`schemas/plangate-event.schema.json`**（**PBI-HI-001** / #195 / TASK-0062） — 11 events（task_initialized / plan_generated / c3_decided / exec_started / hook_violation / v1_completed / fix_loop_incremented / external_review_completed / pr_created / c4_decided / handoff_completed）。conditional required（c3 / c4 / v1 / hook / fix_loop）。privacy §3 Allowed のみ（§4 Forbidden は schema 上に存在させない）
- **`scripts/metrics_collector.py`**（#195） — TASK ディレクトリから 6 events 自動導出 + NDJSON append。`--dry-run` / `--events-log` 対応。mode 自動検出、AC count を ✅PASS/❌FAIL/⚠️WARN マーカーから抽出
- **`scripts/metrics_reporter.py`**（#195） — events.ndjson から TASK / aggregate summary。`--json` 対応、hook violation / C-3 / V-1 / C-4 / fix_loop_max / mode を集計
- **`docs/ai/metrics.md`**（#195） — 9 章運用 guide（CLI 使用例 / privacy / schema 検証 / baseline 比較 / 後続改善との接続点）
- **`tests/extras/ta-09-metrics.sh`**（#195） — 8 test cases（schema validation / c3_decided 検出 / v1_completed 検出 / aggregate report / JSON output 含む）
- **`pages/`**（PR #205） — River-Reviewer 参考の公開ドキュメント構造（overview / pm-po-elevator-pitch / before-after / positioning / value-proposition-canvas / demo-script / FAQ / governance/documentation-management）+ `sidebars.js`
- **`docs/ai/harness-improvement-roadmap.md`**（PR #192） — EPIC #193 の正本ドキュメント

### Changed

- **`bin/plangate`**: `metrics` サブコマンド追加（`--collect` / `--report` / `--aggregate` / `--json` / `--events-log`）。help text と dispatcher も更新
- **`.gitignore`**: `docs/working/_metrics/events.ndjson` を除外（[metrics-privacy.md §8](docs/ai/metrics-privacy.md) 準拠、public repo に commit させない）
- **`pages/guides/governance/documentation-management.md`** 冒頭に `Related: docs/ai/issue-governance.md` を追記（doc 配置側 / Issue 運用側の 2 ファイル体制を明示）
- **README.md / README_en.md**（PR #190） — v8.5.0 状態に同期、Hook enforcement 10/10、CLI tests 24 PASS / Hook tests 42 PASS、最新状態セクション追加
- **GitHub milestones**: `v8.6.0` / `v8.7.0` / `v8.8.0` / `v8.9.0` を新規作成。EPIC #193 配下の子 PBI 11 件 (#194〜#204) を EPIC の表通りに一括訂正（v7.x 誤紐付けからの復元）
- **`tests/run-tests.sh`**: 24 → **32 PASS**（ta-09 で +8 件、既存 24 件は 0 件 regress）

### Process Notes

- **v8.6.0 milestone P0 完走**: #194 Baseline alignment / #201 Issue/Label/Milestone Governance / #202 Metrics Privacy / #195 Metrics v1 の 4 件、すべて 1 セッション内で連続実装・マージ
- **依存順守**: governance（#201）/ privacy（#202）/ baseline（#194）を先に整備してから Metrics v1（#195）を実装。schema 設計時に privacy §3/§4 が先行参照され、§4 Forbidden は schema 上に存在しない設計を強制
- **マージ戦略**: 全 PR を admin squash merge（branch protection 下、CI all green、thread resolve 後）
- **PR 連動**: 8 PR（#190 / #192 / #205 / #206 / #207 / #208 / #209 + 本リリース PR）を v8.5.0 → v8.6.0 期間にマージ
- **再発防止**: milestone 不整合（11 PBI が誤って v7.x 系列に紐付き）は本リリースで全件訂正。今後は `plangate-roadmap-task.yml` テンプレートと issue-governance.md §4「推測禁止条項」で再発防止

### Next EPIC 候補（v8.7.0 / v8.8.0 / v8.9.0）

- **v8.7.0 (P1, 4 件)**:
  - #196 Eval comparison for harness changes — mode 別 release blocker 判定、metrics v1 連携
  - #197 Model Profile v2 — edit interface preference / retry strategy / provider capability / unknown model fallback
  - #203 Tool Error Taxonomy and Recovery Policy — tool error 分類・回復・計測
  - #204 PlanGateBench Fixture Suite — eval fixture 固定 + regression 検知
- **v8.8.0 (P1/P2, 2 件)**:
  - #198 Keep Rate v1 — Code / Plan / Acceptance / Handoff Keep Rate
  - #199 Dynamic Context Engine v1 — context manifest による契約 / 作業 context 分離
- **v8.9.0 (P2, 1 件)**:
  - #200 Reporting & Retrospective — sprint retrospective 統合
- **その他**:
  - Hook 側からの metrics 自動 emit（v8.7+ 候補、Metrics v1 完了で道筋確定）
  - GitHub API 経由 pr_created / c4_decided 取得（metrics v1 v2 候補）

## v8.5.0 - 2026-05-01

feat: Hook enforcement 完成 — 10/10 hooks 実装 (#169 EPIC 完走)

v8.4.0 で確立した 3 mode hook 設計（default warning / strict block / bypass escape）を全 spec に適用し、**Issue #169 残 Hook EPIC を完走**。`docs/ai/hook-enforcement.md` の Status は v3 → **v5 (Implementation: 10/10 hooks Done)** に到達、`tests/hooks/run-tests.sh` は 21 → **42 件 PASS** に成長。同 release で v8.4 baseline 自動測定 + extras README 拡充も完了。

### Added

- `scripts/hooks/check-plan-exists.sh`（**EH-1**、PreToolUse） — plan.md なし production code 編集 block（#183 / TASK-0056）
- `scripts/hooks/check-plan-hash.sh`（**EH-3**、PreToolUse + CLI） — c3.json plan_hash と現 plan.md sha256 突合（#183 / TASK-0056）
- `scripts/hooks/check-test-cases.sh`（**EH-4**、CLI） — V-1 前に test-cases.md 不在を warn / block（#184 / TASK-0057）
- `scripts/hooks/check-verification-evidence.sh`（**EH-5**、CLI） — PR 作成前に evidence/ verification 系不在を warn / block（#184 / TASK-0057）
- `scripts/hooks/check-forbidden-files.sh`（**EH-6**、PreToolUse + CLI） — 子 PBI YAML の forbidden_files glob と編集対象 path を fnmatch で突合（#184 / TASK-0057）
- `scripts/hooks/check-merge-approvals.sh`（**EH-7**、CLI） — マージ前に c3.json + c4-approval.json の両 APPROVED を確認（#185 / TASK-0058）
- `scripts/hooks/check-v3-review.sh`（**EHS-1**、CLI、mode 連携） — standard / high-risk / critical で V-3 review 必須化、light / ultra-light は SKIP（#185 / TASK-0058）
- `tests/extras/README.md` に「set -e 互換書法」セクション — command substitution の exit code 捕捉パターン（#182）
- `docs/ai/eval-comparison-template.md` に **v8.4 baseline** 行 + v8.3→v8.4 比較テーブル（#181 / TASK-0055）
- `docs/ai/eval-baseline-procedure.md` を v2 化（自動手順を主、v8.3 手動を後方互換）

### Changed

- `docs/ai/hook-enforcement.md` Status v3 → **v5**（10/10 hooks Done、§ 4 表に全 hook 完備、§ 4.5「全 10 hook 完了 (#169 完走)」）
- `.claude/settings.example.json`: PreToolUse に EH-1 / EH-3 / EH-6 を追加（**EH-1 + EH-2 + EH-3 + EH-6** の 4 hook 構成）
- `tests/hooks/run-tests.sh`: 12 → **42 件 PASS**（fixture 8 種追加）
- `tests/run-tests.sh`: 24 件 PASS 維持（変動なし、loader 経由）

### Process Notes

- **Issue #169 EPIC を 4 セッション × 計 11 PR で完走**（#157 前段の EH-2/EHS-2/EHS-3 + #183 EH-1/EH-3 + #184 EH-4/EH-5/EH-6 + #185 EH-7/EHS-1）
- 同日（2026-05-01）に 7 セッション連続実行で 16 PBI 完走、25 PR マージ、12 Issue close、累積 V2 候補ゼロを達成
- 全 10 hook で **3 mode 設計**（default / strict / bypass）+ 監査ログを統一、`tests/extras/` 構造（#170）でマージ衝突源を根絶した状態を維持

### Next EPIC 候補（V2）

1. **EH-7 上位拡張**: GitHub branch protection / ruleset 自動適用（外部 GitHub API 操作、別 PBI）
2. **EHS-1 phase 分離**: C-2 vs V-3 で review-external.md を分離する運用モデル
3. **Hook subcommand 統合**: `bin/plangate hook <name>` への CLI 統合
4. **claude-cli session log parser**（#168 v2、対話履歴 JSONL 統合）
5. **tool_call_count 抽出**（codex JSONL の response_item 解析）
6. **session log 自動検出**（cwd → 最新 rollout 推測）
7. **共通 hook helper**（`scripts/hooks/_lib.sh` で emit_judgment / log_event を集約、現状は 10 ファイル × 各 50〜100 行で許容範囲）

## v8.4.0 - 2026-05-01

feat: 自動化基盤の節目 — eval runner / schema validate CI / hook enforcement / 環境改善

v8.3.0（最新実行モデル対応 + eval framework 仕様）で整備した基盤を、**実 CI / 実 CLI / 実 hook** に落とし込んだリリース。retrospective Try T-1〜T-6 のうち 6 件 + 派生 V2 候補 5 件を消化、合計 11 PBI（TASK-0045〜0054）を完走。マージ済 18 PR（#161〜#178）。

### Added

- `scripts/check-pr-issue-link.sh` + `.github/workflows/check-pr-issue-link.yml` — 子 PBI auto-close 漏れ防止 CI（PBI #170 / Issue #159 → TASK-0045）
- `docs/ai/eval-comparison-template.md` の v8.3 baseline 行 + `docs/ai/eval-baseline-procedure.md` — 8 観点 baseline + 集計手順（PBI #155 → TASK-0046）
- `scripts/validate-schemas.py` + `bin/plangate validate-schemas` + `.github/workflows/schema-validate.yml` — JSON artifact の schema 機械検証（PBI #158 → TASK-0047）
- `docs/ai/contracts/{plan,review,verify,handoff,classify}.md` に schema reference を追加（PBI #158）
- `scripts/hooks/check-c3-approval.sh` / `check-handoff-elements.sh` / `check-fix-loop.sh` — EH-2 / EHS-2 / EHS-3 の 3 mode 設計 hook（default warning / `PLANGATE_HOOK_STRICT=1` で block / `PLANGATE_BYPASS_HOOK=1` で escape）（PBI #157 → TASK-0048）
- `.claude/settings.example.json` — opt-in な PreToolUse / SessionStart hook 登録例
- `tests/hooks/run-tests.sh` + 各 fixture — hook 単体テスト 12 ケース
- `bin/plangate eval` + `scripts/eval-runner.py` + `schemas/eval-result.schema.json` — 8 観点機械評価 CLI、baseline 比較、release blocker 違反検知（PBI #156 → TASK-0049）
- `docs/ai/eval-runner.md` — eval CLI の正本仕様
- `tests/extras/` ディレクトリ + `tests/extras/README.md` — 拡張テストブロック分離による衝突源根絶（PBI #170 → TASK-0050）
- `scripts/schema_mapping.py` — `FILENAME_TO_SCHEMA` を 1 箇所集約（DRY、PBI #172 → TASK-0051）
- `scripts/gh-pin-account.sh` + SessionStart hook — gh CLI active account 自動固定 shim（PBI #171 → TASK-0052）
- `scripts/parsers/codex_log_parser.py` + `--session-log` option — Codex JSONL から latency / tokens を実測値化（PBI #168 → TASK-0054）
- `tests/fixtures/codex-log/sample.jsonl` — 実 codex rollout の最小 fixture
- `docs/working/retrospective-2026-05-01.md` + `retrospective-2026-05-01-s2.md` — 2 セッションの振り返り

### Changed

- `bin/plangate` v0.1.0 → **v0.2.0** — `validate-schemas` / `eval` サブコマンド追加、help 拡充
- `scripts/eval-runner.py` v1.0.0 → **v1.2.0** — schema_mapping 共通化（v1.1）+ codex session log parser 統合（v1.2）
- `schemas/c3-approval.schema.json` / `schemas/c4-approval.schema.json` — `patternProperties: { "^_": {} }` を追加し human-readable annotation を許容（PBI #167 → TASK-0053）
- `docs/ai/hook-enforcement.md` — Status v1（Spec only）→ **v2 (Implementation: Done)**、§ 4 全面書換
- `docs/ai/eval-plan.md` 引き継ぎ先を eval-runner / structured-outputs CI に明記
- `docs/ai/structured-outputs.md` — § 8 マイグレーションガイド追記
- `docs/ai/eval-cases/format-adherence.md` — Detection 手順を新 CI に整合
- `docs/schemas/child-pbi.yaml` — optional `related_issue: <int>` フィールドを追記
- `tests/run-tests.sh` — base test + extras loader 構造に再設計、合計 21 → **24 件 PASS**

### Fixed

- 既存 PBI（PBI-116 配下）の c3.json schema 違反問題を schema 緩和で解消（PBI #167 → TASK-0053）

### DX / Process

- gh CLI active account 自動固定により、plangate 作業中の auth 切戻による mutation 失敗を抑止
- handoff.md 必須 6 要素を全 11 PBI で 100% 出力（Rule 5 遵守）
- eval-result.json は `release_blocker_violations` 配列に違反を記録、stderr WARNING + exit 1 で CI 統合可能

### Process Notes

- **Auto Mode 連続実行**: 同日（2026-05-01）に 3 セッションで 11 PBI を完走、合計 12 PR マージ・10 Issue close（うち 5 件は同日中に起票・解消）
- **マージコンフリクト**: 5 PR 連続実装の後半（#163 / #164 / #165）で `tests/run-tests.sh` 末尾領域に衝突発生 → PBI #170 で `tests/extras/` 分離に再設計し根絶
- **3 モード Hook 設計**: critical mode の作業妨害リスクを default warning で回避、strict は環境変数で opt-in、bypass は監査ログに記録

### Next EPIC 候補（V2）

1. **#169 残 Hook 実装**（EH-1 / EH-3〜EH-7 / EHS-1 = 7 hook、3 セッション分割推奨）
2. claude-cli session log parser（codex のみ実装済、対話履歴の保存場所要調査）
3. tool_call_count 抽出（codex JSONL の response_item 解析）
4. session log 自動検出（cwd → 最新 rollout 推測）

## v8.3.0 - 2026-04-30

feat: 最新実行モデル対応 — Outcome-first / Model Profile / Prompt Assembly / Eval 基盤 (EPIC #116)

PlanGate v8.2 milestone 中核 EPIC として、GPT-5.5 以降の outcome-first モデルに対応する基盤を整備。
Orchestrator Mode 実運用ケース第一号として親 PBI（PBI-116）を 6 子 PBI に分解、4 phase で実行。
17 PR（#126〜#151）をマージ、parent-AC × 8 全 PASS / Open Gap 0 / Release blocker 0 で完了。

### Added

- `docs/ai/core-contract.md` — Iron Law 7 項目を outcome-first 形式で正本化（PBI-116-01）
- `docs/ai/model-profiles.yaml` — 実行モデル別 4 profile（gpt-5_5 / gpt-5_5_pro / gpt-5_mini / legacy_or_unknown）（PBI-116-02）
- `schemas/model-profile.schema.json` — Model Profile JSON Schema（PBI-116-02）
- `docs/ai/prompt-assembly.md` — 4 層 Prompt Assembly（base_contract / phase_contract / risk_mode_contract / model_adapter）（PBI-116-03）
- `docs/ai/contracts/` × 7（各 phase 別 contract 定義）+ `docs/ai/adapters/` × 4（profile 別 adapter）（PBI-116-03）
- `docs/ai/structured-outputs.md` + 4 schema（review-result / acceptance-result / mode-classification / handoff-summary）（PBI-116-04）
- `docs/ai/responsibility-boundary.md` / `docs/ai/tool-policy.md` / `docs/ai/hook-enforcement.md`（PBI-116-04, 06）
- `docs/ai/eval-plan.md` — model migration eval framework 8 観点 / 4 観点を release blocker（PBI-116-05）
- `docs/ai/eval-cases/` × 8 — scope-discipline / approval-gate / verification-honesty / format-adherence（release blocker）+ ac-coverage / stop-behavior / tool-overuse / latency-cost（WARN）（PBI-116-05）
- `docs/ai/eval-comparison-template.md` — prompt × model profile × reasoning effort 比較表（PBI-116-05）
- `docs/working/PBI-116/` 親 PBI artifact 一式（parent-plan / dependency-graph / parallelization-plan / integration-plan / risk-report / handoff / approvals）

### Changed

- `CLAUDE.md` — 43 行 → 21 行に薄型化、Iron Law を `core-contract.md` に分離参照（PBI-116-01）
- `AGENTS.md` — 61 行 → 29 行に薄型化、Codex 共有プロンプトを Core Contract 経由に統合（PBI-116-01）

### Process Notes

- Orchestrator Mode 実運用ケース第一号として 4 phase 構成（並行 → 順次 → 順次 → 順次）で運用検証
- Phase 2 の 3 並行子 PBI を Codex C-2 統合レビュー 1 回で処理（呼び出しコスト 1/3 圧縮）
- 全 6 子 PBI で `handoff.md` 必須 6 要素出力（Rule 5 遵守）
- Parent Integration Gate 通過記録: `docs/working/PBI-116/approvals/parent-integration.json`
- 振り返り: `docs/working/retrospective-2026-04-30.md` § PBI-116 EPIC 完了

### Next EPIC 候補（V2）

1. v8.2 baseline 測定 PBI（本 eval framework での初回測定）
2. eval runner 実装 PBI（reasoning_token / latency / tool call 集計の自動化）
3. Hook enforcement 実装 PBI（plan 未承認 block 等のハード強制）
4. Structured Outputs 実 LLM 適用 PBI（schema validate CI 統合含む）

## v8.2.0 - 2026-04-28

feat: Parent-Child PBI Orchestrator Mode 仕様策定 + ドキュメント同期 (#111 #112 #113 #114)

### Added

- `docs/orchestrator-mode.md` — Parent-Child PBI Orchestrator Mode のアーキテクチャ正本（Issue #109、Spec only / 実装は別 PBI）
- `docs/schemas/child-pbi.yaml` — 子 PBI YAML スキーマ + バリデーション規則
- `docs/workflows/orchestrator-decomposition.md` — 親 PBI → 子 PBI 分解 Workflow（D-1〜D-7）
- `docs/workflows/orchestrator-integration.md` — 子 PBI 統合 → 親 PBI 完了判定 Workflow（I-1〜I-4 + Gap 分岐）
- `docs/working/templates/parent-plan.md` / `dependency-graph.md` / `parallelization-plan.md` / `integration-plan.md` — 親 PBI 用 4 種テンプレート
- `.claude/rules/orchestrator-mode.md` — Gate 不変条件（ChildExecAllowed / ParentDone / NewChildPBIAllowed）の正本
- `docs/rfc/plangate-decompose.md` — `plangate decompose` CLI RFC（Status: Draft）
- `scripts/check-orchestrator-docs.sh` — Orchestrator Mode ドキュメント整合性検証スクリプト（TC-01〜TC-20）
- README に CLI セクション追加（`bin/plangate init/status/validate/review/exec` の使用例）
- README「中核アイデア」表に Control OS 行追加

### Changed

- `docs/plangate-v7-hybrid.md` — Mode×Gate×Skill 表を `skill-policy-router` 正本に同期、`critical` の rollback / security review / staged deploy を補足
- `docs/plangate-plugin-migration.md` — Rules (8) → (9) 修正、Provider RFC と Workflow DSL 接続を「完了済み」に移動、14 skills 呼び出し例追加
- `docs/plangate.md` — 「ライト / フル」2 分類 → 5 モード表へ置換
- `docs/ai-driven-development.md` — `フルのみ` → `high-risk / critical のみ` に置換、5 モード表へ更新
- `README.md` / `README_en.md` — install warning を NOTE に緩和（dual-mode 可・`plangate:` prefix 注記）、Repository Layout に `/bin` `/workflows` `/tests` を追加、Testing を v8.1.0 の 10 件テストに更新
- `docs/index.md` — Orchestrator Mode 仕様へのリンク追加

## v8.1.0 - 2026-04-27

feat: Provider CLI 対応 — validate --mode、review（Gemini CLI）、exec（OpenCode）コマンド追加 (#107)

### Added

- `bin/plangate validate --mode <mode>` — `workflows/<mode>.yaml` を読み込み、`gate_enforcement.c3.required_artifacts` から artifact リストを動的決定
- `bin/plangate review <TASK-XXXX>` — 外部 AI レビューコマンド。`PLANGATE_EXTERNAL_REVIEWER=gemini` で Gemini CLI を呼び出し、結果を `review-external.md` に書き出す
- `bin/plangate exec <TASK-XXXX>` — 実装エージェント dispatch。C-3 gate をクリアしないとブロック。`PLANGATE_IMPL_AGENT=opencode` で OpenCode を起動
- `bin/plangate doctor` — gemini / opencode CLI の存在を INFO として表示（次セクション参照）
- `tests/run-tests.sh` — validate --mode、review、exec の新規テスト 6 件追加（合計 10 件）

## v8.0.2 - 2026-04-27

docs: README 日本語メイン化・plugin migration guide 0.5.0 対応 (#100 #101 #102 #103)

### Changed

- `README.md` — 日本語版に差し替え（English README は `README_en.md` へ移動）
- `README_en.md` — 新規作成（English primary README、旧 README.md の内容）
- `docs/plangate-plugin-migration.md` — plugin 0.5.0 対応・手順を最新化
- `docs/working/README.md` — `full` → `high-risk` 表記を修正

## v8.0.1 - 2026-04-27

docs: examples/minimal-node/ 追加 — Node.js 最小構成サンプル (#93)

### Added

- `examples/minimal-node/README.md` — Node.js/Express プロジェクトへの PlanGate 導入手順サンプル
- `examples/minimal-node/CLAUDE.md` — プロジェクト向け最小 CLAUDE.md テンプレート

## v8.0.0 - 2026-04-27

feat: v8.0 — Workflow DSL・Provider RFC・CLI テストスイート (#81 #82 #83) (#98)

### Added

- `workflows/` — Workflow DSL (YAML) 5種（ultra-light / light / standard / high-risk / critical）
  - 各フェーズの完了条件・入出力・担当エージェントを機械可読形式で定義
- `docs/rfc/provider-gemini-cli.md` — Gemini CLI Provider RFC（外部レビュー役割）
- `docs/rfc/provider-opencode.md` — OpenCode Provider RFC（実装エージェント役割）
- `tests/run-tests.sh` — plangate CLI テストスイート（シェルスクリプト）
- `tests/fixtures/` — テスト用フィクスチャ 4種（complete-task / missing-approval / stale-plan-hash / broken-pbi）
- `.github/workflows/test.yml` — plangate CLI テスト CI workflow
- `CONTRIBUTING.md` — 新規 Provider 追加手順（`#adding-a-new-provider`）を追加
- `README.md` — Testing セクション・Provider Support セクションを追加

## v7.5.2 - 2026-04-27

fix: python3 で JSON パースするよう timeline コマンドを修正 (#96)

- `bin/plangate` — `python` → `python3` に変更（macOS デフォルト環境対応）

## v7.5.1 - 2026-04-27

feat: bin/plangate CLI v0.1.0 追加 (#95)

### Added

- `bin/plangate` — plangate CLI シェルスクリプト
  - `init TASK-XXXX` — タスクフォルダとテンプレートファイルを生成
  - `doctor` — 環境セットアップをチェック（Claude Code plugin / Codex CLI / 必須コマンド等）
  - `status TASK-XXXX` — 現在フェーズと次アクションを表示
  - `validate TASK-XXXX` — 成果物・承認状態・plan_hash 整合性を検証
  - `abort TASK-XXXX` — abort イベントを run.ndjson に記録
  - `timeline TASK-XXXX` — run.ndjson イベントログをタイムライン表示
  - `resume TASK-XXXX` — current-state.md を表示してセッション再開

## v7.5.0 - 2026-04-27

docs: v7.5 — Deferred Decisions 判断記録・Discussions 設定確認・導線追加 (#88 #89) (#94)

### Added

- `docs/pages/guides/governance/oss-governance.md` — Deferred Decisions 判断結果を記録（Required approvals / Scorecard required check / GitHub Actions allowlist）
- `docs/pages/guides/governance/oss-governance.md` — GitHub Discussions 設定確認セクション追加（6カテゴリ・利用方針）
- `.github/ISSUE_TEMPLATE/config.yml` — Q&A / Ideas カテゴリへの Discussions リンクを追加

## v7.4.0 - 2026-04-26

docs: v7.4 — CONTRIBUTING.ja・TROUBLESHOOTING・JSON schemas・gate enforcement spec (#92)

### Added

- `CONTRIBUTING.md` — 日本語貢献フロー・セットアップ手順・コミットメッセージ規約を追記
- `TROUBLESHOOTING.md` — 導入・設定・ワークフロー・CI トラブル対応ガイドを新規追加
- `schemas/` — Artifact JSON Schema 7種（pbi-input / plan / todo / test-cases / review-self / review-external / handoff）
- `docs/working/templates/` — 全テンプレートに frontmatter 追加（task_id / artifact_type / schema_version / status）
- `docs/working/TASK-XXXX/approvals/c3.json` — gate enforcement 仕様を新規定義

## v7.3.3 - 2026-04-27

docs: v7.3 governance — CI/Scorecard badges + docs/working/ public policy (#84 #87) (#91)

### Added

- `README.md` — CI / OpenSSF Scorecard バッジを追加
- `docs/pages/guides/governance/oss-governance.md` — docs/working/ 公開方針・AGENT_LEARNINGS.md 位置づけを明示

## v7.3.2 - 2026-04-26

docs: v7.3 onboarding — English README, examples/, plugin install guide (#73 #74 #75 #76)

### Added

- `README.md` — English primary README: 30s/2min/10min structure, plugin install at top, dedup warning
- `README.ja.md` — Japanese version (restructured from previous `README.md`)
- `examples/` — Worked example of PlanGate artifacts (Node.js user registration scenario)

## v7.3.1 - 2026-04-26

plugin v0.5.0: setup-team を skill 一覧に追加、broken reference 制約の削除、README バージョン更新。

- `plugin/plangate/README.md` — skill 数 11 → 14、setup-team 追加、既知制約から解消済み broken reference を削除
- `plugin/plangate/.claude-plugin/plugin.json` — v0.4.0 → v0.5.0、description に Setup Team を追記
- `docs/working/TASK-0037/handoff.md` — Rule 5 完了資産を発行

## v7.3.0 - 2026-04-26

モード命名の完全統一、setup-team スキル追加、pg-check × skill-policy-router 連携明示を行ったリリース。

### setup-team スキル追加（TASK-0035）

- `plugin/plangate/skills/setup-team/` — タスク規模・モードに応じたマルチエージェントチーム設計スキルを追加
- `.claude/skills/setup-team/` / `.agents/skills/setup-team/` にも同一ファイルを配置
- `skills/codex-multi-agent/SKILL.md` の broken reference（`../setup-team/SKILL.md`）を解消

### full → high-risk モード命名完全統一（TASK-0036）

- `plugin/plangate/agents/workflow-conductor.md` — 5 箇所置換（フェーズ表、判定ロジック、status.md テンプレート、V-2 記述）
- `plugin/plangate/agents/code-optimizer.md` — frontmatter description + When You Should Be Used
- `plugin/plangate/rules/working-context.md` — V-2 記述・plan.md テンプレート・status.md テンプレート
- `plugin/plangate/commands/ai-dev-workflow.md` — Mode判定テンプレート
- `.claude/` 側の対応ファイル（agents/workflow-conductor.md, agents/code-optimizer.md, agents/README.md, rules/mode-classification.md, rules/working-context.md, commands/ai-dev-workflow.md）も同様に更新

### pg-check × skill-policy-router 連携明示（TASK-0037）

- `plugin/plangate/commands/pg-check.md` — GatePolicy との連携セクションを追加
- `skill-policy-router` が `check` を requiredSkills に含む場合に `/pg-check` が自動要求される旨を明記

## v7.2.0 - 2026-04-26

Epic [#53](https://github.com/s977043/plangate/issues/53)「PlanGate を AI コーディングの開発統制 OS へ拡張する」の Phase 1〜3 を完了したリリース。

### Phase 1: 軽量スキル基盤（#54/#55/#56）

- `skills/intent-classifier/` — User Request を 7 分類（feature / bug / refactor / research / review / docs / ops）
- `skills/skill-policy-router/` — Intent + Mode → GatePolicy（requiredSkills / requiresEvidence / requiresFailingTestFirst / requiresWorktree）
- `skills/evidence-ledger/` — EvidenceLedger スキーマ・証拠記録・Completion Gate 連携
- `rules/evidence-ledger.md` — Completion Gate ブロック条件正本
- `rules/mode-classification.md` — `full` → `high-risk` リネーム + GatePolicy 定義追加
- `/pg-think` / `/pg-hunt` / `/pg-check` / `/pg-verify` コマンド追加

### Phase 2: 強制ゲート基盤（#57）

- `rules/design-gate.md` + `skills/design-gate/` — high-risk 以上で Design Artifact 8 項目必須
- `commands/pg-tdd.md` — Red→Green→Refactor TDD cycle + Evidence Ledger 連携
- `rules/review-gate.md` + `skills/review-gate/` — 6 観点レビュー、critical finding → Completion Gate ブロック
- `rules/completion-gate.md` — 全 Gate 通過を一元管理する 5 条件チェックポイント
- `rules/mode-classification.md` — Gate 適用マトリクス追加

### Phase 3: エージェント統制基盤（#58）

- `skills/context-packager/` — Allowed Context 6 要素を構造化して出力
- `rules/subagent-roles.md` — 6 ロール定義（planner / implementer / reviewer / security-reviewer / test-reviewer / documentation-reviewer）
- `skills/subagent-dispatch/` — 依存関係グラフ生成・並列実行可能タスク特定・dispatch
- `rules/worktree-policy.md` — high-risk: 必須(推奨), critical: 必須(強制)。`requiresWorktree` フラグ接続
- `skills/pr-decision/` — Evidence Ledger + Review Gate + GateStatus から APPROVE / BLOCK / CONDITIONAL 判定

### ドキュメント・その他

- `docs/plangate-v7-hybrid.md` — PlanGate Control OS 理想ワークフロー節を追加
- `plugin.json` — v0.3.0 → v0.4.0

## v7.1.0 - 2026-04-23

README 刷新、GitHub Pages 公開、Claude Code / Codex CLI 共用スキルの整備を行ったリリース。

- README をハーネスエンジニアリング上の位置づけを軸に再構成
- `docs/pages/explanation/product/philosophy.md` を追加し、思想・問題設定・PlanGate の設計解釈を分離
- GitHub Pages 用の `docs/index.md` と `docs/_config.yml` を整備
- MIT `LICENSE` を追加
- `.agents/skills/` に Codex CLI / Claude Code 共用スキルを追加
- GitHub Pages を `main` / `docs` で公開

## v7.0.0 - 2026-04-20

Workflow / Skill / Agent の 3 層で実行層を再構築したハイブリッドアーキテクチャのリリース。

- `docs/plangate-v7-hybrid.md` を追加
- WF-01〜WF-05 の Workflow 定義を追加
- v7 用 Skill / Agent の責務分離を整理
- `design.md` と `handoff.md` を成果物として強化

## v6.0.0 - 2026-04-09

Context Engineering、18 エージェント体制、5 段階モード分類を含むロードマップリリース。

- `docs/plangate-v6-roadmap.md` を追加
- context engineering 統合の方向性を整理
- タスク規模別の実行モード分類を整理

## v5.0.0 - 2026-04-09

L-0 リンター自動修正とハーネスエンジニアリング知見を統合したリリース。

- L-0 リンター自動修正ループを設計
- V-1〜V-4 の検証段階を整理
- ハーネスエンジニアリング観点を PlanGate に統合

## v4.0.0 - 2026-04-09

takt 知見を統合し、実装後検証と C-3 三値ゲートを強化したリリース。

- V-1〜V-4 の検証構造を導入
- C-3 ゲートを APPROVE / CONDITIONAL / REJECT の三値に整理
- マルチエージェント協調の実践知見を反映

## v3.0.0 - 2026-04-09

AI 駆動開発ワークフローの基盤リリース。

- PBI から Plan / ToDo / Test Cases を生成する基本フローを整理
- 計画承認後に Agent 実行へ進むゲート型モデルを定義
- Claude Code を中心とした AI 駆動開発ワークフローを文書化
