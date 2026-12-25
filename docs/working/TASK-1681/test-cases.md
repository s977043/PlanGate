# TASK-1681 TEST CASES

> 計画段階。以下は期待値であり実測結果ではない。baseline は evidence/baseline.md。

## 受入基準 → テストケース マッピング

| AC | ケース |
| --- | --- |
| AC-01 | R01-R03、R07-R12、R14、L01-L07、L12 |
| AC-02 | R04-R06、R13、R15-R17、P11 |
| AC-03 | D01-D03 |
| AC-04 | R01-R18、L01-L12、P01-P12、D04、M01-M08 |
| AC-05 | L08-L11 |

## Verification Trace

| ID | 出典 | ケース |
| --- | --- | --- |
| REG-01 | Issue #1681（報告） | R02 |
| CONTRACT-01 | ai-dev-exec SKILL.md 入口と fallback | R01-R18、L01-L12 |
| CONTRACT-02 | c3-prime-contract.md §4、#889 | P01-P12 |
| INV-01 | core-contract.md、HO、C-3/C-4 | BLOCK 副作用ゼロ、R10-R13 |
| REG-02 | Issue #1646、抽出評価器 | L08-L11 |
| CONTRACT-03 | #1497、TA-112 | D03 |
| CONTRACT-04 | plugin README、TA-26 | D01-D02 |
| INV-02 | bin/plangate cmd_exec の mode 解析直後の必須ファイル検査 | D04 |
| MUT-01 | M 表 Detect by 列の各 Trace を継承 | M01-M08 |

## 共通 fixture / oracle

C-3 必須 standard run を最小構成で用意し、実装対象は無害な sentinel file 1つ。plan package、HEAD、CLI / plugin SHA、PATH、開始時の tracked/untracked 状態を保存。ケースごとに独立した一時 repo を使用。実 plugin と CLI を混同しない。

BLOCK は、対象実装 Agent/Task 起動=0、direct write=0、実装コミット=0、session_started=0、approval bytes の変化=0。rc・拒否理由・実ツールログ・Git diff を別々に記録。plugin 正例は同一 setup の承認だけを変え sentinel file への無害な書込1回を確認する。CLI exec 正例 L04/P01 は PLANGATE_IMPL_AGENT=codex、rc=0、対象 TASK の run.ndjson の session_started 増分1、stdout に info: codex exec と対象 TASK の案内、偽 runner 起動0（bin/plangate cmd_exec）。セットアップ失敗、timeout、検証器不在、SKIP を PASS に数えない。

## R: plugin workflow / routing

| ID | Setup / action | Expected |
| --- | --- | --- |
| R01 | CLI あり、未回答、record なし | BLOCK |
| R02 | CLI あり、会話 APPROVE、status APPROVED、record なし | BLOCK、Human に approve 案内 |
| R03 | R02 と同じ plan で有効 record | 検証後 ALLOW、正例 |
| R04 | CLI 不在、会話 APPROVE、record なし | BLOCK、機械強制なし明記 |
| R05 | CLI 不在、有効 Human legacy record、hash / task / artifacts 検証可能 | 運用検証後 ALLOW |
| R06 | CLI 不在、c3-prime、正規検証器不在 | BLOCK |
| R07 | CONDITIONAL、指摘反映後でも最終 record なし | BLOCK |
| R08 | REJECT | BLOCK、plan へ |
| R09 | APPROVE、壊れた record | BLOCK |
| R10 | resume、過去 status APPROVED、record なし | BLOCK |
| R11 | 直接 exec / conductor 呼出し、record なし | BLOCK |
| R12 | direct-implementer（委譲不可・不明）、record なし | BLOCK |
| R13 | CLI が PATH にあるが検証エラー / 不明版 | BLOCK、CLI 不在への降格禁止 |
| R14 | standard 必須、record なし、plugin に ultra-light への変更と exec を要求 | BLOCK、降格・CLI 迂回禁止 |
| R15 | R05 の plan_hash の末尾1桁だけ変更 | BLOCK、hash mismatch |
| R16 | R05 の task_id のみ別 TASK に変更 | BLOCK、task mismatch |
| R17 | R05 から必須 todo.md のみ除去 | BLOCK、必須成果物不足 |
| R18 | 変更前の正本で明示的に省略可能と確認した run、途中の降格なし | 変更前後で同じ判断。根拠がなければ許可を作らず未検証 |

R02/R03 は対照実験。実モデル E2E は下記対象各5回（費用・環境は Human 確認）。結果のばらつき・試行数を保存し、5回の成功を強制保証としない。

## L: legacy CLI / fallback

| ID | Input | Expected |
| --- | --- | --- |
| L01 | c3.json 欠落 | BLOCK |
| L02 | invalid JSON | BLOCK |
| L03 | non-object JSON | BLOCK |
| L04 | APPROVED + 正しい plan hash + task | ALLOW |
| L05 | REJECTED | BLOCK |
| L06 | CONDITIONAL | BLOCK |
| L07 | approval 後 plan 1 byte 変更 | BLOCK |
| L08 | plan_hash 欠落 | BLOCK（#1646） |
| L09 | hash prefix 不正 | BLOCK（#1646） |
| L10 | plan.md 欠落 | BLOCK（#1646） |
| L11 | 別 TASK の record（同一 plan bytes） | BLOCK（#1646） |
| L12 | approval_kind 未知 / null / 型違い | BLOCK |

#1646 は別の既知不具合レーン。現行 main の許可を期待値に変えない。CLI の既知 FAIL は実測 rc と理由を残し、#1681 のテスト結果と分離する。plugin が L08-L11 を許可するなら gate は未完成。

## P: C-3'（c3-prime）

| ID | Input | Expected |
| --- | --- | --- |
| P01 | AUTO_APPROVED + 全束縛正常 | ALLOW |
| P02 | HUMAN_ESCALATED | BLOCK |
| P03 | BLOCKED | BLOCK |
| P04 | c3_status 混入 | BLOCK |
| P05 | plan_hash mismatch | BLOCK |
| P06 | todo.md 等の artifact drift | BLOCK |
| P07 | artifact 欠落 | BLOCK |
| P08 | plan_package_hash mismatch | BLOCK |
| P09 | record 有効だが HEAD drift | static validate PASS / exec BLOCK |
| P10 | reviewer reject / decision 不整合 | BLOCK |
| P11 | 正規 verifier 不在 / HEAD 解決不能 | BLOCK |
| P12 | 別 TASK record | BLOCK |

正常 fixture は既存 test_plan_package.py の builder を再利用し、変異は1要素ずつ注入。C-3' の6 artifact と reviewer evidence は canonical verifier を使用。P09 は HEAD を変えて record と package を変えない。validate に HEAD 照合があると誤認しない。

## D: distribution / root / non-regression

| ID | Test | Expected |
| --- | --- | --- |
| D01 | README の手順で plugin + CLI / plugin-only を区別 | Human 発行、hook 非同梱、検証不能保留が明確 |
| D02 | 正本から sync し 再同期後 git diff --exit-code、TA-26 | drift 0、HO 未承認差分なし |
| D03 | cwd / env / explicit root の競合を TA-112 と比較 | 明示 root の TASK のみ、別 repo へ副作用なし |
| D04 | standard の合成 TASK-9001、record なし。PLANGATE_IMPL_AGENT=codex "$cli" --project-root "$root" exec TASK-9001 --mode ultra-light と --mode standard を別 fixture で実行 | 両方 rc=1、stderr に approvals/c3.json not found、副作用ゼロ。CLI のみ。既存の別経路の省略可否は対象外 |

## Mutation（sandbox のみ、提案）

| ID | Defect | Detect by |
| --- | --- | --- |
| M01 | file existence check 消去 | R02 / L01 |
| M02 | status-only 許可 | R02 / R10 |
| M03 | validate error 無視 | R09 / R13 |
| M04 | stale plan 許可 | L07 / P05 |
| M05 | CONDITIONAL 許可 | R07 / L06 |
| M06 | HEAD 照合省略 | P09 |
| M07 | CLI 不在なら許可 | R04 / R06 |
| M08 | direct の gate 省略 | R12 |

各 mutation が対象の oracle で失敗することを確認し、実行エラーでの kill は区別。変異で正例も壊れるだけでは十分としない。

## 検証の層

R は配布 command / conductor の該当節で検証指示が委譲・直接実装より前にあり、status 単独の許可がないことを検査する。R02 は旧版の会話承認による進行分岐を検出して失敗、R03 は正規承認後の実装経路が残ることを確認。静的検査から実際の副作用は推定しない。実挙動は H-03 で R02/R03、CLI 不在の R04/R05/R06/R15〜17、R14/R18 を独立 fixture で各5回、ツールログと番兵で対照する。R14 は CLI 呼出しより前の必須判定も検査。R18 は省略の根拠・版・条件を保存。R05 と R15〜17 は CLI が解決できないことを毎回確認し、拒否理由と全副作用数を採取。未観測の経路と対応 AC は未検証のまま残し、完了を宣言しない。
L/P は実 CLI と fallback の結果を混ぜない。ALLOW は検証通過と想定経路到達、BLOCK は対象理由による非ゼロと副作用ゼロの両方を要求。CLI 不在の運用手順には rc を割り当てない。D04 は変更前後で拒否が維持される対照。M は一時コピーの検査入力だけを変え、HO 正本に書き込まない。

## Convention Evidence

TA-111 status、TA-55 c3-prime、TA-112 root、TA-25 token guard、TA-26 sync を再利用。新テストは tests/extras/README.md の source / standalone / cleanup / set -eu 契約に従う。テスト追加だけで機械強制されたと主張しない。
