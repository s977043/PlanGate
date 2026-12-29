# S1 着手前の照合（Preflight）

> 照合日: 2026-12-25。base は origin/main `d40d31049fcf5cea60fb42f21fafc26c06940bc5` を merge した `f352f2f9`。
> 対象は plan "Preflight before the slice named in the table" の S1 の行。方法は `scripts/ai-loop-v2/run_event.py` の目視。

| 項目 | 結果 | 根拠（`run_event.py`、行番号は上の base のもの） |
|---|---|---|
| PF-2 | 満たす | `failure_recorded` の必須キーに `verification_ref`（208 行）、空でない検査（215 行）、前に無い ref の拒否（451 行） |
| PF-3 | 満たす | `pr_convergence_recorded` に `observed_artifact_ref`（67 行）、sha256 形の検査（257 行） |
| PF-7 | 満たす | `CONVERGENCE_DOMAINS`（36・250 行）、`blocking_threads` は bool でない 0 以上の int（253 行）、`conflict` は bool（255 行） |
| PF-8 | 満たす | `plan_contract_bound` に `loop_contract_ref` と `required_verifiers`（55・181〜188 行）。kind は無い。I-3 が deterministic だけを許す間はこれで足りる |

承認との対応: plan.md の sha256 は `293863f5bf8eb3317334723e188fd00e270f17e75dd6f9760d5e898f667f22ba` で、c3.json の `plan_hash` と一致する（`c3_status` = APPROVED、2026-12-25T06:53:22Z）。同じ hash の名指しの確認は decision-log.jsonl に 14 件ある。

PF-6（import allowlist テスト）は S1 の成果物で、`test_DC_09_DC_12_import_allowlist` にある。**CI での実行はまだ**（push していない）。

## `docs/ai/ai-loop-v2/` を変えるときの手続き

S1 が変えるのは `evidence-certification-promotion.md` §13.1 だけ。freeze の例外も I4 のレビューも要らないと読んだ。最終の判断は Human の C-4。

- I4: `phase0-migration.md` §7 の対象は canon 7 本（README / north-star / phase0-migration / taxonomy / harness-manifest / evaluation-trust-boundary / artifact-responsibilities）。この文書は含まれず、自ら "Non-canon" と書いている
- freeze: `phase0-migration.md` §2 の対象は Legacy ai-loop（`scripts/ai-loop/**` など）で、S1 は触らない
