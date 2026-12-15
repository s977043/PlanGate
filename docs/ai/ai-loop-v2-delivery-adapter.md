# ai-loop v2 Delivery adapter の境界

TA-87 のシナリオは worker・verifier・PR convergence の観測を入力として与える。`delivery_runtime.py` は観測をイベントに変換し、Decision core の結果に stream 参照と verifier verdict を添えて `decision_made` を組み立てる。永続化アダプタは stream の位置と binding を供給する。

RunEvent 層はイベントの構造、binding、連番、過去イベントへの参照、終端と ready の条件を検査する。append 時にだけ Decision の入力件数と canonical event 全体のバイト数を再検査する。RunEvidence は受理済み stream を検査して結果を投影する。既存 stream の load に現在の append 上限は適用しない。

TA-87 は修復収束と NO_PROGRESS 停止のシナリオを検証する。TA-93 は Python の実装に対する受入を実行し、上限ちょうどの append、超過拒否、load 時の互換性、#1623 fixture と実 validator の一致を確認する。正式な Model B の永続化は #1392、DecisionInput の I-11 検査は #1393 / #1623-b が担当する。
