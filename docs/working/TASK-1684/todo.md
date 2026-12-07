# TASK-1684 EXECUTION TODO

## Mode

high-risk（plan.md「Mode判定」）。実装タスクは `rollback:` 必須。

## 🤖 Agent タスク

### 1. 準備

- [ ] T-01 Q-1 の決定（案 A、Human 決定 2026-12-03）と C-3 の結果を decision-log.jsonl に記録 — owner: agent / depends_on: H-2 / 🚩 / rollback: 不要（記録のみ）
- [ ] T-02 変更前ベースラインを 2 回採取（`sh tests/run-tests.sh`、`Results:`・base pass・extras 件数）→ `evidence/test-runs/baseline.log` — owner: agent / depends_on: T-01 / 🚩 2 回一致 / rollback: 不要（読取のみ）

### 2. 実装

> **exec の最初の工程**（C-2 打ち切り時の Human 決定 2026-12-03）: runner を変える前に ta-121 を書き、RED を確認する。C-2 で確定できなかったシェル実装依存の挙動は、ここでの実測で確定する。

- [ ] T-03 `tests/extras/ta-121-extras-selection.sh` を**先に**作成（TC-01〜TC-11 / TC-E2〜E19、契約 TC-C1〜C6 を満たす形）、変更前 runner で RED を確認 — owner: agent / depends_on: T-02 / 🚩 RED / rollback: `git rm tests/extras/ta-121-extras-selection.sh`
- [ ] T-03a C11〜C16 の各クラスに対応するケース（test-cases.md「クラス別の実測」）を **bash と dash の両方**で実行し、シェルごとの結果を `evidence/test-runs/class-<shell>.log` に保存（変更前 runner では RED、T-05 後に両シェルで GREEN） — owner: agent / depends_on: T-03 / 🚩 両シェルの結果が一致 / rollback: 不要（実行のみ）
- [ ] T-03b 実行環境に dash が無い場合は、導入するか CI（ubuntu の `sh` = dash）の実行結果を証跡にする。片方のシェルだけの結果で GREEN と記録しない — owner: agent / depends_on: T-03a / rollback: 不要
- [ ] T-03c 変異注入: test-cases.md「変異注入」表の全行を scratchpad の runner 複製に 1 つずつ入れ、各変異で対応するケースが落ちることを両シェルで確認し `evidence/test-runs/mutation.log` に保存（T-09 を exec の早い段階に前倒しし、T-05 の後に実施） — owner: agent / depends_on: T-05 / 🚩 全変異で FAIL / rollback: 不要（複製上）
- [ ] T-04 sandbox 構成が ta-72 パターン（plan U-1 closed）と一致することを確認し decision-log に記録 — owner: agent / depends_on: T-03 / rollback: 不要
- [ ] T-05 `tests/run-tests.sh` に D-6 の処理順（手順 0〜9）で D-1〜D-3 と D-4 層 1（読み取り直後の空代入、`unset` は書かない）を実装（Q-1 案 A のため `[base]` 行を出す。base スキップ env は足さない） — owner: agent / depends_on: T-03 / 🚩 ta-121 GREEN / rollback: `git checkout origin/main -- tests/run-tests.sh`
- [ ] T-06 `ta-61` の子起動 4 箇所（:438 / :445 / :1214 / :1224）に `PG_EXTRAS_INCLUDE= PG_EXTRAS_EXCLUDE=` を前置（D-4 層 2） — owner: agent / depends_on: T-05 / 🚩 / rollback: `git checkout origin/main -- tests/extras/ta-61-extra-contract.sh`
- [ ] T-07 `tests/extras/README.md` に env と規約上の制約（unset 集合に足さない・glob 行固定）を追記し、diff が純追加か確認 — owner: agent / depends_on: T-05 / rollback: `git checkout origin/main -- tests/extras/README.md`
- [ ] T-08 `evidence/test-yml-matrix.patch` を作成し、作業ツリーを汚さずに `git apply --check` で検証 — owner: agent / depends_on: T-05 / 🚩 / rollback: `git rm` 当該 patch

### 3. 検証

- [ ] T-09 最終確認として、T-06〜T-08 の変更後に T-03c の変異注入を両シェルで再実行し、全変異で FAIL のままであることを確認 — owner: agent / depends_on: T-08 / rollback: 不要（複製上）
- [ ] T-10 `ta-61`・`ta-26`・`ta-72` を standalone で実行（TC-R1〜R3） — owner: agent / depends_on: T-06 / 🚩 / rollback: 不要
- [ ] T-11 TC-I1a（ta-121 なし複製で S-0 と完全一致）・TC-I1b（全件の増分内訳）・TC-I2（shard env を設定したシェルで 2 shard、`[base]` 一致）を実行し `evidence/test-runs/` に保存 — owner: agent / depends_on: T-10 / 🚩 / rollback: 不要
- [ ] T-12 Replan Triggers の機械値（ta-121 ≤ 30 秒・ta-61 shard wall ≤ S-0 の ta-61 所要 + 60 秒・全件 wall ≤ S-0 + 60 秒）を照合 — owner: agent / depends_on: T-11 / rollback: 不要

### 4. 完了

- [ ] T-13 status.md / INDEX.md 更新、handoff.md 作成（AC-5 は未完了として既知課題に記載） — owner: agent / depends_on: T-12 / rollback: 不要
- [ ] T-14 PR を Ready にする前に patch を最新 main で `git apply --check` 再実行 — owner: agent / depends_on: T-13 / rollback: 不要

## 👤 Human タスク

- [x] H-1 ruleset の必須チェックが `Markdown lint` のみであることを確認（job 名変更の影響確認） — Human 確認済み 2026-12-03
- [ ] H-2 C-3: plan / todo / test-cases / review-self / review-external を確認し、APPROVED の c3.json を発行（Q-1 は 2026-12-03 に案 A で決定済み） — exec 前ゲート
- [ ] H-3 C-4: PR レビュー・merge
- [ ] H-4 merge 後に `evidence/test-yml-matrix.patch` を `.github/workflows/test.yml` へ適用（HO パス）
- [x] H-5 Issue #1684 の AC-3 文言を案 A に修正（Human 実施済み 2026-12-03）

## ⚠️ 依存関係（Agent ↔ Human）

- T-01 ← H-2（C-3 APPROVED。Q-1 は決定済み）
- H-4 ← H-3（runner 変更が main に入ってから matrix を当てる。逆順だと shard env が無視され両 job が全件を回す）
- AC-5 記録（agent）← H-4 適用後の main 実行
