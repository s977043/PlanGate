# TASK-1393 Current State

> 更新: 2026-12-26（前回 2026-11-05。それ以前の内容は git 履歴と status.md）
> 本ファイルは状態の投影であり、承認 artifact・実行許可・独立レビューではない。

## フェーズ: verify（L-0 / V-1〜V-4）

## 進捗

Human が Revision 2.11 の C-3 を承認した（2026-12-25T06:53:22Z、plan_hash `sha256:293863f5…`）。
S1（判断 core、テストと CI の配線、TA-102 の更新）をブランチ `feat/task-1393-s1-decision-engine` に実装した。S1 の判定は条件付き PASS（[handoff.md](handoff.md) §1）。PR は #1786。CI の「pages」の lint の失敗を直した（R-191）。ビルドとリンクの検査は CI で確かめる。
S2（byte 検査）、S3（adapter）、S4（ratchet の移行）は未着手。

## ブロッカーと解除条件

| 対象 | 残る条件 | Owner |
|---|---|---|
| S1 の V-1 の完了 | `sh scripts/apply-claude-settings.sh` の実行（この worktree に settings が無く、`doctor --check-settings` が FAIL） | Human |
| DC-20 / PF-6 | S1 の PR の CI で、TA-1393 が 0 件でない PASS になること。PR #1786 の CI で確かめる | AI |
| R-174 | P-1 が `failure_ref` の集合だけを比べる。計画を改訂して直すかの判断（S1 は止めない） | Human |
| delivery 側の移行 | #1395 S4 の作業。#1393 S1・S3・S4、PR #1672 の merge、#1395 S2・S3 と C-3 を待つ | #1395 |
| #1422 B-8 / B-13 | 未凍結。S1〜S4 は止めないが、第一リリースの条件で、PASS と報告しない | #1391 / #1395 |
| `LOOSE-1`〜`LOOSE-7` | Human は未選択。#1395 S2〜S5 の C-3 で 1 件ずつ聞く | Human |

## 次のアクション

1. Human が settings を適用する。
2. PR #1786 の CI で「pages」、DC-20、PF-6 を確かめて C-4 に渡す。merge の後に S2 / S3 へ進む。
3. TASK-1395 の計画の「#1393 と共通の選択」を、選択済みの内容にそろえる（#1395 側の作業）。

TA-92 の simulation、局所の PASS、Issue のチェック数を、owner-backed E2E や live-shadow の実績に読み替えない。
