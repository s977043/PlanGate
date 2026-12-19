# C-1 初回照合 2026-12-19 JST

対象 c4db6d078ae411644119a85322c609e81af5306c。plan.md、todo.md、test-cases.md を静的照合。実装・CLI の実行結果は含まない。

- SUP-PLAN-01 — todo T-02 は ta-122-plugin-c3-entry.sh（仮番号）、T-03 は「T-02 と同じ」。T-01 が H-01 後なので承認時に対象が固定されない。候補番号を main と未マージ PR で照合し、事前に実パスを固定する。
- SUP-PLAN-02 / TODO-08 — T-05 が同期、OS 別回帰、mutation、全件を一括管理。同期差分確認、各 OS の各 suite、変異単位の検出、集計に分け、コマンド・期待 exit・証跡を個別に定義する。#1694 は merged。2 shard の共通テストは重複集計しない。
- TODO-12 — T-03 は RED 記録のみ。R02 で拒否すべき入力が通ることと R03 の正例成立を対で要求し、runner 未起動や timeout 等の環境不成立を RED と数えない。T-05 では R02 BLOCK かつ副作用ゼロと R03 ALLOW を要求する。
- TEST-14 — test-cases の D04 は AC 表と Verification Trace のどちらにも ID がない。省略可能モードの根拠・fixture・期待値を明記し、必須モードの降格禁止との対照を追加する。

#1646 と #1689 は open。legacy の既知不一致を免除せず、Q1/Q5 の検証経路が確定するまで停止。修正後 C-1 を再実施し、その後に独立 C-2 の設計妥当性・コードベース整合の両レーンへ渡す。
