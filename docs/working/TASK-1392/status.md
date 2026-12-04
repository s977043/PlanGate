# TASK-1392 Status

## フェーズ履歴

| 日時 | フェーズ | 内容 |
|------|---------|------|
| 2026-10-23 00:19 | C-3 待ち → BLOCKED | C-3 APPROVED（`plan_hash` `sha256:f02d69cf…`）。exec は Preflight 待ち |
| 2026-11-30 10:25 | exec | 最初の差分 `be7be811`（状態イベント型の切替と ST-25 / ST-26 の静的走査）。PR #1672 |
| 2026-12-04 15:00 | exec | PR #1672 独立レビュー（major 1 / minor 4）を RED → GREEN で是正 |
| 2026-12-04 15:30 | BLOCKED | Model B 新モジュールの配置が Human 判断待ち（下記 Q-1） |

## 2026-12-04 独立レビューの是正

| 指摘 | disposition | テスト |
|------|------------|-------|
| major 1 `transition()` が専用型の draft を受理 | 是正。`state_transitioned` / `state_conflict` の draft を `EventContractError`、変更ゼロ（ST-44） | `test_st44_caller_draft_of_owner_types_is_rejected` |
| minor 2 境界値の変異が生存 | 是正。負値・bool・1 キー欠落・空文字列を追加。変異注入で全滅を確認 | `test_ev36_owner_event_payload_boundaries` |
| minor 3 数値でない CAS トークンで `TypeError` | 是正。int（bool 除く）かつ 0 以上でなければ `EventContractError` | `test_non_integer_cas_token_is_a_contract_error` |
| minor 4 未来の revision | 是正。`InvalidExpectedRevision`、変更ゼロ、conflict event なし（ST-21h） | `test_st21h_ahead_token_is_rejected_without_conflict_event` |
| minor 5 静的走査の抜け道 | 指摘の 6 形（`print(file=)` / `getattr` / 別名 / `shutil` / promote の `getattr` と別名）と `from os import write` を正対照つきで塞いだ。走査範囲は Q-1 | `test_st25_st26_positive_controls` |

残る抜け道（静的走査では塞がない）: `eval` / `exec` の文字列、変数で組み立てた `getattr` 名、`os.open` + `os.write` 以外の低水準 I/O を動的に解決する形。外部コマンドは既存の `check_exec_boundary.py` が担う。

## 計画からの変更点 / 停止理由

- plan「Implementation placement and static coverage」は、Model B のモジュール配置の前に「ST-25 / ST-26 の静的検査が実際に走査する場所に置く、または検査を拡張する」ことを求める。現行の走査は TA-93 内の専用走査で `run_event.py` / `run_state.py` の 2 ファイルだけ。検査の拡張先（ta-70 `_T70_DIRS` / `check_exec_boundary.py`、CI workflow）は HO を含みうる
- このため Model B の writer（todo RED/GREEN の strict loader 以降）は着手していない

## Human 判断待ち

- **Q-1**: ST-25 / ST-26 の走査範囲。(a) TA-93 内の専用走査を正とし、Model B の新モジュールを走査対象リストに追加する（plan との乖離を status に記録して継続） / (b) plan どおり `check_exec_boundary.py` 等を `scripts/ai-loop-v2/` に拡張する（HO を含む部分は Human 適用） / (c) モジュールを既存の走査対象ディレクトリに置く

## 残タスク

- [x] 独立レビュー指摘の是正（major 1 / minor 2〜5 の塞げる部分）
- [ ] Q-1 の決定（`blocker`: 走査範囲 / `owner`: Human / `unblock_condition`: Q-1 の回答）
- [ ] todo RED/GREEN: strict loader 以降の Model B
