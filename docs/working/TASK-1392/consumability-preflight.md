# TASK-1392 着手前の依存照合

暫定照合の基準は main `2d5bd4fb`、#1391 Draft PR #1667 の `924e45c0`、#1623-a Draft PR #1669 の `18a9df0b`。#1392 の着手判定は #1391 が main にマージされた時点の固定 SHA でやり直す。

| Preflight 項目 | 固定コミットでの確認 |
| --- | --- |
| Append API と binding | #1391 head の `run_event.py:288` に `finalize_event(draft, bound_context, event_seq)`、同 :477 に `validate_append` がある。main への owner 実装の着地は確認待ち。 |
| Replan の segment 境界 | #1391 head の `run_event.py:407–420` は `plan_contract_bound` で binding を更新。`run_evidence.py:48` は `validate_stream` を呼ぶ。#1392 のトランザクション内再束縛と事後 projection の組み合わせは受入テストで実証する。 |
| #1392 所有イベント | #1391 head の `run_event.py:69,265` は旧 `state_conflict_recorded` を維持。新版の `state_transitioned` / `state_conflict` は未登録。#1391 plan の P1B-8 は新型の登録・旧名廃止を #1392 の実装と同じ変更に置く。#1392 todo の事前条件には「既存の型または拡張点」があり、現時点の head に専用の拡張点は確認できない。 |
| バイト上限と reserve | #1669 の `limits.py` は 27,042 bytes を定義。#1392 が参照する定数は #1623-a の main 着地待ち。#1391 の append 時強制はスライス B の受入まで未確認。 |

## 着手判定で解決する点

- #1392 の事前条件と P1B-8 を突き合わせ、#1392 所有型について「#1391 が既に型または専用の拡張点を提供する」ことを求めるか、「#1392 の最初の変更で #1391 の validator に登録する」ことを受け入れるかを確定する。後者は P1B-8 と一致し、前者は #1391 側に先行変更が必要になる。#1392 の承認済み計画の意味が変わる場合は Human 判断へ戻す。
- 後者を採る場合は、旧名の削除、旧・新混在の拒否、未知型の拒否、両新型を append 経由で受理する RED/GREEN を同じ差分で扱う。accepted stream を durable writer が直接作る経路がないことも検証する。
- マージ後の main SHA で受理 API・再束縛・サイズ上限を再照合し、#1329 の前後記録と C-3 ハッシュを確認する。このメモは着手承認を記録するものではない。

## 2026-11-30 更新

- #1669 は main `841b23fa` にマージ。バイト定数と fixture は main で確認済み。#1667 は同 main を取り込み、スライス B を push した。マージ後の固定 SHA で append API、バイト検査、再束縛を再照合する。
- 推奨の着手条件は二段階。着手前は #1391 が main で提供する finalize / append、segment 境界、binding、上限、旧型の現状を検査する。#1392 の最初の差分では新型を validator へ登録し、旧型・新旧混在・未知型の拒否を RED/GREEN で確定してから Model B の writer に進む。
- この解釈で todo の「型または拡張点」を満たす扱いにしてよいかを owner/Human が確定する。変更の必要性を判断するまでは承認済み plan と C-3 記録を編集しない。#1329 preflight と C-3 hash の確認も着手条件。
- 承認済みの #1392 plan は main `841b23fa` と承認 worktree `866cc0d7` で同一。SHA-256 `f02d69cf…` は保管した C-3 の plan_hash と一致。着手時はその時点の main と再照合する。

## #1667 マージ後の着手判定（2026-11-30）

- Human が C-4 を承認。#1667 は head `663318e0`・12 チェック PASS で squash merge。main の固定基準は `2ac20bc582526837edb2306cf7e5e8e932404773`。
- main に finalize / append API、再束縛 segment、27,042 bytes の append 上限があり、固定ツリーの delivery テストは 80 件 PASS。承認済み #1392 plan のハッシュ `f02d69cf…` も一致。
- Human 決定: 新型登録・旧型廃止・新旧混在拒否を #1392 の最初の差分で扱う。旧型 producer は暫定 `DurableRunStore` にも残るため、切替時は caller と固定テストを同じ差分で追従させる。
- #1329 before: M-1 ヒットなし、M-2 は `scripts/ai-loop-v2`、M-3 は 14 ファイル。変更対象には RunEvent 契約と永続化が含まれるため semantic invalidation は YES。旧 I1 例外は失効済みで、M-1〜M-3 は参考記録。after は実装差分が確定してから採取する。
- 残る着手前条件は ST-25 / ST-26 の実効的な静的走査。TA-70 は V2 を収集済み。一方、現行 `check_exec_boundary.py --dir scripts/ai-loop-v2` は main で既存の 5 件を報告（`scope_observer.py` の EXEC_TOKEN 4、`test_ratchet.py` の ARGV_HEAD 1）。既存 checker は実行トークンを検査するが、#1392 の直接イベント writer の重複を検出する経路は確認できない。
- 次工程は #1392 の対象パスと検出対象を明示した静的検査を確立し、実行・昇格プリミティブと直接 writer の正対照で FAIL を確認すること。既存 V2 5 件を理由に全体の検査を無効化せず、#1392 の対象に適用する。着手前条件が閉じるまで runtime の変更は保留。
- 固定 main の `check_source("run_state.py", source)` で正対照を実測。外部マージ呼び出しには `EXEC_TOKEN`、直接 JSONL append writer には違反 0 件。ST-26 の実行プリミティブ側は検出したが、ST-25 は専用の正対照と走査配線が必要。

## 着手前の静的検査と最初の差分

- 固定 main から `codex/task-1392-event-types` を作成。TA-93 が `run_event.py` と `run_state.py` に絞って AST と既存の実行境界検査を実行する。暫定 store の既存書き込み 3 箇所だけを一度ずつ許容。直接 JSONL writer、外部マージ呼び出し、昇格呼び出しを一時コピーに足すと検査は各 rc=1、復元後は rc=0。
- 新しい `state_transitioned` と `state_conflict` を登録し、旧型を除外。新旧混在は append / load で拒否。revision は event envelope に保持し、状態遷移 payload には from/to のみを置く。暫定 store の stale conflict producer も新型へ追従。暫定 store の position は既存の「成功遷移ごとに revision +1」の履歴から導出する。Model B では position を create / commit envelope から導出する。
- TA-70、TA-87、TA-92、TA-93（82 件）、TA-118 は standalone PASS。#1329 は変更後も対象ファイル集合に差分なし。意味上の変更は YES のまま。Model B の writer と厳密 fold は後続差分。
