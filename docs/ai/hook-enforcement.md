# Hook Enforcement — runtime で強制すべき不変条件

> **種別**: 規範
> **効力**: 一部（hook ごとに既定の挙動が違う。EH-1 / EH-2 / EH-6 は既定 warn、EH-3 の HO・no-task 経路 / EH-9 / EH-12 / EH-13 は既定 block。CLI 層は `bin/plangate` 実行時のみ。§0.2 の表が正本）
> **対象読者**: 上流リポジトリの運用者（plugin 配布物に hook は含まれない）
> **要約**: どの hook が、どの経路で、既定で何をするか（warn / block）を定める。hook の件数・既定挙動・配線状態は §0.1 と §0.2 の表から読み、本文に件数を書かない。
>
> **EH-12（配線済み）**: protected branch 上の破壊的 git 操作
> block（`check-git-destructive.sh`）。hook 本体は非 HO の `scripts/` 直下にあり、
> PreToolUse `Bash` matcher への配線は `.claude/settings.example.json` に反映済み
> （配線スクリプト: `scripts/apply-eh-git-destructive-guard.sh`、適用は Human-owned）。
> 番号は **EH-10 / EH-11 が既に予約済み**（#760 PostToolUse 軽量品質
> チェック / #762 Stop 軽量 verify の「候補」名として
> [`.claude/settings.example.json`](../../.claude/settings.example.json) のコメントで使用、
> かつ EH-10 は [`docs/rfc/ai-self-set-gate-hook-enforcement.md`](../rfc/ai-self-set-gate-hook-enforcement.md)
> の RFC Draft が保持）のため、衝突しない最小の空き番号として **EH-12** を採番した。
>
> **EH-13（採番のみ・配線済み）**: 承認トークン直書き block
> （[`scripts/check-approval-token-write.sh`](../../scripts/check-approval-token-write.sh)、TASK-0123 で導入・TASK-1023 #1023 で
> fail-closed 化）。`settings-wiring-contract.md` 旧記載の「EH-10」は上記予約
> （#760 / #762）と衝突していたため、TASK-1023 G-6（Human 裁定 2026-08-10）で
> 衝突しない最小の空き番号 **EH-13** へ改番した。
>
> **実装と物理配線の区別**: 「スクリプト実装 + 単体テスト済み」と
> 「発火経路（settings.json / CI / bin/plangate）への物理配線済み」は別物である。
> hook ごとの配線状態は下表と §0.1 の表を正本とし、件数は表から読む（本書に件数を書かない）。
> EH-7 のみ doctor 可視化 + 手動推奨で、配線の完全化は
> [#500 Wiring Integrity Enforcement](https://github.com/s977043/plangate/issues/500)
> （仕様策定済み）の実装範囲。
>
> ⚠️ **下表の「配線済み」は Claude Code 側（`.claude/settings*.json`）を数えたものであり、
> `.codex/hooks.json` を配線済みとして数えてはならない（#1078 実測 2026-08-13）**:
> `.codex/hooks.json` は top-level の仕様外キーにより **JSON 全体が parse 拒否**され、
> **Codex 側の hook 登録は 0 件**（`hooks/list` 実測）。**EH-1/2/3/6/9 は Codex
> セッションで一度も発火していない**。本注記の「発火経路」列挙に
> `.codex/hooks.json` を含めるのは**現時点では誤り**である。
> 正本: [`settings-wiring-contract.md`](./settings-wiring-contract.md) §Codex CLI parity。
> **一般則**: 配線の記述件数を「配線済み」と数える運用は、今回と同型の silent failure
> （設定は正しいがランタイムが受理していない）を見逃す。**ランタイム側の登録状態を
> 問い合わせた証跡**を伴って初めて配線済みと数えること。
>
> **発火条件の供給（EPIC #527 follow-up・配線済み）**: EHS-1/2/3 の発火条件
> `PLANGATE_VALIDATION_BIAS=strict` は、`bin/plangate verify` / `handoff --verify` が
> `--profile <key>` を受理し `model-profiles.yaml` の `validation_bias` を解決して内部
> export する（TASK-0147 / #644 で配線・適用済み）。env で明示注入済みなら尊重し、
> normal/lenient profile・無指定では非発火（既存挙動不変）。未知 key / yaml 欠落時は
> normal fallback + stderr 警告（[`scripts/_resolve_validation_bias.py`](../../scripts/_resolve_validation_bias.py)）。
>
> | 配線状態 | Hook | 発火経路 |
> |---------|------|---------|
> | ✅ 配線済み | EH-1 / EH-2 / EH-3 / EH-6 / EH-9 / EH-12 / EH-13 | Claude PreToolUse（matcher は §0.1）~~+ Codex hooks.json~~（**Codex 側は登録 0 件・未発火 / #1078**） |
> | | EH-8 | CI（metrics-privacy.yml）+ doctor + codex-guarded |
> | ✅ CLI 配線（apply 後） | EH-4 / EH-5 | `bin/plangate verify` —EH-4: V-1 前 strict / EH-5: V-1 後 warn（TASK-0143） |
> | | EHS-1 | `bin/plangate verify` —V-3 不合格時に `validation_bias=strict` で block（TASK-0145 増分1） |
> | | EHS-3 | `bin/plangate verify` —V-1 FAIL 時に fix-loop increment + `validation_bias=strict` で上限超過 block（TASK-0146 増分2） |
> | | EHS-2 | `bin/plangate handoff --verify` —handoff.md 6 要素不足を `validation_bias=strict` で block（TASK-0146 増分3） |
> | ⏳ doctor 可視化のみ | EH-7 | `bin/plangate doctor` CLI Hook Wiring セクション + 手動推奨（#500 後続） |
>
> 関連: [`responsibility-boundary.md`](./responsibility-boundary.md) / [`tool-policy.md`](./tool-policy.md) / [`model-profiles.md`](./model-profiles.md)
> 実装: [`scripts/hooks/check-plan-exists.sh`](../../scripts/hooks/check-plan-exists.sh) / [`check-c3-approval.sh`](../../scripts/hooks/check-c3-approval.sh) / [`check-plan-hash.sh`](../../scripts/hooks/check-plan-hash.sh) / [`check-test-cases.sh`](../../scripts/hooks/check-test-cases.sh) / [`check-verification-evidence.sh`](../../scripts/hooks/check-verification-evidence.sh) / [`check-forbidden-files.sh`](../../scripts/hooks/check-forbidden-files.sh) / [`check-merge-approvals.sh`](../../scripts/hooks/check-merge-approvals.sh) / [`check-v3-review.sh`](../../scripts/hooks/check-v3-review.sh) / [`check-handoff-elements.sh`](../../scripts/hooks/check-handoff-elements.sh) / [`check-fix-loop.sh`](../../scripts/hooks/check-fix-loop.sh)
> 設定例: [`.claude/settings.example.json`](../../.claude/settings.example.json) / 単体テスト: [`tests/hooks/run-tests.sh`](../../tests/hooks/run-tests.sh)

## 0. 運用モード別の強制実態（CLI 依存度 / 2026-06-28 現状把握）

> 各強制は「いつ発火するか」が経路ごとに異なる。とくに **CLI（`bin/plangate`）を
> 通さない運用では、CLI 層の強制（EH-4 / EH-5 / EHS-1/2/3）は一度も発火しない**。
>
> **「ローカル強制」の前提に注意**: 層 A（Claude PreToolUse）/ 層 E（Codex hooks）は
> **Claude Code / Codex などの AI ツールを介して編集・コミットしたときのみ**ローカル発火する。
> エディタで直接ファイルを編集して `git` で直接コミットする**完全手動運用では層 A/E も
> 発火しない**（その場合の最終防壁は層 B の CI = PR/push トリガー）。以下の「手動 / AI 任せ」は
> 主に「AI ツールは使うが `bin/plangate` CLI は回さない」運用を指す。

### 発火層の分類

| 層 | 強制 | 発火契機 | CLI を使わない運用での実態 |
|----|------|---------|--------------------------|
| **A. Claude PreToolUse**（自動発火。**既定で block するかは hook ごとに違う**。§0.2）| EH-1 / EH-2 / EH-3 / EH-6 / EH-9 + **EH-13**（承認トークン直書き block / TASK-0123・TASK-1023）+ **EH-12** | **hook ごとに matcher が異なる**（下記 §0.1）。EH-1 / EH-2 / EH-3 / EH-6 は `Edit\|Write` のみ、EH-9 / EH-12 は `Bash` のみ、EH-13 は両方 | ✅ **配線された matcher 経路でのみ**常時発火（別経路は非発火 / #1104）。発火しても EH-1 / EH-2 / EH-6 は既定 warn で止めない |
| **B. CI**（自動・bypass 不能）| EH-8（metrics privacy）/ settings drift / schema-validate / skip-ack / pr-issue-link | PR / push | ✅ 常時発火 |
| **C. CLI**（`bin/plangate` 実行時のみ）| EH-4 / EH-5 / **EHS-1 / EHS-2 / EHS-3** | `verify` / `handoff --verify` を**実行したときだけ** | 🔴 **休眠**（CLI 未実行なら不発） |
| **D. 外部設定**| EH-7（マージ 2 段階レビュー）| main へのマージ | 🔶 GitHub branch protection 設定に依存（Human-owned admin）|
| **E. Codex hooks**| （記述上は EH-3 / check-script-basename 等）| Codex セッション中の apply_patch / Bash 等 | 🔴 **現状は登録 0 件で発火しない**（`.codex/hooks.json` が parse 拒否 / #1078。正本: [`settings-wiring-contract.md`](./settings-wiring-contract.md) §Codex CLI parity）|

### 0.1 matcher 別の適用範囲（#1104 / 実測 2026-08-15・`origin/main` = `dfaeebb`）

> 層 A（Claude PreToolUse）は「発火する / しない」ではなく **どの tool 経路に配線されているか**で
> 適用範囲が決まる。**`matcher` に無い tool から同じ操作をしても hook は呼ばれない。**
> 配線の正本は `.claude/settings.json` の `hooks` 配列（**HO 対象・Human-owned**。本書は
> その写しであり、乖離した場合は `settings.json` が正）。

`.claude/settings.json` に配線済みの hook の matcher 内訳は以下（実測。件数は本表から読む）。
tracked な [`.claude/settings.example.json`](../../.claude/settings.example.json) も
**同一の matcher 集合**（実測一致）であり、本ギャップは導入先にもそのまま配布される:

| matcher | event | hook | 守るもの |
|---------|-------|------|---------|
| **`Edit\|Write`** | PreToolUse | [`check-plan-exists.sh`](../../scripts/hooks/check-plan-exists.sh)（EH-1）| plan.md 存在チェック |
| **`Edit\|Write`** | PreToolUse | [`check-c3-approval.sh`](../../scripts/hooks/check-c3-approval.sh)（EH-2）| C-3 承認ゲート |
| **`Edit\|Write`** | PreToolUse | [`check-plan-hash.sh`](../../scripts/hooks/check-plan-hash.sh)（EH-3）| **Hardening Override 12 カテゴリ + plan.md ゲート + plan_hash 改竄** |
| **`Edit\|Write`** | PreToolUse | [`check-forbidden-files.sh`](../../scripts/hooks/check-forbidden-files.sh)（EH-6）| forbidden_files（scope 逸脱） |
| **`Edit\|Write`** | PreToolUse | [`check-approval-token-write.sh`](../../scripts/check-approval-token-write.sh)（EH-13）| 承認トークン直書き |
| **`Bash`** | PreToolUse | [`check-approval-token-write.sh`](../../scripts/check-approval-token-write.sh)（EH-13）| 承認トークン直書き（**唯一の両経路配線**） |
| **`Bash`** | PreToolUse | [`check-plan-hash.sh`](../../scripts/hooks/check-plan-hash.sh)（EH-3b / #1104・#1267）| **現状は何も守らない**（下記「#1267 の実測」）|
| **`Bash`** | PreToolUse | [`check-delegation-commit-boundary.sh`](../../scripts/hooks/check-delegation-commit-boundary.sh)（EH-9）| 委譲 commit/push 境界 |
| **`Bash`** | PreToolUse | [`check-git-destructive.sh`](../../scripts/check-git-destructive.sh)（EH-12）| protected branch 上の破壊的 git 操作 |
| `Edit\|Write\|MultiEdit` | PostToolUse | `scripts/hooks/check-post-edit-diff.sh` | 編集後 diff 可視化（block ではない） |
| （なし）| Stop | `scripts/hooks/check-stop-diff-status.sh` | 停止時 diff 状態 |
| （なし）| SessionStart | `scripts/gh-pin-account.sh` | gh アカウント固定 |

#### 明示: ファイル書き込みガードは `Edit|Write` 経路のみ

- **HO 12 カテゴリ / plan.md ゲート / plan_hash 改竄検知（EH-3）**、
  **forbidden_files（EH-6）**、**C-3 承認ゲート（EH-2）**、**plan 存在チェック（EH-1）** は
  **`Edit|Write` matcher にのみ配線されている**。
  したがってこれらは **Edit / Write tool 経由の書き込みでのみ強制**され、
  **`Bash` tool 経由の書き込み（`>` / `>>` / `tee` / `cp` / `mv` / `sed -i` /
  `python3 -c "open(...,'w')"` / heredoc など）では発火しない。**
- **HO 判定ロジックを持つ配線済み hook は `check-plan-hash.sh` の 1 本のみ**
  （repo 全体で `_override=1` を持つのは同 hook と apply スクリプト
  [`scripts/apply-eh3-ho-always.sh`](../../scripts/apply-eh3-ho-always.sh) の 2 本。
  後者は **hook ではなく適用スクリプト**）。
  他の `Bash` matcher 3 本（EH-9 / EH-12 / EH-13）は **いずれも `plan.md` も HO も参照しない**（実測 grep 0 件）。
  ⇒ **HO 判定が実際に効くのは `Edit|Write` 経路だけ**（`Bash` 経路にも同 hook が配線されたが、
  次項のとおり対象パスが解決されないため一致しない）。
- 書き込みガードのうち **両経路で実効的なのは EH-13（承認トークン直書き）だけ**。

##### #1267 の実測（2026-08-28 / `origin/main` = `3f0cadd`）

PR #1267 が `.claude/settings.example.json` の `Bash` matcher へ `check-plan-hash.sh` を追加した
（上表 EH-3b）。**しかし配線だけでは何も守れない**:

- `check-plan-hash.sh` の対象パス抽出は `tool_input.file_path` のみ。Bash の PreToolUse payload が
  持つのは `tool_input.command` なので **`target_file` は常に空**になり、**HO 判定は一度も一致しない**
- その結果、`Bash` レーンでは (a) no-task セッションで全 Bash が `exit 2`、
  (b) `PLANGATE_SKIP_REASON` で回避すると `skip-decision-log.jsonl` へ未追認エントリが積まれ
  `check-skip-acknowledged.sh` が FAIL、という **摩擦だけ**が残る
- 是正 patch（Bash レーンの明示 no-op 化）と残存脅威モデル:
  [`docs/working/_reports/1104-bash-lane-noop-patch-applicable.md`](../working/_reports/1104-bash-lane-noop-patch-applicable.md)。
  回帰テスト: `tests/extras/ta-79-eh3-bash-lane.sh`
- **したがって `Bash` 経路の欠落（#1104）は解消していない。** 配線の有無と強制力の有無を混同しないこと

#### Bash 経路の欠落は #1104 で追跡中

- 追跡 issue: **[#1104](https://github.com/s977043/plangate/issues/1104)**
  （`Bash` 経路へのガード配線方式の設計・実装。AC-3 正規経路維持 / AC-4 偽陽性ゼロ /
  AC-5 パス抽出不能時の方針が要点）。**本書への matcher 表の記載は #1104 AC-7 に対応する開示**。
- 併せて **[#1101](https://github.com/s977043/plangate/issues/1101)**（`Edit|Write` 経路の
  `..` / 大小文字 / 末尾空白の正規化）が **別の穴**として存在する。両者は代替関係ではない。
- **実例 4 件（すべて自己申告で発覚）**:

  | 時期 | 主体 | 件数 | 出典 |
  |------|------|------|------|
  | 2026-07-12 | 委託サブエージェント（3 体中 3 体）| 3 | [#833](https://github.com/s977043/plangate/issues/833)（docs 対応のみで CLOSE。技術層は未着手）|
  | 2026-08-15 | メインセッションの AI（TASK-1101 作業中）| 1 | [#1104](https://github.com/s977043/plangate/issues/1104) |

- **4/4 とも意図的な迂回ではなく「ツールを Bash に変えただけ」で規律が破れた**。
  同一内容を `Write` tool で書くと `[Hook EH-3] BLOCK` になる。
- **監査ギャップ**: Bash 経路の書き込みは hook を通らないため
  `docs/working/_audit/skip-decision-log.jsonl` にも `hook-events.log` にも痕跡が残らない。
  **申告されなければ検出されない**（層 B の CI が PR 差分として捕捉するのが唯一の後段防壁）。

### 0.2 hook ごとの既定挙動（warn / block の正本）

> 「hook が発火する」と「操作が止まる」は別である。**発火しても既定では warning だけ出して
> 通す hook がある。** 各 hook の既定挙動は下表を正本とする（スクリプト本体の実装から転記）。
> [`versioning-stability-policy.md`](./versioning-stability-policy.md) §2.2 の「既定挙動」は本表の「既定（env なし）」列を指す。

| Hook | 層 / matcher | 判定の前提 | 既定（env なし）| `PLANGATE_HOOK_STRICT=1` | `PLANGATE_BYPASS_HOOK=1` |
|------|-------------|-----------|----------------|--------------------------|--------------------------|
| EH-1 plan 存在 | A / `Edit\|Write` | TASK を解決できたとき（env / 引数 / `file_path` の `TASK-NNNN`）。解決できなければ SKIP | **warn**（`continue:true`。編集は通る）| block（`continue:false`）| 常時 allow |
| EH-2 C-3 承認 | A / `Edit\|Write` | 同上 | **warn**（`continue:true`。編集は通る）| block（`continue:false`）| 常時 allow |
| EH-3 HO パス | A / `Edit\|Write` | TASK 文脈の有無に依らない | **block**（exit 2）| block | 常時 allow |
| EH-3 no-task 経路 | A / `Edit\|Write` | `PLANGATE_HOOK_TASK` 未設定 | plan.md は **block**（初回作成の例外は下記 EH-3 節）。非 plan は doc-light / メンテ窓 / `PLANGATE_SKIP_REASON` のいずれかが無ければ **block**（exit 2）| 一律 block | 常時 allow |
| EH-3 plan_hash 照合 | A / `Edit\|Write` | TASK 文脈あり・c3.json に `plan_hash` あり | **warn**（不一致でも exit 0）| exit 1（注）| 常時 allow |
| EH-3b | A / `Bash` | — | 何も守らない（`BASH_LANE_NOOP`。§0.1「#1267 の実測」）| — | — |
| EH-6 forbidden_files | A / `Edit\|Write` | 対象 TASK（`PLANGATE_HOOK_TASK` か第 1 引数）と対象ファイル（`PLANGATE_HOOK_FILE` か第 2 引数）の両方が渡り、子 PBI YAML があるとき。stdin は読まない。`settings.example.json` の呼び出しは引数なしのため、配線しただけで env が無ければ SKIP | **warn** | block（`continue:false`。`forbidden_files` に一致したときだけ。`allowed_files` の外は allow のまま）| 常時 allow |
| EH-9 委譲境界 | A / `Bash` | `PLANGATE_DELEGATION_NOCOMMIT=1` の文脈のみ | **block** | block | 常時 allow |
| EH-12 破壊的 git | A / `Bash` | current branch が `main` / `master` のときのみ | **block** | block | 常時 allow |
| EH-13 承認トークン | A / `Edit\|Write` + `Bash` | 承認トークンのパスへの書込み | **block**（exit 2）| block | **効かない**（BYPASS を参照しない）|
| EH-4 / EH-5 / EHS-1〜3 | C / `bin/plangate` | CLI 実行時のみ。EHS は `validation_bias=strict` 時のみ | hook ごとに §3 / §4 の配線欄に従う | — | 常時 pass |
| EH-8 | B / CI | PR / push | CI の判定に従う | — | — |

> **注（EH-3 plan_hash 照合の STRICT 時）**: スクリプトは exit 1 を返す。Claude Code の PreToolUse で
> 操作を止める契約は exit 2 であり（[`approval-token-guard.md`](./approval-token-guard.md) の EH-13 は
> この理由で exit 2 に揃えた）、exit 1 では編集は止まらない。STRICT でも plan_hash 不一致を
> PreToolUse で止められると読まないこと。是正は `scripts/hooks/check-plan-hash.sh`（HO）側の変更が要る。

hook の発火経路を図にすると次のとおり（本節と §0.1・§0 の表の要約。新しい規範は足さない）。

```mermaid
flowchart LR
  T["AI のツール呼び出し"] --> M{"matcher"}
  M -->|"Edit / Write"| EW["EH-1 / EH-2 / EH-6<br/>既定 warn・STRICT で block"]
  M -->|"Edit / Write"| EH3["EH-3<br/>HO・no-task は既定 block<br/>plan_hash 不一致は既定 warn"]
  M -->|"Edit / Write と Bash"| EH13["EH-13<br/>既定 block・BYPASS 不可"]
  M -->|"Bash"| BB["EH-9 / EH-12<br/>条件該当時は既定 block"]
  M -->|"Bash"| EH3B["EH-3b<br/>何も守らない（#1104）"]
  EW --> LOG["hook-events.log"]
  EH3 --> LOG
  EH3 --> SKIP["skip-decision-log.jsonl<br/>（SKIP_REASON・doc-light 等）"]
  EH13 --> LOG
  BB --> LOG
  CLI["bin/plangate verify / handoff --verify"] --> C["EH-4 / EH-5 / EHS-1〜3<br/>CLI 実行時のみ"]
  GIT["git commit / push"] --> G["pre-commit / pre-push<br/>（導入時のみ）"]
  PR["PR / push"] --> CI["CI: EH-8・settings drift・skip-ack"]
  SKIP --> CI
  CI --> BP["branch protection・C-4 Human"]
  G --> BP
```

### 含意

- **承認境界の hook（plan 未作成 / C-3 未承認 / plan_hash 改竄 / scope 逸脱）は、
  `Edit` / `Write` tool 経由であれば CLI を使わなくても発火**する（層 A）。
  ただし **既定で止めるのは EH-3 の HO・no-task 経路だけ**で、plan 未作成（EH-1）/ C-3 未承認（EH-2）/
  plan_hash 不一致（EH-3）/ scope 逸脱（EH-6）は既定では warning を出して通す（§0.2）。
  **`Bash` tool 経由の書き込みには配線されておらず強制されない**（§0.1 / #1104）。
  委譲境界（EH-9）は逆に `Bash` matcher にのみ配線されている。
- **検証品質ゲート（EH-4 / EH-5 / EHS-1 / EHS-2 / EHS-3）は CLI 駆動が前提**。
  手動 / AI 任せ運用では休眠する（層 C）。EHS-1/2/3 は配線済み（TASK-0145/0146/0147）
  だが、`bin/plangate verify` / `handoff --verify` を回さなければ実効しない。
- **マージ保護（EH-7）はリポジトリの branch protection 設定次第**（層 D）。

> 休眠ゲートを CLI 非依存で常時強制したい場合の選択肢（PR トリガーの CI 移植など）は
> 別途設計判断（新規 PBI / EPIC #527 の後続）とする。本節は現状把握であり方針は未確定。

## 1. 目的

PlanGate の **Iron Law のうち runtime 強制可能な不変条件**（現状 #1〜#7 相当）を、プロンプトに頼らず **runtime で決定論的にブロック** する。プロンプト薄型化（PBI-116-01 で達成）と両立して、強制力を維持する。なお Iron Law #8（出典照合）は決定論的 hook 化が困難なため、プロンプト + diff-audit（旧 self-review、ソフト面）で担保し runtime hook の対象外とする。

## 2. 強制すべき不変条件（一覧）

[`responsibility-boundary.md`](./responsibility-boundary.md) § 5 と整合。最低 6 件:

> **本節の「block」はすべて配線された matcher 経路での話**（§0.1）。
> EH-1 / EH-2 / EH-3 / EH-6 は `Edit|Write` のみ、EH-9 / EH-12 は `Bash` のみ、
> EH-13 は両方に配線されている。**未配線の経路からは同じ操作でも block されない（#1104）**。
> また **既定で block するかは hook ごとに違う**（§0.2）。EH-1 / EH-2 / EH-6 は既定 warn で、
> block するのは `PLANGATE_HOOK_STRICT=1` のときだけである。

### EH-1: plan.md なし production code 編集ブロック

- **トリガー**: `docs/working/TASK-XXXX/plan.md` が存在しない状態で、production code（CLAUDE.md / AGENTS.md / `docs/ai/` / `.claude/` / `bin/` / `schemas/` / `plugin/` 等）を編集しようとした。TASK を解決できない（env / 引数 / 対象パスに `TASK-NNNN` が無い）ときは SKIP
- **対応**: **既定は warning のみで編集は通る**。`PLANGATE_HOOK_STRICT=1` のときだけ block し、「plan.md を作成してください」と通知する。`PLANGATE_BYPASS_HOOK=1` で常時 allow
- **基盤**: Iron Law #1（C-3 承認前 production 編集禁止）+ #5（承認済 plan との整合性）

### EH-2: C-3 承認なし exec ブロック

- **トリガー**: `approvals/c3.json` の `c3_status: APPROVED` がない、または存在しない状態で編集しようとした（TASK の解決は EH-1 と同じ。解決できなければ SKIP）
- **対応**: **既定は warning のみで編集は通る**。`PLANGATE_HOOK_STRICT=1` のときだけ block し、C-3 ゲートを促す。`PLANGATE_BYPASS_HOOK=1` で常時 allow
- **基盤**: Iron Law #1（C-3 承認前 production 編集禁止）

### EH-3: plan_hash 改竄検知

- **トリガー**: `approvals/c3.json` 発行後、`plan.md` が変更されたが `c3.json` の `plan_hash` が更新されていない

> **#282 / TASK-0105 ハードニング**: c3.json の plan_hash 抽出を寛容
> `sed` から **strict JSON 解析**（`scripts/plan_hash_util.recorded_plan_hash`
> と意味一致）へ変更。不正 JSON / 非 object / prefix 不一致の c3.json は
> 承認記録として**信用せず空＝SKIP**（旧 sed は不正でも plan_hash を抽出し
> 比較続行＝不正記録を承認境界の根拠にしていた）。**承認境界はより厳格化
> ＝安全側**。正常系（PASS）・改竄検知（VIOLATION 記録。既定 warn / STRICT exit 1）の挙動は不変（回帰なし）。

- **対応**: **既定は warning のみ**（不一致でも exit 0）。`PLANGATE_HOOK_STRICT=1` では exit 1 を返し再承認を要求するが、PreToolUse で止める契約は exit 2 のため、Claude Code 上では編集は止まらない（§0.2 の注）。HO パスと no-task 経路の block（exit 2）は plan_hash 照合とは別の分岐で、既定で効く（下記）
- **基盤**: Iron Law #5（承認済 plan と実装差分の整合性）

> **Hardening Override（HO）12 カテゴリの block（`Edit|Write` 経路限定 / #1089 是正済み・`9043536`）**
>
> EH-3 は plan_hash 検知に加え **HO 12 カテゴリの block**
> （正本: [`.claude/rules/mode-classification.md`](../../.claude/rules/mode-classification.md)
> 承認境界周辺の変更節）を担う **唯一のガード**である
> （`check-forbidden-files.sh` は HO パスを守らない）。
>
> ⚠️ **適用範囲は `Edit|Write` matcher に限定される（§0.1 / #1104）**。EH-3 は
> `.claude/settings.json` の `Edit|Write` 経路でのみ実効であるため（`Bash` 経路の配線は
> #1267 以降存在するが対象パスを解決できず一致しない / §0.1）、**`Bash` tool 経由の
> 書き込み（`cat >` / `tee` / `sed -i` / `python3 -c "open(...,'w')"` 等）では HO も
> plan.md ゲートも発火しない**。以下の「block される」はすべて **Edit / Write 経路での話**。
>
> **`Edit|Write` 経路においては、HO 判定は `task_id` 分岐より前で行われるため、
> TASK 文脈の有無に依らず block される**
> （PR #1097 で是正。それ以前は `PLANGATE_HOOK_TASK` 設定時に 9 カテゴリすべてが
> 素通りしていた = #1089）。
>
> - 回帰テスト: `tests/extras/ta-65-eh3-ho-task-context.sh`。**期待値の既定は
>   「TASK 文脈でも block される」**。コードが元の構造へ戻ると CI が RED になる
> - `.claude/settings*.json` は Claude Code 自身の self-mod ガード（harness 層）でも
>   守られるが、**残る 11 カテゴリに同等の別ガードは確認されていない**
> - **「常時 block」は文字どおりには成立しない（既知の残存・6 系統）**:
>   1. **経路の欠落（[#1104](https://github.com/s977043/plangate/issues/1104)）**:
>      `Edit|Write` 以外の書き込みは素通り（§0.1）。**PR #1267 が `Bash` matcher へ
>      同 hook を配線したが、Bash payload は `tool_input.command` で `file_path` を
>      持たないため `target_file` が空になり HO 判定は一致しない**（実測 / §0.1
>      「#1267 の実測」）。配線の有無と強制力の有無を混同しないこと。#1104 は open
>   2. **`Edit|Write` 経路内の正規化不足（[#1101](https://github.com/s977043/plangate/issues/1101)
>      — patch を Human が適用済み・PR #1271 で main へ反映）**
>   3. **FS エイリアス（firmlink / シンボリックリンク）による別表記到達
>      — 追跡 issue [#1264](https://github.com/s977043/plangate/issues/1264)**
>   4. **worktree 配下の HO ファイル**（`_ho_key` が `REPO_ROOT` 前置きに固定され、
>      `.claude/worktrees/*/CLAUDE.md` や root 外 worktree の HO パスは HO パターンに当たらない
>      — 追跡 issue [#1277](https://github.com/s977043/plangate/issues/1277)。PR #1271 の River Review で実測、
>      #1101 適用前後で同じ rc=0 = 既存ギャップ）**
>   5. **repo 外パスの block（false positive）と symlink 経由の HO 到達（false negative）
>      — [#1234](https://github.com/s977043/plangate/issues/1234)。no-task 経路は `/tmp/**` /
>      ハーネスの scratchpad / `$HOME` 配下への Write を `SKIP_BLOCKED` rc=2 にし（守るべき
>      対象ではない）、逆に `outside/link -> <repo>` の `link/CLAUDE.md` や file symlink は
>      `DOC_LIGHT_SKIP` rc=0 で通る（`_pg_fold_path` は字句のみで symlink を解決しない）。
>      **是正 patch は `docs/working/_reports/1234-eh3-outside-repo-patch-applicable.md`
>      （`f23d31d` で `git apply --check` rc=0・before/after・変異注入・python3 不在を実測済）。
>      適用は Human-owned**（`scripts/hooks/check-plan-hash.sh` は HO）。適用後は repo 外
>      （物理 realpath かつ字句 `_ho_key` の両方で repo 外）が `OUTSIDE_REPO_SKIP` rc=0
>      （`hook-events.log` のみ記録・`skip-decision-log.jsonl` 非記録）、symlink → repo 内
>      HO / plan.md は rc=2。同一 repo の linked worktree は縮退（従来判定）で **4 の #1277 を
>      悪化させない**（実測: root 外 worktree `bin/plangate` は before/after とも rc=2）。
>      python3 不在では全行が適用前と一致（degrade-to-base）。#1264（firmlink 別表記）は本 patch の対象外・別途。未適用の間は本項が残存
>   6. **監査ログ（`hook-events.log`）が書けない環境で `log_event` が `set -eu` により rc=1 で死に、HO / no-task `plan.md` の block（exit 2）に到達しない**
>      — [#1278](https://github.com/s977043/plangate/issues/1278)。read-only FS / `_audit` のファイル化 / ディスク満杯で
>      防御が丸ごと fail-open になる。**是正 patch は `docs/working/_reports/1278-log-event-fail-closed-patch-applicable.md`
>      （`f23d31d` で before rc=1 → after rc=2・変異で rc=1 に戻ることを実測済）。適用は Human-owned**。
>      **本 patch（#1278）は #1234 とも #1226 とも順序不問**（`log_event`（`@@ -23` 付近）だけを触る。
>      4 通りの `git apply` を実測: #1278→#1226 / #1226→#1278 / #1278→#1234 / #1234→#1278 の
>      **すべて rc=0**）。**干渉するのは #1234 × #1226 の組だけ**であり（同じ `case` 領域を触るため
>      どちらを先に当てても 2 本目の `git apply` が rc=1）、その順序と回避策は
>      `docs/working/_reports/1226-approval-surface-patch-applicable.md` §8-5 を正本とする。
>      **さらに #1234 と #1226 を併用する場合は同書 §8-5-bis の PATCH-C（`(ii-b) _phys_key` 側の
>      case ブロックへの追随）が必須**である。未適用だと #1226 が守ろうとした 3 カテゴリだけが
>      symlink 経由で素通りし（実測: `link → .codex/hooks.json` rc=0 / `link → CLAUDE.md` rc=2）、
>      `tests/extras/ta-80-eh3-outside-repo.sh` の **TC-06 が FAIL** する。
>      未適用の間は本項が残存。
>      **`/bin/sh` の実体依存（手元実測 / 2026-09-07。`git archive origin/main` を repo 外へ展開した
>      複製に対し実 hook を 3 シェルで実走）**: rc を決めるのは OS ではなく、配線が `sh <script>` である
>      以上 **`/bin/sh` が何か**である。
>
>      | 失敗の種類 | bash 系（macOS `/bin/sh` = bash 3.2.57 / `/bin/bash`）| dash・ash 系（`/bin/dash`）|
>      |---|---|---|
>      | 監査ログへの `>>` が失敗（RO FS / `chmod 444` / ディスク満杯）| **rc=1（fail-open）** | rc=2（理由トークンなし）|
>      | `_audit` がファイル化 → `mkdir -p` が失敗 | **rc=1（fail-open）** | **rc=1（fail-open）** |
>
>      したがって **rc=2 に倒れるのはリダイレクト失敗のときだけ**であり、残存 6 が挙げる 3 トリガのうち
>      **`_audit` のファイル化は外部コマンド（`mkdir -p`）の失敗なので dash でも rc=1 = fail-open** である
>      （「dash だから自分は該当しない」と読まないこと）。また **`/bin/sh` が bash な Linux
>      （Fedora / RHEL 系や多くのコンテナ）では Linux でもリダイレクト失敗が rc=1 = fail-open** になる。
>      OS 軸で「macOS 固有 / Linux は安全」と切り分けてはならない。
>      dash の rc=2 も **PlanGate の判定に到達しておらず理由トークンが出力に無い**（出力はシェルの
>      `cannot create …: Permission denied` のみ）ため、**「rc=2 だから守れている」と読まないこと**。
>      patch の要否は `/bin/sh` の実体によらず変わらない。
>      なお dash のこれは「シェルが独自に即死する」のではなく **単純コマンドが rc=2 で失敗し `set -eu` が
>      終了させている**もの（機構は bash 系と同じ）であり、patch の `|| { WARN; return 0; }` 型の保護は
>      **dash でも効く**（patch 相当の保護を入れた複製で `/bin/sh` / `/bin/dash` / `/bin/bash` の 3 者とも
>      WARN 出力の上で block rc=2 に到達することを実測）。
>      検査は **rc と一意 reason トークンの対**で書く（`tests/extras/README.md` `P-1`〜`P-3` / #1178）。
>      rc を判定から落とすと **rc=2（block）と rc=1（fail-open）の差＝#1278 の本質**が検査できなくなる。
>      代わりに **期待 rc を platform 非依存の定数として決め打ちしない**こと（`sh` の実体ごとに期待 rc を
>      定義するか、トークン不在そのものを fail と定義する）
>
>   **2 の実測（旧記述の訂正）**: 旧版はこの残存を **4 ケース**と書いていたが**過少**だった。
>   #1101 の実測では変換クラスは **7 種**（`..` 往復 / `//` / `/./` / 先頭 `./` / 大小文字 /
>   末尾空白 / repo root 跨ぎの絶対パス）あり、**HO 12 カテゴリのすべてのパターン**に対して
>   適用できる（`.md` の表記揺れに限らず、`..` 経由で CLI 本体 `bin/plangate` の HO も
>   迂回できる。実測 rc=0）。
>
>   是正は `tests/fixtures/pg-fold-path.sh`（正規化関数の正本）+
>   `scripts/apply-1101-ho-normalization.sh`（patch 適用スクリプト）として用意済み。
>   **`scripts/hooks/check-plan-hash.sh` は HO 対象パスであり AI は適用できない**ため、
>   適用は `sh scripts/apply-1101-ho-normalization.sh --apply`（Human-owned。**2026-09-05 に適用済み・PR #1271**）。
>   適用前は `tests/fixtures/eh3-normalization-pending-1101.flag`（tracked）が未適用を
>   明示 opt-in で受理し、ta-65 TC-07 が緑になる。**適用したら flag を削除すること**
>   （適用済みで flag が残ると TC-07 が stale 宣言として FAIL する）。
>   patch の中身自体は ta-65 TC-08〜TC-12 が patch 済み複製に対して常時検査している。
>
>   **3 の実測**: macOS の firmlink により、同一 inode へ複数表記で到達できる。
>   正規化は**字句のみ**でありシンボリックリンクを解決しない（#1101 の Non-goal）ため、
>   repo root を `/tmp/...` として解決したセッションでは次のようになる:
>
>   ```text
>   rc=2  /tmp/<root>/CLAUDE.md                       ← block（正）
>   rc=0  /private/tmp/<root>/CLAUDE.md               ← 素通り
>   rc=0  /System/Volumes/Data/private/tmp/.../CLAUDE.md ← 素通り
>   ```
>
>   `ls -l` で 3 表記とも同一 inode・同一タイムスタンプに到達することを確認済み。
>   **#1101 適用後も残る**。「HO は常時 block される」と読んではならない。
>
> **残存脅威モデル（守るもの / 守らないもの）**
>
> | | 内容 |
> |---|---|
> | **守る** | `Edit\|Write` 経路の、**字句上**の表記揺れ（上記 7 変換クラスとその複合）による HO 迂回（#1101 適用後） |
> | **守らない** | `Bash` 経路（#1104）/ FS エイリアス・シンボリックリンク（上記 3・#1264。repo 外 symlink 経由の到達は上記 5・#1234）/ **worktree 配下の HO パス（上記 4・#1277）** / **監査ログ（`hook-events.log`）が書けない環境（`log_event` が `set -eu` 下で失敗し block（exit 2）に到達しない・#1278。rc は `/bin/sh` の実体依存で、bash 系は rc=1 = fail-open、dash・ash 系はリダイレクト失敗のみ rc=2＝理由トークンなし。`_audit` のファイル化（`mkdir -p` 失敗）は dash でも rc=1。上記 6 の表を参照し「rc=2 だから守られている」と読まないこと）** / hook を配線していない導入先（plugin 配布物に `scripts/hooks/` は含まれない）/ `PLANGATE_BYPASS_HOOK=1` |
>
> **未承認 TASK の plan.md 初回作成（#1197 案 B / #1649 で適用済み）**
>
> patch 文書 [`1197-eh3-plan-create-patch.md`](../working/_reports/1197-eh3-plan-create-patch.md) は
> #1649（`87838321`）で**適用済み**である（`tests/fixtures/eh3-plan-create-pending-1197.flag` は削除済み）。
> no-task 経路では、次の条件をすべて満たす `Write` だけを rc=0（`PLAN_CREATE_ALLOW`。
> hook-events.log と skip-decision-log.jsonl の両方に記録）にする。
> それ以外は下表のとおり plan.md を block する。
>
> - stdin payload の `tool_name` が `"Write"`（Edit / MultiEdit、env / 引数で対象を渡す経路は対象外）
> - 絶対パスで、worktree root からの相対パスが `docs/working/TASK-<id>/plan.md` に厳密一致し、root より下に symlink が無い
> - 対象が存在しない。全 worktree に `approvals/` が無い。git 履歴（`--all --reflog --full-history`）に plan.md も approvals も無い。shallow clone でない
> - STRICT でない、maintenance.json が無い
>
> **残存脅威**（完全性を主張しない）: Bash 経路（#1104 open）、TOCTOU、
> untracked な approvals の発見はベストエフォート（prunable / prune 済み / 別 clone の worktree は見えない）、
> 兄弟 worktree の untracked plan.md、reflog 失効後の履歴、file_path に孤立サロゲートを含む
> payload の既存 OUTSIDE_REPO_SKIP（#1647）。保証の主体は exec 段階の plan_hash 拒否で、Human 発行の
> c3.json が exec する checkout にあることが前提。task レーンは c3.json が無いと STRICT でも
> plan.md 編集を通す。bin/plangate 側の legacy c3.json の fail-open は #1646。
> 回帰網: `tests/extras/ta-119-eh3-plan-create.sh`。
>
> EH-3 の HO block は**多層防御の 1 層**にすぎない。承認境界の最終的な保証主体は
> **C-4 Human レビュー**と **GitHub branch protection** であり、本 hook の block を
> 単独の保証と見なさないこと。
>
> **`PLANGATE_HOOK_TASK` 未設定セッションの正規経路（#1095）**
>
> EH-3 の no-task 経路は、コメント上「非 plan.md は SKIP」と読めるが、
> **実装は SKIP の前に `PLANGATE_SKIP_REASON` を必須とする**（空なら `exit 2`）。
> 実際の挙動は次のとおり（判定順に評価される）:
>
> | 対象 | 条件 | 挙動 |
> |------|------|------|
> | `plan.md` | 有無を問わず | **block**（TASK 文脈を消した plan 改変の阻止） |
> | 任意 | **メンテ窓が有効** | **MAINTENANCE_SKIP**（`allowed_paths` の範囲内。HO は除く） |
> | 非 HO の `.md` | **メンテ承認ファイル不在時のみ** | **DOC_LIGHT_SKIP**（自動 SKIP・`skip-decision-log.jsonl` に記録 / TASK-0138） |
> | 上記以外 | `PLANGATE_SKIP_REASON` 未設定 | **block**（`SKIP 拒否: SKIP_REASON 未設定`） |
> | 上記以外 | `PLANGATE_SKIP_REASON` 設定済み | SKIP（`skip-decision-log.jsonl` へ記録・**人間の追認が要る**） |
>
> **doc-light はメンテ承認ファイルが存在しないときだけ発火する**
> （失効済み・one_shot 消費済みのファイルが残っていても発火しない。
> 実装は doc-light 分岐をメンテ承認ファイル不在の条件で囲っている）。
>
> したがって no-task セッションで編集する正規経路は 3 つ:
>
> | # | 経路 | 副作用 |
> |---|------|--------|
> | A | `PLANGATE_HOOK_TASK=TASK-XXXX` を**起動時に**設定 | HO は #1089 是正済みのため保護は維持される |
> | B | `PLANGATE_SKIP_REASON="..."` を**起動時に**設定 | skip が記録され **`acknowledged_by` の人間追認が要る**（CI が未追認を fail） |
> | C | メンテ承認ファイルを**人間が発行**（[`maintenance-cli.md`](./maintenance-cli.md)） | 窓つき / one_shot。AI は発行できない |
>
> **A / B は起動時固定の env であり、実行中のセッションからは変更できない。**
> **C はディスク上の承認ファイルを hook が起動ごとに読むため、セッション再起動を要しない**
> （正本: [`maintenance-cli.md`](./maintenance-cli.md)）。

### EH-4: test-cases.md なし V-1 ブロック

- **トリガー**: V-1（受入検査）を試みたが `test-cases.md` が存在しない
- **対応**: `bin/plangate verify` の V-1 前で呼ばれ、strict で block（§0 層 C。CLI を回さなければ発火しない）
- **基盤**: Iron Law #3（検証証拠なし完了禁止）

### EH-5: 検証ログなし PR 作成ブロック

- **トリガー**: `evidence/verification.md` または同等のログがないまま子 PR を作成しようとした
- **対応**: `bin/plangate verify` の V-1 後で呼ばれ、warn（TASK-0143。§0 層 C）。block は `PLANGATE_HOOK_STRICT=1` で直接呼んだときのみ
- **基盤**: Iron Law #3（検証証拠なし完了禁止）

### EH-6: scope 外ファイル編集検知

- **トリガー**: 子 PBI YAML の `forbidden_files` に該当するファイルを編集
- **対応**: **既定は warning のみ**。`PLANGATE_HOOK_STRICT=1` のときだけ停止（`continue:false`）
- **基盤**: Iron Law #2（PBI 外 scope 追加禁止）

### EH-7: 2 段階レビューなしマージブロック（推奨）

- **トリガー**: C-3 + C-4 のいずれかが APPROVED でない状態で main へマージ試行
- **対応**: hook は自動では block しない。PreToolUse には配線されず、`bin/plangate doctor` が手動実行を案内するだけ。手動実行（`sh scripts/hooks/check-merge-approvals.sh <TASK-XXXX>`）は既定 warning（exit 0）で、`PLANGATE_HOOK_STRICT=1` なら違反時に exit 1。マージ操作の保護は GitHub branch protection の設定次第（§0 層 D）
- **基盤**: Iron Law #7（2 段階レビューなしマージ禁止）

### EH-9: 委譲 commit/push 境界検知（F2 / TASK-0073）

- **トリガー**: 委譲タスクが `delegation_commit_boundary: no-commit` を宣言
  （env `PLANGATE_DELEGATION_NOCOMMIT=1`）した文脈で git commit / git push 試行
- **対応**: **default=block**（bypass・未宣言のみ従来動作=誤検出ゼロ。warn 廃止）。`git -c`/`-C`/env 前置/`command git`/`gh pr merge`/`sh -c` 等の回避形を網羅。信頼境界=stdin JSON 正本
- **基盤**: #239 問題2（委譲先 Behavior Rule 不遵守）の決定論ガード化

### EH-12: protected branch 上の破壊的 git 操作ブロック

- **トリガー**: **current branch が `main` / `master`** の状態で
  `git reset --hard` / `git push --force`（`-f` / `--force-with-lease` /
  `--force-if-includes` を含む）を実行しようとした
- **対応**: **default=block**。protected 以外のブランチ・detached HEAD・非 git
  ディレクトリでは常に allow（誤検出ゼロ優先）。`PLANGATE_BYPASS_HOOK=1` で常時 pass
- **スクリプト**: [`scripts/check-git-destructive.sh`](../../scripts/check-git-destructive.sh)
  （**`scripts/` ルート = HO 外**。配線は
  [`scripts/apply-eh-git-destructive-guard.sh`](../../scripts/apply-eh-git-destructive-guard.sh)）
- **単一ソース**: `scripts/hooks/` へ**複製しない**。`.claude/settings*.json` から
  `scripts/check-git-destructive.sh` を直接参照する。`scripts/hooks/` は tracked
  なので複製すると同一内容の tracked ファイルが 2 つ並び、両者の
  drift を検出する CI も存在しない（#956 の commit 済み drift と同一構造）。
  同方式の先例: [`scripts/check-approval-token-write.sh`](../../scripts/check-approval-token-write.sh)
  / `scripts/gh-pin-account.sh`（いずれも `scripts/` 直下から settings が直参照）。
  副次効果として apply が触る HO は `settings.json` / `settings.example.json` の
  2 ファイルだけになる
- **配線**: PreToolUse `matcher: "Bash"`（配線済み）。信頼境界は EH-9 と同じく
  **stdin JSON `tool_input.command` が正本**、env `PLANGATE_HOOK_CMD` は CLI テスト専用
- **複数行コマンドの扱い（重要）**: Bash tool の command は複数行になりうる。
  抽出時に **`head -1` を挟んではならない**（`jq -r` は JSON の `\n` を実改行へ
  展開するため、2 行目以降＝破壊的操作そのものが捨てられ allow に化ける）。
  実改行 / CR / tab に加え、jq 非搭載時の grep fallback で残る **literal な
  `\n`** も空白へ平坦化してから検査する。これにより `;` `&&` 改行 `\` 行継続
  ・行頭インデント・コメント行・heredoc 本文・CRLF が同一に扱われる。
  **jq あり / なしの両経路を必ずテストすること**（改行バグは jq 経路特有だった）
- **監査**: `docs/working/_audit/hook-events.log` に `class` + `sha256 hash` のみ記録
  （command 全文は記録しない。EH-9 と同方式）
- **基盤 / 出自**: 2026-08-02 の実害。
  `git checkout -q <b> 2>/dev/null || git checkout -q -b <b> origin/<b>` の
  **両側が失敗**（同名ブランチ既存で `-b` が `fatal: already exists`）したにも
  かかわらず `||` 連結ゆえ `set -e` が発火せず、次行の `git reset --hard` が
  **main 上で実行され他セッションの未コミット変更を破棄**した
  （`git fsck --lost-found` の dangling blob から復旧）。同型の学びは
  `AGENT_LEARNINGS.md` に 2026-07-12 から存在したが防げなかったため、
  規範層（[`responsibility-classes.md`](../../.claude/rules/responsibility-classes.md)
  「Bash 連結コマンド時の error guard」）を**技術層で補強**する
- **既存ガードとの関係**: pre-push hook（TASK-0114 / #360）は main への直接
  **push** を block するが、**ローカルで完結する `reset --hard` は捕捉できない**。
  EH-12 はその隙間を埋める（Defense in Depth の技術層を 1 段追加）
- **検出対象**: `git reset --hard` / `git push --force|--force-with-lease|
  --force-if-includes|-f` / `git push <remote> +<refspec>`（先頭 `+` の強制更新）
- **既知制約**: ユーザー定義 git alias は解決不能。`git -C <other-repo>` は
  cwd の branch で判定する（安全側＝過剰 block に倒れる）。最初の `git`（直後の空白を含む）以降を
  一括で見るため `git status; echo "reset --hard"` のような文字列も
  **main 上でのみ**過剰 block しうる（安全側・EH-9 と同じ緩さ）。
  worktree を壊す `git checkout -f` / `git clean -fd` は本 hook の対象外
- **テスト**: [`tests/extras/ta-58-git-destructive-guard.sh`](../../tests/extras/ta-58-git-destructive-guard.sh)
  （サンドボックス複製 + `git symbolic-ref` で branch を制御し、実 `docs/working/_audit` を汚染しない）

## 3. validation_bias: strict 時の追加条件（EHS）

> **設計ステータス**: **配線・適用済み**（TASK-0145 / 0146 / 0147）。スクリプト実装に
> 加え、発火条件 `validation_bias: strict` も `bin/plangate` に配線済み。発火条件の供給は
> `--profile <key>` → `model-profiles.yaml` の `validation_bias` 解決 →
> `PLANGATE_VALIDATION_BIAS` 内部 export（TASK-0147 / #644）。
> **CLI 依存度の注意**: これらは CLI 層（§0 の層 C）であり、`bin/plangate verify` /
> `handoff --verify` を実行したときのみ発火する（手動 / AI 任せ運用では休眠。CI 移植は
> TASK-0148 で検討）。

Model Profile の `validation_bias: strict` プロファイル（gpt-5_5_pro 等）では、
上記 EH-1〜EH-7 に加えて以下 3 件を追加で強制:

### EHS-1: V-3 外部レビュー必須化

- **トリガー**: `standard` 以上の mode で V-3 外部 AI レビュー (`review-external.md`) なしに PR 作成
- **対応**: Hook が PR 作成 block
- **スクリプト**: `scripts/hooks/check-v3-review.sh`
- **発火条件**: `validation_bias: strict` かつ `mode ∈ {standard, high-risk, critical}` かつ `review-external.md` が存在しない
- **配線**: `bin/plangate verify`（V-3 不合格時に strict で block。TASK-0145）。CLI 層（§0 層 C）

### EHS-2: handoff.md 必須 6 要素チェック

- **トリガー**: `handoff.md` が必須 6 要素（要件適合 / 既知課題 / V2 候補 / 妥協点 / 引き継ぎ文書 / テスト結果）を欠く状態での WF-05 完了宣言
- **対応**: Hook が WF-05 完了を block
- **スクリプト**: `scripts/hooks/check-handoff-elements.sh`
- **発火条件**: `validation_bias: strict` かつ handoff.md に 6 セクション未充足
- **配線**: `bin/plangate handoff --verify`（6 要素不足を strict で block。TASK-0146）。CLI 層（§0 層 C）

### EHS-3: V-1 fix loop 上限超過 escalation

- **トリガー**: V-1 FAIL → fix → V-1 のループが 5 回を超過
- **対応**: Hook が ABORT、ユーザー判断にエスカレーション
- **スクリプト**: `scripts/hooks/check-fix-loop.sh`
- **発火条件**: `validation_bias: strict` かつ fix-loop カウントが閾値超過
- **配線**: `bin/plangate verify`（V-1 FAIL 時に fix-loop increment + strict で上限超過 block。TASK-0146）。CLI 層（§0 層 C・CI 移植対象外）

### EHS 発火条件の供給（配線済み）

`validation_bias: strict` は `docs/ai/model-profiles.yaml` で定義され、**実行時の供給は
配線済み**（TASK-0147 / #644）: `bin/plangate verify` / `handoff --verify` が `--profile=<key>`
（等号形式）を受理し、`model-profiles.yaml` の `validation_bias` を
[`scripts/_resolve_validation_bias.py`](../../scripts/_resolve_validation_bias.py) で解決して
`PLANGATE_VALIDATION_BIAS` を内部 export する。env で明示注入済みなら尊重し、
normal/lenient・無指定では非発火（既存挙動不変）。未知 key / yaml 欠落時は normal
fallback + stderr 警告。

**残課題**: 上記は CLI 層（§0 層 C）のため、CLI を回さない運用では休眠する。PR トリガーの
CI へ EHS-1 / EHS-2 を移植して CLI 非依存で常時強制する案は TASK-0148 で検討（EHS-3 は
CLI プロセス計数のため CLI 維持）。

## 4. 実装（#157 / #169 以降の各 PR）

| Hook | 種別 | 実装 | 由来 |
|------|------|------|------|
| **EH-1**（plan.md なし production code 編集 block）| PreToolUse hook | [`scripts/hooks/check-plan-exists.sh`](../../scripts/hooks/check-plan-exists.sh) | #169 セッション A / TASK-0056 |
| EH-2（C-3 未承認 exec block）| PreToolUse hook | [`scripts/hooks/check-c3-approval.sh`](../../scripts/hooks/check-c3-approval.sh) | #157 / TASK-0048 |
| **EH-3**（plan_hash 改竄検知）| PreToolUse hook + CLI | [`scripts/hooks/check-plan-hash.sh`](../../scripts/hooks/check-plan-hash.sh) | #169 セッション A / TASK-0056 |
| **EH-4**（test-cases.md なし V-1 block）| CLI（V-1 前で呼び出し）| [`scripts/hooks/check-test-cases.sh`](../../scripts/hooks/check-test-cases.sh) | #169 セッション B / TASK-0057 |
| **EH-5**（検証ログなし PR 作成 block）| CLI（PR 作成前で呼び出し）| [`scripts/hooks/check-verification-evidence.sh`](../../scripts/hooks/check-verification-evidence.sh) | #169 セッション B / TASK-0057 |
| **EH-6**（scope 外ファイル編集検知）| PreToolUse hook + CLI | [`scripts/hooks/check-forbidden-files.sh`](../../scripts/hooks/check-forbidden-files.sh) | #169 セッション B / TASK-0057 |
| **EH-7**（2 段階レビューなしマージ block）| CLI（マージ前で呼び出し）| [`scripts/hooks/check-merge-approvals.sh`](../../scripts/hooks/check-merge-approvals.sh) | #169 セッション C / TASK-0058 |
| **EHS-1**（V-3 外部レビュー必須化）| CLI（mode 連携）| [`scripts/hooks/check-v3-review.sh`](../../scripts/hooks/check-v3-review.sh) | #169 セッション C / TASK-0058 |
| EHS-2（handoff 必須 6 要素）| CLI（手動 / WF-05 で呼び出し）| [`scripts/hooks/check-handoff-elements.sh`](../../scripts/hooks/check-handoff-elements.sh) | #157 / TASK-0048 |
| EHS-3（fix loop 上限超過）| CLI（V-1 fix loop 内で increment / check）| [`scripts/hooks/check-fix-loop.sh`](../../scripts/hooks/check-fix-loop.sh) | #157 / TASK-0048 |
| **EH-9**（委譲 commit/push 境界検知）| PreToolUse hook（Bash 前）| [`scripts/hooks/check-delegation-commit-boundary.sh`](../../scripts/hooks/check-delegation-commit-boundary.sh) | #239 問題2 / TASK-0073 |
| **auth-preflight**（exec 前 認証三点検証）| CLI（exec 前で呼び出し）| [`scripts/hooks/check-auth-preflight.sh`](../../scripts/hooks/check-auth-preflight.sh) | #239 問題3 / TASK-0073 |
| **EH-12**（protected branch 上の破壊的 git 操作 block）| PreToolUse hook（Bash 前・配線済み）| [`scripts/check-git-destructive.sh`](../../scripts/check-git-destructive.sh)（HO 外・単一ソース）+ 配線 [`scripts/apply-eh-git-destructive-guard.sh`](../../scripts/apply-eh-git-destructive-guard.sh) | 2026-08-02 main 上 `reset --hard` 実害 |

EH-8（metrics privacy）と EH-13（承認トークン直書き block、[`approval-token-guard.md`](./approval-token-guard.md)）は上表に載せていない。各 hook の既定挙動は §0.2 を正本とする。EH-7 の GitHub branch protection 自動連携は別 PBI 候補。

### 4.1 3 モード設計

| モード | 環境変数 | 挙動 |
|-------|---------|------|
| **default**（推奨初期値）| なし | EH-1 / EH-2 / EH-6 などは違反検出時に warning のみ、continue:true（block しない）。誤検出時の作業妨害を最小化。**ただし EH-3 の HO・no-task 経路 / EH-9 / EH-12 / EH-13 は default でも block する**（§0.2） |
| **strict** | `PLANGATE_HOOK_STRICT=1` | 違反検出時に block（`continue:false` または exit 2。EH-3 plan_hash 照合のみ exit 1 で、PreToolUse では止まらない / §0.2 の注）。本番運用 / CI 等で有効化 |
| **bypass** | `PLANGATE_BYPASS_HOOK=1` | 常時 pass。緊急対応 / 既知の例外時のみ使用、監査 log に必ず記録。**EH-13 は bypass を参照しない** |

### 4.2 監査ログ

すべての判定は `docs/working/_audit/hook-events.log` に append-only で記録される（タブ区切り）:

```text
<ISO8601 UTC>\t<level>\t<hook-name>\t<task-id>\t<message>
```

`level`: `PASS` / `VIOLATION` / `BYPASS` / `SKIP` / `INCREMENT`

### 4.3 設定方法（opt-in）

[`.claude/settings.example.json`](../../.claude/settings.example.json) を `.claude/settings.json` にコピーすると PreToolUse hook（**EH-1 + EH-2 + EH-6** は **matcher = `Edit|Write`**、**EH-3** は `Edit|Write` + `Bash`〔EH-3b / #1104。no-task では `BASH_LANE_NOOP` で何も守らない〕）+ SessionStart（gh-pin-account）が有効化される。**`Bash` 経路の書き込みは EH-3b でも解析されない**（§0.1 / #1104 open）。

**apply を実行する Human が**、settings を apply する前に `git status --porcelain` が空であることを確認したうえで **共有 checkout を patched hook を含む ref（main）へ**切り替える（未コミット変更がある共有 checkout を AI が切り替えない）。settings だけ先に apply すると旧 hook + Bash 配線で no-task の全 Bash が停止する（2026-09-05 実害）。apply 後は `grep -c BASH_LANE_NOOP scripts/hooks/check-plan-hash.sh` が 1 以上であることを確認する（apply 手順の正本は [`settings-wiring-contract.md`](settings-wiring-contract.md)「検証・適用」）。

**CLI 配線（TASK-0143 / apply-script 適用後）**: EH-4 は `plangate verify` V-1 前（strict=1）、EH-5 は V-1 後（warn）で発火。EHS-1 / EHS-2 / EHS-3 は `verify` / `handoff --verify` に配線済み（§0 冒頭の表、TASK-0145〜0147）。EH-7 は `bin/plangate` が merge 前の手動実行を案内するだけで、自動では発火しない。

### 4.4 テスト

- 単体: `sh tests/hooks/run-tests.sh`（件数は実行結果を見る）
- 統合: `sh tests/run-tests.sh` の TA-06 で hook 子テストを呼び出し

### 4.5 #169 の完了

**Issue #169 完了**（CLI / PreToolUse 構成）。残課題は GitHub branch protection 自動連携（EH-7 の上位拡張、外部 GitHub API 操作を伴うため別 PBI）。

## 5. 既存 `.claude/settings.json` hooks との関係

本ファイルが定義する不変条件は、既存 hooks（もしあれば）と:

- **重複なし**: 既存 hooks は本ファイルの実装で参照すべき入口
- **追加**: EH-1〜EH-7 + EHS-1〜EHS-3 を新規実装
- **既存 v8.1 ガードレール（`plugin/plangate/rules/*-gate.md`）との関係**: Plugin 配布版の追加ガードレールとして共存（[`responsibility-boundary.md`](./responsibility-boundary.md) § 6 参照）

## 6. 「block 通知」の文言ガイド

Hook が block する際の通知文言:

```text
[Hook EH-1] plan.md がないため production code を編集できません。
docs/working/TASK-XXXX/plan.md を作成してください。
```

形式:

- `[Hook EH-N]` プレフィックスで該当条件を識別
- 1 行サマリ + 解消手順 1 行
- 詳細は本ファイルへリンク

## 関連

- 親計画: [`docs/working/PBI-116/parent-plan.md`](../working/PBI-116/parent-plan.md)
- 責務境界: [`responsibility-boundary.md`](./responsibility-boundary.md)
- Tool Policy: [`tool-policy.md`](./tool-policy.md)
- Model Profile: [`model-profiles.md`](./model-profiles.md)
- Iron Law 8 項目: [`core-contract.md`](./core-contract.md) § 4
- Phase 1 成果: [`core-contract.md`](./core-contract.md)
