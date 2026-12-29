# TASK-1393 Current State

> 更新: 2026-12-26（前回 2026-11-05。それ以前の内容は git 履歴と status.md）
> 本ファイルは状態の投影であり、承認 artifact・実行許可・独立レビューではない。

## フェーズ: verify（L-0 / V-1〜V-4）

## 進捗

Human が Revision 2.11 の C-3 を承認した（2026-12-25T06:53:22Z、plan_hash `sha256:293863f5…`）。
S1（判断 core、テストと CI の配線、TA-102 の更新）は PR #1786 で main に merge 済み（`79a03f1f`）。DC-20・PF-6・「pages」は、その PR の CI で確認した。
S2（I-11 の byte 検査、DI-45）をブランチ `feat/task-1393-s2-byte-check` に実装した。判定は条件付き PASS（[s2-v1.md](evidence/verification/s2-v1.md)）。push と PR の作成はまだ。
S3（adapter）と S4（ratchet の移行）は未着手。DC-13 は S3 と一緒に行う。

## ブロッカーと解除条件

| 対象 | 残る条件 | Owner |
|---|---|---|
| S1・S2 の V-1 の完了 | `sh scripts/apply-claude-settings.sh` の実行（この worktree に settings が無く、`doctor --check-settings` が FAIL） | Human |
| S2 の CI | push と PR の作成の指示。その後、CI の全件テストで確かめる | Human / AI |
| R-174 | P-1 が `failure_ref` の集合だけを比べる。計画を改訂して直すかの判断（S1 は止めない） | Human |
| delivery 側の移行 | #1395 S4 の作業。#1393 S1・S3・S4、PR #1672 の merge、#1395 S2・S3 と C-3 を待つ | #1395 |
| #1422 B-8 / B-13 | 未凍結。S1〜S4 は止めないが、第一リリースの条件で、PASS と報告しない | #1391 / #1395 |
| `LOOSE-1`〜`LOOSE-7` | Human は未選択。#1395 S2〜S5 の C-3 で 1 件ずつ聞く | Human |

## 次のアクション

1. Human が settings を適用する。
2. S2 を push して PR を作り、CI を確かめて C-4 に渡す。S3 は S2 の merge を待たずに始められる。
3. TASK-1395 の計画の「#1393 と共通の選択」を、選択済みの内容にそろえる（#1395 側の作業）。

TA-92 の simulation、局所の PASS、Issue のチェック数を、owner-backed E2E や live-shadow の実績に読み替えない。
