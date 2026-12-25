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

## R2（2026-12-06、対象 = R1 是正案。HEAD `c44be308`）

### R2-b: 独立サブエージェント

| ID | 対象 | severity | 要旨 | クラス |
|---|---|---|---|---|
| R-014 | R-005 / R-002 | major | 「ソースディレクトリ不在は skip」により、ソースを丸ごと rename / 削除すると古い `ai-loop-v2-preview/` が配布物に残ったまま rc=0・差分 0 になる（汎用 skills ループは正本に無いスキルの配布物を消さない: `sync-plugin-plangate.sh:208-212`）。是正: skip は「ソースも配布物も無い」ときだけ。配布物があってソースが無ければ停止し、配布物は保持 | C2 同型（是正漏れ） |
| R-015 | R-007 / R-013 | major | preview ディレクトリだけを削除しても、`install-plangate-skills.sh` を再実行すると復活する（除外オプション無し: `:17-31`、全件展開: `:140-175`）。是正: README に復活することを明記し、除外手段（`--exclude` 追加、または preview を除いた `--source` を渡す手順）と「削除 → 再実行 → 不在のまま」の TC を用意 | **新 C10** 撤去が持続しない |
| R-016 | R-004 | major（条件付き） | `git status --porcelain` に切り替えると、配布側 `scripts/` で import したときに作られる `__pycache__` を drift として誤検出しうる（`.gitignore:47-52` は既存パスの列挙で、新パスは含まない）。是正: `.gitignore` を `plugin/plangate/**/__pycache__/` に一般化、同期のコピー対象を `*.py` に限定、「import 後も porcelain が空」の TC | **新 C11** fail-closed 化による正常系の誤検出 |
| R-017 | R-008 | minor | Human が置く `openai.yaml` が効くのは Codex Marketplace 経路だけ。直接展開では毎回生成して上書きされる（`install-plangate-skills.sh:235-245`）。是正: 配布経路マトリクスに効き先を明記し、Codex Marketplace 経路の AC-2 で配置済みを確認条件にする | C6 同型 |

R-012（feedback テンプレート）は指摘なし（ラベル実在、`config.yml` は `blank_issues_enabled: false` で整合）。
主管が実物確認したもの: R-015（オプションは `--target/--source/--force/--json` のみ）、R-016（`.gitignore:47-52` は個別パスの列挙）。

### R2-a: Codex（静的読解。判定 FAIL）

| ID | 対象 | severity | 要旨 | クラス |
|---|---|---|---|---|
| R-018 | R-002/003/005 | major | R-014 と同じ指摘（ソース全体の rename が「対象外」扱いになる）に加えて、事前検証を専用セクションの直前に置くと、それより前に汎用ループが配布側 `SKILL.md` を書き換える。是正: 実リポジトリでは preview を既定で必須にし、存在から推定しない。最小 fixture だけを明示的に対象外にする。検証は**最初の書き込みより前**に置き、通常実行・`--dry-run`・override の各経路で非ゼロ終了と配布先の不変を確認 | C2 同型 |
| R-019 | R-005/009 | major | TC-05 は `.agents/skills/` を丸ごと持ち込むが Python は `scripts/ai-loop/` だけをコピーするため、preview 追加後は「SKILL.md だけ在る」状態になり、部分欠損で停止する規則が TC-05 の rc=0 を壊す。TC-37/42/43 の最小 fixture も同じ。是正: TC-05 の builder に v2 正本を供給し、最小 fixture は明示的に対象外にする | **新 C12** 正常 fixture の適用条件の誤判定 |
| R-020 | R-004/008 | major | main push 側の `Check for changes` も plugin を `git diff --quiet` で判定しており（`sync-plugin-plangate.yml:231`、主管確認）、未追跡の preview ファイルだけが復元されたときは自動同期 PR が作られない。是正: Human 適用パッチで両ジョブの判定を変える（main 側は `openai.yaml` の除外規則を保つ）。未追跡ファイルだけを生成する fixture で両分岐を確認 | C3 同型 |
| R-021 | R-001/002 | major | Codex 直接展開の `--source` / `PLANGATE_SKILLS_DIR` と `install.sh --codex` は sync の事前検証を通らない。空の `scripts/` が導入先の既存 `scripts/` を置き換えうる。是正: マトリクスにこれらの経路を明記し、実行可能な preview として保証する経路では導入先を更新する前に P1 固定集合を検証する。保証対象外にする経路はその旨を明記する | C1 / C2 同型 |
| R-022 | R-008/006 | major | `plugin/plangate/**/agents/*.yaml` は HO-plugin-dist だが、EH-3 の case に無いため、EH-3 を通ったことは編集権限の根拠にならない。直接展開は導入先の yaml を生成するため、Human 配置の有無を判定できない。是正: workflow 適用と yaml 配置を別々の必須依存にし、選択時の description と起動後の本文をロード経路ごとに確認する | C4 / C6 同型 |
| R-023 | R-006 | minor | `env -u PYTHONPATH` だけでは `PYTHONSAFEPATH=1` が継承され、正常な導入物でも import が失敗しうる。是正: `python3 -I -S -B` で起動し、導入先 `scripts/` の絶対パスを探索パスに明示して、4 モジュールの `__file__` を照合 | C1 同型（検証漏れ） |
| R-024 | R-012 | minor | フォームは既定ブランチに反映されて初めて表示される。配布文書は上流フォームの絶対 URL を使い、反映後・告知前にフォームが開くことと両ラベルの実在を確認する（ラベル実在は R2-b が `gh label list` で確認済み） | C9 同型 |
| R-025 | R-007/013 | minor | R-015 と同じ指摘（再展開で preview が復活する）。経路ごとに「やめる / 撤去する / 更新後も外す」の効果を書き分ける | C10 同型 |
| — | 計画 | info | CI の Test job は main で 9m54s、上限 10 分まで 6 秒しかない。Replan Trigger の「+30 秒」より先に打ち切られうる。R-010/011 は「併用を preview の成立条件にするか」で扱いが変わる（併用するなら `--ho-paths` 明示と corpus_hash の degrade 記録を手順と AC に入れる） | — |

## R2 収束判定

**未収束**。R2 で新しいクラス **C10・C11・C12** が出た（R2-b・R2-a それぞれ独立に新クラスを検出）。R3 に進む。R3 の焦点は R2 是正（特に「preview 必須の既定化と fixture の明示的な対象外」「両ジョブの判定変更」「撤去の持続」「porcelain 判定と `__pycache__`」）そのものを疑うこと。

## R2 是正案（R1 是正案への差分。確定反映は収束後に 1 回）

| ID | 是正案 |
|---|---|
| R-014 / R-018 / R-019 | 同期の v2 節は **既定で必須**。対象外は環境変数などで明示した場合だけ（最小 fixture 専用。名前は exec で決め、`run-tests.sh` の unset 集合と TC-33 の規約を確認する）。必須集合（4 py + 正本 SKILL.md）の検証は**スクリプトの最初の書き込みより前**に置く。TC-05 の builder は v2 正本を供給し、TC-37/42/43 は明示的に対象外にする |
| R-020 | HO パッチ案を拡張し、drift-check（PR）と Check for changes（main push）の両方で plugin を `git status --porcelain -- plugin/plangate/` 判定にする。main 側は既存の `openai.yaml` 除外を保つ |
| R-016 | `.gitignore` に `plugin/plangate/**/__pycache__/` を追加し、v2 のコピーを `*.py` 固定一覧に限る。TC で「import 後も porcelain が空」を確認 |
| R-021 | 配布経路マトリクスに (d') `--source` / `PLANGATE_SKILLS_DIR` 上書き、(f) `install.sh --codex` を追加。preview の実行を保証するのは (a)(c)(d) の既定ソースだけとし、他の経路は README で保証対象外と明記する。installer の変更は本 PBI に含めない（Q-6 で Human に確認） |
| R-015 / R-025 | README に経路ごとの「やめる / 撤去する / 更新後も外す」を書く。installer の除外オプション追加は R-021 と合わせて Q-6 |
| R-017 / R-022 | todo に H-3a（workflow パッチ）と H-3b（plugin 側 openai.yaml の配置）を別々の必須依存として置き、T-11 はその両方に依存させる。AC-4 はロード経路ごとに description と本文を確認する |
| R-023 | import 確認は `python3 -I -S -B` で起動し、探索パスを明示して `__file__` を照合する |
| R-024 | feedback フォームへのリンクは上流の絶対 URL を使う。告知前の確認を todo に置く |
| info | Replan Trigger の CI 時間条件を「main 対照からの増分」ではなく「Test job が 9m30s を超える」に改める |

## R3（2026-12-06、対象 = R2 是正案。HEAD `b8adf052`）

| ID | 出所 | 対象 | severity | 要旨 | クラス |
|---|---|---|---|---|---|
| R-026 | 独立 + Codex（独立に同じ指摘） | R-014/018/019 | major | fixture 用の「対象外」フラグを env にすると、CI の job env や開発者のシェルに残ったときに、実リポジトリの sync が v2 の必須検査を飛ばして rc=0 になる。CI の同期ジョブは `run-tests.sh` を経由しないので unset の防御が効かない。unset 集合に足す方法は extras 規約（`tests/extras/README.md:262-264`、主管確認）が禁じている。是正: 対象外の判定は env ではなく「ソースも配布物も無い」という事実か、sandbox 内の marker ファイルで行う | **新 C13** fixture 専用の例外が通常経路へ漏れる |
| R-027 | 独立 + Codex | R-018 | minor | 最初の書き込みは agents/rules/commands の `sync_dir`（`:94,104,112`、`mkdir` は DRY_RUN 条件なし）。検証はパス定義の直後、`:166` より前に置く必要がある。dry-run は guard 発火でも exit 0 にする既存契約（`:902`）の例外を明文化し、exit code の優先順位（`:904`）に追記する。TC-08/09 の guard fixture も v2 入力なしで動くため、棚卸しが要る | C2 / C12 同型 |
| R-028 | 独立 + Codex | R-021 | major | `PLANGATE_SKILLS_DIR` が残っていると、README の既定手順でも保証対象外の経路を通り、空の `scripts/` に置き換わったうえで導入成功と表示される。`install.sh --codex` と自動検出も同じ installer に届く。是正: 利用者側の手順の最初に `__file__` 照合による導入確認を置く。installer で検証するなら HO 判断（Q-6） | C1 / C2 同型 |
| R-029 | 独立 + Codex | R-017/022 | major | H-4（C-4）の前提に H-3a・H-3b・T-11 が無い。H-3a は v2 PR の merge 以前（または同じ PR）に入る必要がある。H-3b は exec が生成したブランチに依存する（exec → H-3b）。H-3b の確認は Codex Marketplace 経路のロード結果で行い、直接展開が生成する yaml とは別の証跡にする | C6 / C4 同型 |
| R-030 | Codex | R-020 | major | porcelain 化では、検出する集合と bot が stage する集合を揃える必要がある（`.codex/skills` の openai.yaml 除外は判定と `git add` の両方に維持する）。sync はルートの `.claude-plugin/marketplace.json` にも書き込むが、plugin の pathspec に入っていない | C3 / C6 / C11 同型 |
| R-031 | Codex | R-016 | minor | 直接展開は Git の ignore を見ずに作業ツリーを再帰コピーする（`install-plangate-skills.sh:190-193`、主管確認）。`.gitignore` で隠した `__pycache__` は、`git status` が空でも導入先へ混入する | **新 C14** Git の判定対象と実際の導入対象のずれ |
| — | 独立 | R-016 | info | CI の checkout はクリーンで sync はスクリプト実行のため、CI 上で `__pycache__` は生じない。焦点 3 の誤検出は無し |

## R3 収束判定と打ち切り

**未収束のまま打ち切る（Replan Trigger 発火）**。R1 で C1〜C9、R2 で C10〜C12、R3 で C13・C14 が出た。毎ラウンド新しいクラスが出ており、plan の Replan Trigger「C-2 で 3 ラウンド目にも新しい回避クラスが出る」に該当する。§7-quater に従い、ラウンドを足すのではなく **設計モデルそのものを疑う** 段階として Human に上げる。

### 設計モデルを疑う根拠

R2・R3 の新クラス（C10〜C14）は、どれも「sync・CI・installer の 3 層それぞれに fail-closed を足す」是正が、別の層の前提（env の継承、Git の判定対象、installer の再帰コピー）とずれるところから出ている。検査の粒度（層ごとのパッチ）が、配布という対象領域（経路が 6 つあり、うち installer と workflow は HO または既存方針で触れない）と合っていない。

### 見直しの選択肢（Human 判断。Q-7）

| 案 | 内容 | 残る穴 |
|---|---|---|
| A | P1 を「上流リポジトリで試す」に絞り、Plugin 配布は P2 以降に回す（preview は clone した上流で `scripts/ai-loop-v2/` を直接使う） | Plugin 経由の利用者のフィードバックは取れない |
| B | 配布経路を (a) Claude Marketplace だけに絞り、Codex と直接展開は保証対象外と明記する。検証は導入後の `__file__` 照合に一本化し、sync の fail-closed は「4 ファイル + SKILL.md の存在」だけにする | 他の経路の利用者は自己責任。installer 経由の混入（C14）・空 scripts（R-028）は残るため、README の導入確認で検出する |
| C | 現行設計のまま R4 以降を続ける | 毎ラウンド新クラスが出ている状況が変わる見込みが無い |

主管の推奨は **B**。P1 の目的（イベント粒度のフィードバック）に必要なのは 1 経路で動くことで、全経路の保証は §7 の正式版で扱えばよい。ただし P1 の範囲（4 ファイルか縦切りか）の決定と連動するため、その決定と合わせて判断してほしい。

### 残存脅威モデル（打ち切り時点）

- **守るもの（是正案で塞ぐ見込みのもの）**: 正本ソースの欠損・rename による配布物の欠落や陳腐化（C2）、PR 段階の未追跡ファイルの見逃し（C3、HO パッチ適用が前提）、preview 表示の到達（C4）、HO パスへの AI の直接編集（C6）、feedback の受け皿（C9）
- **守らないもの（本 PBI の範囲外、または未解決）**:
  - installer 経由の経路（env による上書き、再帰コピーによる混入、再展開による復活）。C10・C13・C14 と R-028 にあたる。installer の変更は HO 判断（Q-6）
  - 既存 ai-loop-cycle の HO 表の解決順と corpus_hash（C7・C8、R-010・R-011）。別 Issue 候補（Q-5）
  - Human 適用（H-3a・H-3b）がされない場合の CI の見逃し
- **多層防御での位置づけ**: 本 PBI の sync 検査は 1 層にすぎない。保証の主体は、導入後の `__file__` 照合（利用者側）、CI の drift-check（HO パッチ適用後）、C-4 の Human レビューの 3 つ
- **fixture と実環境**: R1〜R3 はすべて静的読解で、sync・installer・CI は一度も実行していない。実 API の形状やタイミング由来の失敗は未検証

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
| C12 正常 fixture の適用条件の誤判定 | TC-05 が SKILL.md だけを持ち込み、部分欠損で停止する | R2 | 既定必須 + 最小 fixture を明示的に対象外 + TC-05 に v2 正本を供給 | R1 の是正（全欠損だけ skip する例外）が生んだもので、R1 時点では存在しなかった |
| C13 fixture 専用の例外が通常経路へ漏れる | env の対象外フラグが CI / シェルに残る | R3 | 事実ベースまたは marker ファイルで判定 | R2 の是正が導入したフラグ。R2 は「正しい fixture が対象外になるか」の向きだけを見て、対象外の仕組みが本番経路に作用する向きを見ていなかった |
| C14 Git の判定対象と実際の導入対象のずれ | ignore した `__pycache__` を installer が再帰コピー | R3 | 導入物一覧の検証（installer 変更は Q-6） | R2 の広い ignore と installer の再帰展開の組み合わせで生じる。R2 の C11 は「キャッシュが差分判定を汚す」向きだけを見ていた |
| C10 撤去が持続しない | preview を消しても installer の再実行で復活 | R2 | README 明記 + 除外手段 + 再実行 TC | R1 は撤去を一時点（1 回の uninstall で何が消えるか）で見ており、その後の再導入・更新の流れを見ていなかった |
| C11 fail-closed 化による正常系の誤検出 | porcelain 判定が `__pycache__` を drift 扱い | R2 | `.gitignore` 一般化 + `*.py` 限定コピー + TC | R1 は見逃しを減らす向きだけで検査し、判定を厳しくしたときの誤検出を測っていなかった |
| C15 並行 PR との共有名前空間の衝突 | extras 番号 121 / 122 が open PR で使用済み | R4（Human） | TA-123 へ改番 | R1〜R3 は main だけを見て、open PR が予約した名前を照合していなかった |
| C16 検証手順が検証対象の存在・版を前提にする | T-1 が未作成 CLI を実走、clone が PR head を含まない | R4 | 既存 runtime 直呼び / head checkout | 新範囲で初めて生じた手順 |
| C17 非正式の境界が単一フラグに依存 | `authoritative:false` だけ満たす不正 trace が実行される | R4 | 入力検証 + 負例 | 新範囲で初めて生じた入力経路 |
| C9 目的の出口（受け皿）未定義 | feedback ラベルへの経路が無い | R1-c | feedback issue テンプレート追加 | R1-a/C-1 は「配布できるか」に閉じ、P1 の目的（フィードバック取得）まで AC を遡っていなかった |

## 範囲変更後の再振り分け（2026-12-07、D-006 / D-007）

Human 決定で P1 は「上流 clone で `scripts/ai-loop-v2/` を直接使う縦切り」になり、Plugin 配布は P2 以降に回った。R-001〜R-031 を次のとおり振り分ける。

| 区分 | R-NNN | 理由 |
|---|---|---|
| **P2 へ繰り延べ**（Plugin 配布経路に起因） | R-001〜R-009, R-014, R-015, R-017〜R-023, R-025〜R-030 | sync / CI drift-check / installer / Codex ミラー / openai.yaml / preview 表示の到達はいずれも P1 で使わない。P2 の plan はこの節と回避クラス台帳 C1〜C6・C10〜C14 を入力にする |
| **P1 に反映** | R-012, R-013, R-024 | feedback の受け皿・試す手順と期待出力・フォームの絶対 URL は上流での試行でも必要 |
| **P1 に反映（形を変えて）** | R-016, R-031 | clone での実行でも `scripts/ai-loop-v2/__pycache__/` が未追跡で生じる（`git check-ignore` で ignore 対象外を実測）。手順は `python3 -I -B` で起動し、生成物を作らないことを TC で確認する |
| **P1 対象外・Q-5 継続** | R-010, R-011 | 既存 ai-loop-cycle の問題。P1 の手順は ai-loop-cycle を使わない |

## R4（2026-12-07、新範囲の初回。対象 HEAD `12e96d19`）

- R4-a Codex（読み取り専用）: 9 件。R4-b 独立サブエージェント: アプリ再起動で中断し結果なし（unavailable、WARN。代替観点 = Codex と主管照合。未充足リスク = 単一モデルの盲点）
- R-032 はオーガナイザー（Human）由来。`git ls-tree --name-only origin/main tests/extras/` で 120 が最大・123 が空きと主管確認

| R-NNN | 出所 | severity | 指摘 | 是正（plan / todo / test-cases に反映） | クラス |
|---|---|---|---|---|---|
| R-032 | Human | major | extras の 121 は #1685、122 は #1672 が使用済み。merge 順で番号衝突する | TA-123 に変更し全参照を更新 | **新 C15** 並行 PR との共有名前空間の衝突 |
| R-033 | Codex | major | T-1 が未作成の CLI の実走を前提にし、T-7 の clone 手順に PR head の checkout が無い | T-1 は既存 runtime の直接呼び出し、T-7 は head SHA を checkout | **新 C16** 検証手順が検証対象の存在・版を前提にする |
| R-034 | Codex | major | 最終行に RESULT と非正式表示の両方、末尾に URL も要求し、順序が矛盾 | 出力順を固定し期待出力を全行で記載 | C16 同型 |
| R-035 | Codex | major | RED が CLI 不在だけで成立し、fixture の値を表示するだけの偽実装も通る | fixture の decision / projection を書き換えた写しで再計算値を検査（TC-E05） | C3 同型（変更前・偽実装でも通る検査） |
| R-036 | Codex | major | TC-E03 の改変コピーを `--fixture` で渡すと照合が省略され、負例が成立しない | 隔離コピーの同梱 fixture を改変し引数なしで実行 | C16 同型 |
| R-037 | Codex | major | runtime は `authoritative` 以外（kind / schema / harness 一致 / 終端後イベント）を検査しない | 試用スクリプトで入力検証し、負例を TC-E04 に追加 | **新 C17** 非正式の境界が単一フラグに依存 |
| R-038 | Codex | major | runtime は root に state / events / lock を作る。TC-04 は scripts 配下 2 ディレクトリしか見ない | root を clone 外に取り、clone 全体の `--ignored` 付き porcelain を前後比較 | C11 / C14 同型（判定対象と実際の生成物のずれ） |
| R-039 | Codex | minor | standalone（stdin 遮断）実行が検証に無い | T-6 に `</dev/null` の standalone 実行を追加 | C12 同型 |
| R-040 | Codex | major | AC-1 が抜粋照合で、`artifact_changed` / `progress_assessed` の欠落でも通る | イベント全行（番号・種別・順序）照合に変更 | C3 同型 |
| R-041 | Codex | major | TC-06 が集計用タイトル接頭辞・自由記述欄の欠落を検出せず、H-3 は表示確認のみ | タイトル既定値・必須欄・URL 一致を TC-06 に、送信と集計確認を H-3 に | C9 同型 |

### R4 収束判定

新範囲の初回のため新クラス（C15〜C17）が出るのは想定内。**未収束** → R5 で R4 是正を攻撃する。

## R5（2026-12-07〜08、対象 = R4 是正。HEAD `0f919045`）

R5-a Codex（読み取り専用、Request Changes）: 8 件。**全件が R4 までのクラスと同型（新クラスなし）**。

| R-NNN | severity | 指摘 | 是正（plan / todo / test-cases に反映） | クラス |
|---|---|---|---|---|
| R-042 | major | TC-E03 で修復後検証 `v3` を `fail` にすると FailureRecord 欠落で先に例外になり、outcome 照合に届かない。汎用の非ゼロだけ見ると照合を消しても通る | `v3` を `unavailable` にして runtime に `BLOCKED` を返させ、`expected=MERGE_READY actual=BLOCKED` の診断行を検査 | C16 同型 |
| R-043 | major | 終端後イベントの禁止が 3 種の名前だけ。終端後の通常イベント（`worker_completed` 等）は runtime が黙って捨てる | runtime の戻りイベント数と入力の未消費イベントを比較し、終端後に未消費入力があれば `ERROR:` | C17 同型 |
| R-044 | major | 各イベントの harness 参照が一致しても `run_binding.harness_manifest_ref` との食い違いを拒否できない | トップレベル・`run_binding`・各イベントの 3 か所一致を要求。binding だけ変えた負例と `schema_version` 違いの負例を追加 | C17 同型 |
| R-045 | major | TC-E05 は runtime を呼ばず正常系の固定出力を返す実装でも通る | runtime が消費する検証結果を変えて outcome が実際に変わる変種（R-042 の写し）を `--fixture` で実行し、元と変種の両方を照合 | C3 同型 |
| R-046 | major | T-1 の完了条件（期待出力全行）は runtime の戻り値だけでは満たせない。T-3 が後続 T-4/T-5 の成果物を要求する | T-1 = runtime のイベントと投影のみ、T-3 = CLI の挙動（TC-01/02/04/E*）、T-6 = 手順書・テンプレートを含む全件 | C16 同型 |
| R-047 | major | 異常終了ケースが runtime の書き込み前に終わりうる。`set -eu` 下で非ゼロを捕捉しないと後続検査に進まない | 汚染検査は runtime が結果を返した後に照合で落ちる入力（R-042 の写し）で行う。非ゼロは `if` で捕捉してから診断・生成物を確認 | C11/C14・C12 同型 |
| R-048 | minor | `--ignored` porcelain では既存の未追跡ディレクトリ配下の増加を見逃す。実行 root が clone 外である確認が無い | `--untracked-files=all` を追加し、実行 root の実パスが clone 外であることを CLI で検証（clone 内なら `ERROR:`） | C11/C14 同型 |
| R-049 | minor | TA-123 改番の最終差分での再確認が無い。ローダーは番号重複を検査しない | PR 作成直前（C-4 前）に origin/main と open PR の `ta-123-*` を再照合する手順を todo に追加 | C15 同型 |

R5-b 独立サブエージェント（2026-12-08 再実施）: 3 件（major 1 / minor 2）。**新クラスなし**。正常系（同梱 fixture 2 件）が R4 の入力検証で落ちないことを実物照合で確認。

| R-NNN | severity | 指摘 | 是正 | クラス |
|---|---|---|---|---|
| （R-044 と重複） | major | イベント同士の harness 一致だけでは `run_binding` 側の食い違いを拒否できない | R-044 で反映済み（3 か所一致 + 負例 (e)） | C17 同型 |
| （R-043 と重複） | minor | 終端後の禁止が種別ブロックリストで、リスト外の終端後イベントが黙って捨てられる | R-043 で反映済み（未消費入力の検出 + 負例 (g) をリスト外種別で） | C3 / C17 同型 |
| R-050 | minor | TC-04 の汚染検査が `--fixture` での正常終了（手順書の「変種を試す」経路）の後を見ていない。偽実装検査が exec の一時確認だけで常設されない | TC-04 の対象に TC-E05 を追加。TC-E05 (a)(b) は TA-123 に常設の assert として置く（(b) が固定出力実装を常に落とす） | C11 / C14 同型 |

### R5 収束判定

**収束**。R5 は Codex 8 件・独立 3 件（重複 2）のいずれも C1〜C17 の同型で、新しい回避クラスは出なかった（§7-quater: 同型の再検出は是正漏れとして直し、収束の妨げにしない）。R4 の新クラス C15〜C17 の是正（改番・手順の前提・入力境界）に対して、R5 は同じクラスの取りこぼしだけを検出した。

### 残存脅威モデル（P1 縦切り・R5 時点）

- **守るもの**: 試用の出力が runtime の再計算値であること（C3）、非正式の入力境界（kind / schema / authoritative / harness の 3 か所一致 / 終端後入力の検出。C17）、clone の無汚染（C11 / C14）、手順書と出力の一致、feedback の受け皿（C9）、extras 番号の衝突検出（C15、C-4 前の再照合）
- **守らないもの**:
  - 暫定 runtime そのものの正しさ（#1391〜#1395 の責務。TA-87 / TA-93 が担保）
  - 利用者自身のリポジトリでの実行（Q-8、P2）
  - Plugin 配布経路（P2。C1〜C6・C10〜C14 の旧指摘は P2 の入力）
  - #1395 merge 後の API 変更（TA-123 が CI で検出するが、手順の更新は別 PR）
- **多層防御での位置づけ**: TA-123 は 1 層。保証の主体は、暫定 runtime の正しさ = TA-87 / TA-93、試用の振る舞い = TA-123、公開の判断 = C-4 の Human レビュー
- **fixture と実環境**: R4 / R5 は静的読解と、主管による暫定 runtime の実走（2 シナリオ + `v3` の改変 2 種）まで。CLI はまだ無く、clone での 1 周は exec の T-7 で行う

## 監査表（指摘 → 反映）

| R-NNN | status | reflected_in(commit) | notes |
|---|---|---|---|
| R-012, R-013, R-016, R-024, R-031 | reflected | 本 commit（`Refs: R-012, R-013, R-016, R-024, R-031`） | P1 縦切りの plan / todo / test-cases に反映 |
| R-001〜R-009, R-014, R-015, R-017〜R-023, R-025〜R-030 | deferred-P2 | — | D-007。P2 の plan で再評価 |
| R-010, R-011 | deferred-Q-5 | — | 別 Issue 化の判断待ち |
| R-032〜R-041 | reflected | `0f919045` | R5 で是正を検証 |
| R-042〜R-049 | reflected | `956472c9` | 新クラスなし |
| R-050 | reflected | R5 収束 commit | 独立レーン由来。新クラスなし |
