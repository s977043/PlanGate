# TASK-1684 外部AIレビュー結果（C-2）

> 追記専用。指摘は `R-NNN` で採番し、計画本体への反映は全ラウンド集約後に 1 回で確定する（working-context.md C-2 指摘の差分管理）。

## 外部レビュー実行可否

| ラウンド | レーン | 実行者 | 状態 |
|---|---|---|---|
| R1 | 設計妥当性 | 独立サブエージェント（plan 一式のみ読む） | 実施 |
| R1 | コードベース整合 | 独立サブエージェント（既存 extras・runner と照合） | 実施 |

外部 CLI（Codex / Gemini）は本 TASK では使っていない。レビュアーは同一モデル系の独立コンテキストであり、モデル多様性は無い（残存リスク）。

## R1 コードベース整合レーン

| ID | severity | 要旨 | 根拠 |
|---|---|---|---|
| R-001 | critical | shard の選択 env が export され、ta-61 の per-file standalone 子経由で、sandbox で runner を起動する extras（ta-72、新規 ta-121）に漏れる。ta-61 shard で ta-72 が未知名・0 件 FAIL → ta-61 TC-12(a)/TC-13 FAIL。D-4 の「per-file 子は runner を呼ばない」前提が誤り | ta-72:99-106/:129/:153-155、ta-61:516-581 |
| R-002 | major | R-001 を runner の `unset` で直すと ta-26 TC-33 / ta-62 が runner の**全** unset 行を走査しているため全 extras が落ちる。Global Constraints が「冒頭の unset 集合」だけを禁じており不十分 | ta-26:975-991、ta-62:93 |
| R-003 | major | ta-121 が満たすべき extras 契約（TC-09 marker / TC-10 init / TC-20 番号一意 / TC-33 unset 包含 / TC-12・13・15 clean・汚染 env / TC-34 書込先）が test-cases に無い | ta-61:259-340 |
| R-004 | major | U-1 は ta-72 の sandbox パターン（bin スタブ・fixtures symlink・runner cp・base 合否不使用）で決着済み。D-3 の selection 行が ta-72 の出力検査と干渉しない回帰確認も欠落 | ta-72:95-99 |
| R-005 | minor | matrix の要素キー `include`/`exclude` は予約キーと紛らわしい → `extras_include`/`extras_exclude` | plan D-5 |
| R-006 | info | nested 呼び出しは ta-61 :1214 / :1224 の 2 箇所で plan と一致。:1224 は `env $(...)` 形のため TC-09 の静的検査は前置位置 2 通りを受理する表現にする | ta-61:1214/:1224 |

新しい失敗クラス（R1-code）: 継承 env による sandbox runner 汚染 / 無害化手段が静的契約に抵触 / shard 固有経路でしか出ない FAIL

## R1 設計妥当性レーン

| ID | severity | 要旨 |
|---|---|---|
| R-007 | major | R-001 と同クラス（独立に検出）: ta-121 の sandbox 起動が CI の shard env を継承し TC-01 が未知名 FAIL。runner 起動箇所の全数を静的検査し TC-09 を一般化すべき |
| R-008 | major | AC-1 の照合式が ta-121 追加による ta-61 per-file 側の件数増分を数えていない → (a) ta-121 除外で S-0 と完全一致、(b) 増分の内訳照合、の 2 段にする |
| R-009 | minor | Q-1 案 A に賛成。ただし base 件数を `[base] pass=N fail=M` で独立出力し、両 shard で一致することも照合条件に |
| R-010 | minor | ta-121 の sandbox runner が実 job の `GITHUB_STEP_SUMMARY` を汚染 → 全 TC で sandbox 内ファイルに向ける |
| R-011 | info | TC-E1（重複名）は continue フィルタでは構造上落ちず変異で検出不能 → 削除 |

新しい失敗クラス（R1-design）: job env の sandbox への漏れ（R-001 と同クラス）/ per-file 拡張による件数二重増 / 差引基準値の shard 間揺れ / CI 副作用先の汚染

## R1 回避クラス台帳

| クラス | 代表例 | 検出 | 是正 | 前ラウンドが見つけられなかった理由 |
|---|---|---|---|---|
| C1 継承 env による sandbox runner 汚染 | shard の INCLUDE が ta-72 の sandbox runner に効く | R1 | runner が読み取り直後に空代入（R-001 a） | 初回（plan 作成時に per-file 子が runner を呼ぶ extras を列挙しなかった） |
| C2 無害化手段が静的契約に抵触 | runner に `unset` を足すと TC-33 | R1 | 空代入のみ・runner に unset を書かない | 初回 |
| C3 件数照合式の欠落項 | ta-121 追加で per-file 件数も増える | R1 | AC-1 照合を 2 段化 | 初回 |
| C4 CI 副作用先の汚染 | sandbox が実 Step Summary に追記 | R1 | sandbox 内に向ける | 初回 |

## 計画本体への反映（1 回確定）

| R-NNN | status | reflected_in | notes |
|---|---|---|---|
| R-001 / R-007 | reflected | 本 PR の反映コミット | D-4 を「runner が読み取り直後に空代入」へ変更、ta-61 前置は多層の 2 層目として維持、TC-09 を runner 起動箇所の全数検査に一般化 |
| R-002 | reflected | 同上 | Global Constraints を「runner のどこにも unset PG_EXTRAS_* を書かない」へ |
| R-003 | reflected | 同上 | test-cases に契約 TC-C1〜C6 を追加 |
| R-004 | reflected | 同上 | U-1 を ta-72 パターン踏襲で close、回帰 TC-R3（ta-72）追加 |
| R-005 | reflected | 同上 | matrix キーを extras_include / extras_exclude に |
| R-006 | reflected | 同上 | TC-09 を前置位置 2 通り受理に |
| R-008 | reflected | 同上 | TC-I1 を 2 段に |
| R-009 | reflected | 同上 | D-3 に base 行、TC-I2 に base 一致条件 |
| R-010 | reflected | 同上 | test-cases 共通前提に Summary の向け先 |
| R-011 | reflected | 同上 | TC-E1 削除 |

## R2（R1 是正の検証 / 独立サブエージェント 1 体）

確認済み（指摘なし）: sh の空代入は export 属性を保ち子に空が渡る / base 部は runner を起動しない / CI の ta-61 shard で層 1 は効く / runner を起動する extras は ta-61・ta-72・ta-121 のみ（ta-62・ta-83・ta-26 は読むだけ）/ 空代入は TC-33・ta-62・TC-15 と干渉しない / D-3 追加行は ta-72 の正規表現と干渉しない。

| ID | severity | クラス | 要旨 |
|---|---|---|---|
| R-012 | major | C4 同型（是正漏れ） | ta-72 の sandbox（:129/:155）は Summary を上書きせず runner を起動するため、`[base]` 行を Summary に書くと base 全滅の偽行が CI Summary に最大 4 行混入 |
| R-013 | minor | **新 C5** sandbox base 常時 FAIL による rc 判定の素通り | TC-05/06 の「rc≠0」は base スタブで常に成立し D-2 の終了経路を検証しない |
| R-014 | minor | C1 同型 | ta-61 の per-file worker（:438 / :445）は env を継承。ta-61 を standalone 直接起動すると層 1 を経ず ta-72 の sandbox に漏れる |
| R-015 | minor | C2 同型 | TC-09(2) の「起動箇所」の定義が無く、ta-83 の heredoc 内 YAML に誤一致・変数経由起動を取りこぼす |
| R-016 | minor | C3 同型 | TC-I1a の複製と S-0 の条件が異なる（untracked docs・パス依存 extras） |
| R-017 | info | **新 C6** per-file 実行による所要時間の倍化 | ta-121 は ta-61 shard で clean+汚染の 2 回走る。閾値が ta-121 単独のみ |

R2 回避クラス台帳追記:

| クラス | 代表例 | 検出 | 是正 | 前ラウンドが見つけられなかった理由 |
|---|---|---|---|---|
| C5 sandbox base 常時 FAIL による rc 判定の素通り | TC-05 の rc≠0 が無条件成立 | R2 | 固定文言の `[FAIL]` 行数で判定、rc を期待値から外す | R1 で採用した ta-72 パターン（R-004）の判定式への影響は採用後の是正であり R1 の検査対象外 |
| C6 per-file 実行による所要時間倍化 | ta-121 が ta-61 shard で 2 回 | R2 | 閾値を ta-61 shard wall 増分で定義 | R1 は件数軸のみで時間軸を見ていなかった |

反映（1 回確定）:

| R-NNN | status | notes |
|---|---|---|
| R-012 | reflected | `[base]` 行は stdout のみ。Summary の selection 行は選択 env が非空のときだけ書く（sandbox には層 1 で空が渡るため書かれない）。TC-I2 は stdout で照合 |
| R-013 | reflected | 選択由来 FAIL を固定文言化、TC-05/06 は文言行数と `Results:` の fail 差分で判定 |
| R-014 | reflected | ta-61 の層 2 を nested 2 箇所 + per-file worker 2 箇所（:438/:445）の計 4 箇所に |
| R-015 | reflected | TC-09 に判定パターンと期待集合を固定 |
| R-016 | reflected | S-0 も同じ複製手順で採る |
| R-017 | reflected | RK-5 / Replan 閾値を「ta-61 shard wall の増分 ≤ 60 秒」に |

## R3（R2 是正の検証 / 独立サブエージェント 1 体）

確認済み（指摘なし）: R-014 の 4 箇所で ta-61 の子起動は全数（:354 / :1189 は runner・ta-72 を起動しない）/ :445 の前置は `_w_contam_args` と干渉せず TC-15(loop) と衝突しない / R-012 の「非空のときだけ」条件は層 1 と整合し ta-72 TC-04・TC-08 と衝突しない。

| ID | severity | クラス | 要旨 |
|---|---|---|---|
| R-018 | major | **新 C7** fail-closed 条件の重なりで期待件数が矛盾 | 未知名のみの INCLUDE は 0 件にもなり unknown と no-selected が両方計上 → TC-05/07/E2 の「+1」と矛盾 |
| R-019 | minor | **新 C8** 選択由来 FAIL の会計漏れ | 検査位置次第で base failures に混入するか、Summary のどこにも出ない（typo shard が赤なのに原因不明） |
| R-020 | minor | C2 同型 | TC-09 が `_w_to VAR= sh` の壊れた前置位置（rc=127）も受理する |
| R-021 | info | C4 同型 | selection 行が Summary 見出しより上に出る |

R3 回避クラス台帳追記:

| クラス | 代表例 | 検出 | 是正 | 前ラウンドが見つけられなかった理由 |
|---|---|---|---|---|
| C7 fail-closed 条件の重なり | unknown-only INCLUDE で fail +2 | R3 | 未知名があればゼロ件 FAIL を出さない（D-2 に固定） | 期待値「+1」は R2 是正（R-013）で新規に書かれ、R2 は rc 素通り（C5）のみを検査 |
| C8 選択由来 FAIL の会計漏れ | typo shard が赤なのに Summary が無言 | R3 | 検査位置を `_PG_RUN_BASE_FAIL` 取得後に固定、Summary ブロック内に selection 行と selection failures を出す | R2 は Summary の汚染有無のみを見て、base/extras 会計への収まりを範囲外にしていた |

反映（1 回確定）:

| R-NNN | status | notes |
|---|---|---|
| R-018 | reflected | D-2: 未知名が 1 件以上あればゼロ件 FAIL は出さない。TC-05/07/E2 は fail +1 で据え置き、TC-06 はゼロ件のみ。変異表に「重なり時に両方計上」を追加 |
| R-019 | reflected | D-2/D-3: 未知名検査は `_PG_RUN_BASE_FAIL` 取得（:247）の後・ループ前、ゼロ件判定はループ後に `_PG_RUN_COUNT` で（フィルタを二重に持たない）。Summary ブロック内に selection 行と `selection failures: N` を fail 時も出す。TC-10 に未知名ケース追加 |
| R-020 | reflected | TC-09 の受理位置を「`_w_to` より前」または「`env` と `sh` の間」に限定 |
| R-021 | reflected | selection 行は既存 Summary ブロック内（見出しの後）に書く |

## R4（判定式と計数会計の整合 / 独立サブエージェント 1 体）

確認済み（指摘なし）: TC-I2 の fail 合計 0 と selection failures の整合 / TC-05・06 の +1 と変異表 +2 は R-018 と整合 / TC-I1a・I1b の照合式に影響なし / ta-61 TC-12・13 の clean・汚染件数比較に影響なし / ta-72 は TC-R3 の範囲内。

| ID | severity | クラス | 要旨 |
|---|---|---|---|
| R-022 | minor | C8 同型 | `[base]` 行の値の出所と未知名検査との順序が未定。typo shard で選択由来 FAIL が `[base] fail` に混入しうる |
| R-023 | minor | **新 C9** 無害化後の env を判定条件に参照 | 層 1 で空代入した後の env を「非空か」判定に使うと selection 行・ゼロ件 FAIL が常に不発 |
| R-024 | minor | C8 同型 | ゼロ件判定を `if -d` ブロック内に置くと EXCLUDE のみ指定・extras 無しで 0 件緑 |

R4 回避クラス台帳追記:

| クラス | 代表例 | 検出 | 是正 | 前ラウンドが見つけられなかった理由 |
|---|---|---|---|---|
| C9 無害化後の env を判定条件に参照 | 空代入後の `PG_EXTRAS_INCLUDE` で「非空」判定 | R4 | 退避した内部変数で判定 | R3 は Summary 位置と会計（C8）を見たが、R1 是正（層 1）と R3 追加条件の時系列干渉は範囲外 |

反映（1 回確定）:

| R-NNN | status | notes |
|---|---|---|
| R-022 | reflected | `[base]` は :247 直後・未知名検査前の値 |
| R-023 | reflected | 判定条件は `_PG_SEL_INCLUDE` / `_PG_SEL_EXCLUDE`（退避変数）で |
| R-024 | reflected | ゼロ件判定は `fi`（:329）の後・`Results:` の前 |

重大度の推移: R1 critical 1 / major 5 → R2 major 1 → R3 major 1 → R4 minor のみ。

## R5（R4 是正の検証 + D-1〜D-4 の通し読み / 独立サブエージェント 1 体）

確認済み（指摘なし）: R-022〜R-024 はいずれも効いている経路・新たな穴・正常系破壊なし。

| ID | severity | クラス | 要旨 |
|---|---|---|---|
| R-025 | minor | **新 C10** 同じ値の算出時点が節によって食い違う | D-3 の `N of M`（ループ前）と D-2 の「事前計算しない」が両立しない |
| R-026 | info | C9 同型 | D-3 の「設定されている」と R-023 の「非空」が不一致（TC-08 で差が出る） |

| クラス | 代表例 | 検出 | 是正 | 前ラウンドが見つけられなかった理由 |
|---|---|---|---|---|
| C10 節間の算出時点の食い違い | `N of M` をループ前に出す vs 事前計算禁止 | R5 | D-6 として処理順の正本を 1 箇所に集約、フィルタは選択済みリスト 1 本 | R4 は置き場所と判定変数に焦点を絞り、R1 から不変の D-3 記述と R3/R4 追加制約の照合は範囲外 |

反映: R-025 → D-6 新設（選択済みリスト方式 (b)）。R-026 → D-3 を「退避変数が非空」に統一。

## 収束判定と打ち切り

| ラウンド | 指摘（crit/major/minor+info） | 新クラス |
|---|---|---|
| R1（2 レーン） | 1 / 5 / 5 | C1〜C4 |
| R2 | 0 / 1 / 5 | C5, C6 |
| R3 | 0 / 1 / 3 | C7, C8 |
| R4 | 0 / 0 / 3 | C9 |
| R5 | 0 / 0 / 2 | C10 |

- **判定: 未収束（新クラスは毎ラウンド 1〜2 件出続けている）**。ただし重大度は R4 以降 minor 以下で、R3 以降の新クラス（C7〜C10）はすべて「是正で足した記述同士・既存会計との整合」という同じ軸に由来する。review-principles §7-quater に従い、これは打ち切りどきではなく**設計モデルを疑うサイン**として扱い、R5 是正で節ごとに散っていた処理規定を D-6 の単一の処理順に集約した（記述を分散させたまま是正を重ねていたことが、毎回新クラスが出た構造的な原因と判断）。
- D-6 集約後のラウンド（R6）は未実施。C-3 で Human が「R6 を回してから exec」か「exec 中の TDD（ta-121 の変異注入）で検出する」かを決める。
- 残存脅威モデル: 守るもの = 選択 env の正しさ・子への漏れ止め・CI Summary の正確さ・既存契約（TC-28 / TC-33 / ta-62 / ta-72）との非衝突。守らないもの = 実 CI 上の所要時間（AC-5 で Human 適用後に実測）、外部 CLI（別モデル系）によるレビュー（本 C-2 は同一モデル系の独立コンテキストのみ）。本レビューは多層防御の 1 層であり、保証の主体は exec の ta-121 変異注入・shard 実測（TC-I1a〜I2）と C-4 Human レビュー。
