# TASK-1392 Current State

> 更新: 2026-12-26

> **2026-12-26 JST 現在**: exec。C-3 APPROVED。main `79a03f1f` を取り込み、第 1 便（Preflight と #1391 側の変更）を commit 済み（push 前の差分照合待ち）。詳細は `status.md` の先頭の節。

> **2026-12-24 JST 時点（4 回目の改訂、履歴）**: `77cfa65f` の独立レビューの指摘 6 件を R-220〜R-225 として plan 一式に反映。設計・上限・200 ms は不変。次は Human C-3（確認事項 9 件）。この改訂自体の独立レビューは未実施。

> **2026-12-24 JST 時点（3 回目の改訂、履歴）**: 200 ms の合否を実際に使う形の履歴に限定する Human 決定と、再レビューの指摘を R-202〜R-219 として plan 一式に反映（L-4 / L-5 を含む）。次は Human C-3（確認事項 9 件）。この改訂自体の独立レビューは未実施。

> **2026-12-24 JST 時点（2 回目の改訂、履歴）**: 両レーンの再レビューと Human 決定（入力の上限、halt の方針）を R-186〜R-201 として plan 一式に反映。次は Human C-3（確認事項 9 件）。この改訂自体の独立レビューは未実施、L-4 / L-5 は本文が未着。

> **2026-12-24 JST 時点（1 回目の改訂、履歴）**: 案 A + B（Human 決定 2026-12-23）と再レビューの指摘を R-175〜R-185 として plan 一式に反映。再レビューは反例レーンのみ有効（設計レーンは読み取り制限で未実施）。未収束（新クラス 2 件）。次は両レーンの独立再レビュー、その後に新しいハッシュで Human C-3。

> **2026-12-23 JST 時点（履歴）**: 独立レビューの指摘と Human 決定（案 A）を R-162〜R-174 として plan 一式に反映。未収束（新クラス 3 件）。次は独立再レビュー、その後に新しいハッシュで Human C-3。

> **2026-12-19 JST 時点**: #1735 は main e987fec8 に反映済み。Q-2(b) は #1395 の別 PR。更新版 plan.md の SHA-256 に対する Human C-3 再承認待ち。旧ハッシュは無効。以下の日付付き記録は履歴。

> **2026-12-11 時点**: フェーズ C-3 待ち。Replan B の C-2 は R6 で収束（新クラス 0）、簡易 C-1 は PASS with WARN。次: Human が plan.md sha256 `d635144b…` で `approvals/c3.json` を発行し、#1391 への増分 API 依頼（`replan-proposal.md` §8）を Human が投稿。exec は #1391 API が main に入るまで BLOCKED。以下の「フェーズ」節は 2026-10-23 時点の記録。詳細は `status.md`

> **2026-12-04 時点（2）**: フェーズ verify（L-0 / V-1）。Q-1 = (a)。Model B（`run_store.py`、TA-122）を実装し、V-1 は WARN。次: ST-32 を CI の実測で判定し、Q-2（delivery_runtime の移行）の Human 判断を待って handoff。詳細は `status.md`。
>
> **2026-12-04 時点**: フェーズ BLOCKED。exec の最初の差分（PR #1672）と独立レビューの是正は完了。Model B のモジュール配置が Q-1（ST-25 / ST-26 の走査範囲、`status.md`）の Human 判断待ち。以下は 2026-10-23 時点の記録。

## フェーズ: exec
## 進捗: 第 1 便（main の取り込みと #1391 側の変更）。store の変更は第 2 便以降。

## 直近の完了タスク

- 普通の値だけの大きな commit と ST-32b の残りの計測を「合否あり」に変更、p95 での見込みの明記、conflict で古くなった Decision の作り直し、decision-log の補完（2026-12-24、R-220〜R-225）
- 200 ms の合否の範囲（「合否あり」と「記録のみ」）、普通の形の計測、終了用の証拠の再試行、`create_run` と halt evidence の境界の反映（2026-12-24、R-202〜R-219）
- 入力の上限（入れ子 12 段、1 回の commit は 8,192 要素・2 MiB、整数は符号付き 64 bit）、終了か停止かの方針、計測 fixture の条件、例外の漏れの反映（2026-12-24、R-186〜R-201）
- 案 A + B の反映: prefix の複製を省く引数、必ず終了できる予約、tail の要素数の軸、`TypeError` の修正方針ほか（2026-12-24、R-175〜R-185）
- 独立レビューの反映: 要素数の上限、書いたものを読み直す検査、lock file 作成の競合、入れ子の上限ほか（2026-12-23、R-162〜R-174）
- C-3 承認: Human が `bin/plangate approve` で発行（2026-10-23。c3.json は承認に使った worktree に untracked で保管）
- #1393 PF-5 への追従: terminal reserve を event 全体基準・envelope overhead 0・`limits.py` 出典に変更（2026-10-23、R-105〜R-108）
- C-3 準備の改訂: #1422 owner 凍結・SnapshotInvalid の扱い・#1393 I-11 / PF-5 参照・#1391 現状・P1〜P4 を反映（2026-10-22）

- C-2 R12: 両レーン収束。是正漏れ R-095〜R-098 を記述で閉じ、残存脅威モデルを記録（2026-09-28）
- C-2 R1〜R11（R-017〜R-094）と Human 決定の反映（2026-09-25〜28。経緯は INDEX と review-external）

## 現在のタスク

- なし。第 1 便（Preflight、`VALIDATOR_REF` /2、`resume_stream(adopt_prefix=)`、ST-61、ST-53a〜f）は commit 済みで、push 前の差分照合待ち。ST-59b と ST-53c の schema 4 部分は第 2 便

## ブロッカー

- なし（第 1 便の範囲）。テスト以外での利用と rollout は、保存データの棚卸しが終わるまで不可。

## 次のアクション

オーガナイザーが第 1 便の差分を照合して push した後、第 2 便（store の変更）に入る。

### 過去の判断（現行の着手許可には使わない）

- #1391 が consumable になり、`limits.py` が main に入り、#1329 preflight を通ったら exec に着手する（todo Preflight）

## 計画からの乖離（C-2 の Human 決定による設計変更）

- 永続化モデルを A から B（envelope `kind` + events のみ保存、ほかは導出）へ変更（R-017）
- 冪等性（transaction_id / replay）を first slice から外し、CAS を revision + position に（R-046 / R-049）
- 応答を失ったときの回復は #1395 が stream から導き直す契約（R-060）
- halt marker と pending marker で停止・耐久性不明・Run の消失を永続化（R-071 / R-077）
- 1 回の呼び出しは 1 つの dirfd に束ね、root の同一性を lock 後に照合（R-090 / R-095）
- `load_run` 自身の dir flush は削除（R-089）
