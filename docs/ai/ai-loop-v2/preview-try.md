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

## 実タスクへの手動適用

実タスクでは、検証方法と停止条件を先に決める手順だけを借ります。次の欄を自分の plan に写してください。preview は実タスクを実行しません。手動記録は runtime の出力や承認の代わりにはなりません。

```text
NON-AUTHORITATIVE PREVIEW（手動記録）
対象タスク・期待動作・変更範囲 =
Human C-3 の着手判断への参照 =
停止条件 = 同じ失敗が再発し有意な差分がない場合（NO_PROGRESS）、または修正上限 __ 回
検証ごとに着手前に記入
  Verifier 名・必須/任意・コマンド・成功条件 =
  CI job・設定ファイル・対象/除外・CI との差 =
  前提・利用不能時の代替手段・担当・再開条件 =
試行ごとに追記
  試行 ID・対象 SHA・ローカル差分の識別子・Verifier 名 =
  実行範囲・終了値または未実行理由・PASS/FAIL/INCONCLUSIVE・証跡 =
  失敗箇所と規則・修正差分・再検証結果 =
停止理由・未検証項目・引継先 =
Human C-4 の最終判断への参照 =
```

例として、phpcs 2 種、phpstan、PHPUnit を別々に記録します。

- **対象外**。一方の phpcs が CI の `.phpcs.xml` で `./app` のみを対象とするなら、`tests` の指摘は根拠とともに別記します。対象内の合否は別に確認し、失敗後に検証範囲を狭めません。
- **利用不能**。テスト DB がなく PHPUnit を実行できない場合は「未実行・INCONCLUSIVE」と記録します。preview の停止理由では `VERIFIER_UNAVAILABLE` に相当します。必須なら判断を保留し、修正を含む同一 SHA の CI 結果を待ちます。未コミットの差分は CI で検証できません。
- **対象内の FAIL**。修正して再検証します。同じ失敗が続き、有意な差分がなければ `NO_PROGRESS` と記録して人へ引き継ぎます。上限だけに達した場合は「上限到達」と書き分けます。

`MERGE_READY` はマージ許可を意味しません。手動記録や fixture を共有する際は、社内の識別子・認証情報・生ログを除いてください。

## 変種を試す

上の DB 不在のような状況を模擬するには、実データを使わず、同梱 fixture の写しを書き換えて `--fixture` で渡せます。`--fixture` を指定すると、同梱ファイルをそのまま渡しても期待値を照合しません。イベント列と判定結果を表示し、正常終了時は `RESULT: SHOWN` と出ます。

```sh
cp tests/fixtures/ai-loop-v2/delivery/repair-convergence.json /tmp/my.json
# /tmp/my.json を編集（例: id が v3 の verification の status を "unavailable" にする）
python3 -I -B scripts/ai-loop-v2-preview/try_delivery.py --fixture /tmp/my.json
```

上の例では `outcome=BLOCKED stop=['VERIFIER_UNAVAILABLE']` に変わります。

書き換えの決まり:

- 止まり方を変えるために書き換えるのは、必須の `deterministic.tests`（id が v1 / v3）の `status` です。`unavailable` と `inconclusive` はどちらも `BLOCKED` になります
- `verifier_id` / `kind` / `required_verifiers` は変えないでください。値によっては受け付けられません
- `specification.plan`（id が pv1）は `pass` 以外を受け付けません
- `independent.review`（id が v2）はこの fixture では必須でないため、`unavailable` にしても `MERGE_READY` のままです。自分の手動記録で必須にした Verifier を実行できなかったときは、この結果を合格と読まず、手で `BLOCKED` と報告してください
- 止まる判定の後のイベントは消します。v1 を書き換えるなら seq 7 以降を削除します（判定は 7 行目に出ます）。`decision_made` / `progress_assessed` は runtime が計算し直すので、省いてもかまいません
- `fail` への書き換えは、後に続くイベントの組み直しが要るため案内しません。同じ失敗が続いて止まる例は同梱の `no-progress-stop.json` を見てください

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

次のフォームから issue を作成してください（`feedback` / `ai-loop` ラベルとタイトル接頭辞 `[ai-loop-v2-preview]` とその直後の半角スペースが付きます）。

<https://github.com/s977043/plangate/issues/new?template=ai-loop-v2-preview-feedback.yml>

聞きたいこと: clone から出力の意味を説明できるまでの時間、手順の外で確認が要った箇所、出力から repair の回数と停止理由を読み取れたか。

## 非正式の範囲と既知の制約

- 暫定 runtime（`scripts/ai-loop-v2/delivery_runtime.py`）は `authoritative: false` の記録済み fixture しか受け付けません。自分のリポジトリ・タスクでは回せません（#1395 以降の予定）
- #1395 で delivery の実装が #1392 / #1393 の API へ移ると、このスクリプトの呼び方が変わりえます。#1395 の merge 後に本手順を更新します（CI の TA-123 が壊れて検出します）
- Plugin 配布物には含まれません。上流リポジトリの clone でのみ試せます
