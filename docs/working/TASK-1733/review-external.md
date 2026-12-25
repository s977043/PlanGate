# 外部レビュー: TASK-1733

> 追記専用。指摘 ID は `R-NNN`

## ラウンド 1: C-2（計画、2026-12-18）

- レーン: 設計妥当性（R-001〜R-005）/ コードベース整合（R-006〜R-011）。それぞれ別のサブエージェント
- 件数: critical 0 / major 7 / minor 4

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-001 | major | `declared_files` が maker の申告なので、水増しすれば通る | 採用 | 申告をやめ、裁定時の `changed_files` と比べる。入力の差し替えは、裁定し直して record と比べて防ぐ |
| R-002 | major | 証跡の `ref` は存在だけを見るので、無関係なファイルで通る | 採用（配置先の限定は不採用） | 本文に HEAD の SHA と verdict の行を求める。保存先は導入先が決めるスキルなので、`docs/working/` に限定しない |
| R-003 | major | `target_sha` が HEAD と一致しても通るのは誤り | 採用 | base との一致だけを認める |
| R-004 | minor | 不正な形の `declarations` が exit 1 になりうる | 採用 | `validate_input` で拒否しないと明記。TC-04 に文字列・配列を追加 |
| R-005 | minor | freeze 例外の弱い点に PR-1 が無い | 採用 | Q-1 を 3 つに分けて裁定してもらう |
| R-006 | major | SKILL.md は 4 か所にあり、`.codex` の更新が計画に無い | 採用 | 生成の手順と TC-12 を追加。4 ファイルが tracked であることを確認 |
| R-007 | major | 新しい `.py` に PG-SH-GUARD ヘッダが要る（ta-70） | 採用 | plan と T-12 に明記 |
| R-008 | major | 同期対象は for ループと case の両方に 2 ファイルずつ要る | 採用 | plan と T-13 に明記。列挙が 2 か所であることを確認 |
| R-009 | major | 既存テストの `_base_input()` と `@v4` の更新が計画に無い | 採用 | Step 4 と T-8 に明記。`c3-prime-contract.md` の例示は、承認面の台帳に登録されているため対象外 |
| R-010 | minor | PR 作成前チェックを Step 4 の直後に置くと、grader より前になる | 採用 | Step 5.5 の後に変更し、Step 5 の exit 0 の行も直す（AC-2・TC-02） |
| R-011 | minor | SKILL.md の Step 1 に `declarations` の作り方が要る | 採用 | T-9 に明記 |

計画側で追加: freeze 例外の承認後は `phase0-migration.md` §2 の実例に残す決まりがあるため、手編集の対象に加えた。

## ラウンド 2: 反映後の再レビュー（2026-12-18）

- 対象: R-001〜R-011 を反映した計画と関連文書。件数: critical 0 / major 5 / minor 1
- R-012〜R-015 は、R-001・R-003 で足した「裁定のやり直し」と、呼び出し側から渡す差分・SHA が原因。maker が書ける入力を重ねて照合しても偽造は防げないため、継ぎ足さずに `pre_pr_check.py` の目的を「飛ばし忘れ・取り違えの検出」に絞って設計し直した

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-012 | major | record に `changed_files` が無く、裁定後に入力を広げても検出できない | 採用 | record に `changed_files` を刻み、裁定のやり直しをやめる |
| R-013 | major | 運用記録を同じ PR に入れる正常な run が落ちる | 採用 | 実例（#1014 は 24 ファイル中 22 が `docs/working/`）を確認し、TASK 文書と run 記録を除外。`approvals/` は除外しない |
| R-014 | major | ho-paths の解決元の違いで、正しい record も不一致になる | 採用 | 裁定のやり直しをやめたので、照合そのものが無くなる |
| R-015 | major | 差分・base・HEAD も maker の申告 | 採用 | `gh_exec.run_git` で自分で取得（手元で動作を確認）。`--base` を選べることは「守れないこと」に明記 |
| R-016 | major | 証跡の形式が定型に無く、追記で `pass` と `fail` が同居でき、C-4 で見られない | 採用 | 形式を手順に書き、`verdict:` は 1 行だけ。要点を PR 本文に載せる |
| R-017 | minor | 再裁定の `target_sha` が `decision-table.md` §5 と矛盾 | 採用 | §5 に「PR 作成前の再裁定は base」と足す |

## ラウンド 3: 作り直した部分の確認（2026-12-18）

- 対象: `pre_pr_check.py` の設計と関連する AC・TODO・TC。件数: critical 0 / major 5 / minor 1

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-018 | major | grader の出力を run 記録として commit すると `head_sha` が古くなり、正常な run が落ちる | 採用 | その後の差分が運用記録だけなら通す |
| R-019 | major | rename の旧ファイルと未 commit の変更を見逃し、日本語のファイル名が一致しない | 採用 | git の設定を環境変数で渡し、未 commit の変更は exit 2 |
| R-020 | major | `test_*.py` から実 git を作ると境界検査に違反する | 採用 | unit は差し替え、実 git は TA（sh）で確かめる |
| R-021 | major | 運用記録の除外が固定パスで、導入先や `docs/working/` が対象の run に合わない | 採用（後半は範囲外と明記） | `--records` で足せるようにし、除いた一覧を出力。対象そのものが運用記録の run は止めないことを「守れないこと」に書く |
| R-022 | major | record に項目を足すと既存の全体一致テスト 15 件が落ちる | 採用 | 期待値に 2 項目を足すと Step 4 と T-8 に明記 |
| R-023 | minor | リポジトリの直下以外で実行したときの扱いが無い | 採用 | exit 1 と明記 |

**収束の判断**: `pre_pr_check.py` は 3 ラウンドとも新しい種類の major が出ており、収束していない。PR-3 として切り離し、実施するかを Human に決めてもらった。AI の推奨は見送りだったが、Human は含めると決定（2026-12-22）。収束の確認は PR-3 の実装時の敵対レビューで行う。ラウンド 3 の反映後は、レビューをしていない。

## V-3: PR-1 の差分レビュー ラウンド 1（2026-12-24、対象 `cc413dab`）

- レーン: 設計・要件適合（critical 0 / major 0 / minor 4 / info 1）/ 敵対（critical 0 / major 5 / minor 4 / info 1）。それぞれ別のサブエージェント。重複はまとめた
- 反映の範囲は Human が決定（「すべて反映する」）。R-025 と R-027 は、必須チェックに例外を足す変更として個別に示した

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-024 | major | PR 後の修正で、grader をやり直すかが SKILL.md と runbook で食い違う | 採用 | runbook §2 (7) を、どの修正でも (5b) と (6) を再実行する形にそろえる。grader の上限は修正ラウンドごと |
| R-025 | major | grader の上限超過後は、Human が続行を認めても PR を作れない | 採用 | Human が名指しで決めた場合だけ続ける。`fail` の証跡は書き換えず、決定を併記 |
| R-026 | major | `BLOCKED` でも Human の承認で exec に進めると読める | 採用 | `BLOCKED` は終了と明記 |
| R-027 | major | 証跡を commit すると「宣言外の変更が無い」を満たせない | 採用 | 運用記録を除き、除いたファイルを一覧で残す。`plan.md` と `approvals/` は除かない |
| R-028 | major | W チェックの「未検証」が裁定に効かない | 採用 | 判定を左右する主張が未検証なら approve にしない。解消するまで Step 3 に進まない |
| R-029 | minor | 貼付があれば検証済みと読め、定型に計画とコマンドの欄が無い | 採用 | 貼付は根拠にしないと明記し、2 欄を追加 |
| R-030 | minor | grader が見た commit を特定できない | 採用 | commit してから呼び、対象に `<base>...<head_sha>` を書く |
| R-031 | minor | Human が承認した run が対象かどうかが、箇所によって違う | 採用 | Step 5.5 と runbook (5b)(6) をそろえる |
| R-032 | minor | 証跡の置き場所と分け方が曖昧 | 採用 | grader は run 記録、再試行ごとに別ファイル、PR 本文は下書き |
| R-033 | minor | freeze 例外の実例が、計画の挙げた弱い点に答えていない | 採用 | `phase0-migration.md` の実例に補足 |
| R-034 | info | 強化セルフレビューの差し戻しに回数の上限が無い（既存） | 見送り | この変更より前からの問題。PR 本文に既知の課題として書く |

## V-3: PR-1 の差分レビュー ラウンド 2（2026-12-24、対象 `331ff9f1`）

- 焦点: ラウンド 1 の是正そのもの。件数: critical 0 / major 2 / minor 5 / info 1。すべて R-024〜R-032 の是正漏れか、是正が作った穴

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-035 | major | grader の項目 2 に運用記録の除外が無く、証跡を commit すると再試行が fail する（R-027 の漏れ） | 採用 | grader の定型に一覧を渡す欄を追加。定義に当たらないものがあれば fail |
| R-036 | major | 「未検証」と書く対象が「判定を左右する主張」に狭まり、AC-3 を満たさない（R-028 の副作用） | 採用 | 再実行しなかった主張はすべて書かせ、影響の有無で表記を分ける |
| R-037 | minor | runbook §2 (7) の行 5・6 と手順 2・3 に再実行の指示が無い（R-024 の漏れ） | 採用 | 4 か所に追加 |
| R-038 | minor | 停止条件が runbook と C / D に無く、再依頼に上限が無い（R-028 の漏れ） | 採用 | runbook (2) に参照を足し、再依頼は 1 回まで |
| R-039 | minor | `fail` のまま進める決定を、別の判定に流用できる（R-025 の副作用） | 採用 | `head_sha` と `failed_criteria` を併記し、その判定にだけ有効 |
| R-040 | minor | 証跡の「全文貼付」と「別ファイル」が両立しない（R-032 の漏れ） | 採用 | 本体は run の保存先の別ファイル、PR 本文は要点 |
| R-041 | minor | 運用記録の定義に場所の条件が無い（R-027 の漏れ） | 採用 | run の保存先に限り、コード・テスト・設定を除外の対象外にする |
| R-042 | info | 計画の PR-3 は `docs/working/TASK-*/` を除くため、`plan.md` も除かれて SKILL.md と食い違う | PR-3 で対応 | PR-3 の実装時に SKILL.md の定義へそろえる |

## V-3: PR-1 の確認（2026-12-24、対象 `8bae51ed`）

- 是正の確認: R-035〜R-041 はすべて塞がり、新しい critical / major は無い。**収束と判断**。残る minor 3 件（grader に運用記録の定義の本文を渡さない / `理由` が 1〜3 文のまま / Step 2 で escalate すると record が残らない）は PR 本文に既知の課題として書く
- canon（`phase0-migration.md`）の確認: critical 0 / major 0 / minor 3

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-043 | minor | 実例が、freeze 例外を広げる先例として読める | 採用 | 既定は不許可側であること、#1733 に限ることを明記 |
| R-044 | minor | 範囲の説明に提案 C（W チェックの条件）が無い | 採用 | 「W チェックの委託条件の厳格化」を追加 |
| R-045 | minor | 個別の裁定をたどれず、`status.md` の「推奨どおり」が Q-1 (3) と逆 | 採用 | `status.md` に項目ごとの結果を書き、実例からリンク |

canon の再確認（2026-12-24、対象 `7bc435e1`、それまで関与していない別のサブエージェント）: critical 0 / major 1 / minor 2 / info 2

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-046 | major | 「C-3 で個別に承認した」が、`status.md` の記録より強い | 採用 | 個別の決定は `pre_pr_check.py` だけで、手順は Plan 全体の承認と書き分ける。明示の確認は C-4 で求める |
| R-047 | minor | W チェックの条件は、計画の「範囲」行に無く Q-1 にある | 採用 | 承認の欄の参照先に Q-1 を追加 |
| R-048 | minor | 不許可カテゴリに当たらない理由が断定になっている | 採用 | 「承認された Plan の解釈では」を追加 |
| R-049 | major | CI の `pages` が、実例から `docs/working/` へのリンク 3 本を新しいリンク切れとして検出（公開サイトは `docs/working/` を含まない） | 採用 | 同じ文書の §7 にならい、リンクをパス表記に変更 |

PR の外部レビュー（Copilot）は、依頼者の利用枠不足で実行不可（unavailable）。代わりの観点は、上の V-3 のサブエージェントによるレビュー。未充足のリスク: 別のモデル系列による確認をしていない。

## V-3: PR-2 の差分レビュー ラウンド 1（2026-12-25、対象 `78008b1e`）

- レーン: 実装の敵対レビュー（critical 0 / major 1 / minor 2 / info 3。乱数入力 6 万件の新旧比較で、承認の迂回と他の裁定の変化は 0 件）/ 文書の敵対レビュー（critical 0 / major 2 / minor 5 / info 3）。それぞれ別のサブエージェント

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-050 | major | Model A が確かめた `declarations` と arbiter に入れるものが同じという決まりが無い。C/D の再裁定で後から足した申告が `AUTO_APPROVED` になる（実測） | 採用 | SKILL.md 2 部: 渡した申告をそのまま入れる、書き直してやり直さない、C/D では変えない、PR 作成前は Step 2 からやり直す、欠けた項目は reject。decision-table §3 に検出できないことを明記 |
| R-051 | major | PR 作成前の `target_sha` を base にした影響が書かれていない。`source_sha` を実装 commit にすると priority 1.65 で blocked になる（実測） | 採用 | decision-table §5 を計画時 / PR 作成前 / PR 作成後に分け、runbook §2 (1) と W チェックの「対象」をそろえる |
| R-052 | minor | 根拠を示せないとき、Model A が reject すると exit 3 になり「常に exit 2」と合わない | 採用 | 根拠を示せない軸は `lite` も `false` にする。「常に」を直す |
| R-053 | minor | 入力例の `c1.reason` が「結論だけを書かない」に反し、申告と「要約を渡さない」の関係も書かれていない | 採用 | 例を具体的にし、定型に「確かめる対象であり、根拠にしない」と足す |
| R-054 | minor | decision-table の「現行ベースラインは `@v2`」が古い | 採用 | 版の番号を消し、履歴を参照 |
| R-055 | minor | flow-detect・rollout-policy・agentic-six-stage-loop・arbiter-policy に `declarations` の条件が無い | 見送り | 計画の手編集の一覧に無い（Replan Trigger）。実装は escalate するので危険側ではない。PR 本文に既知の残りとして書く |
| R-056 | minor | 正直な `sensitive_change: true` も「不備」と出て、書き漏れと区別しにくい | 採用 | decision-table §3 に読み方を追加 |
| R-057 | info | 例の `follows_pattern.source` が変更対象そのもの | 採用 | 既存の別ファイルに変更 |
| R-058 | major | record に申告の文章とファイル名が入るため、stdout が ascii / cp1252 だと exit 1 で落ち、cp932 だと `metrics.py` が読めない（実測） | 採用 | stdout を UTF-8 に固定。テストを追加 |
| R-059 | minor | 孤立サロゲートを含む入力で落ちる（実測） | 採用 | 同じ修正で `\udXXX` として出す。テストを追加 |
| R-060 | minor | `BLOCKED` を escalate に変える変異を、テストが検出できない（実測） | 採用 | `declarations` なしの `BLOCKED` 2 通りのテストを追加 |
| R-061 | info | ゼロ幅文字だけの `reason` が通る | 見送り | 「中身の無い `reason` は検出できない」の範囲 |
| R-062 | info | JSON の重複キーは後勝ちで、record に跡が残らない / `gates.breakdown` に根拠を求めない | 採用 | docstring と decision-table §5 に明記 |

## V-3: PR-2 の差分レビュー ラウンド 2（2026-12-25、対象 `562ba447`）

- 焦点: ラウンド 1 の是正そのもの。件数: critical 0 / major 1 / minor 4 / info 2。新しいクラスが 3 つ（R-063・R-066・R-067）
- 正常な run（計画時 → C/D の再裁定 → PR 作成前の再裁定）は、`plan_package` の有無とも `AUTO_APPROVED` に到達（実測）

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-063 | major | C/D の再裁定で「ほかの項目は変えない」とした（R-050）ため、`round_index` も固定され、`cost_cap` の超過を見逃す（実測） | 採用 | `round_index` は +1 すると明記 |
| R-064 | minor | 申告の作り直しと `source_sha` の合わせ方が PR 作成後に無い（R-050・R-051 の漏れ）。空の差分で止まる決まりが SKILL.md に無い | 採用 | 「実装後の再裁定（PR 作成の前後とも）」に広げ、SKILL.md と decision-table にも書く |
| R-065 | minor | `sensitive_change` を判断できず省略すると、Model A の reject で `BLOCKED` になり Human に渡らない（R-052 の漏れ） | 採用 | 判断できなければ `true` |
| R-066 | minor | stdin は端末の文字コードのまま。latin-1 では `declarations` が化けたまま承認される（stdout だけ直した R-058 による退行。実測） | 採用 | stdin も UTF-8 に固定し、復号できなければ入力エラー（exit 1）。`--input` は以前から UTF-8 だけ。cp932 の端末で cp932 の JSON を stdin に渡す使い方は通らなくなる |
| R-067 | minor | PR 作成前の再裁定で、run の record を commit しただけで scope や件数の条件に触れ escalate する（実測） | 採用 | 「PR 作成前チェック」の定義に当たる運用記録を除き、一覧で残す |
| R-068 | info | base を指す `c3.json` は、`delivery.py assess` に実装の HEAD を渡すと一致しない | 見送り | 計画時の record でも同じで、以前からの挙動。`delivery.py` は変更対象外。PR 本文に書く |
| R-069 | info | `main()` を import して呼ぶと、呼び出し後も stdout の設定が残る | 見送り | 直接呼ぶのはテストだけ |

## V-3: PR-2 の差分レビュー ラウンド 3（2026-12-25、対象 `53feee5d`）

- 件数: critical 0 / major 0 / minor 3 / info 3。**新しいクラスなし**（すべて台帳にあるクラスの是正漏れか、以前からの挙動）。ここで収束とする
- R-072 は、レビュアーが「除外で境界の判定を通り抜ける」という別のクラスか迷ったと報告した。原因が台帳の「手順の間で対象から除くものが違う」と同じなので、同型とした

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-070 | minor | 実装後の再裁定で `round_index` をどうするか書かれておらず、1 に戻すと `cost_cap` の超過を見逃す（実測。R-063 の漏れ） | 採用 | 直前の裁定の +1 と明記 |
| R-071 | minor | 迷って `sensitive_change: true` にした申告を Model A が誤りと見て reject すると、`BLOCKED` になり Human に渡らない（R-065 の漏れ） | 採用 | `true` を理由に reject にしない |
| R-072 | minor | 除いた運用記録の一覧が W チェックに渡らない。誤って `bin/plangate` を除いても裁定の段階で気づけない（実測。R-067 の漏れ） | 採用 | 一覧を「対象」に書き、定義外があれば reject |
| R-073 | info | `plan.md` を base より後に commit した run は、実装後の再裁定で escalate する | 見送り | 安全側で、以前からの挙動。PR-3 で除外の定義とそろえる |
| R-074 | info | `changed_files` の見出しが「PR 前の再確認」のまま（R-064 の漏れ） | 採用 | 「PR 作成の前後とも」 |
| R-075 | info | 閉じた stdin は traceback で終わる（exit 1） | 見送り | 承認にならず、以前からの挙動 |

R-070〜R-074 の是正は SKILL.md の文だけで、別エージェントの再レビューはしていない。

### 仕上げで直した軽微な指摘（2026-12-25、RR レビュー、対象 `4015368e`）

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-076 | minor | Step 1 の「残りが空なら裁定に進まない」に、その後の行き先が無い | 採用 | SKILL.md 2 部: 停止して Human に報告する |
| R-077 | minor | `round_index` の定義が「再試行ごとに +1」のままで、C/D の再裁定と実装後の再裁定でも +1 する手順（R-063・R-070）と合わない | 採用 | SKILL.md 2 部の `run` の説明と decision-table §5 の 2 か所を「裁定をやり直すたびに +1」にそろえ、`cost_cap` がこの回数を数えることを明記 |

### 文書レビュー（2026-12-25、対象 `95097b56`、River Review の `river-review-docs`、それまで関与していないサブエージェント）

件数: critical 0 / major 0 / minor 2。新しいクラスなし。R-070・R-071・R-072・R-074 は塞がっていると確認された。

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-078 | minor | runbook §2 (1) に、差分が空のときの行き先が無い（R-076 の漏れ）。`changed_files: []` は arbiter では `AUTO_APPROVED` になり、止めるのは手順だけ（実測） | 採用 | runbook §2 (1) と「確認カデンス」(a) |
| R-079 | minor | `cost_cap` の文の位置で「省略すると legacy」の主語がずれた。`run` の中に置くことも書かれておらず、外に置くと上限が黙って効かない（実測。R-077 の副作用） | 採用 | SKILL.md 2 部の順序を直し `run.cost_cap` と書く。decision-table §5 の例と表に追加 |

R-078・R-079 の是正は、別エージェントの再レビューをしていない（major 以上が無かったため）。

残存脅威: 申告の虚偽、`source` の実在、誤った除外は arbiter では検出できない。確かめるのは Model A・grader・C-4 の Human レビューで、arbiter の検査は多層の 1 つにすぎない。

### PR-2 の回避クラス台帳（追記専用）

| クラス | 代表例（最小再現） | 検出ラウンド | 是正 | 前ラウンドが見つけられなかった理由 |
|---|---|---|---|---|
| 確認した対象と裁定する対象の食い違い | C/D の再裁定の入力に、Model A が見ていない `declarations` を足す | R1 | 手順で固定し、機械では検出できないと明記（R-050） | 最初のラウンド。TDD は 1 回の裁定だけを見ており、W チェックから裁定までの受け渡しを見ていなかった |
| 記録の項目を足したことによる出力の失敗 | `PYTHONIOENCODING=ascii` で日本語の `reason` | R1 | stdout を UTF-8 に固定（R-058・R-059） | テストが stdout を `StringIO` に差し替え、文字コードを通らなかった |
| 同じ語の指すものが手順の段階で変わる | PR 作成前に `target_sha` = base、`source_sha` = 実装 commit | R1 | 段階ごとに定義（R-051） | 計画は「1 文足す」とだけ書き、`plan_package` の照合への影響を見ていなかった |
| 不変であることのテスト漏れ | `BLOCKED` を escalate に変える変異が通る | R1 | テストを追加（R-060） | 既定の入力が有効な `declarations` を持ち、「なし」の組み合わせが priority 1 だけだった |
| 固定する範囲が広すぎて、進めるべき値まで止まる | C/D の再裁定で `round_index` を 1 のままにし、`cost_cap=1` を超えても承認 | R2 | `round_index` だけ +1（R-063） | R1 の是正で初めて入った文だった |
| 入力側の文字コード | UTF-8 の JSON を latin-1 の stdin に渡し、化けたまま承認 | R2 | stdin も UTF-8 に固定（R-066） | テストの JSON は非 ASCII をエスケープしており、復号の違いが出なかった |
| 手順の間で対象から除くものが違う | run の record を commit した後の再裁定が escalate | R2 | 同じ定義で除く（R-067） | 記録を commit した後の再裁定を試していなかった |

## V-3: PR-3 の差分レビュー ラウンド 1（2026-12-25、対象 `7522ef2c`）

- 実装に関与していないサブエージェントによる敵対レビュー（一時リポジトリでの実測）。件数: critical 0 / major 3 / minor 4 / info 1

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-080 | major | TASK 文書 4 つ（`plan.md`・`pbi-input.md`・`todo.md`・`test-cases.md`）を実装と同じ PR に入れる run が必ず exit 2 になる。R-013 の実例 #1014 も落ちる。SKILL.md の定義と、計画の条件 3・R-013 が両立しない | 保留（Human の判断待ち） | — |
| R-081 | major | `--base <PR の base>` に `main` を渡すと、ローカルの `main` にある未 push の commit を見逃して exit 0 | 採用 | 手順を `--base origin/<base ブランチ>` に変更。`origin/` の同じ名前の枝と merge-base が違えば exit 2 |
| R-082 | major | `.gitmodules` の `ignore = all` は `diff.ignoreSubmodules` より優先され、submodule の更新が見えない。逆に `none` では submodule 内の未追跡ファイルだけで exit 2 | 採用 | submodule ごとの `ignore` も上書きし、値は `untracked` |
| R-083 | minor | 後の裁定が `BLOCKED` でも、前の `AUTO_APPROVED` の record で通る | 採用（文書） | 「守れないこと」に追加し、手順を「最後の裁定 record」にする |
| R-084 | minor | 除外する拡張子が手順に無く、`.png`・`.patch` などの証跡が落ちる | 採用 | 5 種を追加し、SKILL.md 2 部に一覧を書く |
| R-085 | minor | git の出力を端末の文字コードで復号するため、UTF-8 以外の端末で日本語名が一致しない。`"` を含む名前も落ちる | 採用 | `core.quotePath=true` にして自分で戻す（計画の `false` から変更） |
| R-086 | minor | Human が `fail` のまま進めると決めた run が対象外か読み取れない | 採用 | SKILL.md 2 部に対象外と明記 |
| R-087 | info | Step 1 の差分コマンドでは、日本語名が引用され、rename の旧ファイルも出ない | 採用 | SKILL.md 2 部の Step 1 と runbook §2 (1) のコマンドを変更 |

**R-080 の決定（2026-12-25）**: 案 A を採用。TASK 文書 4 つは宣言外でも止めず、運用記録とは別の一覧に出す。証跡の後に変わったときは、証跡を古いとみなす。SKILL.md 2 部の定義に例外を足し、計画の条件 3 と R-013 に合わせた。決定の経緯は `status.md`「計画からの変更点」。

### PR-3 の回避クラス台帳（追記専用）

| クラス | 代表例（最小再現） | 検出ラウンド | 是正 | 前ラウンドが見つけられなかった理由 |
|---|---|---|---|---|
| 除外も宣言もできないファイル | #1014 の差分で exit 2 | R1 | 保留（R-080） | 最初のラウンド。正常系のテストに TASK 文書が無かった |
| ローカルの ref と PR の base の取り違え | 未 push の commit がある `main` を `--base` に渡す | R1 | R-081 | 同上。テストは `origin/main` だけを使っていた |
| 全体の設定が個別の設定に負ける | `submodule.<name>.ignore = all` | R1 | R-082 | 同上。渡した設定の値だけを見て、効果を見ていなかった |
| 裁定の新旧を区別しない | `BLOCKED` の前の record を渡す | R1 | 限界として明記（R-083） | 同上。record が 1 つの run しか試していなかった |
| 文書と実装の定義のずれ | `evidence/` の `.png`、`fail` のまま進める run、Step 1 のコマンド | R1 | R-084・R-086・R-087 | 同上。手順を文書どおりに通していなかった |
| 文字コードの環境依存 | `LC_ALL=en_US.ISO8859-1` | R1 | R-085 | 同上。UTF-8 の端末でしか試していなかった |

## V-3: PR-3 の差分レビュー ラウンド 2（2026-12-25、対象 `a28fbecd`）

- 実装にもラウンド 1 にも関与していないサブエージェント。焦点はラウンド 1 の是正。件数: critical 0 / major 2 / minor 3 / info 1

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-088 | major | TASK 文書の例外（R-080）が Step 1・W チェック・grader の定型に届いていない。再裁定すると 4 文書が `changed_files` に残り、件数超過で HUMAN_ESCALATED になる（実測）。grader には例外を伝える欄が無い | 採用 | SKILL.md 2 部の Step 1・Step 2・grader の定型・チェックリスト、runbook §2 (1)(6) |
| R-089 | major | 手順と案内が remote 名 `origin` に固定され、fork からの PR では案内どおりに直しても通らない。正しい `upstream/main` がどこにも書かれていない | 採用 | 手順と NG の文言を「PR 先の remote の追跡枝」に変更。`origin/` に同じ名前の枝が無いと照合しないことは「守れないこと」に追加 |
| R-090 | minor | `.gitmodules` の書式違い（大文字の節名、`[submodule.lib]`、空白 2 つ、`\"` を含む名前、行末コメント）と sparse checkout で、`ignore = all` が残る | 採用 | 読める書式を広げ、読めない節があれば exit 1。sparse checkout は「守れないこと」に追加 |
| R-091 | minor | R-087 の差分コマンドが、チェックリストと runbook §2 (6) に届いていない | 採用 | どちらも Step 1（§2 (1)）のコマンドへの参照に変更 |
| R-092 | minor | `target_sha` の不一致の案内が、base の取り込みだけを原因にしている | 採用 | 文言を変更し、SKILL.md 2 部の `target_sha` を「base との分岐元」と明記 |
| R-093 | info | Linux の UTF-8 以外の端末では、日本語の `source` を「実在しない」とする見込み（未実測） | 不採用 | 止める側に倒れ、合格にはならない |

### PR-3 の回避クラス台帳（ラウンド 2 の追記）

| クラス | 代表例（最小再現） | 検出ラウンド | 是正 | 前ラウンドが見つけられなかった理由 |
|---|---|---|---|---|
| remote の構成の仮定（`origin` = PR 先） | `origin` が古い fork で、`--base origin/main` が exit 2 | R2 | R-089 | R-081 の是正で初めて入った仮定。ラウンド 1 の時点では `origin` を前提にした照合が無かった |

R-088 は「除外も宣言もできないファイル」、R-090 は「全体の設定が個別の設定に負ける」、R-091・R-092 は「文書と実装の定義のずれ」、R-093 は「文字コードの環境依存」の同型。

## V-3: PR-3 の差分レビュー ラウンド 3（2026-12-25、対象 `1fc346e8`）

- 実装にもラウンド 1・2 にも関与していないサブエージェント。件数: critical 0 / major 1 / minor 2 / info 2
- **新しい失敗クラスは 0**。5 件とも既存クラスの同型なので、敵対レビューはここで打ち切る（指摘が無くなったという意味ではない）

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-094 | major | R-088 の是正で、計画で宣言した TASK 文書まで再裁定の `changed_files` から落ちる。TASK 文書だけが作業対象の run は、一覧が空になって止まる（実測） | 採用 | SKILL.md 2 部の Step 1 と runbook §2 (1) に「plan の Files to Touch にあるものは除かない」を追加 |
| R-095 | minor | Step 1 の差分コマンドに、`ignore = all` の submodule の更新が出ない | 採用 | 同じ 3 か所に `--ignore-submodules=none` を追加 |
| R-096 | minor | TASK 文書の場所を「run の保存先」と書いたため、record だけ `ai-loop-runs/` に置く run で読み方が割れる | 採用 | SKILL.md 2 部の定義に `docs/working/TASK-*/` を明記 |
| R-097 | info | `decision-table.md` §5 の説明が「運用記録を除く」のまま | 保留 | 計画の手編集 7 ファイルの外。SKILL.md Step 1 への参照があり、実害は小さい。Human に報告する |
| R-098 | info | ta-126 の fork のテストが、`origin` が古い状態を作っていない | 採用 | `origin/main` を base より前の commit に向ける |

R-094〜R-097 は「文書と実装の定義のずれ」または「全体の設定が個別の設定に負ける」（R-095）、R-098 は「remote の構成の仮定」の同型。

残る限界: `.gitmodules` の 1 行に節を 2 つ書いた形は読めず、`ignore = all` が残る（git が書く形ではない）。

## V-3: PR-3 の River Review（2026-12-25、対象 `063f60a6`）

- コード観点と文書観点を、実装に関与していない別々のサブエージェントが 1 回ずつ実施（プラグイン 1.150.0）。件数: コード critical 0 / major 0 / minor 2 / info 1、文書 critical 0 / major 1 / minor 2 / info 1

| ID | severity | 観点 | 指摘 | 採否 | 反映先 |
|----|----------|------|------|------|-------|
| R-099 | major | 文書 | PR 作成後に (6) をやり直すとき、このチェックも使うのか決まっていない。PR 作成後の再裁定は `target_sha` が実装の commit なので、必ず exit 2 になる（実測） | 採用 | runbook §2 (6) と SKILL.md 2 部に「使うのは PR 作成前だけ」と明記 |
| R-100 | minor | 文書 | 証跡が読めないときは exit 2 なのに、docstring と runbook は exit 1 と読める | 採用 | 文書を実装に合わせる |
| R-101 | minor | 文書 | 摩擦台帳が既定の保存先の外にある導入先で、`--records` が要ると分からない | 採用 | SKILL.md 2 部 |
| R-102 | info | 文書 | docstring の使い方の例が、リポジトリの直下では動かない | 採用 | docstring |
| R-103 | minor | コード | 除外する拡張子の一覧がテストで固定されていない | 採用 | 10 種をテストに追加 |
| R-104 | minor | コード | 版と申告 4 項目が `arbiter.py` の写しで、項目が増えても気づけない | 一部採用 | 一致を確かめるテストを追加。本体からの import は TC-09（`gh_exec` だけ）に反するので見送り |
| R-105 | info | コード | ta-126 に効果の無い行がある | 採用 | 削除 |

R-099〜R-102 は「文書と実装の定義のずれ」の同型。新しい失敗クラスは無い。

## V-3: PR-3 の独立検証（2026-12-25、対象 `46e8561b`）

- 別の Claude セッションによる検証。件数: critical 0 / major 1 / minor 5 / info 1。R-106〜R-109 はこのセッションでも再現し、R-110〜R-112 は該当箇所を読んで確かめた

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-106 | major | runbook の `pre_pr_check.py` へのリンクが公開サイトの外を指し、CI のリンク検査が新しい壊れたリンクとして落とす（R-049 と同じ種類） | 採用 | リンクなしの表記に変更 |
| R-107 | minor | `--base` を綴りで判定しており、`heads/main`、ローカルの `main` の SHA、`origin/main` という名前のローカルの枝で、未 push の commit を見落として exit 0 | 採用 | `refs/remotes/<base>` として解決する。追跡枝か 40 桁の SHA 以外は exit 1（R-081 の照合は廃止）。SHA で渡すとローカルの枝でも通ることは「守れないこと」に追加 |
| R-108 | minor | 枝の名前に `+` `#` `@` や日本語があると、`gh_exec.py` が拒否して exit 1 | 採用（文書） | runbook §2 (6) に、追跡枝の SHA を渡す方法を追加 |
| R-109 | info | `git -c` の alias などから起動すると `GIT_CONFIG_PARAMETERS` が優先され、保存先へ移したファイルの rename を見落とす | 採用 | この環境変数を外す |
| R-110 | minor | セルフレビューの証跡が無い場合のテストが無い | 採用 | unit に追加 |
| R-111 | minor | submodule の設定の上書きと、読めない `.gitmodules` で exit 1 になることが、「計画からの変更点」に無い | 採用 | `status.md` と PR 本文案 |
| R-112 | minor | 上流リポジトリの `<skill_dir>` には `scripts/` が無く、SKILL.md のコマンドが動かない | 採用 | `.agents` の SKILL.md に上流でのパスを追加（`.claude` 版はもともと上流のパス） |

R-107 は「ローカルの ref と PR の base の取り違え」、R-109 は「全体の設定が個別の設定に負ける」、R-112 は「文書と実装の定義のずれ」の同型。

## V-3: PR-3 の是正の再レビュー（2026-12-25、対象 `46e8561b..2bed2be2`）

- 実装に関与していないサブエージェントが、修正箇所だけを 1 回レビュー。件数: critical 0 / major 0 / minor 1 / info 3

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-113 | minor | R-109 の是正で、`git -c safe.directory=…` で起動した正しい run が exit 1 になる | 採用（文書） | 引き継がないことと代わりの渡し方をコードのコメントに書く。止める側に倒れ、git が直し方を表示する |
| R-114 | info | 追跡枝が無いとき、git の名前解決により、`git describe` の形の名前や `refs/remotes/…` という名前のローカルの枝が通る | 不採用 | 偶然にはまず起きない |
| R-115 | info | SHA を 40 桁に限る条件がテストで固定されていない | 採用 | unit に追加 |
| R-116 | info | R-106 の是正で、配布版の runbook に導入先には無いパスが出る | 採用 | ファイル名だけの表記に変更 |

R-113〜R-116 の是正（`94dc308c`）は、変異とテストで確かめ、再レビューはしていない。

### PR-3 の回避クラス台帳（独立検証と再レビューの追記）

| クラス | 代表例（最小再現） | 検出ラウンド | 是正 | 前ラウンドが見つけられなかった理由 |
|---|---|---|---|---|
| 防御の追加が正常系を止める | 所有者の違う作業ツリーで、`git -c safe.directory=…` から起動 | 再レビュー | R-113 | R-109 の是正で初めて入った動作 |

## PR-3 の CI の失敗（2026-12-25、#1785 の `d062a4f8`）

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-117 | major | ta-126 の standalone 分岐に、`tests/run-tests.sh` 冒頭と同じ 7 個の env の `unset` が無い（`tests/extras/README.md`「隔離・後始末の規約」8）。ta-26 の TC-33 が失敗し、その子の実行を見る TC-13 も連鎖で失敗した | 採用 | ta-118 と同じ形で追加 |

それまでの検査で見つからなかったのは、手元で選んだ extras 9 本に、`tests/extras/` 全体を走査する ta-26 が無かったため。

## V-3: PR-3 の最後の独立レビュー（2026-12-25、対象 `5d450e6b`）

- 別の Claude セッションが 2 レーン（最後の是正 `94dc308c` / plugin の利用者の手順）と検証役で実施し、結果をこのセッションへ伝えた。件数: critical 0 / major 0 / minor 1 / info 1。このセッションでは該当箇所を読んで確かめた

| ID | severity | 指摘 | 採否 | 反映先 |
|----|----------|------|------|-------|
| R-118 | minor | `00_concept.md` §3.4（正本と plugin の references）に、古い差分コマンド `git diff --name-only <base>...HEAD` と「機械化は Phase 3 で未実装」の説明が残る。rename の元の path を見落とすが、`pre_pr_check.py` が exit 2 で止める | 保留（計画の変更対象の外。R-097 と同じ） | `handoff.md` の既知課題 |
| R-119 | info | 共通の祖先が無いとき（shallow clone を `--depth 1` で取り直した場合など）、`git merge-base` が何も出力せず、エラーの理由が空になる。exit 1 で止まる | 保留（止める側に倒れる） | `handoff.md` の既知課題 |

新しい失敗クラスは無い。レビューで未確認のまま残ったのは、git 2.52.0 より古い版、Linux / Windows での手元の実行、criss-cross の履歴、SHA-256 のリポジトリ。

## 監査表

| R-NNN | status | reflected_in(commit) | notes |
|-------|--------|----------------------|-------|
| R-001〜R-011 | reflected | 最初の commit で記入 | 配置前の下書きに反映。R-001・R-003 の「裁定のやり直し」は R-012 で置き換え |
| R-012〜R-023 | reflected | 最初の commit で記入 | 同上 |
| R-050〜R-062 | reflected | `562ba447` | R-055・R-061 は見送り |
| R-063〜R-069 | reflected | `53feee5d` | R-068・R-069 は見送り |
| R-070〜R-075 | reflected | `Refs: R-070` の commit | R-073・R-075 は見送り |
| R-076〜R-077 | reflected | `95097b56` | |
| R-078〜R-079 | reflected | `e0792a65` | |
| R-080 | reflected | `a28fbecd` | 案 A |
| R-081〜R-087 | reflected | `0c58e034` | |
| R-088〜R-093 | reflected | `1fc346e8` | R-093 は不採用 |
| R-094〜R-098 | reflected | `063f60a6` | R-097 は保留（計画の変更対象の外） |
| R-099〜R-105 | reflected | `b831d111` | R-104 は一部採用 |
| R-106〜R-110、R-112 | reflected | `2bed2be2` | |
| R-111 | reflected | `Refs: R-111` の commit | |
| R-113〜R-116 | reflected | `94dc308c` | R-114 は不採用 |
| R-117 | reflected | `Refs: R-117` の commit | |
| R-118〜R-119 | open | — | 保留。`handoff.md` に記載 |
