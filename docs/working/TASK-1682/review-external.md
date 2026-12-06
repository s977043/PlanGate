# TASK-1682 外部レビュー結果（C-2）

> 追記専用。指摘は R-NNN で採番し、計画本体への反映は 1 回だけ確定する（`Refs: R-NNN`）。
> ラウンド設計: review-principles §7-quater（high-risk + 外部作用 → 2 ラウンド以上）。各ラウンドで Codex と独立サブエージェントを併用。

## R1（2026-12-04、対象 HEAD `9b33d825` + 作業ツリー）

### R1-a: Codex（静的読解。同期・テストの実行なし）

| ID | severity | 要旨 | 回避クラス |
|---|---|---|---|
| R-001 | major | Codex のリポジトリ側ミラー（`.codex/skills/`）は CI が SKILL.md を要求する一方、`install-plangate-skills-to-codex.sh` は `scripts/` をコピーしない。配布経路ごとの契約が未定義 | C1 配布経路間の実行物欠落 |
| R-002 | major | ソース欠損の非ゼロ終了と配布物保持が結びついていない。既存 ai-loop の Python 削除ループに guard は無く、`spec_missing` は終端で警告のみ。1 件欠損は `stale=1, base=3` で guard を通過し、配布物が先に消える。空一覧は `0/0` で素通り | C2 必須入力の欠損・空集合 |
| R-003 | major | 正本 `SKILL.md` の消失・rename は汎用 skills ループで読み飛ばされ、専用一覧（Python 4 件）の検査に含まれない | C2 |
| R-004 | major | CI の Plugin drift 判定は `git diff --quiet` で未追跡ファイルを拾わない（同 workflow の Codex 側は `git status --porcelain` を使うと明記）。HO パッチ案は path filter のみ | C3 未追跡の見逃し・変更前でも通る検査 |
| R-005 | major | TC-01 は配布先を空にしない、TC-07 は変更前でも成立、TC-09 は絶対 PASS を求めない。既存 ta-26 TC-05 / TC-42 は v2 を含まない sandbox で rc=0 を要求しており、v2 必須化で壊れる | C3 |
| R-006 | major | AC-2/AC-4 はモデルに preview 説明が届いた証拠にならない。import 確認の cwd 指定が矛盾し、`PYTHONPATH` 混在で別コピーを import しても成功しうる | C4 preview 通知の到達確認不足 |
| R-007 | major | AC-3 の「やめ方」が `install.sh --uninstall` の削除単位（既存スキルまで消しうる、#1636）を検査しない | C5 試用終了時の削除範囲の誤認 |
| R-008 | major | H-3（HO 適用）と v2-only PR での drift-check 起動確認が完了条件に無い。Plugin 側 `agents/*.yaml` は `docs/ai/ai-loop/ho-paths.md` で HO-plugin-dist（同期元を持たない独自実体）であり、手置きは HO 直接編集になる | C6 Human 適用の依存漏れ・HO への直接編集 |
| R-009 | minor | 配布版スキル索引 `plugin/plangate/skills/README.md`（正本 `.agents/skills/README.md`）に preview の掲載が無い | C4 |

主管による実物確認: R-004（`sync-plugin-plangate.yml` の drift-check が `git diff --quiet -- plugin/plangate/`）、R-008（`ho-paths.md:65` `plugin/plangate/**/agents/*.yaml` = HO-plugin-dist、`install-plangate-skills-to-codex.sh:234` が openai.yaml は sync 対象外と明記）を確認済み。

### R1-b: 独立サブエージェント

**unavailable**（external-reviewer-interface §10）。理由: 2 回のセッション終了で 2 回とも中断し、最終報告が得られなかった。代替観点: R1-c（オーガナイザー側レビュー）と R2 の独立サブエージェントで補う。未充足リスク: R1 の独立レーンが見るはずだった観点（Python 実行環境要件・既存 install 系テスト）が R2 にずれ込む。verdict: WARN。

### R1-c: オーガナイザー側レビュー（2026-12-06 受領。主管が origin/main `e8d977fd` で実物確認）

| ID | severity | 要旨 | 実物確認 | 回避クラス |
|---|---|---|---|---|
| R-010 | major（pre-existing・preview の前提） | 導入先に `docs/ai/ai-loop/ho-paths.md` が無いと、`arbiter.py` の解決順（`_candidate_ho_paths_sources`: CLI → CWD `docs/ai/ai-loop/ho-paths.md` → 同梱 `references/ho-paths.md`）で上流 PlanGate 用の表が採用され、priority 0（unresolved → fail-closed escalate）に到達しない。導入先の HO が素通りする | `arbiter.py:187-199,952-964` で確認 | C7 導入先で上流既定値に黙って落ちる |
| R-011 | major（pre-existing） | 配布版 `ai-loop-cycle/SKILL.md` Step 1 が `scripts/ai-loop/corpus_hash.py` の実行を指示するが配布されない。導入先で停止する規約は `references/run-evidence-contract.md:224` にのみあり SKILL.md 本文に無い | `SKILL.md:107-117`、契約 `:224-229` で確認 | C8 配布物の手順が非配布物に依存 |
| R-012 | major | `feedback` ラベル（`issue-governance.md:81`）へ意見を集める経路が無い。`.github/ISSUE_TEMPLATE/` に feedback テンプレートが無く、plan に SKILL/README からのリンクも無い。P1 の目的（フィードバック取得）に到達しない | テンプレート 4 種に該当なしを確認 | C9 目的の出口（受け皿）未定義 |
| R-013 | major | preview スキルだけをやめる手順と、利用者が「試した」と言える実行例・期待出力が plan に無い | plan / test-cases に該当なしを確認 | C5 / C9 |

## R1 是正案（R2 の攻撃対象。計画本体への確定反映は R2 収束後に 1 回）

> P1 の範囲（4 ファイル / 縦切り）は **Human 判断待ち**。範囲に依存する書き換えは保留し、範囲非依存の是正だけを示す。

| ID | 是正案 |
|---|---|
| R-001 | 配布経路マトリクスを plan に追加: (a) Claude Marketplace（plugin）(b) `install.sh --claude` (c) Codex Marketplace (d) Codex 直接展開（`plugin/plangate/scripts/install-plangate-skills.sh`、`scripts/` を再帰同期）(e) リポジトリ側 `.codex/skills/` ミラー（`install-plangate-skills-to-codex.sh`、`scripts/` 非対象）。(e) は「SKILL.md のみ・実行物なし」を契約とし、SKILL.md に「`.codex/skills/` ミラーには実行物が無い。plugin / 直接展開を使う」と明記。ミラー生成は exec の対象に入れる |
| R-002 | v2 同期は **事前検証 → コピー → 削除** の順で、期待集合（一意・非空）と全ソースの実在を最初に検証し、1 件でも欠ければ配布先に触れず非ゼロ終了（`--dry-run`・mass-delete override でも停止）。コピーと削除は同じ期待集合を使う。既存 ai-loop / ai-dev の終了契約は変えない |
| R-003 | 事前検証に正本 `SKILL.md` を含める。本文は汎用 skills ループ、`scripts/*.py` は専用セクションと管理責任を固定 |
| R-004 | AC-1 を「コミット済み配布物が同期前から正本と一致し、同期後も **未追跡を含めて** 差分 0」に改める。ta-26 の新 TC は `git status --porcelain -- plugin/plangate` で判定。HO パッチ案に drift-check の判定を `git status --porcelain` へ変える差分を追加（適用は Human） |
| R-005 | 新 TC は ID を `TC-V2-NN` とし、空の配布先から生成。正常系 fixture に v2 ソースを明示的に置き、既存 TC-05 / TC-42 の sandbox で v2 不在時の扱い（v2 セクションはソースディレクトリ不在なら「対象外」として skip、ただし **一部だけ在る** 場合は停止）を定義。空一覧・1 件欠損・全欠損・SKILL.md 欠損を個別 TC に。TC-09 は対象 TC の絶対 PASS と SKIP 差分 0 |
| R-006 | AC-2/4 の確認を「導入後にモデルがスキル選択時に読む description」と「起動後の本文警告」の両方に。import 確認は導入済み `scripts/` を cwd、`PYTHONPATH` を空、`-I` 不可（相対 import のため）なので `env -u PYTHONPATH python3 -c` で各モジュールの `__file__` が導入先を指すことを記録 |
| R-007 / R-013 | README の preview 節に「preview だけをやめる」手順を経路別に（Marketplace: plugin 全体の uninstall しか無い旨と、スキル単位で止める方法（使わない）を明示 / 直接展開: `ai-loop-v2-preview/` ディレクトリのみ削除、`install.sh --uninstall` は使わない（#1636））。加えて「試し方」に最小実行例（RunEvent を 1 件 append して RunEvidence を投影）と期待出力を載せ、TC で実行して出力一致を確認 |
| R-008 | H-3 と「v2-only PR で drift-check が起動した」確認を C-4 前の完了条件にする。Plugin 側 `agents/openai.yaml` は HO-plugin-dist のため AI は置かない。選択肢: (1) sync に openai.yaml 生成を加え派生成果物化（HO 対象外になる。ただし既存方針 #1288 と衝突しうる）(2) Human が置く。**推奨 (2)**（既存方針を変えない）。文面案を TASK ディレクトリに用意 |
| R-009 | `.agents/skills/README.md` に preview の行を追加し、配布版への同期を AC-2 に含める |
| R-010 | v2-preview は arbiter を配布しないが、preview の利用者は同じ plugin の ai-loop-cycle と併用する。**本 PBI では修正しない**（ai-loop-cycle は Freeze、修正は security/critical 例外として別 Issue）。README preview 節の「既知の制約」に明記し、別 Issue を起票候補として Human に上げる（Q-5） |
| R-011 | 同上の扱い。v2-preview の SKILL.md は非配布スクリプトを指示しない（TC で `scripts/ai-loop/` 等の上流パス参照 0 件を検査）。ai-loop-cycle 側は別 Issue 候補（Q-5 に含める） |
| R-012 | `.github/ISSUE_TEMPLATE/ai-loop-feedback.yml`（`labels: [feedback, ai-loop]`）を追加し、SKILL.md / README preview 節からリンク。**`.github/ISSUE_TEMPLATE/` は HO 12 カテゴリ外**（`.github/workflows/` のみ HO）なので AI が作成可。plan の Files に追加 |

## 回避クラス台帳（追記専用）

| クラス | 代表例（最小再現） | 検出ラウンド | 是正 | 前ラウンドが見つけられなかった理由 |
|---|---|---|---|---|
| C1 配布経路間の実行物欠落 | `.codex/skills/ai-loop-v2-preview/` に scripts が無い | R1 | plan「配布経路マトリクス」 | 初回（C-1 は経路を Plugin 単体で見ていた） |
| C2 必須入力の欠損・空集合 | 4 件中 1 件 rename で guard 通過 | R1 | plan「同期の fail-closed 契約」 | 初回（C-1 は既存 guard を既定で安全と仮定） |
| C3 未追跡の見逃し・変更前でも通る検査 | 未コミット新規ファイルで drift-check 成功 | R1 | test-cases 改訂 / HO パッチ案拡張 | 初回 |
| C4 preview 通知の到達確認不足 | 一覧に名前は出るが description 未確認 | R1 | AC-2/4 の確認方法を改訂 | 初回 |
| C5 試用終了時の削除範囲の誤認 | `install.sh --uninstall` で既存スキルも消える | R1 | AC-3 の確認方法を改訂 | 初回 |
| C6 Human 適用の依存漏れ・HO 直接編集 | openai.yaml の手置き | R1 | todo 依存と HO 境界の明記 | 初回（C-1 は HO を workflow のみと把握） |
| C7 導入先で上流既定値に黙って落ちる | 導入先に ho-paths.md が無いと同梱の上流表で判定 | R1-c | 本 PBI では README 既知制約 + 別 Issue 候補（Q-5） | R1-a/C-1 は「v2 の 4 ファイル」だけを配布対象として見ており、同じ plugin で併用される既存スキルの解決順を見ていなかった |
| C8 配布物の手順が非配布物に依存 | SKILL.md Step 1 が非配布の corpus_hash.py を指示 | R1-c | v2-preview SKILL.md の上流パス参照 0 件を TC 化。ai-loop-cycle 側は Q-5 | 同上（既存スキル本文の手順を配布物の観点で読んでいなかった） |
| C9 目的の出口（受け皿）未定義 | feedback ラベルへの経路が無い | R1-c | feedback issue テンプレート追加 | R1-a/C-1 は「配布できるか」に閉じ、P1 の目的（フィードバック取得）まで AC を遡っていなかった |

## 監査表（指摘 → 反映）

| R-NNN | status | reflected_in(commit) | notes |
|---|---|---|---|
| R-001〜R-013 | open | — | 是正案を R2 で検証中。確定反映は R2 収束後に 1 回。P1 範囲に依存する部分は Human 決定待ち |
