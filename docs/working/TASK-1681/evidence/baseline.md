# TASK-1681 baseline evidence

## 固定ソース（2026-12-08 JST）

main: [5977359b31d409976a23223249a5090bddd2b866](https://github.com/s977043/PlanGate/commit/5977359b31d409976a23223249a5090bddd2b866)。#1685 が先端。Issue #1681 Open。#889/#1492/#1497/#1649/#1685 は merged、#1689/#1694 は open（調査時）。

- [plugin command](https://github.com/s977043/PlanGate/blob/5977359b31d409976a23223249a5090bddd2b866/plugin/plangate/commands/ai-dev-workflow.md#L331-L336): 会話承認から exec。
- [conductor](https://github.com/s977043/PlanGate/blob/5977359b31d409976a23223249a5090bddd2b866/plugin/plangate/agents/workflow-conductor.md#L79-L88): status-only の判定記述。
- [skill](https://github.com/s977043/PlanGate/blob/5977359b31d409976a23223249a5090bddd2b866/plugin/plangate/skills/ai-dev-exec/SKILL.md#L29-L45): record、承認種別、validate が必要。
- [CLI evaluate](https://github.com/s977043/PlanGate/blob/5977359b31d409976a23223249a5090bddd2b866/bin/plangate#L979-L1083): 共通評価器と legacy hash 条件。
- [CLI exec](https://github.com/s977043/PlanGate/blob/5977359b31d409976a23223249a5090bddd2b866/bin/plangate#L2180-L2299): 欠落拒否、C-3' HEAD 束縛、session_started / runner。
- [C-3' contract](https://github.com/s977043/PlanGate/blob/5977359b31d409976a23223249a5090bddd2b866/plugin/plangate/skills/ai-dev-exec/references/c3-prime-contract.md#L73-L95): 静的 validate と exec の差。

## 抽出評価器の再測定

Linux /bin/sh、mktemp の合成 TASK、CLI 実装 root に正規 c3prime_verify.py を配置しない限定条件。bin/plangate L73-80、L979-1083 の抽出関数を呼ぶハーネス。実 CLI や plugin は起動していない。実 TASK / 実承認 / モデル / settings を使用しない。

前回の15行の結果を再実行で全行照合。初回再実行では REJECTED fixture の hash の有無が前回と違い hash_state が match / missing で不一致になった（拒否 rc は一致）。fixture を前回同様の status-only に合わせ、15/15行一致を確認。

| case | observed rc | kind | hash_state | ready | expected rc |
| --- | --- | --- | --- | --- | --- |
| missing | 1 | missing | n/a | 0 | 1 |
| conversation_only | 1 | missing | n/a | 0 | 1 |
| malformed_json | 1 | invalid | n/a | 0 | 1 |
| json_array | 1 | legacy | missing | 0 | 1 |
| unknown_kind | 1 | invalid | n/a | 0 | 1 |
| null_kind | 1 | invalid | n/a | 0 | 1 |
| legacy_rejected | 1 | legacy | missing | 0 | 1 |
| legacy_conditional | 1 | legacy | missing | 0 | 1 |
| legacy_stale_hash | 1 | legacy | mismatch | 0 | 1 |
| legacy_valid | 0 | legacy | match | 1 | 0 |
| legacy_missing_hash | 0 | legacy | missing | 1 | 1 |
| legacy_bad_prefix | 0 | legacy | missing | 1 | 1 |
| legacy_missing_plan | 0 | legacy | no-plan | 1 | 1 |
| legacy_wrong_task | 0 | legacy | match | 1 | 1 |
| prime_verifier_missing | 1 | invalid | n/a | 0 | 1 |

期待値一致 11、不一致 4（#1646 の4件）。json_array の kind=legacy は正規 verifier 不在時の fallback 分類であり、受理はされていない。正規 verifier ありの C-3' 受理は未実施。

再現: 固定 SHA から上記関数と plangate_sha256 を抽出し、個別一時 TASK の plan.md と c3.json を作る。valid legacy は task_id=TASK-9999、c3_status=APPROVED、plan_hash=sha256:（plan.md bytes の SHA-256）。各変異は case 名の1要素のみ変更。missing/conversation_only は record なし（後者は status.md に APPROVED）。malformed_json は '{not-json'、json_array は '[]'、REJECTED/CONDITIONAL は status-only JSON、unknown/null は approval_kind に異常値、prime_verifier_missing は c3-prime 種別の record。関数戻り値・kind・hash_state・ready を観測する。実 checkout で検査する場合は test-cases.md を使用。

## 未実施

直接 clone はこの環境で DNS 解決不可。前回用意した25ケース CLI ハーネスは Python 構文チェックのみ（今回再確認）。full CLI / macOS / plugin E2E / mutation / CI は未実施。完全な12月2日ツールログも未取得。修正完了・実モデル試験・独立レビューを主張しない。
