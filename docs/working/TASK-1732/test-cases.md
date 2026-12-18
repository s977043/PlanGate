# TEST CASES: TASK-1732

## AC → TC マッピング

| AC | TC |
|----|----|
| AC-1 自分のタスクで試す節（できないこと・手で真似ること） | TC-01 |
| AC-2 Legacy README から上流 URL へのリンク（正本・plugin・drift なし） | TC-02, TC-03 |
| AC-3 Verifier 表テンプレート | TC-04 |
| AC-4 fixture を書いて流す案内と、その実行照合 | TC-05, TC-06 |
| 回帰（既存の preview 試用） | TC-07 |

## テストケース

| ID | 前提 | 操作 | 期待 | 種別 |
|----|------|------|------|------|
| TC-01 | T-3 完了 | `grep -n '^## 自分のタスクで試す' docs/ai/ai-loop-v2/preview-try.md` と節の目視 | 見出しが 1 件。節内に「自分のリポジトリでは回せない（#1395 以降）」旨と、Verifier 一覧・停止条件（`NO_PROGRESS` / `VERIFIER_UNAVAILABLE`）・終端語彙での報告の 3 点がある | doc |
| TC-02 | T-4 完了 | `grep -cF 'https://github.com/s977043/plangate/blob/main/docs/ai/ai-loop-v2/preview-try.md'` を `docs/ai/ai-loop/README.md` と `plugin/plangate/skills/ai-loop-cycle/references/README.md` に | 両方 1 | doc |
| TC-03 | T-5 完了・コミット前の作業ツリー | `sh scripts/sync-plugin-plangate.sh` を再実行し `git status --porcelain plugin/plangate` | 再実行で新たな差分が出ない（出力は T-5 時点の `references/README.md` 1 件のみ） | 同期 drift（CI と同じコマンド） |
| TC-04 | T-3 完了 | 節内の表ヘッダを目視 | 列に「対象範囲」「CI と同じか」「unavailable 時の扱い」があり、空行と記入例がある | doc |
| TC-05 | T-3 完了 | 節 A-4 に書いたコマンドを、記載どおり（パス・編集内容）に scratchpad で実行 | 記載した rc と `=>` 行（例: `outcome=BLOCKED evidence_status=terminal_unready` と `stop=['VERIFIER_UNAVAILABLE']`）に一致 | 実行照合 |
| TC-06 | T-2 完了 | 節 A-4 の「runtime が再計算する種別」の記述と T-2 (ii) の実測を照合 | 記述が実測と矛盾しない（受理されるなら「省ける」、受理されないなら「残す・値は無視」） | 実行照合 |
| TC-07 | T-3, T-5 完了 | `sh tests/extras/ta-123-ai-loop-v2-preview-try.sh` と、CI 経路 `env PG_EXTRAS_INCLUDE=ta-123-ai-loop-v2-preview-try.sh sh tests/run-tests.sh` | どちらも rc=0、FAIL 0 | 回帰（CI と同じ経路を含む） |

## エッジケース

- 節の追加で TA-123 の TC-05（期待出力ブロック照合）が別ブロックを拾う: 新節に `TA-123:expected-output` マーカーを書かない。TC-07 で検出
- 相対リンク: 新節から既存節へのアンカー（`#変種を試す` 等）を張る場合は、見出しの実在を `grep` で照合（TC-01 の目視に含める）
- plugin 側のリンク変換: 絶対 URL は変換対象外（`scripts/_ai_loop_link_rewrite.py` の `_EXTERNAL_SCHEMES`）。TC-02 の plugin 側 1 件で確認
