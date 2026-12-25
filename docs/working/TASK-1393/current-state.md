# TASK-1393 Current State

> 更新: 2026-12-25（前回 2026-11-05。それ以前の内容は git 履歴と status.md）
> 本ファイルは状態の投影であり、承認 artifact・実行許可・独立レビューではない。

## フェーズ: C-3 待ち

## 進捗

plan の最新は Revision 2.11。Human が 11 件の選択をすべて A に決めた（2026-12-25、decision-log.jsonl）。**選択であって C-3 の承認ではない。**
Revision 2.10 の C-3（2026-10-29、plan_hash `sha256:ed637f48…`）は改訂後の plan に効かない。
main にある #1393 の実装は `limits.py`（件数・文字数は #1622、byte 系 3 定数は #1669）と TA-118 の配線（#1624）だけ。判断 core、adapter、移行は未着手。

## ブロッカーと解除条件

| 対象 | 残る条件 | Owner |
|---|---|---|
| C-3 | Revision 2.11 の c3.json の発行（★ 8 件と読み方 6 件の名指しの確認は 2026-12-25 に記録済み。`plan_hash` が違えば取り直す） | Human |
| 記録上の BLOCKED | 1393-5 は確認済みだが、c3.json が発行されるまで続く。その後は plan のスライスごとの条件 | Human |
| delivery 側の移行 | #1395 S4 の作業。#1393 S1・S3・S4、PR #1672 の merge、#1395 S2・S3 と C-3 を待つ | #1395 |
| #1422 B-8 / B-13 | 未凍結。S1〜S4 は止めないが、第一リリースの条件で、PASS と報告しない | #1391 / #1395 |
| `LOOSE-1`〜`LOOSE-7` | Human は未選択。#1395 S2〜S5 の C-3 で 1 件ずつ聞く | Human |

## 次のアクション

1. Human が Revision 2.11 の C-3 を判断する。
2. 確認の記録と同じ `plan_hash` の c3.json が発行された後、S1（判断 core、テストと CI の配線、TA-102 の更新）から始める。
3. TASK-1395 の計画の「#1393 と共通の選択」を、選択済みの内容にそろえる（#1395 側の作業）。

TA-92 の simulation、局所の PASS、Issue のチェック数を、owner-backed E2E や live-shadow の実績に読み替えない。
