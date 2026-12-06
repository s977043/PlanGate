# TASK-1682 作業ステータス

- Issue: #1682 / Mode: high-risk / ブランチ: `docs/TASK-1682-plan`

## フェーズ履歴

| 日時 | フェーズ | 内容 |
|---|---|---|
| 2026-12-04 14:01 | plan | plan パッケージ作成開始（base `6378f57d`） |
| 2026-12-04 14:20 | C-1 | セルフレビュー完了。総合 WARN（FAIL 0、WARN 2: U-1 / TC-08 Codex 部分） |
| 2026-12-04 14:25 | C-3 待ち | commit `9b33d825` を push。Draft PR は gh 401 で未作成。C-2 未実施 |
| 2026-12-04 19:08 | C-2 | Human 決定 Q-1〜Q-4 = すべて推奨どおり（D-002〜D-005）。plan / todo / test-cases に反映、HO パッチ案 `ho-patch-sync-paths.md` を作成。C-2 R1 開始 |

| 2026-12-06 10:30 | C-2 | Draft PR #1690 作成。R1 を review-external.md に集約（R-001〜R-009 = Codex、R-010〜R-013 = オーガナイザー側レビューを主管が origin/main `e8d977fd` で実物確認）。R1 の独立サブエージェントは 2 回中断し unavailable（WARN）。R1 是正案に対する R2（Codex + 独立サブエージェント）を開始 |

| 2026-12-06 11:30 | C-2 | R2 完了（独立サブエージェント 4 件 + Codex 8 件 = R-014〜R-025）。新クラス C10〜C12 が出たため未収束。R3 へ |

| 2026-12-06 12:30 | BLOCKED | C-2 R3 完了（R-026〜R-031）。新クラス C13・C14 が出て、R1〜R3 の 3 ラウンド連続で新クラスが出た。plan の Replan Trigger「C-2 で 3 ラウンド目にも新しい回避クラスが出る」が発火したため、未収束のまま打ち切り、残存脅威モデルを review-external.md に記録した。計画本体への反映と簡易 C-1 の再実施は、Q-7 と P1 範囲の決定待ち |

## Human 判断待ち

- **Q-7（新規・最優先）**: C-2 の未収束を受けて、設計モデルを見直す。案 A（P1 は上流リポジトリで試し、Plugin 配布は後に回す）/ 案 B（Claude Marketplace だけに絞り、検証は導入後の照合に一本化する。主管推奨）/ 案 C（現行のまま R4 以降も続ける）。詳細は review-external.md「R3 収束判定と打ち切り」。P1 範囲の決定と合わせて判断してほしい
- BLOCKED: 計画本体への反映 — blocker: Q-7 と P1 範囲が未決定 / owner: human / unblock_condition: 両方が決まる

- **Q-6（新規）**: Codex 直接展開の `--source` 上書きと `install.sh --codex` を preview の保証対象外にし、installer の変更（除外オプションと展開前の集合検証）を本 PBI に含めない方針でよいか（R-015 / R-021 / R-025）

- **P1 の範囲**（2026-12-06 時点で Human 判断中）: 今の 4 ファイル（limits / run_event / run_state / run_evidence）か、Verify FAIL→Repair→PASS の縦切りか。範囲を前提にした plan の書き換えは決定まで保留する。D-005（4 ファイル）は決定が出たら更新または維持を decision-log に追記する
- **Q-5（新規）**: R-010（導入先に ho-paths.md が無いと arbiter が同梱の上流表で判定し fail-closed にならない）と R-011（ai-loop-cycle の SKILL.md が非配布の corpus_hash.py を指示）は既存 ai-loop-cycle の問題。本 PBI では README の既知制約に書くにとどめ、別 Issue として起票するか

## Human 決定（2026-12-04）

> 「Q-1〜Q-4 はすべて推奨どおり。」

- Q-1: `sync-plugin-plangate.yml` の監視パスに `scripts/ai-loop-v2/**` を足す。差分案は本ディレクトリ、適用は Human
- Q-2: Codex にも配布する
- Q-3: `docs/ai/ai-loop/README.md` の「V2 は同梱しない」を exec で更新する
- Q-4: 配布は P1 の 4 ファイルに限る

## 全体構成（PR 一覧）

| PR | ブランチ | 状態 |
|---|---|---|
| plan PR（本 PR） | `docs/TASK-1682-plan` | Draft |

## 残タスク

- [ ] C-3（Human）
- [x] Q-1〜Q-4 回答（Human、2026-12-04）
- [ ] HO パッチ適用（Human）
- [ ] C-2 R1 / R2
- [ ] exec（todo.md T-1〜T-13）
- BLOCKED: T-8〜T-11 — blocker: #1392 未 merge / owner: human（#1672 の C-4）/ unblock_condition: #1392 の PR が main に merge

## 計画からの変更点

なし

## V 系ステップ進捗

未着手

## 次の作業（Claude Code プロンプト）

`docs/working/TASK-1682/INDEX.md` から読み、C-3 の結果と Q-1〜Q-4 の回答を status.md に記録してから、plan.md「レビューレーン計画」に従って C-2 R1 を実施する。`scripts/ai-loop-v2/` と HO パスは編集しない。
