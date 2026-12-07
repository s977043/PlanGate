# TASK-1682 Implementation Plan

> Issue: #1682 / Parent: #1383
> 測定基準: `origin/main` = `b2f63fa0`（2026-12-07）。本 plan は承認・実行許可ではない。C-3 は Human が行う。
> 範囲: Human 決定 D-006（P1 = 縦切り）/ D-007（Q-7 案 A: 上流 clone で試す。Plugin 配布は P2 以降）で 2026-12-07 に全面改訂。旧範囲（Plugin 配布・4 ファイル）の C-2 指摘は review-external.md「範囲変更後の再振り分け」で P2 へ繰り延べた。

## Goal

上流リポジトリを clone した利用者が、ai-loop v2 の **Verify FAIL → Repair → Verify PASS** が 1 本通る経路（と、進捗が無いときの安全停止）をコマンド 1 つで実行し、出たイベント列を見て `feedback` ラベル付き issue で意見を返せるようにする。暫定 runtime を使う部分は「非正式（non-authoritative）」と明示する。

## Context

- 実行計画「2026-12-02 更新」節の P1。P1 の目的は v2 のイベント粒度・停止理由について利用者のフィードバックを得ること
- 旧設計（Plugin 配布）は C-2 R1〜R3 で毎ラウンド新しい回避クラスが出て未収束（Replan Trigger 発火）。原因は配布経路の多層で、P1 の目的には不要（D-007）

## 依存 issue の実測（2026-12-07、`gh issue list` / origin/main `b2f63fa0`）

| issue | 内容 | 状態 | P1 縦切りへの影響 |
|---|---|---|---|
| #1391 | RunEvent spine / RunEvidence projection | OPEN | main に `run_event.py` / `run_evidence.py` が既にある（暫定）。縦切りはこれを使う |
| #1392 | RunState CAS（Draft #1672） | OPEN | main の `run_state.py`（`DurableRunStore`）が暫定で動く。merge 待ち不要 |
| #1393 | Verification / Failure / Decision core | OPEN | main の `decision_core.py`（`decide` / `assess_progress`）が暫定で動く |
| #1395 | owner-backed Delivery E2E（TA-87 実走） | OPEN | main の `delivery_runtime.py` は「暫定 / fixture-only / 移行予定（#1395 で #1392・#1393 へ移す）」（実行計画 `ailoop-v2-delivery-critical-path` :403） |
| #1383 | Delivery E2E Gate（親） | OPEN | — |

**実走で確認した事実**（主管、一時ディレクトリのみ使用、`python3 -I -B`、Python 3.14.7）:

- `delivery_runtime.run_spec_fixture` に `tests/fixtures/ai-loop-v2/delivery/repair-convergence.json` を渡すと、`deterministic.tests=fail` → `decision action=repair` → `artifact_changed` → `deterministic.tests=pass` → `decision outcome=MERGE_READY`、投影 `evidence_status=ready`（11 イベント）
- `no-progress-stop.json` では 2 回目の失敗後に `progress_assessed` → `outcome=HUMAN_ESCALATED stop_reasons=[NO_PROGRESS]`、投影 `terminal_unready`
- `scripts/ai-loop-v2/__pycache__/` は `.gitignore` の対象外（`git check-ignore` rc=1）。`-B` 無しで実行すると clone に未追跡ファイルが残る

**結論**: 依存 issue はすべて未完了だが、**main の暫定実装だけで縦切りは組める**（merge 待ち不要）。制約は次の 2 点で、どちらも「非正式」表示と Q-8 で扱う。

1. 暫定 runtime は `authoritative: false` の spec fixture（記録済みのシナリオ）しか受け付けない。利用者自身のリポジトリ・タスクでは回せない。試せるのは「同梱シナリオの実行」と「fixture の写しを書き換えた変種の実行」まで
2. #1395 で delivery が #1392 / #1393 の API へ移ると、`run_spec_fixture` の呼び方が変わりうる。TA-121（下記）が CI で壊れて検出する

## Scope

### In Scope（exec で作るもの。すべて非 HO）

1. `scripts/ai-loop-v2-preview/try_delivery.py`（新規）: 同梱 2 シナリオ（または `--fixture <path>` で指定した写し）を一時ディレクトリで実行し、イベント列・最終判定・投影を表示する。冒頭と末尾に `NON-AUTHORITATIVE PREVIEW（非正式）` を出す。既定 2 シナリオの outcome が期待と違えば非ゼロ終了。`scripts/ai-loop-v2/` は import するだけで変更しない
2. `docs/ai/ai-loop-v2/preview-try.md`（新規）: 試す手順（clone からの実行例と期待出力）、成功確認、やめ方、意見の出し方、非正式の範囲、既知の制約
3. `.github/ISSUE_TEMPLATE/ai-loop-v2-preview-feedback.yml`（新規）: `labels: [feedback, ai-loop]`。指標用の入力欄を持つ（下記「成果の指標」）
4. `docs/ai/ai-loop-v2/README.md`: preview-try.md への 1 行リンク
5. `tests/extras/ta-121-ai-loop-v2-preview-try.sh`（新規）: 手順書の期待出力と実際の出力の一致、生成物ゼロ、改変 fixture での非ゼロ終了を検査

### Out of Scope

- Plugin 配布（sync / CI / installer / Codex / openai.yaml）。P2 以降（D-007）
- `scripts/ai-loop-v2/` の変更、#1391〜#1395 の実装
- 利用者自身のリポジトリで回す経路（暫定 runtime が対応しない。Q-8）
- HO パスの編集、tag / Release

## Global Constraints

- HO パス・`scripts/ai-loop-v2/` は編集しない
- 承認境界（C-3 / C-4 / HO / merge・tag・Release の名指し承認）を緩めない
- 試用は clone に生成物を残さない（一時ディレクトリ + `-B`）。正式版の主張をしない

## 利用者が試す手順（preview-try.md の骨子。期待出力は実走値）

```sh
git clone https://github.com/s977043/plangate.git
cd plangate
python3 -I -B scripts/ai-loop-v2-preview/try_delivery.py
```

期待出力（抜粋。1 行目と末尾に非正式の表示）:

```text
NON-AUTHORITATIVE PREVIEW（非正式）: ai-loop v2 暫定 runtime / fixture 専用
[repair-convergence]
 4 verification_recorded deterministic.tests=fail
 7 decision_made action=repair outcome=None
 9 verification_recorded deterministic.tests=pass
11 decision_made action=stop outcome=MERGE_READY
 => outcome=MERGE_READY evidence_status=ready
[no-progress-stop]
11 decision_made action=stop outcome=HUMAN_ESCALATED stop=['NO_PROGRESS']
 => outcome=HUMAN_ESCALATED evidence_status=terminal_unready
RESULT: OK (2/2 scenarios matched)
```

- **成功確認**: 終了コード 0、最終行が `RESULT: OK (2/2 scenarios matched)`、実行後に `git status --porcelain` が空
- **変種を試す**: `cp tests/fixtures/ai-loop-v2/delivery/repair-convergence.json /tmp/my.json` を書き換え、`--fixture /tmp/my.json` で実行（既定シナリオ以外は期待値照合をせず、イベント列だけを表示）
- **やめ方**: 何もインストールしないので、clone したディレクトリを削除するだけ。clone を残す場合も `git status --porcelain` が空なら痕跡なし
- **意見の出し方**: 手順書と出力末尾に、テンプレート `ai-loop-v2-preview-feedback.yml` の絶対 URL（`https://github.com/s977043/plangate/issues/new?template=ai-loop-v2-preview-feedback.yml`）を表示する。テンプレートは既定ブランチへ merge 後に初めて開ける（R-024）

## 成果の指標（north-star §18 から選定）

| 指標（§18） | P1 での測り方 | 取得元 |
|---|---|---|
| Time to Learning | clone 開始から「期待出力を得てイベント列の意味を説明できた」までの分数（自己申告） | feedback テンプレートの数値欄 |
| avoidable confirmation / recovery burden | 試用中に手順外の確認（コードを読む・質問する・やり直す）が要った回数と箇所 | 同テンプレートの数値欄 + 自由記述 |
| repair rounds / no-progress の読み取り | 利用者が出力から repair 回数と停止理由を正しく読み取れたか（設問: 「repair は何回か」「なぜ止まったか」） | 同テンプレートの選択式設問。正答率で集計 |

集計: `gh issue list --label feedback --label ai-loop --search "ai-loop-v2-preview in:title" --state all --json number,body` を P1 の振り返りで集計する。目標値は置かない（初回はベースライン取得）。

## Work Breakdown

| Step | 内容 | Output | Owner | Risk | 🚩 |
|---|---|---|---|---|---|
| 1 | try_delivery.py（RED: TA-121 を先に書く） | ta-121 / try_delivery.py | agent | 中 | TA-121 が変更前に FAIL、変更後に PASS |
| 2 | preview-try.md と README リンク | docs 2 件 | agent | 低 | 手順書の期待出力 = TA-121 の照合対象 |
| 3 | feedback テンプレート | yml 1 件 | agent | 低 | `labels` の 2 ラベルが実在 |
| 4 | L-0 / V-1 / V-3 | 検証ログ | agent | 低 | CI と同じ経路（`tests/run-tests.sh`）で PASS |

## Files / Components to Touch

| ファイル | 種別 | HO |
|---|---|---|
| `scripts/ai-loop-v2-preview/try_delivery.py` | 新規 | 非 HO |
| `docs/ai/ai-loop-v2/preview-try.md` | 新規 | 非 HO |
| `docs/ai/ai-loop-v2/README.md` | 1 行追加 | 非 HO |
| `.github/ISSUE_TEMPLATE/ai-loop-v2-preview-feedback.yml` | 新規 | 非 HO（HO は `.github/workflows/` のみ） |
| `tests/extras/ta-121-ai-loop-v2-preview-try.sh` | 新規 | 非 HO |

`ho-patch-sync-paths.md`（旧範囲の HO 差分案）は **P1 では不要**。D-007 により P2 の入力として残す（削除しない）。

## Testing Strategy

- **Unit / 機械検証**: TA-121（standalone-capable、extras 規約準拠）
- **変更前でも通る期待値の禁止**（#1631）: TA-121 は try_delivery.py が無い状態で FAIL することを RED として記録
- **CI 経路**: `tests/run-tests.sh` 経由で実行（CI が呼ぶコマンドと同じ）
- **実環境 1 周**: 新規 clone（`git clone --depth 1` を scratch に）で手順書どおり実行し、出力と `git status --porcelain` を evidence に保存

## Risks & Mitigations

| リスク | 対策 |
|---|---|
| 暫定 runtime を正式と誤認される | 出力 1 行目・末尾、手順書冒頭、テンプレートに「非正式」。手順書に「Production runtime / Decision Engine ではない」（TA-87 冒頭の宣言と同文） |
| #1395 で `run_spec_fixture` が変わり手順が壊れる | TA-121 が CI で FAIL して検出。手順書に「#1395 merge 後に更新」を明記 |
| clone を汚す（`__pycache__`） | `-I -B` を手順に固定し、TA-121 で生成物ゼロを検査（R-016 / R-031 の P1 版） |
| `-I` で import が壊れる | try_delivery.py は自身の位置から `scripts/ai-loop-v2` を `sys.path` に明示追加（実走で確認済みの方式） |
| 利用者の変種 fixture が不正で例外 | 例外は捕捉して `ERROR: <理由>` と非ゼロ終了。スタックトレースは `--debug` 時のみ |

## Stop Condition / Replan Triggers

- 停止: Step 1 の RED が作れない（変更前でも TA-121 が通る）
- Replan: #1395 が exec 中に merge され `run_spec_fixture` が消える / C-2 で新しい回避クラスが 3 ラウンド連続で出る / 変更ファイルが 7 件を超える

## Questions / Unknowns

- **Q-8（Human）**: 暫定 runtime は記録済み fixture しか受け付けない。P1 の「試す」を「同梱シナリオと、その写しを書き換えた変種の実行」に限ってよいか。自分のリポジトリで回せる形は #1395 以降（P2）になる
- U-1: feedback テンプレートは既定ブランチ反映前は開けない。告知は merge 後（todo H-3）

## Mode判定

**モード**: standard

- 変更ファイル数: 5 → standard
- 受入基準数: 5 → standard
- 変更種別: 小機能追加（試用スクリプト + 手順書）→ standard
- リスク: 中（暫定 runtime の誤認・clone 汚染）。外部配布なし、HO なし、承認境界に触れない → standard
- **最終判定**: standard（旧範囲の high-risk は Plugin 配布という外部作用が根拠で、D-007 で消えた）。ただし Human 指示により C-2 は 2 ラウンド以上実施する

## レビューレーン計画

- C-2 は新範囲で R4 から再開（Codex + 独立サブエージェント）。収束判定は新クラスの有無
- C-3: Human（standard だが範囲変更直後のため autonomous APPROVE は使わない）

## Human Approval Boundary

- C-3 / C-4 / merge は Human
- D-002（HO パッチ）・D-003（Codex 配布）・D-004（docs/ai/ai-loop/README.md 更新）・D-005（4 ファイル）は D-006 / D-007 で置き換え済み（decision-log 参照）
