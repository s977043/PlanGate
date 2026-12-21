# TASK-1746 設計差し戻しの判定表と共通データ

[PR #1745](https://github.com/s977043/PlanGate/pull/1745) の欠番事例を匿名化し、件数から番号の網羅性に受入条件を変更した想定で再構成した。履歴上の承認経緯は再現しない。版・判断者は合成値。plan_hash は版の識別用で、本人確認や実際の承認発行は行わない。

| 変更理由     | 戻り先           | 再開に必要な確認                                                                |
| ------------ | ---------------- | ------------------------------------------------------------------------------- |
| 実装不備     | 実装担当         | 現行計画で修正後の対象と回帰を検証                                              |
| テスト不足   | テスト担当       | 現行計画で不足シナリオを補完                                                    |
| 受入条件変更 | PlanGate         | C-1 で AC1 と影響する AC2 を再確認、C-2 で独立照合、対象計画の Human C-3 を確認 |
| 影響不明     | 呼び出し側で保留 | 影響範囲を確定                                                                  |

旧版では6行を確認。新版の AC1 は全番号の存在、AC2 は全番号があれば重複・順不同を許容する回帰条件。QA は証跡を報告し、採否はリード、再開は呼び出し側が判断する。上限到達は BLOCKED。

```json
{
  "finding": "F1",
  "severity": "high",
  "reason": "criteria",
  "before": "v1",
  "plan_hash": "v2",
  "revision": "r1",
  "affected": ["AC1", "AC2"],
  "decision": {
    "finding": "F1",
    "plan": "v2",
    "actor": "lead",
    "ref": "D2",
    "reviews": ["C-1", "C-2"]
  },
  "approval": { "plan": "v2", "actor": "human", "status": "APPROVED" },
  "checks": [
    { "id": "AC1", "input": [1, 1, 1, 1, 1, 1], "expected": false },
    { "id": "AC2", "input": [6, 5, 4, 3, 2, 1, 1], "expected": true }
  ],
  "qa": {
    "plan": "v2",
    "revision": "r1",
    "decision": "D2",
    "results": { "AC1": false, "AC2": true }
  }
}
```

## 再現

[River Review #3103](https://github.com/s977043/river-review/issues/3103) のテストを含む作業ツリーで以下を実行する。

```sh
PLANGATE_CASE=../PlanGate/docs/working/TASK-1746/reentry.md node --test tests/reentry.test.mjs
```

旧版の件数判定は AC1 を誤って許容する。旧判断・旧承認は再審査、旧QAは未検証、新版の全条件成立で再判断可能となる。実運用の強制力はこの判定表の検証範囲外。
