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

> レビュー日時: 2026-12-16（R1〜R3、Human 決定後に R4〜R9）
> レビューア: Codex CLI 0.171.0（`codex exec --sandbox read-only`、モデルは CLI 既定。ファイル変更・テスト実行なし）。各ラウンドで設計妥当性レーンとコードベース整合レーンを 1 プロンプトに併記
> 判定: **WARN**（R9 で収束、R10 で R9 是正の有効性を確認・新クラス 0）— 累計 critical=0, major=32, minor=12（R-NNN 単位。R-036 は R7 の 3 件を集約した 1 件）。全件を plan / test-cases / todo に反映済み。WARN の理由: K-4 を Human レビューに置いていること、R10 は Codex 不可のため別モデル（Claude）で実施したこと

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
| R-025 | R5 | major | 不正パス（`./`・`..`）が代表・深さ代表を兼ね、unsafe-path で (iv) を通る | reflected | plan D-3-2(p)(vi) / TC-10c(k)(l) | R-007・R-011 と同型 |
| R-026 | R5 | major | 同一キー内で `KNOWN_GAPS` を大文字表記に差し替えて陳腐化を隠せる | reflected | plan D-3-2(p) / TC-10c(m) | R-009・R-021 と同型 |
| R-027 | R5 | major | `realpath` 一致は symlink 先の別表を読んでも成立 | reflected | plan D-3-4 / TC-10d | R-019・R-023 と同型 |
| R-028 | R5 | major | **新クラス**: TC-10b の変異入力が正本固定と衝突 | reflected | plan D-3-4（解決と検査を分離）/ TC-10b | |
| R-029 | R5 | major | **新クラス**: TC-20 の RED 期待値の集計単位が深さ代表追加と不一致 | reflected | plan D-3-5 / TC-20 | |
| R-030 | R5 | minor | GREEN が最終形より前に取得され得る | reflected | plan S-2 / todo T-06 ← T-08c | R-024 と同型 |
| R-031 | R6 | major | **新クラス**: 組単位の失敗集合では、組に帰属しない失敗（未登録キー等）を返せない | reflected | plan D-3-5（種別付き失敗リスト）/ TC-10 | |
| R-032 | R6 | major | **新クラス**: TC-20 の旧版入力が通常の全件 GREEN と衝突 | reflected | plan D-3-5 / TC-20 を証跡手順に | |
| R-033 | R6 | major | TC-17 に解決と検査の分離が未反映 | reflected | plan D-4 / TC-17 | R-028 と同型 |
| R-034 | R6 | minor | 正規形に NUL の拒否が無い | reflected | plan D-3-2(p) 文字集合 / TC-10c(n) | R-025 と同型 |
| R-035 | R7 | major | **新クラス**: 旧表入力で `depth` が併発し TC-20 の期待（`pair` 以外 0 件）を満たせない | reflected | plan D-3-5 / TC-20 | `depth` 6 キーを完全一致で期待 |
| R-036 | R7 | major | TC-20 の分離が S-1 に未反映 / TC-17 の入力・検査項目・T-07 未整備 / NUL と空白の変異が未分離 | reflected | plan S-1・D-4 / TC-10c / TC-17 / todo T-07 | R-028・R-032・R-033・R-034 と同型（是正漏れ） |
| R-037 | R8 | major | TC-20 が組内の失敗検査項目の欠落を見逃す | reflected | plan D-3-5 / TC-20（各組 `{ii, iv}` 完全一致） | R-035 と同型 |
| R-038 | R8 | minor | TC-20 の期待セルが余分な `\|` で分割 | reflected | test-cases TC-20 | Codex は新クラスと判定。表記の誤り（作業順・入力・判定の層ではない）のため、回避クラス台帳には入れない（下記「収束状況」参照） |
| R-039 | R8 | minor | `KNOWN_GAPS` 側の NUL と空白が未分離 | reflected | TC-10c (n2)(n3) | R-036 と同型 |
| R-040 | R9 | major | `{ii, iv}` 完全一致でも (iv) 内の直接照合の欠落を検出できない | reflected | plan D-3-2(iv) iv-a/iv-b 分離 / TC-10c(o) / TC-20 `{ii, iv-b}` | R-037 と同型 |
| R-041 | R9 | major | NUL・空白の変異が文字集合検査の欠落を他の `form` 失敗で隠せる | reflected | plan D-3-5 `form` 理由 / TC-10c(n)〜(n3) | R-033 と同型 |
| R-042 | R10 | minor | TC-10c 行末に重複断片 `、(m) は form または gap` があり列が 6 つ | reflected | test-cases TC-10c | 表記の誤り（台帳に入れない） |
| R-043 | R10 | minor | `pair` の失敗検査項目の値域が `ii/iii/iv` のまま（R-040 の追従漏れ） | reflected | plan D-3-5 | 先行一致への誤依存（R-022）と同型 |
| R-044 | R10 | minor | `form` の理由の値域・併発の扱いが D-3-5 本文に無い | reflected | plan D-3-5 | 失敗種別の併発（R-035）と同型 |
| R-024 | R4 | minor | **新クラス**: 同期後に元文書を変更でき、drift 証跡が失効 | reflected | todo T-08 ← T-08c、T-08b ← T-08 | |

`reflected_in(commit)`: R-001〜R-019 は本 plan パッケージの初回コミット（a8f468f5）、R-020〜R-024 は 4b9b9b56、R-025〜R-041 は Human 決定反映の後続コミット。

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
| 変異用入力と正本固定の衝突 | 並べ替えた一時表を渡すと正本照合で落ち、正本を読むと並べ替えを検証しない | R5 | 解決関数と検査関数の分離（R-028） | R4 は並べ替え正常系と解決元固定を別々に規定し、同じ入口で両立する条件を見ていなかった |
| RED の集計単位の不一致 | 深さ代表で既存キーが新規パターンを参照し、RED 対象が「新規行 7」から「キー 9」にずれる | R5 | 組単位の失敗集合で完全一致（R-029） | R4 で深さ代表を足した是正が、RED 期待値の単位に波及することを見ていなかった |
| 組に帰属しない失敗の欠落 | 未登録キーを足しても、既存の組が全部正常なら失敗集合が空 | R6 | 種別付き失敗リスト（R-031） | R5 は RED の粒度を組に揃えた是正で、その返却形式が他の検査条件を表せるかを見ていなかった |
| RED 専用入力と通常テストの衝突 | 旧版の表を期待する TC-20 が GREEN の全件実行で落ちる | R6 | 証跡手順に分離（R-032） | R5 は比較単位だけを直し、同じテストが GREEN でも収集されることを見ていなかった |
| 失敗種別の併発 | 旧表を与えると `pair` に加えて `depth` も失敗し、期待値「他 0 件」が成立しない | R7 | 併発する種別も完全一致で期待（R-035） | R6 は種別と実行経路を分けたが、旧表入力で複数の種別が同時に出る条件を照合していなかった |
| 同期後の証跡失効 | T-08（同期・drift）の後に T-08c で元文書を変更できる | R4 | 依存順の固定（R-024） | R1〜R3 の配布版指摘は実行時の解決元に集中し、作業順と証跡の鮮度の層を見ていなかった |

## 未収束の扱い（R3 時点・解決済み）

- Human 判断待ちだった Q-3 は 2026-12-16 に案 S（対応表モデル）で決定。R4 以降は対応表モデルに対して実施

## 収束状況（R4〜R9 / 2026-12-16）

| ラウンド | 新クラス数 | 指摘（major / minor） |
|---|---|---|
| R4 | 3 | 4 / 1 |
| R5 | 2 | 5 / 1 |
| R6 | 2 | 3 / 1 |
| R7 | 1 | 3 / 1（R-036 は 3 件を集約） |
| R8 | 1（Codex 判定。R-038 は表記の誤りのため台帳に入れない） | 1 / 2 |
| R9 | **0** | 2 / 0（いずれも既存クラスと同型） |

- **収束**: R9 で新しい回避クラスが出なかった（§7-quater。指摘ゼロではない）。R9 の同型 2 件（R-040 / R-041）は是正済みだが、是正後のラウンドは実施していない
- R4 以降に出たクラスはすべて、AC-4 の検査関数の**結果契約と証跡手順**（空集合・先行一致・種別の帰属・旧表入力・失敗種別の併発）の層。対応表モデルの検出対象そのもの（EH-3 キー集合の過不足）を素通りする経路は R4〜R9 で示されていない

## R10（2026-12-17 / 是正の検証ラウンド）

- レビューア: **Claude 独立サブエージェント**（読み取り専用）。Codex CLI はワークスペースのクレジット切れで実行不可（`codex exec` rc=1）。Human 指示により代替。R1〜R9 とモデルが異なる
- 方法: `scripts/ai-loop/arbiter.py` の `_ho_pattern_to_regex` / `boundary_check` / `parse_ho_paths_table` を 85a25c72 版と現行の ho-paths.md に当てて実測
- 実測で確認: TC-20 の 15 組が `{ii, iv-b}`（旧表で clean、写像先単体は一致）/ TC-17 が `{iv-a, iv-b}`（`*` は `/` を跨がない）/ TC-10c(o) が `iv-a` のみ / NUL・空白は `boundary_check` で clean のため `form` charset が唯一の検出点（R-041 の是正は必要かつ有効）
- 推測（未実行）: TC-10b 並べ替え正常系・TC-20 と GREEN 全件の非衝突
- 指摘: minor 3（R-042〜R-044）、**新クラス 0**。是正は同型のため R11 は実施しない

| ラウンド | 新クラス数 | 指摘（major / minor） |
|---|---|---|
| R10 | **0** | 0 / 3 |

- 残存脅威: plan.md K-1〜K-4。特に K-4（代表パスの網羅性は Human レビューに置く）は Human 決定で受け入れたトレードオフ

## V-3（実装後外部レビュー / exec 2026-12-18）

- レビューア: **Codex 不可・別モデルで代替**。Codex CLI はワークスペースのクレジット切れで実行不可（§7-ter の unavailable。Human 指示により Claude の独立サブエージェント〔読み取り専用〕で代替）。代替観点: 別コンテキストの独立エージェントが実装差分を実行ベースで検証。未充足リスク: R1〜R9 と異なるモデル系統の視点が欠ける
- 対象: `85a25c72..HEAD` の ho-paths.md / test_arbiter.py / ta-125 / ta-30 / README

### V-3 R1（2026-12-18 / 設計整合・素通り経路）

- 実測: test_arbiter.py 277 件 OK、ta-125 単独 PASS、harness 経由で ta-125 TC-01・ta-30 TC-08 PASS。配布写しのパース結果 28 件が正本と一致
- 7 パターンの別表記（空ベース名・`//`・末尾 `/`・ゼロ幅文字・拡張子違い）: HO / unsafe-path / clean が EH-3 と同範囲（実行確認）
- 指摘（すべて info、**新クラス 0**）:

| ID | severity | status | reflected_in | notes |
|---|---|---|---|---|
| R-045 | info | accepted | — | ta-30 を standalone 実行すると `FIXTURES_DIR` 未設定で TC-08 が FAIL（既存の harness 専用設計。本変更と無関係）。standalone 結果を証跡に使わない |
| R-046 | info | accepted | — | 深さ代表は抜き取りで全深さを保証しない。K-4 と同型（既知クラス） |
| R-047 | info | V2 | handoff §3 | `.codex/config.toml` は arbiter / EH-3 とも HO 外。将来 config で hook を無効化できるなら迂回経路。#1226 の範囲判断のため本 PBI 外 |

### V-3 R2（2026-12-18 / R1 と是正そのものを疑う）

- 焦点: `resolve_ho_parity_sources` の順序変更で上流が skip に落ちる経路、ta-125 のモジュール取り違え、ta-30 TC-08 変更の set -eu 下の中断・誤 PASS、CI（ubuntu）での正常系
- 実測: ta-125 `run=1 skipped=0 ok=True`、test_arbiter.py 277 件 OK、上流と同梱写しが cmp 一致。他はコード読解（推測と明記）
- 指摘（**新クラス 0**）:

| ID | severity | status | reflected_in | notes |
|---|---|---|---|---|
| R-048 | minor | accepted | handoff §2 | symlink 検査が ho-paths.md 側のみで、`check-plan-hash.sh` が symlink ならリンク先を正本として照合する（推測）。R1 の「解決元検査」と同型。前ラウンドが見なかった理由: R1 は表側の解決元だけを対照にした。上流の正本は実ファイルで変更は C-4 で人が見るため、再編集（証跡の取り直し）は行わない |
| R-049 | info | accepted | — | ta-125 harness で root の cd が失敗すると set -e で全体停止（PASS にはならない。他 extras と同形） |
| R-050 | info | — | — | TC-08 の一時 cwd 実行で arbiter の cwd 段を確実に外せている（是正有効の確認） |

### V-3 収束

| ラウンド | 新クラス数 | 指摘（major / minor / info） |
|---|---|---|
| V-3 R1 | **0** | 0 / 0 / 3 |
| V-3 R2 | **0** | 0 / 1 / 2 |

- 2 ラウンド連続で新しい回避クラスなし（§7-quater の下限 2 ラウンドを充足）。残存脅威は plan.md K-1〜K-4 と R-048
