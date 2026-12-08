# ai-loop v2 を試す（preview）

> **NON-AUTHORITATIVE PREVIEW（非正式）**: ai-loop v2 の暫定 runtime を、記録済みの fixture（シナリオ）で動かすだけの試用です。Production runtime / Decision Engine ではありません。出力の形式・語彙は今後変わります。

上流リポジトリを clone して、ai-loop v2 の **Verify FAIL → Repair → Verify PASS** の 1 周と、進捗が無いときの安全停止（`NO_PROGRESS`）をコマンド 1 つで実行できます。出たイベント列を見て、[意見を送ってください](#意見の出し方)。

## 試す手順

必要なもの: `git` と Python 3（標準ライブラリのみ。何もインストールしません）。

```sh
git clone https://github.com/s977043/plangate.git
cd plangate
python3 -I -B scripts/ai-loop-v2-preview/try_delivery.py
```

`-I -B` は clone に `__pycache__` を残さないために付けます。runtime の作業ファイル（`state.json` / `events.jsonl` / lock）は clone の外の一時ディレクトリに作られ、終了時に消えます。

### 期待出力

<!-- TA-123:expected-output:begin -->
```text
NON-AUTHORITATIVE PREVIEW（非正式）: ai-loop v2 暫定 runtime / fixture 専用。Production runtime / Decision Engine ではない
[repair-convergence]
 1 plan_contract_bound
 2 verification_recorded specification.plan=pass
 3 worker_completed
 4 verification_recorded deterministic.tests=fail
 5 verification_recorded independent.review=pass
 6 failure_recorded
 7 decision_made action=repair outcome=None stop=[]
 8 artifact_changed
 9 verification_recorded deterministic.tests=pass
10 pr_convergence_recorded
11 decision_made action=stop outcome=MERGE_READY stop=[]
 => outcome=MERGE_READY evidence_status=ready
[no-progress-stop]
 1 plan_contract_bound
 2 verification_recorded specification.plan=pass
 3 worker_completed
 4 verification_recorded deterministic.tests=fail
 5 failure_recorded
 6 decision_made action=repair outcome=None stop=[]
 7 repair_attempted
 8 verification_recorded deterministic.tests=fail
 9 failure_recorded
10 progress_assessed
11 decision_made action=stop outcome=HUMAN_ESCALATED stop=['NO_PROGRESS']
 => outcome=HUMAN_ESCALATED evidence_status=terminal_unready
RESULT: OK (2/2 scenarios matched)
FEEDBACK: https://github.com/s977043/plangate/issues/new?template=ai-loop-v2-preview-feedback.yml
NON-AUTHORITATIVE PREVIEW（非正式）
```
<!-- TA-123:expected-output:end -->

読み方:

- `[repair-convergence]`: 決定的テストが FAIL（4）→ 独立レビューが PASS でも修復を選ぶ（7 `action=repair`）→ 成果物が変わる（8）→ 再検証が PASS（9）→ PR の収束条件が揃って `MERGE_READY`（11）
- `[no-progress-stop]`: 修復を試みたが成果物も失敗の指紋も変わらない（7〜9）→ 進捗判定（10）→ `NO_PROGRESS` を理由に止めて人へ渡す（11 `HUMAN_ESCALATED`）
- `=>` 行は runtime が出したイベントから作った投影（RunEvidence）の結論です。fixture に書かれた判定値は表示に使いません

## 成功確認

- 終了コードが 0
- `RESULT: OK (2/2 scenarios matched)` 行がある
- 実行後の `git status --porcelain --ignored` が実行前と同じ

期待と違う結果になった場合は `MISMATCH ...` 行と `RESULT: NG ...` を出して非ゼロで終わります。

## 変種を試す

同梱 fixture の写しを書き換えて `--fixture` で渡せます。既定 2 シナリオ以外は期待値の照合をせず、イベント列だけを表示します。

```sh
cp tests/fixtures/ai-loop-v2/delivery/repair-convergence.json /tmp/my.json
# /tmp/my.json を編集（例: id が v3 の verification の status を "unavailable" にする）
python3 -I -B scripts/ai-loop-v2-preview/try_delivery.py --fixture /tmp/my.json
```

上の例では `outcome=BLOCKED stop=['VERIFIER_UNAVAILABLE']` に変わります。

受け付けない入力（`ERROR:` 1 行で非ゼロ終了）:

- `authoritative` が `false` でない / `kind` が `ai_loop_v2_delivery_e2e_trace` でない / `schema_version` が `spec-1` でない
- トップレベル・`run_binding`・各イベントの `harness_manifest_ref` が一致しない
- `merge_executed` / `auto_merge` / `production_promotion` のイベントを含む
- 終端の判定の後に、runtime が処理しなかった入力イベントが残る
- 一時ディレクトリ（`TMPDIR`）が clone の中を指している

runtime が fixture を受け付けない場合も `ERROR:` で終わります。原因を調べるときは `--debug` でスタックトレースを表示します。

## やめ方

何もインストールしないので、clone したディレクトリを削除すれば終わりです。clone を残す場合も、`git status --porcelain` が空なら試用の痕跡はありません。

## 意見の出し方

次のフォームから issue を作成してください（`feedback` / `ai-loop` ラベルとタイトル接頭辞 `[ai-loop-v2-preview] ` が付きます）。

<https://github.com/s977043/plangate/issues/new?template=ai-loop-v2-preview-feedback.yml>

聞きたいこと: clone から出力の意味を説明できるまでの時間、手順の外で確認が要った箇所、出力から repair の回数と停止理由を読み取れたか。

## 非正式の範囲と既知の制約

- 暫定 runtime（`scripts/ai-loop-v2/delivery_runtime.py`）は `authoritative: false` の記録済み fixture しか受け付けません。自分のリポジトリ・タスクでは回せません（#1395 以降の予定）
- #1395 で delivery の実装が #1392 / #1393 の API へ移ると、このスクリプトの呼び方が変わりえます。#1395 の merge 後に本手順を更新します（CI の TA-123 が壊れて検出します）
- Plugin 配布物には含まれません。上流リポジトリの clone でのみ試せます
