---
task_id: TASK-1722
artifact_type: todo
schema_version: 1
status: draft
created_by: AI（C-3 前 draft）
---

# TASK-1722 TODO

## 👤 Human タスク

- [x] H-1: Q-1〜Q-3 を決める — owner: human（2026-12-16「全部推奨案で」: Q-1 案 A / Q-2 案 A / Q-3 案 S）
- [ ] H-2: C-3（plan.md D-3 の対応表と `KNOWN_GAPS` の確認を含む。approvals/c3.json の発行） — owner: human / depends_on: H-1
- [ ] H-3: C-4（PR レビュー・merge） — owner: human / depends_on: T-10

## 🤖 Agent タスク

### 準備

- [ ] T-01: ベースライン（変更前の test_arbiter.py 全件・Issue 再現 CLI・`sh tests/run-tests.sh` の所要時間）を evidence/test-runs/baseline.log に保存 — owner: agent / depends_on: H-2 / 🚩 既存テスト緑 / rollback: 不要（読取のみ）

### 実装

- [ ] T-02: test_arbiter.py に TC-01〜TC-08 を追加 — owner: agent / depends_on: T-01 / rollback: `git checkout -- scripts/ai-loop/test_arbiter.py`
- [ ] T-03: test_arbiter.py に AC-4 検出テスト（対応表モデル。TC-09。TC-20 はテストに足さず T-04 の証跡手順で行う）と変異用の引数口（TC-10）を追加。対応表・`KNOWN_GAPS` は plan.md D-3 の内容から変えない — owner: agent / depends_on: T-01 / rollback: 同上
- [ ] T-04: RED 実行（TC-13 / TC-14 / TC-20）→ red.log — owner: agent / depends_on: T-02, T-03 / 🚩 期待どおり FAIL / rollback: 不要（実行のみ）
- [ ] T-05: ho-paths.md の表の末尾に 7 行（#1226 の 5 行 + `.claude/commands/**/*.md`・`.claude/agents/**/*.md`）と「パターンマッチの例」を追加、件数下限・docstring を更新 — owner: agent / depends_on: T-04 / rollback: `git checkout -- docs/ai/ai-loop/ho-paths.md scripts/ai-loop/test_arbiter.py`
- [ ] T-06: GREEN 実行 → green.log — owner: agent / depends_on: T-05, T-08c（最終形の表で取る。表・テストを再編集したら GREEN・同期・drift を取り直す / R-030） / 🚩 全 PASS / rollback: 不要
- [ ] T-07: 変異注入（TC-15 / TC-10 / TC-10b / TC-10c / TC-10d / TC-17）→ mutation.log — owner: agent / depends_on: T-06 / 🚩 5/5 + AC-4 / rollback: 不要（scratchpad の一時ファイルのみ）
- [ ] T-08: `sh scripts/sync-plugin-plangate.sh` → 同梱写しを上流表の無い cwd で test_arbiter.py（TC-11 / TC-12） — owner: agent / depends_on: T-06, T-08c（同期・drift 確認は元文書の最終形に対して行う / R-024） / 🚩 drift 0・source が同梱 / rollback: `git checkout -- plugin/plangate/skills/ai-loop-cycle/`
- [ ] T-08b: `tests/extras/ta-125-ho-paths-parity.sh`（番号の空きを再確認） と README 1 行を追加、ta-30 TC-08 を上流表の無い cwd で実行する形に変更、TC-18 / TC-19 — owner: agent / depends_on: T-08 / 🚩 positive control で FAIL / rollback: `git rm tests/extras/ta-125-ho-paths-parity.sh` + `git checkout -- tests/extras/README.md tests/extras/ta-30-install-skills.sh`
- [ ] T-08c: ho-paths.md「touches-HO 判定ルール」節に残存脅威（K-3）の 1 段落を追加（T-06 より前に行う） — owner: agent / depends_on: T-05 / rollback: `git checkout -- docs/ai/ai-loop/ho-paths.md`

### 検証

- [ ] T-09: `sh tests/run-tests.sh`（TC-16）→ run-tests.log — owner: agent / depends_on: T-08, T-08b, T-08c / 🚩 新規 FAIL 0・所要 +60 秒未満 / rollback: 不要

### 完了

- [ ] T-10: V-3 を 2 ラウンド以上（§7-quater）、handoff.md（K-1 の `KNOWN_GAPS` / K-2 / K-3 / K-4 を既知課題・V2 に） — owner: agent / depends_on: T-09 / rollback: 不要（docs/working のみ）

## ⚠️ 依存関係

- T-01 は C-3 APPROVED（H-2）まで開始しない
- T-05 の追加行数は H-1（Q-1 案 A）で 7 行に確定
