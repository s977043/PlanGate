---
task_id: TASK-1722
artifact_type: review-external
schema_version: 1
status: draft
verdict: WARN
reviewer_tool: codex
created_by: orchestrator
---

# TASK-1722 外部AIレビュー結果（C-2）

> レビュー日時: 2026-12-16（R1〜R3）
> レビューア: Codex CLI 0.171.0（`codex exec --sandbox read-only`、モデルは CLI 既定。ファイル変更・テスト実行なし）。各ラウンドで設計妥当性レーンとコードベース整合レーンを 1 プロンプトに併記
> 判定: **WARN**（未収束）— 累計 critical=0, major=15, minor=4。全件を plan / test-cases / todo に反映済み。R3 で新クラス 2 件が出たため収束していない

## 外部レビュー実行可否（必須）

実行済み（executed）・finding は下記。

## ラウンド設計（review-principles.md §7-quater）

- 下限 2 ラウンド（high-risk・承認境界）。R1〜R3 を実施
- R2 以降は前ラウンドの是正だけを攻撃させた（プロンプトに R-NNN の是正内容を渡し、「別経路で同じ目的を達成できないか / 是正が新しい穴を作っていないか / fail-closed が正常系を壊していないか」）
- **収束状況: 未収束**。R2 で 1 件、R3 で 2 件の新クラス。いずれも AC-4 の「シェルパターンを合成パスへ展開する」モデルに由来するため、打ち切りではなくモデルを疑う時点と判断し、plan.md Q-3 として Human に上げた（R4 は Q-3 の結論を待つ）

## 指摘一覧（追記専用）

| R-NNN | ラウンド | severity | 指摘 | status | reflected_in | notes |
|---|---|---|---|---|---|---|
| R-001 | R1 | major | AC-4 が実在ファイルの深さしか検証しない。`*/*.md` 追加でも固定 2 階層止まり | reflected | plan D-3 / Q-1 / TC-17 | 合成パスを常に作る |
| R-002 | R1 | major | AC-4 抽出が一部の arm の脱落を見逃す | reflected | plan D-3-1 / TC-10(b) | 全行消費 |
| R-003 | R1 | major | 現行 CI では AC-4 が回帰を止めない（写しでは skip） | reflected | plan D-3-5 / Q-2 | ta-125 案 |
| R-004 | R1 | major | 配布版テストが cwd の上流表で通り得る | reflected | plan S-4 / TC-12 | |
| R-005 | R1 | major | RED 入力に `allowed_paths` が無く priority 1.5 で escalate する | reflected | plan D-4 / TC-06 / TC-14 | |
| R-006 | R1 | major | 改名・symlink・大文字小文字の適用境界が無い | reflected | plan K-3 | 残存脅威として記録 |
| R-007 | R1 | minor | `..` の期待値が曖昧（unsafe-path で素通り） | reflected | test-cases エッジケース | |
| R-008 | R1 | minor | 所要時間の比較元が無い | reflected | plan S-0 / Replan | |
| R-009 | R2 | major | **新クラス**: 例外表の陳腐化（表にある差が消えても検出しない） | reflected | plan D-3-3 / TC-10(d)(e) | 完全一致に |
| R-010 | R2 | minor | `<pat>` の許容文法が未定義 | reflected | plan D-3-1 / TC-10(c) | |
| R-011 | R2 | major | 複数 `*`・接尾辞・空展開の規則が無い | reflected | plan D-3-2 | R-001 の是正漏れ |
| R-012 | R2 | major | ta-125 が skip を判別できない・runner への伝播条件が無い | reflected | plan Q-2 / TC-18 | R-003 の是正漏れ |
| R-013 | R2 | major | CI の ta-30 TC-08 が配布表の自立性を保証しない | reflected | plan Q-2 / TC-19 | R-004 の CI 側 |
| R-014 | R3 | major | 例外表のキーがパス文字列だけで、同名の追跡パスを吸収する | reflected | plan D-3-3 / TC-10(c2) | R-009 の是正漏れ |
| R-015 | R3 | major | 「リテラル文字」の許可集合が未定義（`$` 等） | reflected | plan D-3-5 / TC-10(c) | R-010 の是正漏れ |
| R-016 | R3 | major | 大文字小文字の差が新規 5 パターンにも及ぶ | reflected | plan K-2 | arbiter 変更が要るため V2 |
| R-017 | R3 | major | **新クラス**: 独立直積の候補数に上限が無い | reflected | plan D-3-4 / TC-10(c3) | |
| R-018 | R3 | major | **新クラス**: `git ls-files` が別 index を読んでも検知できない | reflected | plan D-3-4 | |
| R-019 | R3 | minor | `ho_paths_source` が symlink 先・パス表記差を保証しない | reflected | TC-19 | |
| R-020 | R4 | major | **新クラス**: 代表パスを空にすると (iii)(iv) を実行せずに通る | reflected | plan D-3-2(o) / TC-10(i) | 件数 1〜3 |
| R-021 | R4 | major | `KNOWN_GAPS` の削除・差し替えを検出できない | reflected | plan D-3-3(vi) / TC-10(j) | 「例外の陳腐化」と同型。深さ代表の必須化 |
| R-022 | R4 | major | **新クラス**: (iv) が first-match の返却パターンに依存し、表の並べ替えで正常な HO が FAIL | reflected | plan D-3-2(iv) / TC-10b | 写像先単体の一致 + boundary を分離 |
| R-023 | R4 | major | ta-125 の HO 表が cwd 依存で解決される | reflected | plan D-3-4 / TC-18(e) | 「解決元のすり替え」と同型 |
| R-024 | R4 | minor | **新クラス**: 同期後に元文書を変更でき、drift 証跡が失効 | reflected | todo T-08 ← T-08c、T-08b ← T-08 | |

`reflected_in(commit)` は本 plan パッケージの初回コミット（C-3 前の draft）。

## 回避クラス台帳（追記専用）

| クラス | 代表例（最小再現） | 検出ラウンド | 是正 | 前ラウンドが見つけられなかった理由 |
|---|---|---|---|---|
| 検出の深さ不足 | `.codex/hooks/*.sh` に縮めても実在ファイルが直下だけなら AC-4 が通る | R1 | 合成パス（R-001） | — |
| 抽出の部分脱落 | arm 1 行の改行変更で抽出から落ちる | R1 | 全行消費（R-002） | — |
| CI 不到達 | 写しでは AC-4 が skip | R1 | ta-125（R-003） | — |
| 解決元のすり替え | cwd の上流表で配布版テストが通る | R1 | 隔離 cwd（R-004） | — |
| 例外の陳腐化 | 是正済みの差が例外表に残り、同じ組の退行を再び許す | R2 | 完全一致（R-009） | R1 には例外表そのものが無かった（R-001 の是正で生まれた） |
| 候補数の爆発 | `*` 15 個で 1,400 万候補、CI 10 分枠を消費 | R3 | 上限で即 FAIL（R-017） | R2 は直積展開（R-011）を導入した直後で、量の軸を見ていなかった |
| 検査母集団のすり替え | `GIT_INDEX_FILE` 等で別 index を読ませても exit 0 | R3 | env 隔離 + toplevel 照合（R-018） | R2 は「テストが実行されたか」（testsRun）を見ており、実行の入力が正しいかの層を見ていなかった |
| 代表検査の空集合通過 | 対応表の代表パスを `[]` にすると (iii)(iv) が 0 回実行で PASS | R4 | 件数 1〜3 を検査（R-020） | R1〜R3 は展開モデルで、代表パスを渡す入口が存在しなかった（Q-3 のモデル変更で生まれた） |
| 先行一致への誤依存 | 表の行順を入れ替えると HO のままでも (iv) が FAIL | R4 | 写像先単体の一致と boundary を分離（R-022） | 旧モデルは HO 判定の値だけを見ており、返却パターン文字列への依存は R4 の設計で入った |
| 同期後の証跡失効 | T-08（同期・drift）の後に T-08c で元文書を変更できる | R4 | 依存順の固定（R-024） | R1〜R3 の配布版指摘は実行時の解決元に集中し、作業順と証跡の鮮度の層を見ていなかった |

## 未収束の扱い

- Human 判断待ち: plan.md Q-3（案 S: 展開をやめて対応表モデルにする / 案 K: 展開モデルで R4 以降を続ける）
- 案 S なら R-009/R-011/R-014/R-017 のクラスは構造的に消えるため、R4 は対応表モデルに対して行う
