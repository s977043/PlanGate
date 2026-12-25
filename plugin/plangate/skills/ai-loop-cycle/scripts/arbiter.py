#!/usr/bin/env python3
""":"
# --- PG-SH-GUARD (#1169): sh / bash 誤起動ガード ---
# sh はこのファイルの module docstring を二重引用符文字列として読むため、
# docstring 内のバッククォートがコマンド置換として評価され、repo を書き換える
# 副作用が起きる。python3 以外のインタプリタでは何も評価する前にここで止める。
echo "ERROR: $0 is a Python script; do not run it with sh/bash." >&2
echo "       Use: python3 $0 [args...]" >&2
exit 2
":"""

from __future__ import annotations

__doc__ = """arbiter.py — ai-loop L2 裁定エンジン PoC（決定論のみ）。

適用ドメイン（Phase 1 / #807）: ①plangate 本体 = docs/workflows/ai-loop/ 配下のみ
（dogfooding 域）②導入先リポジトリ = ho-paths 確定 + LoopSpec scope.allowed_paths
宣言を前提に適用可。PlanGate 本番フロー（bin/plangate・scripts/hooks/）からは
一切呼ばれない隔離 PoC スクリプト。

正本:
- docs/workflows/ai-loop/decision-table.md（§2 入力軸 / §3 Decision table / §5 provenance）
- docs/ai/ai-loop/ho-paths.md（boundary=touches-HO 判定の正本）
- docs/workflows/ai-loop/lite-criteria.md（lite 4 軸 / AC-8 安全側）
- docs/workflows/ai-loop/flow-detect.md（§3.2.1 severity マッピング / §3.3 C/D 裁定）

本モジュールは python3 標準ライブラリのみに依存する（外部依存なし）。
L2（本裁定器）は「決定論のみ」を担う。LLM 判断（W チェック: Model A/B/C/D）は
L1（呼び出し側）が別途取得し、その verdict を本モジュールへ入力として渡す。

入力（UTF-8 の JSON、stdin または --input <file>）:
    {
      "changed_files": [str, ...],
      "allowed_paths": [str, ...],
      "lite": {
        "size_ok": bool,                 #   申告値。arbiter が changed_files 実数で機械検証する
                                          #   （#780 Slice C・SIZE_OK_MAX_FILES）。申告 true だが
                                          #   実ファイル数が閾値超過なら priority 1.9 で escalate
        "no_new_design": bool,
        "follows_pattern": bool,
        "reversible": bool
      },
      "class": "merge" | "no-merge",
      "verdicts": {
        "model_a": "approve" | "reject",
        "model_b": "approve" | "reject",
        "reject_category": str | null,
        "model_c": "approve" | "reject" | null,
        "model_d": "approve" | "reject" | null
      },
      "target_sha": str,
      "gates": {                         # 任意（#780 Slice B 追加・additive）
        "c1": str,                       #   "PASS" 厳密一致のみ plan-quality を満たす
        "breakdown": str                 #   "pass" 厳密一致のみ plan-quality を満たす
      } | 省略可,                        # 省略・null・非 dict・値不一致はすべて priority 1.7 escalate（安全側）
      "run": {                          # 任意（#780 Slice D 後半 追加・additive）
        "run_id": str,                  #   非空 string（run 単位の連番識別子）
        "round_index": int,             #   bool 不可・必須（run 提供時）
        "task_id": str,
        "repair_action": str            #   任意（再試行時のみ）
      } | 省略可,                       # 省略時は provenance に run キー自体を刻まない（null も出さない）
      "production": bool,               # 任意（TASK-0872 追加・additive）。true = Plan-first
                                        #   正式入口の宣言。true で plan_package 欠落/構造不正なら
                                        #   priority 1.6 で escalate（AC-1/AC-4）。bool 厳密
      "plan_package": {                 # 任意（TASK-0872 追加・additive）。plan_package.py が
        "plan_hash": str,               #   検証・組み立てた Plan Package ブロック。契約正本:
        "source_sha": str,              #   docs/workflows/ai-loop/c3-prime-contract.md §2/§3。
        "plan_package_hash": str,       #   reviewer snapshot 三つ組不一致・source_sha≠target_sha・
        "c1_evidence_ref": str,         #   snapshot 欠落は priority 1.65 で BLOCKED（fail-closed）。
        "c2_evidence_ref": str,         #   全裁定経路の provenance にそのまま刻まれる（AC-5）
        "reviewers": {"model_a": {...}, "model_b": {...}}
      } | 省略可,
      "declarations": {                 # AUTO_APPROVED に必須（TASK-1733）。申告の根拠
        "no_new_design":   {"reason": str, "source": str},   # reason / source は空白だけも不可
        "follows_pattern": {"reason": str, "source": str},
        "reversible":      {"reason": str, "source": str},
        "c1":              {"reason": str, "source": str},
        "sensitive_change": bool        #   本番の公開挙動・SEO・認証に触れるか。false 厳密
      }                                 # 欠落・型不一致は入力エラーにせず HUMAN_ESCALATED にする
    }

`allowed_paths` は LoopSpec `scope.allowed_paths`（既存必須フィールド）宣言を
そのまま渡す非空の string リスト。必須。`changed_files` の各パスがこの
リストのいずれの glob にも一致しない場合、scope 逸脱として human escalate
する（#809）。ただし HO 接触判定（boundary=touches-HO）が常に先に評価され、
allowed_paths に HO パスを含めても HO escalate は免れない（design-philosophy
I-1 不変条件）。

`gates`（#780 Slice B 追加）は任意フィールド。`gates.c1 == "PASS"` かつ
`gates.breakdown == "pass"`（両方とも厳密一致）のときのみ plan-quality gate
を満たしたとみなす（priority 1.7）。欠落・null・非 dict・型不一致・値の
表記違いはすべて安全側で未充足（human escalate）に倒れる。**この変更は
escalate 条件を追加するだけの安全側変更であり、以前 escalate だった経路を
auto-approve にする効果は一切持たない**（POLICY_REF を @v1 → @v2 へ改版した
理由）。

`run`（#780 Slice D 後半 追加）は任意フィールド。指定すると全裁定経路の
provenance にそのまま刻まれ、`scripts/ai-loop/metrics.py`（#812）が run 単位の
集計（first-pass rate 等）に用いる。省略可・後方互換（既存呼び出しを壊さない）。
**省略時は provenance に `run` キー自体を刻まない**（`"run": null` を出さない）ため、
metrics.py は当該 record を legacy（run メタ未計装）に分類し invalid_run_meta へ
誤計上しない。gate 挙動は変えないため POLICY_REF のバージョンは進めない。

`lite.size_ok`（#780 Slice C 追加の機械検証）は従来どおり申告 bool だが、
arbiter は `changed_files` の実ファイル数と `SIZE_OK_MAX_FILES` を比較し
機械検証する。申告 `size_ok=true` かつ実ファイル数が閾値を超える場合のみ
priority 1.9 で HUMAN_ESCALATED とする（申告と実測が一致するケース、および
申告 `size_ok=false` のケースは既存裁定を維持する安全側変更）。POLICY_REF を
`@v2` → `@v3` へ改版した理由（機械 size 検証の追加）。

`declarations`（TASK-1733 追加）は、裁定が AUTO_APPROVED になるとき（priority 6 と
priority 5 の C/D 合意）だけ最後に確認し、不備があれば HUMAN_ESCALATED にする。
他の裁定と理由は変えない（POLICY_REF を `@v4` → `@v5` へ改版した理由）。
守れないこと: 見るのは形だけで、中身の無い reason、実在しない source、虚偽の
`sensitive_change: false`、Model A が確かめた申告と入力の申告の食い違いは検出できない。
申告の中身は Model A と、record を読む人が確かめる。JSON に同じキーが 2 つあると後の値を
使い、record にも後の値だけが残る。`gates.breakdown` の根拠は求めない。

CLI:
    --input <file>      入力 JSON ファイル（省略時は stdin）
    --ho-paths <file>   HO パス一覧（ho-paths.md）の明示パス（#809）。
                        省略時は実行時解決（下記）。

出力:
    stdout — provenance JSON（decision-table.md §5 準拠）
    stderr — 人間可読の裁定サマリ（適用 priority と理由）

exit code:
    0 = AUTO_APPROVED
    2 = HUMAN_ESCALATED
    3 = BLOCKED
    1 = 入力エラー（stderr に理由メッセージ必須）
"""

import argparse
import dataclasses
import functools
import json
import pathlib
import posixpath
import re
import sys
from datetime import datetime, timezone
from typing import Any

# ---------------------------------------------------------------------------
# boundary 判定: HO（Hardening Override）パス一覧（実行時解決 + fail-closed / #809）
# ---------------------------------------------------------------------------
# 出典: docs/ai/ai-loop/ho-paths.md（本リポジトリの正本）の「## HO パス一覧」表。
# ハードコード定数は持たず、実行時に ho-paths.md 本文をパースして
# (glob パターン, HO 分類) のリストを構築する（導入先リポジトリ固有の
# ho-paths.md にも同一コードで対応するため）。
#
# パターン記法（ho-paths.md の記法をそのまま踏襲）:
#   - `*`  : 1 パスセグメント内の任意文字列（"/" をまたがない）
#   - `**` : 0 個以上のパスセグメント（"/" をまたぐ再帰マッチ）
# fnmatch はパスセグメント非対応（`*` が "/" をまたいでしまう）ため、
# 本モジュールでは独自のセグメントベース matcher（_ho_pattern_to_regex）を
# 使用する。

#: ho-paths.md 本文の「## HO パス一覧」表の 1 行から第 1 列（バッククォート
#: 内のパターン文字列）を抽出する正規表現。列内に注釈括弧（例:
#: `` `docs/ai/*.md`（トップレベルの md のみ。`docs/ai/ai-loop/` 配下は対象外） ``）
#: が付随する場合も、**最初の** バッククォート区間のみを採用することで
#: 注釈中の入れ子バッククォート例を誤って拾わない。
_HO_TABLE_PATTERN_RE = re.compile(r"`([^`]+)`")

#: CLI 未指定時に解決を試みる既定候補（本リポジトリ本体配置）。
_DEFAULT_HO_PATHS_RELATIVE = ("docs", "ai", "ai-loop", "ho-paths.md")
#: CLI 未指定時に解決を試みる第 2 候補（plugin bundled 配置。スクリプト自身の
#: 配置ディレクトリの親 = スキルルート、その配下の references/ho-paths.md）。
_BUNDLED_HO_PATHS_RELATIVE = ("references", "ho-paths.md")


def parse_ho_paths_table(content: str) -> list[tuple[str, str]]:
    """ho-paths.md 本文の「## HO パス一覧」表から (pattern, classification) を抽出する。

    行が「`| `pattern`（backtick 区切り） | 分類 | 理由 |`」形式であることのみを前提とする
    （バッククォート付き第 1 列を持つ行のみが対象。見出し行・区切り行・
    「## 分類定義」等の他表はバッククォート付き第 1 列を持たないため自動的に
    除外される）。パース結果が 0 件の場合は空リストを返す（fail-closed の
    判断は呼び出し側 resolve_ho_patterns / arbitrate が担う）。
    """
    patterns: list[tuple[str, str]] = []
    for line in content.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = stripped.split("|")
        if len(cells) < 4:
            continue
        match = _HO_TABLE_PATTERN_RE.search(cells[1])
        if not match:
            continue
        classification = cells[2].strip()
        if not classification:
            continue
        patterns.append((match.group(1), classification))
    return patterns


def _candidate_ho_paths_sources(cli_path: str | None) -> list[pathlib.Path]:
    """ho-paths.md の解決候補パスを優先順位順に返す。

    解決順（#809）: (1) CLI 明示指定 → (2) CWD の docs/ai/ai-loop/ho-paths.md
    → (3) スクリプト位置基準の ../references/ho-paths.md（plugin bundled 配置用）。
    CLI 指定時は他候補を一切試さない（明示指定を無条件優先）。
    """
    if cli_path:
        return [pathlib.Path(cli_path)]
    script_dir = pathlib.Path(__file__).resolve().parent
    return [
        pathlib.Path.cwd().joinpath(*_DEFAULT_HO_PATHS_RELATIVE),
        script_dir.parent.joinpath(*_BUNDLED_HO_PATHS_RELATIVE),
    ]


def resolve_ho_patterns(
    cli_path: str | None = None,
) -> tuple[list[tuple[str, str]], str | None, list[str]]:
    """HO パターンを実行時解決する（fail-closed / #809）。

    戻り値: (patterns, resolved_source_path or None, searched_paths)
    いずれの候補も存在しない、または存在するがパース結果が 0 件の場合は
    patterns=[] を返す（呼び出し側 arbitrate() が全件 HUMAN_ESCALATED に
    フォールバックする責務を持つ。fail-open は絶対に行わない）。
    """
    searched: list[str] = []
    for candidate in _candidate_ho_paths_sources(cli_path):
        searched.append(str(candidate))
        if not candidate.is_file():
            continue
        try:
            content = candidate.read_text(encoding="utf-8")
        except (OSError, ValueError):
            # UnicodeDecodeError（ValueError サブクラス。不正 UTF-8 / バイナリ）は
            # OSError で捕捉されない。fail-closed を維持するため当該候補を skip し
            # 次候補へ（全候補失敗なら patterns=[] → arbitrate が全件 escalate）。
            continue
        patterns = parse_ho_paths_table(content)
        if patterns:
            return patterns, str(candidate), searched
        # ファイルは存在するがパース結果 0 件 → このソースは不採用、次候補へ
        # （CLI 明示指定時は候補が 1 つのみのため、この分岐通過後は fail-closed）
    return [], None, searched


@functools.lru_cache(maxsize=None)
def _ho_pattern_to_regex(pattern: str) -> re.Pattern[str]:
    """HO パターン文字列をセグメント境界を尊重した正規表現へ変換する。

    `*` は 1 セグメント内、`**` は 0 個以上のセグメント（"/" をまたぐ）に
    マッチする。fnmatch / pathlib.PurePath.match はいずれもこの意味論を
    正しく提供しないため、自前で構築する。

    ho-paths.md の動的読み込み化（#809）で本関数は matches_ho_pattern /
    check_allowed_paths のループから同一パターンで繰り返し呼ばれるため、
    lru_cache でコンパイル済み regex をメモ化する（gemini medium・挙動不変）。
    入力はイミュータブルな str のみ・純関数のためキャッシュ安全。
    """
    segments = pattern.split("/")
    n = len(segments)
    regex = "^"
    for idx, seg in enumerate(segments):
        is_last = idx == n - 1
        if seg == "**":
            # 0 個以上の "セグメント/" の繰り返しにマッチ。
            regex += "(?:[^/]+/)*"
            if is_last:
                # 末尾の ** は最低 1 セグメントの本体にもマッチさせる
                # （例: "plugin/plangate/**" は "plugin/plangate/index.js" に一致）
                regex += "[^/]+"
            continue

        seg_regex = ""
        for ch in seg:
            if ch == "*":
                seg_regex += "[^/]*"
            elif ch == "?":
                seg_regex += "[^/]"
            else:
                seg_regex += re.escape(ch)
        regex += seg_regex

        if not is_last:
            # 次のセグメントが "**" であっても "/" は必要
            # （"**" グループは先頭に "/" を含まないため）。
            regex += "/"
    regex += "$"
    return re.compile(regex)


def matches_ho_pattern(
    path: str, ho_patterns: list[tuple[str, str]]
) -> tuple[bool, str | None, str | None]:
    """path が ho_patterns のいずれかに一致するかを判定する。

    戻り値: (一致したか, 一致パターン文字列 or None, HO 分類 or None)
    """
    for pattern, classification in ho_patterns:
        if _ho_pattern_to_regex(pattern).match(path):
            return True, pattern, classification
    return False, None, None


def boundary_check(
    changed_files: list[str], ho_patterns: list[tuple[str, str]] | None = None
) -> tuple[str, list[dict[str, str]]]:
    """boundary 判定: touches-HO | clean。

    出典: docs/ai/ai-loop/ho-paths.md 判定アルゴリズム。
    1 つでも HO パターンに一致すれば touches-HO（即確定）。

    `ho_patterns` 省略時は resolve_ho_patterns() の既定解決（CLI 指定なし）
    を用いる。fail-closed（解決不能）の判定は呼び出し側（主に arbitrate()）
    の責務であり、本関数はパターン集合が空なら単に touches-HO 0 件
    （＝見かけ上 clean）を返す点に注意 — fail-closed を保証したい呼び出し元は
    resolve_ho_patterns() の戻り値を直接チェックしてから本関数を呼ぶこと。
    """
    if ho_patterns is None:
        ho_patterns, _source, _searched = resolve_ho_patterns()
    matched: list[dict[str, str]] = []
    for path in changed_files:
        norm, err = _safe_normalized_path(path)
        if err is not None:
            # 不正パス（ルート外 traversal 等）は判定不能＝安全側で touches-HO
            # 相当として扱う（本来は validate_input が exit 1 で拒否する第一
            # 防壁があるが、判定関数単体でも fail-open にしない第二防壁）。
            matched.append({"path": path, "pattern": "", "classification": f"unsafe-path（{err}）"})
            continue
        hit, pattern, classification = matches_ho_pattern(norm, ho_patterns)
        if hit:
            matched.append({"path": path, "pattern": pattern or "", "classification": classification or ""})
    return ("touches-HO" if matched else "clean"), matched


# ---------------------------------------------------------------------------
# パス正規化・安全性検査（#809 敵対的レビュー major 反映）
# ---------------------------------------------------------------------------
# changed_files / allowed_paths を素の文字列のまま正規表現に当てると、
# `./bin/plangate`（先頭 ./ 変種）や `docs/ai/ai-loop/../../../bin/plangate`
# （traversal）が HO パターンに一致せず boundary=clean となり、touches-HO
# 絶対条件（design-philosophy I-1）を迂回して AUTO_APPROVED に到達し得る。
# 2 層防御で封鎖する:
#   第一防壁（入力段）: validate_input が不正パス（正規化後も `..` 残存・
#     絶対パス・空セグメント //）を InputError（exit 1）で拒否
#   第二防壁（判定段）: boundary_check / check_allowed_paths がマッチ直前に
#     posixpath.normpath で畳み込んでから評価。判定関数単体に不正パスが
#     渡った場合も安全側（touches-HO 相当 / scope violation）に倒す
def _safe_normalized_path(path: str) -> tuple[str, str | None]:
    """パスを正規化し、リポジトリ相対として不正なら理由文字列を返す。

    戻り値: (正規化後パス, エラー理由 or None)
    エラー条件: 空 / バックスラッシュ（\\）/ 絶対パス（先頭 /）/ 空セグメント（//）/
    `..` セグメントを含む（traversal。normpath でルート内に畳み込める場合も
    含めて一律拒否 — 正規パス表現以外を受理しない）。
    先頭 `./` は normpath が畳み込むためエラーにしない（正規化後の実体で
    マッチ評価する）。

    バックスラッシュ拒否の根拠（gemini security-high / #809）: `.split("/")`
    は `/` でしか分割しないため、`foo\\..\\bar` のようなバックスラッシュ
    区切り path は `..` チェックをすり抜ける（Windows / 一部ツールが `\\` を
    セパレータ扱いする場合の traversal 迂回）。Git のパスは常に `/` 区切りの
    ため、`\\` を含む path は一律不正として拒否する。
    """
    stripped = path.strip()
    if stripped == "":
        return stripped, "空のパス"
    if "\\" in stripped:
        return stripped, "バックスラッシュ（\\）"
    if stripped.startswith("/"):
        return stripped, "絶対パス"
    if "//" in stripped:
        return stripped, "空セグメント（//）"
    if ".." in stripped.split("/"):
        return stripped, "`..` セグメント（traversal）"
    norm = posixpath.normpath(stripped)
    # 上の検査で `..` は既に拒否済みだが、normpath 結果にも残さない（防御的既定）
    if norm == ".." or norm.startswith("../"):
        return norm, "リポジトリルート外（.. セグメント残存）"
    return norm, None


# ---------------------------------------------------------------------------
# scope 判定: allowed_paths 逸脱チェック（#809）
# ---------------------------------------------------------------------------
def check_allowed_paths(changed_files: list[str], allowed_paths: list[str]) -> tuple[bool, list[str]]:
    """changed_files の各パスが allowed_paths のいずれかの glob に一致するか検証する。

    出典: LoopSpec scope.allowed_paths（既存必須フィールド）。パターン記法は
    ho-paths.md と同一のセグメント意味論（_ho_pattern_to_regex を再利用）。

    戻り値: (全件 in-scope か, 逸脱パスのリスト)
    優先順位注意: この関数は boundary_check（touches-HO 判定）より**後**に
    呼び出すこと。allowed_paths に HO パスを宣言していても HO escalate は
    免れない（design-philosophy.md I-1 不変条件）ため、呼び出し順序を
    入れ替えてはならない。
    """
    regexes = [_ho_pattern_to_regex(pattern) for pattern in allowed_paths]
    violations: list[str] = []
    for path in changed_files:
        norm, err = _safe_normalized_path(path)
        if err is not None:
            # 不正パスは定義上 scope 外（安全側）。第一防壁（validate_input）
            # を経ない直接呼び出しでも fail-open にしない。
            violations.append(path)
            continue
        if not any(rx.match(norm) for rx in regexes):
            violations.append(path)
    return (len(violations) == 0), violations


# ---------------------------------------------------------------------------
# lite 判定: 4 軸 AND（AC-8 安全側: 欠落・null・非 bool は false）
# ---------------------------------------------------------------------------
LITE_AXES = ("size_ok", "no_new_design", "follows_pattern", "reversible")


def lite_check(lite_input: Any) -> bool:
    """出典: docs/workflows/ai-loop/lite-criteria.md §2・§3（AC-8 安全側）。

    4 軸すべてが bool 型の True であるときのみ true。
    キー欠落・None・非 bool（0/1/"true" 等含む）は安全側で false 扱いにする。
    """
    if not isinstance(lite_input, dict):
        return False
    for axis in LITE_AXES:
        value = lite_input.get(axis)
        # bool は int のサブクラスのため isinstance(value, bool) を先に確認する
        if not isinstance(value, bool) or value is not True:
            return False
    return True


# ---------------------------------------------------------------------------
# size_ok 機械検証: priority 1.9（#780 Slice C・AC-8 安全側とは独立の追加検証）
# ---------------------------------------------------------------------------
# 出典: docs/workflows/ai-loop/plan-slice-c.md（TASK-0780 Slice C）・
# docs/workflows/ai-loop/lite-criteria.md §2「変更規模」（ファイル数 1〜2 目安）。
# `lite.size_ok` は引き続き申告制（他 3 軸と同じ AC-8 安全側は lite_check が担う）。
# 本節は「申告 size_ok=true」を `changed_files` の実ファイル数で機械検証し、
# 申告と実測が食い違う（実際は blast-radius が大きい）場合のみ escalate を
# 追加する。**この変更は escalate 条件を追加するだけの安全側変更であり、
# 以前 escalate だった経路を auto-approve にする効果は一切持たない**
# （POLICY_REF を @v2 → @v3 へ改版した理由）。
SIZE_OK_MAX_FILES = 2


def _declared_size_ok(lite_input: Any) -> bool:
    """`lite.size_ok` が厳密に bool 型の True で申告されているかを判定する。

    lite_check の各軸判定と同型（bool は int のサブクラスのため
    isinstance(value, bool) を先に確認する）。`lite_input` が dict でない・
    `size_ok` キー欠落・None・非 bool・False はすべて false を返す
    （申告=true と確定できる場合のみ true。機械検証チェックの前提入力）。
    """
    if not isinstance(lite_input, dict):
        return False
    value = lite_input.get("size_ok")
    return isinstance(value, bool) and value is True


def machine_size_check(changed_files: list[str]) -> bool:
    """`changed_files` の実ファイル数が SIZE_OK_MAX_FILES 以下かを機械判定する。

    出典: lite-criteria.md §2「変更規模」（ファイル数 1〜2 目安 = light 相当）。
    """
    return len(changed_files) <= SIZE_OK_MAX_FILES


# ---------------------------------------------------------------------------
# plan 品質ゲート判定: priority 1.7（#780 Slice B・AC-8 安全側）
# ---------------------------------------------------------------------------
# 出典: docs/workflows/ai-loop/decision-table.md §3 priority 1.7 /
# `.agents/skills/ai-loop-cycle/SKILL.md` Step 0（breakdown-gate）・Step 1（C-1）。
# 任意フィールド `gates`（{"c1": str, "breakdown": str}）を厳密一致で判定する。
# **この関数は escalate 条件を追加するだけの安全側変更**であり、以前 escalate
# だった経路を auto-approve に倒す効果を一切持たない（gates 欠落・null・
# 異表記・非 str はすべて false＝escalate 側に倒れる）。
def plan_quality_check(gates: Any) -> bool:
    """gates.c1 == "PASS" かつ gates.breakdown == "pass"（両方とも厳密一致）のときのみ true。

    `gates` 自体が dict でない（欠落・null・非 dict）場合も false。
    値が str でない場合は `==` 比較が自然に False になるため追加の型検査は不要
    （例: 123 == "PASS" は False）。
    """
    if not isinstance(gates, dict):
        return False
    return gates.get("c1") == "PASS" and gates.get("breakdown") == "pass"


# ---------------------------------------------------------------------------
# Plan Package gate 判定: priority 1.6 / 1.65（TASK-0872 / issue #872）
# ---------------------------------------------------------------------------
# 契約正本: docs/workflows/ai-loop/c3-prime-contract.md §2/§3。
# 任意フィールド `plan_package`（plan_package.py が検証・組み立てたブロック）を
# 構造（structure）と整合（integrity）の 2 段で判定する。
# - structure NG → priority 1.6 で HUMAN_ESCALATED（gates と同じ安全側規約）
# - integrity NG（reviewer snapshot 三つ組不一致 / source_sha≠target_sha /
#   snapshot 欠落）→ priority 1.65 で BLOCKED（契約 §3/§4 の fail-closed）
# escalate / BLOCKED 条件を追加するだけの安全側変更であり、以前 escalate だった
# 経路を auto-approve に倒す効果は持たない。
# 契約定数は c3_contract が単一定義（TASK-0896 / #896）。arbiter は I/O なし層
# （定数・純関数）のみを import する（AC-6: sha256_of_file は import / call しない）。
import c3_contract  # noqa: E402

PLAN_PACKAGE_REQUIRED_KEYS = c3_contract.PLAN_PACKAGE_REQUIRED_KEYS
SNAPSHOT_REQUIRED_KEYS = c3_contract.SNAPSHOT_KEYS


def plan_package_check(plan_package: Any, target_sha: str) -> tuple[bool, bool, str]:
    """(structure_ok, integrity_ok, reason) を返す。

    structure_ok=False → priority 1.6（escalate）。integrity_ok=False →
    priority 1.65（BLOCKED）。両方 True なら reason は空文字。
    """
    if not isinstance(plan_package, dict):
        return False, False, f"plan_package が object でない（型: {type(plan_package).__name__}）"
    missing = [k for k in PLAN_PACKAGE_REQUIRED_KEYS if not plan_package.get(k)]
    if missing:
        return False, False, f"plan_package 必須キー欠落: {', '.join(missing)}"

    reviewers = plan_package.get("reviewers")
    if not isinstance(reviewers, dict):
        return True, False, "plan_package.reviewers が object でない"
    # snapshot 5 キー整合 + 三つ組一致は共通純関数（strict_keys=False = 余剰キー
    # 許容の既存挙動を保存）。理由リスト非空 → integrity NG（先頭を reason に）。
    trio_reasons = c3_contract.check_snapshot_trio(
        plan_package, reviewers, strict_keys=False)
    if trio_reasons:
        return True, False, trio_reasons[0]
    if plan_package.get("source_sha") != target_sha:
        return True, False, (
            f"plan_package.source_sha ({plan_package.get('source_sha')}) と "
            f"target_sha ({target_sha}) が不一致（R-011）"
        )
    return True, True, ""


# ---------------------------------------------------------------------------
# 申告の根拠: AUTO_APPROVED の最終条件（TASK-1733）
# ---------------------------------------------------------------------------
DECLARATION_ITEMS = ("no_new_design", "follows_pattern", "reversible", "c1")


def declaration_problems(declarations: Any) -> list[str]:
    """不備のある項目名を返す。空リストなら有効。"""
    if not isinstance(declarations, dict):
        return [*DECLARATION_ITEMS, "sensitive_change"]
    problems = []
    for item in DECLARATION_ITEMS:
        entry = declarations.get(item)
        if not isinstance(entry, dict):
            problems.append(item)
            continue
        for field in ("reason", "source"):
            value = entry.get(field)
            if not isinstance(value, str) or not value.strip():
                problems.append(f"{item}.{field}")
    if declarations.get("sensitive_change") is not False:
        problems.append("sensitive_change")
    return problems


# ---------------------------------------------------------------------------
# severity 分類（priority 5 時のみ使用）
# ---------------------------------------------------------------------------
# 出典: docs/workflows/ai-loop/flow-detect.md §3.2.1 カテゴリマッピング表。
# 未知カテゴリ・null は安全側既定により critical 扱いとする（本既定は
# マッピング表の改版によっても緩和しない）。
SEVERITY_MAP: dict[str, str] = {
    "ho_path_contact": "critical",
    "permission": "critical",
    "irreversible": "critical",
    "security_break": "critical",
    "public_api": "major",
    "data_integrity": "major",
    "migration": "major",
    "auth_change": "major",
    "logic": "minor",
    "performance": "minor",
    "test_shortage": "minor",
    "documentation": "low",
    "format": "low",
    "naming": "low",
}


def classify_severity(reject_category: str | None) -> str:
    """reject_category → severity。未知・null は critical（安全側既定）。"""
    if reject_category is None:
        return "critical"
    return SEVERITY_MAP.get(reject_category, "critical")


# ---------------------------------------------------------------------------
# 裁定値 → provenance decision 値の対応
# ---------------------------------------------------------------------------
DECISION_AUTO_APPROVED = "AUTO_APPROVED"
DECISION_HUMAN_ESCALATED = "HUMAN_ESCALATED"
DECISION_BLOCKED = "BLOCKED"

EXIT_CODES = {
    DECISION_AUTO_APPROVED: 0,
    DECISION_HUMAN_ESCALATED: 2,
    DECISION_BLOCKED: 3,
}

ISSUED_BY = "arbiter-v0.1"
POLICY_REF = "auto-approve-lite-clean@v5"


class InputError(ValueError):
    """入力 JSON のバリデーションエラー（exit code 1 に対応）。"""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise InputError(message)


def _require_normalized_path_list(
    value: Any, field: str, *, kind: str, require_non_empty: bool = False
) -> None:
    """changed_files / allowed_paths 共通の list 検証を集約する（TASK-0814 R3）。

    手順は「(1) value が string のリストであること（require_non_empty=True
    なら非空リスト・非空文字列要素も要求）→ (2) 各要素を
    _safe_normalized_path で検証 → 不正なら _require で InputError」の
    同型 2 回（changed_files / allowed_paths）を 1 関数に集約したもの。

    `require_non_empty`（allowed_paths のみ True）: 空リスト・空文字列要素を
    リスト構造検査の時点で拒否する（LoopSpec scope.allowed_paths 宣言は
    非空必須のため）。changed_files（False）は空文字列要素の拒否を
    _safe_normalized_path（空文字列は「空のパス」エラー）に委ねる —
    元コードの挙動をそのまま踏襲する。
    `kind`: エラーメッセージ中の名詞（changed_files="パス" /
    allowed_paths="パターン"）。
    """
    if require_non_empty:
        _require(
            isinstance(value, list) and len(value) > 0 and all(isinstance(p, str) and p != "" for p in value),
            f"{field} は非空の string リストである必要があります（LoopSpec scope.allowed_paths 宣言を渡す）",
        )
    else:
        _require(
            isinstance(value, list) and all(isinstance(p, str) for p in value),
            f"{field} は string のリストである必要があります",
        )
    for path in value:
        _norm, err = _safe_normalized_path(path)
        _require(
            err is None,
            f"{field} に不正な{kind}があります（{err}。リポジトリ相対の正規{kind}のみ受理）: {path!r}",
        )


def validate_input(data: Any) -> dict[str, Any]:
    """入力 JSON の構造を検証し、明示的失敗（理由メッセージ付き）を返す。"""
    _require(isinstance(data, dict), "入力は JSON object である必要があります")

    _require_normalized_path_list(data.get("changed_files"), "changed_files", kind="パス")
    _require_normalized_path_list(
        data.get("allowed_paths"), "allowed_paths", kind="パターン", require_non_empty=True
    )

    lite = data.get("lite")
    _require(isinstance(lite, dict), "lite は object である必要があります")

    class_value = data.get("class")
    _require(
        class_value in ("merge", "no-merge"),
        'class は "merge" または "no-merge" である必要があります',
    )

    verdicts = data.get("verdicts")
    _require(isinstance(verdicts, dict), "verdicts は object である必要があります")
    model_a = verdicts.get("model_a")
    model_b = verdicts.get("model_b")
    _require(
        model_a in ("approve", "reject"),
        'verdicts.model_a は "approve" または "reject" である必要があります',
    )
    _require(
        model_b in ("approve", "reject"),
        'verdicts.model_b は "approve" または "reject" である必要があります',
    )

    reject_category = verdicts.get("reject_category")
    _require(
        reject_category is None or isinstance(reject_category, str),
        "verdicts.reject_category は string または null である必要があります",
    )

    for key in ("model_c", "model_d"):
        value = verdicts.get(key)
        _require(
            value is None or value in ("approve", "reject"),
            f'verdicts.{key} は "approve" / "reject" / null である必要があります',
        )

    target_sha = data.get("target_sha")
    _require(isinstance(target_sha, str) and target_sha != "", "target_sha は非空の string である必要があります")

    # production（TASK-0872 追加・additive・任意）: Plan-first 正式入口の宣言。
    # true のとき plan_package の presence が必須になる（priority 1.6）。
    # bool 厳密（"true" 等の文字列は拒否・run.round_index と同型の規約）。
    if "production" in data and data.get("production") is not None:
        _require(
            type(data.get("production")) is bool,
            "production は bool である必要があります（文字列不可）",
        )

    # plan_package（TASK-0872 追加・additive・任意）: c3-prime-contract.md §2/§3 の
    # 検証済み Plan Package ブロック。構造の詳細検証は arbitrate 側の
    # plan_package_check（priority 1.6 / 1.65）で安全側判定する（入力エラーに
    # しないのは、欠落・不一致を「escalate / BLOCKED という裁定」として
    # provenance に残すため）。ここでは型のみ検査する。
    if "plan_package" in data and data.get("plan_package") is not None:
        _require(
            isinstance(data.get("plan_package"), dict),
            "plan_package は object または省略である必要があります",
        )

    run = data.get("run")
    if run is not None:
        _require(isinstance(run, dict), "run は object または省略である必要があります")
        run_id = run.get("run_id")
        _require(
            isinstance(run_id, str) and run_id.strip() != "",
            "run.run_id は非空の string である必要があります",
        )
        _require(
            "round_index" in run and type(run.get("round_index")) is int,
            "run.round_index は int である必要があります（bool 不可・必須）",
        )
        task_id = run.get("task_id")
        _require(
            isinstance(task_id, str) and task_id.strip() != "",
            "run.task_id は非空の string である必要があります",
        )
        repair_action = run.get("repair_action")
        _require(
            repair_action is None or isinstance(repair_action, str),
            "run.repair_action は string または省略である必要があります",
        )
        # cost_cap（#749 C案(2)層・任意フィールド）: run 予算の単位は round 数
        # （ユーザー確定）。未宣言（キー欠落・None）なら「予算なし」＝従来どおり
        # 判定に一切関与しない（additive）。宣言する場合は bool を除外した
        # 厳密 int のみ許容（round_index と同型のバリデーション規約）。
        # 0 / 負値は「初回 round から即 escalate」という無意味な予算のため
        # 不正値として拒否する（gemini review 指摘反映）。
        if "cost_cap" in run and run.get("cost_cap") is not None:
            cost_cap_value = run.get("cost_cap")
            _require(
                type(cost_cap_value) is int and cost_cap_value >= 1,
                "run.cost_cap は 1 以上の int である必要があります（bool 不可）",
            )

    return data


def build_provenance(
    *,
    decision: str,
    boundary: str,
    lite_result: bool,
    class_value: str,
    target_sha: str,
    model_a: str,
    model_b: str,
    severity: str | None = None,
    model_c: str | None = None,
    model_d: str | None = None,
    reject_category: str | None = None,
    scope_check: str = "not_evaluated",
    ho_paths_source: str | None = None,
    ho_pattern_count: int = 0,
    run: dict[str, Any] | None = None,
    gates: Any = None,
    plan_package: dict[str, Any] | None = None,
    declarations: Any = None,
    changed_files: list[str] | None = None,
    timestamp: str | None = None,
) -> dict[str, Any]:
    """decision-table.md §5 準拠の provenance JSON を構築する。

    `scope_check`（#809 追加フィールド）: allowed_paths 逸脱チェックの結果。
    - "in_scope": priority 1.5 の scope 検査を**実際に通過**した（合格）
    - "scope_violation": priority 1.5 で allowed_paths 逸脱を検出した
    - "unresolved": ho-paths 未解決（fail-closed）で boundary 判定自体に
      到達しなかった
    - "not_evaluated": scope 検査より前で return した経路（touches-HO 等）で
      scope が未評価。既定値はこれ（未評価を "in_scope" と誤読させないため
      #809 敵対的レビュー minor 反映で "in_scope" → "not_evaluated" に変更）

    `ho_paths_source`（#809 追加）: 解決された ho-paths.md のパス（未解決時は
    None）。`ho_pattern_count`（#809 追加）: 解決した HO パターン抽出件数。
    「boundary=clean だが ho_pattern_count=1」のような過少網羅を監査で
    検知できるようにする（fail-closed 閾値そのものは 0 のまま — 可視化に留める）。

    `run`（#780 Slice D 後半 追加・additive・任意）: 呼び出し側入力の
    `run`（{run_id, round_index, task_id, repair_action?}）をそのまま刻む。
    **run が None（未指定）のときは `run` キー自体を刻まない**（`"run": null` は
    出力しない）。これにより metrics.py（#812）は当該 record を legacy（run メタ
    未計装・集計対象外の正常レコード）に分類でき、invalid_run_meta（run メタを
    主張するが run_id が falsy＝要注意）への誤計上を避けられる。run が与えられた
    ときのみ 4 サブフィールドを刻む。metrics.py が run 単位の集計（first-pass
    rate 等）に用いる。gate 挙動（POLICY_REF）は変えない純粋な additive
    provenance 拡張。

    `gates`（#780 follow-up 追加・additive・任意）: 呼び出し側入力の
    `gates`（priority 1.7 の plan-quality 判定に使われる `{c1, breakdown}` 相当）
    を**生値のまま**刻む（dict でも非 dict でも判定せず診断用にそのまま記録）。
    **gates が None（未指定）のときは `gates` キー自体を刻まない**（`run` と
    同じ規約・`"gates": null` は出力しない）。これにより plan-quality gate で
    escalate した理由（gates 不備の具体的な値）を provenance から監査・集計
    できる（Trust Ledger 強化）。判定ロジック（plan_quality_check）・gate 挙動
    （POLICY_REF）は変えない純粋な additive provenance 拡張。

    `declarations` / `changed_files`（TASK-1733）: 入力の値をそのまま刻む。None なら
    キー自体を刻まない（`run` / `gates` と同じ規約）。
    """
    w_check: dict[str, Any] = {"model_a": model_a, "model_b": model_b}
    if severity is not None:
        w_check["severity"] = severity
    if model_c is not None:
        w_check["model_c"] = model_c
    if model_d is not None:
        w_check["model_d"] = model_d
    if model_b == "reject" and reject_category is not None:
        w_check["reject_category"] = reject_category

    provenance: dict[str, Any] = {
        "decision": decision,
        "issued_by": ISSUED_BY,
        "policy_ref": POLICY_REF,
        "w_check": w_check,
        "target_sha": target_sha,
        "boundary_check": boundary,
        "lite_check": lite_result,
        "class_check": class_value,
        "scope_check": scope_check,
        "ho_paths_source": ho_paths_source,
        "ho_pattern_count": ho_pattern_count,
        # timestamp 注入（TASK-0872 / R-010）: 呼び出し側から固定値を注入できる。
        # 未注入時は従来どおり now（後方互換）。注入により「同一入力 → byte 同一
        # provenance」の冪等検証（c3-prime-contract.md / シナリオ 9）が可能になる。
        "timestamp": timestamp
        if timestamp is not None
        else datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    # run 未指定時は `run` キー自体を省略する（`"run": null` を出さない）。
    # metrics.py の legacy（キー欠落）/ invalid_run_meta（キー有だが run_id falsy）
    # 分類において、未計装を legacy に落とすため（#780 コーディネータ指摘）。
    if run is not None:
        provenance["run"] = run
    # gates 未指定時は `gates` キー自体を省略する（`"gates": null` を出さない・
    # run と同じ additive 規約）。plan-quality escalate（priority 1.7）の理由を
    # record から監査できるようにする（#780 follow-up）。
    if gates is not None:
        provenance["gates"] = gates
    # plan_package 未指定時は `plan_package` キー自体を省略する（run/gates と同じ
    # additive 規約・TASK-0872）。指定時は c3-prime-contract.md §2/§3 の検証済み
    # ブロックをそのまま刻み、AC-5（Model A/B が同一 plan_hash / source_sha を
    # 観たことの record 確認）を成立させる。
    if plan_package is not None:
        provenance["plan_package"] = plan_package
    if declarations is not None:
        provenance["declarations"] = declarations
    if changed_files is not None:
        provenance["changed_files"] = changed_files
    return provenance


# ---------------------------------------------------------------------------
# 判定前処理（TASK-0814 R2）: boundary / scope / lite / verdict の集約
# ---------------------------------------------------------------------------
@dataclasses.dataclass(frozen=True)
class Signals:
    """arbitrate() の priority 分岐に先立つ判定前処理の結果（TASK-0814 R2）。

    _evaluate_signals() の戻り値。boundary_check / check_allowed_paths /
    lite_check / size_ok 機械検証（#780 Slice C） / verdict 正規化
    （model_a-model_b 文字列化）を 1 箇所に集約し、arbitrate() は本
    dataclass を見て priority 分岐のみを行う。
    """

    boundary: str
    matched: list[dict[str, str]]
    scope_ok: bool
    violations: list[str]
    lite_result: bool
    plan_quality_ok: bool
    declared_size_ok: bool
    machine_size_ok: bool
    verdict: str


def _evaluate_signals(data: dict[str, Any], ho_patterns: list[tuple[str, str]]) -> Signals:
    """priority 分岐に先立つ判定前処理をまとめて評価する（TASK-0814 R2）。

    出典: docs/workflows/ai-loop/decision-table.md §3。ここで評価する
    boundary_check（priority 1）/ check_allowed_paths（priority 1.5）/
    lite_check（priority 2）/ verdict 正規化（priority 4/6 判定用の
    "{model_a}-{model_b}" 文字列）は、いずれも純関数の組み合わせであり
    副作用を持たない。

    `ho_patterns` が空（resolve_ho_patterns 未解決・fail-closed 前提）でも
    本関数は呼び出し可能。その場合 `boundary_check` は仕様上 "clean"
    （touches-HO 0 件）を返すが、priority 0（ho-paths 未解決）は
    arbitrate() 側で本関数呼び出しより前に確定判断されるため、当該経路の
    provenance には boundary/scope_ok/violations の値は反映されない。
    `lite_result` は ho_patterns の解決可否と無関係に `data["lite"]` の
    4 軸判定のみで決まるため、priority 0 経路でも同じ値が使われる
    （元コードの計算順序と同一の観測結果）。
    """
    changed_files: list[str] = data["changed_files"]
    allowed_paths: list[str] = data["allowed_paths"]
    verdicts: dict[str, Any] = data["verdicts"]

    boundary, matched = boundary_check(changed_files, ho_patterns)
    scope_ok, violations = check_allowed_paths(changed_files, allowed_paths)
    lite_result = lite_check(data["lite"])
    plan_quality_ok = plan_quality_check(data.get("gates"))
    declared_size_ok = _declared_size_ok(data["lite"])
    machine_size_ok = machine_size_check(changed_files)
    verdict = f"{verdicts['model_a']}-{verdicts['model_b']}"

    return Signals(
        boundary=boundary,
        matched=matched,
        scope_ok=scope_ok,
        violations=violations,
        lite_result=lite_result,
        plan_quality_ok=plan_quality_ok,
        declared_size_ok=declared_size_ok,
        machine_size_ok=machine_size_ok,
        verdict=verdict,
    )


def arbitrate(
    data: dict[str, Any], *, ho_paths_path: str | None = None, timestamp: str | None = None
) -> tuple[dict[str, Any], str]:
    """decision-table.md §3 priority 1〜6 を順に評価し、provenance と適用理由を返す。

    priority 0（#809 追加・decision-table.md 非記載の fail-closed 前置チェック）:
    ho-paths.md が実行時解決できない、またはパース結果が 0 件の場合、boundary
    判定そのものが実行不能なため、lite / class / verdict にかかわらず全件
    HUMAN_ESCALATED とする（fail-open 禁止・絶対条件）。

    priority 1.5（#809 追加・decision-table.md 非記載の scope チェック）:
    boundary=touches-HO の判定（priority 1）より**後**、priority 2（lite）より
    **前**に、changed_files が allowed_paths の宣言範囲内かを検証する。
    範囲外のパスが 1 つでもあれば human escalate とする。

    戻り値: (provenance dict, 人間可読の理由サマリ)
    """
    class_value: str = data["class"]
    verdicts: dict[str, Any] = data["verdicts"]
    target_sha: str = data["target_sha"]

    model_a: str = verdicts["model_a"]
    model_b: str = verdicts["model_b"]
    model_c: str | None = verdicts.get("model_c")
    model_d: str | None = verdicts.get("model_d")
    reject_category: str | None = verdicts.get("reject_category")
    run: dict[str, Any] | None = data.get("run")
    gates_meta: Any = data.get("gates")
    # TASK-0872: Plan-first 正式入口の宣言（production）と検証済み Plan Package。
    production: bool = data.get("production") is True
    plan_package: dict[str, Any] | None = data.get("plan_package")
    declarations: Any = data.get("declarations")

    ho_patterns, ho_source, ho_searched = resolve_ho_patterns(ho_paths_path)
    ho_pattern_count = len(ho_patterns)

    # 全裁定経路の provenance に ho-paths の出典・抽出件数を刻む（#809 監査可視化）。
    # boundary/scope/decision 等の可変フィールドは呼び出し側で個別に渡す。
    # lite_result は fail-closed（priority 0）経路でも刻む必要があるため、
    # signals 未算出の priority 0 経路では data["lite"] から直接評価する
    # （lite_check は ho_patterns の解決可否と無関係な純関数のため、signals
    # 経由でも直接でも同一値。gemini medium 反映の early-return 化に伴う）。
    def _mk(lite_value: bool, **kw: Any) -> dict[str, Any]:
        return build_provenance(
            lite_result=lite_value,
            class_value=class_value,
            target_sha=target_sha,
            model_a=model_a,
            model_b=model_b,
            reject_category=reject_category,
            ho_paths_source=ho_source,
            ho_pattern_count=ho_pattern_count,
            run=run,
            gates=gates_meta,
            plan_package=plan_package,
            declarations=declarations,
            changed_files=data["changed_files"],
            timestamp=timestamp,
            **kw,
        )

    def _require_declarations(decision: str) -> tuple[str, str]:
        """AUTO_APPROVED だけを対象に、(最終裁定, 理由への追記) を返す。"""
        problems = declaration_problems(declarations) if decision == DECISION_AUTO_APPROVED else []
        if not problems:
            return decision, ""
        return DECISION_HUMAN_ESCALATED, f"。declarations の不備: {', '.join(problems)}"

    # priority 0: ho-paths 未解決（fail-closed）は boundary=unresolved 固定で
    # signals（boundary/scope）を一切使わないため、_evaluate_signals を呼ぶ前に
    # early-return する（gemini medium 反映 / TASK-0814 R3+）。これにより
    # 不要なパス正規化・boundary_check・check_allowed_paths を fail-closed 経路
    # で実行しない（eager 評価の解消）。fail-open は絶対に行わない。
    if not ho_patterns:
        provenance = _mk(
            lite_value=lite_check(data["lite"]),
            decision=DECISION_HUMAN_ESCALATED,
            boundary="unresolved",
            scope_check="unresolved",
        )
        reason = f"priority 0: ho-paths unresolved (fail-closed)。探索パス: {', '.join(ho_searched)}"
        return provenance, reason

    # 判定前処理（boundary/scope/lite/verdict）を 1 箇所に集約（TASK-0814 R2）。
    # priority 0（fail-closed）は上で early-return 済みのため、ここに到達する
    # 時点で ho_patterns は非空。
    signals = _evaluate_signals(data, ho_patterns)

    # priority 1/1.5/2/3/4/6 のデータ駆動テーブル（TASK-0814 R1）。各行は
    # decision-table.md §3 の対応 priority 行 1 つに対応する (label, guard,
    # decision, boundary_value, scope_check, reason_fn)。guard が True に
    # なった最初の行が採用される（元の if/return 連鎖と同一の短絡評価）。
    # scope 検査（priority 1.5）通過後の全行は in_scope を刻む（既存優先順位）。
    # priority 0（fail-closed）は上で early-return 済み。priority 5
    # （approve-reject の severity 分類 + C/D 裁定）は 2 段判定で分岐が複雑な
    # ため、無理にテーブルへ押し込まず本テーブルの後で個別処理として残す
    # （TASK-0814 plan の over-engineering 回避方針）。
    def _matched_desc() -> str:
        return ", ".join(f"{m['path']} ({m['pattern']} / {m['classification']})" for m in signals.matched)

    def _gates_reason() -> str:
        gates = data.get("gates")
        # 理由メッセージのみ型を判別（decision・判定ロジックは不変）。gates が
        # dict でない（str/list/int 等）場合は「キー未指定（c1=None）」と区別
        # できるよう型不正を明示する（gemini medium 反映・#780 Slice B）。
        if not isinstance(gates, dict):
            return f"priority 1.7: plan-quality gate 未充足（gates が dict でない・型: {type(gates).__name__}）"
        return f"priority 1.7: plan-quality gate 未充足（c1={gates.get('c1')} breakdown={gates.get('breakdown')}）"

    def _size_mismatch_reason() -> str:
        # 出典: docs/workflows/ai-loop/plan-slice-c.md（#780 Slice C）。
        # 申告 size_ok=true だが実ファイル数が SIZE_OK_MAX_FILES を超える
        # （申告と blast-radius の不一致）ときのみ本行が採用される。
        return (
            f"priority 1.9: size_ok 申告=true だが実ファイル数 {len(data['changed_files'])} が"
            f"閾値 {SIZE_OK_MAX_FILES} を超過（申告と blast-radius 不一致）"
        )

    # cost_cap 超過判定（priority 1.95・#749 C案(2)層・decision-table.md 非記載の
    # 追加割込みチェック。priority 1.9（size 機械検証）の後・priority 2（lite）の
    # 前に評価する）。run.cost_cap（任意・単位=round 数・ユーザー確定）が宣言され、
    # かつ run.round_index が cost_cap を超えた場合のみ human escalate とする。
    # 未宣言（run が None、または run.cost_cap 未指定/None）なら従来どおり本行は
    # 発火しない（additive・安全側 escalate の追加のみ・既存 auto-approve 経路は
    # 広げない）。境界値: round_index == cost_cap は通過（超過のみ escalate）。
    cost_cap = run.get("cost_cap") if run is not None else None
    cost_cap_exceeded = (
        run is not None
        and cost_cap is not None
        and run.get("round_index") is not None
        and run["round_index"] > cost_cap
    )

    def _cost_cap_reason() -> str:
        return (
            f"priority 1.95: run.round_index={run['round_index']} が run.cost_cap={cost_cap} を"
            f"超過（run 予算超過・単位=round 数）"
        )

    # Plan Package gate（TASK-0872 / priority 1.6・1.65）の判定材料。
    # plan_package 未指定時は check を評価しない（structure/integrity とも False の
    # 既定だが、1.6 の guard は production=true のときのみ・1.65 は指定時のみ発火）。
    pp_present = plan_package is not None
    if pp_present:
        pp_structure_ok, pp_integrity_ok, pp_reason = plan_package_check(plan_package, target_sha)
    else:
        pp_structure_ok, pp_integrity_ok, pp_reason = False, False, "plan_package 未指定"

    def _pp_escalate_reason() -> str:
        if not pp_present:
            return (
                "priority 1.6: production run だが plan_package が未指定"
                "（Plan-first 入口以外からの production run は不可 / AC-1・AC-4）"
            )
        return f"priority 1.6: plan_package 構造不正（{pp_reason}）"

    def _pp_blocked_reason() -> str:
        return f"priority 1.65: plan_package 整合検証 NG（{pp_reason}）"

    priority_table: list[tuple[str, bool, str, str, str, Any]] = [
        ("priority 1", signals.boundary == "touches-HO", DECISION_HUMAN_ESCALATED, signals.boundary, "not_evaluated",
         lambda: f"priority 1: boundary=touches-HO（絶対条件・固定）。一致パス: {_matched_desc()}"),
        ("priority 1.5", not signals.scope_ok, DECISION_HUMAN_ESCALATED, signals.boundary, "scope_violation",
         lambda: f"priority 1.5: boundary=clean だが scope_violation（allowed_paths 逸脱パス: {', '.join(signals.violations)}）"),
        # priority 1.6（TASK-0872）: production run の plan_package presence /
        # structure gate。gates.c1 文字列だけでは production 経路を通過できない
        # （AC-4）。非 production で plan_package も無い従来入力は発火しない（additive）。
        ("priority 1.6", (production and not pp_present) or (pp_present and not pp_structure_ok),
         DECISION_HUMAN_ESCALATED, signals.boundary, "in_scope", _pp_escalate_reason),
        # priority 1.65（TASK-0872）: plan_package の整合検証（reviewer snapshot
        # 三つ組一致 / source_sha=target_sha）。不一致・snapshot 欠落は BLOCKED
        # （c3-prime-contract.md §3/§4 の fail-closed）。
        ("priority 1.65", pp_present and pp_structure_ok and not pp_integrity_ok,
         DECISION_BLOCKED, signals.boundary, "in_scope", _pp_blocked_reason),
        ("priority 1.7", not signals.plan_quality_ok, DECISION_HUMAN_ESCALATED, signals.boundary, "in_scope",
         _gates_reason),
        ("priority 1.9", signals.declared_size_ok and not signals.machine_size_ok, DECISION_HUMAN_ESCALATED,
         signals.boundary, "in_scope", _size_mismatch_reason),
        ("priority 1.95", cost_cap_exceeded, DECISION_HUMAN_ESCALATED, signals.boundary, "in_scope",
         _cost_cap_reason),
        ("priority 2", not signals.lite_result, DECISION_HUMAN_ESCALATED, signals.boundary, "in_scope",
         lambda: "priority 2: boundary=clean だが lite=false（低リスク要件未充足）"),
        ("priority 3", class_value == "merge", DECISION_HUMAN_ESCALATED, signals.boundary, "in_scope",
         lambda: "priority 3: class=merge（Human-owned 固定）"),
        ("priority 4", signals.verdict in ("reject-reject", "reject-approve"), DECISION_BLOCKED, signals.boundary, "in_scope",
         lambda: f"priority 4: verdict={signals.verdict}（A が設計妥当性で NG、または両者合意で NG）"),
        ("priority 6", signals.verdict == "approve-approve", DECISION_AUTO_APPROVED, signals.boundary, "in_scope",
         lambda: "priority 6: verdict=approve-approve（合意）"),
    ]

    for _label, guard, decision, boundary_value, scope_check, reason_fn in priority_table:
        if guard:
            decision, note = _require_declarations(decision)
            provenance = _mk(
                lite_value=signals.lite_result, decision=decision, boundary=boundary_value, scope_check=scope_check
            )
            return provenance, reason_fn() + note

    # priority 5: approve-reject → severity 分類 → C/D 裁定。
    # (verdict は入力バリデーションで approve/reject の 2 値に限定済みのため、
    #  ここに到達する場合は必ず approve-reject。テーブル化しない理由は
    #  TASK-0814 plan 参照 — severity 分類 + C/D 裁定の 2 段判定で分岐が
    #  複雑なため個別処理のまま維持する）
    severity = classify_severity(reject_category)

    if severity in ("critical", "major"):
        provenance = _mk(
            lite_value=signals.lite_result,
            decision=DECISION_HUMAN_ESCALATED,
            boundary=signals.boundary,
            scope_check="in_scope",
            severity=severity,
        )
        return (
            provenance,
            f"priority 5: verdict=approve-reject, severity={severity}（reject_category={reject_category!r}）→ human escalate 固定",
        )

    # severity=minor/low → Model C/D 裁定。
    # C か D が欠落している場合は安全側で human escalate。
    if model_c is None or model_d is None:
        provenance = _mk(
            lite_value=signals.lite_result,
            decision=DECISION_HUMAN_ESCALATED,
            boundary=signals.boundary,
            scope_check="in_scope",
            severity=severity,
            model_c=model_c,
            model_d=model_d,
        )
        return (
            provenance,
            f"priority 5: severity={severity} だが model_c/model_d のいずれかが欠落 → human escalate（安全側）",
        )

    cd_verdict = f"{model_c}-{model_d}"
    if cd_verdict == "approve-approve":
        decision = DECISION_AUTO_APPROVED
    elif cd_verdict == "reject-reject":
        decision = DECISION_BLOCKED
    else:
        decision = DECISION_HUMAN_ESCALATED
    decision, note = _require_declarations(decision)

    provenance = _mk(
        lite_value=signals.lite_result,
        decision=decision,
        boundary=signals.boundary,
        scope_check="in_scope",
        severity=severity,
        model_c=model_c,
        model_d=model_d,
    )
    return (
        provenance,
        f"priority 5: severity={severity}, C/D 裁定={cd_verdict} → {decision}{note}",
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="ai-loop L2 裁定エンジン PoC（決定論のみ）。入力は stdin または --input で受け取る。",
    )
    parser.add_argument(
        "--input",
        dest="input_path",
        default=None,
        help="入力 JSON ファイルのパス（省略時は stdin から読む）",
    )
    parser.add_argument(
        "--ho-paths",
        dest="ho_paths_path",
        default=None,
        help="HO パス一覧（ho-paths.md）の明示パス（省略時は実行時解決 / #809）",
    )
    parser.add_argument(
        "--timestamp",
        dest="timestamp",
        default=None,
        help=(
            "provenance に刻む timestamp の固定注入（ISO 8601 UTC）。省略時は now。"
            "同一入力からの byte 同一 provenance 検証用（TASK-0872 / R-010）"
        ),
    )
    args = parser.parse_args(argv)

    try:
        if args.input_path is not None:
            with open(args.input_path, encoding="utf-8") as f:
                raw = f.read()
        else:
            if hasattr(sys.stdin, "reconfigure"):
                sys.stdin.reconfigure(encoding="utf-8", errors="strict")
            raw = sys.stdin.read()
    except (OSError, UnicodeDecodeError) as exc:
        print(f"[arbiter] 入力エラー: 入力を読み込めません（UTF-8 の JSON が必要）: {exc}", file=sys.stderr)
        return 1

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"[arbiter] 入力エラー: JSON パースに失敗しました: {exc}", file=sys.stderr)
        return 1

    try:
        validated = validate_input(data)
    except InputError as exc:
        print(f"[arbiter] 入力エラー: {exc}", file=sys.stderr)
        return 1

    provenance, reason = arbitrate(
        validated, ho_paths_path=args.ho_paths_path, timestamp=args.timestamp
    )
    decision = provenance["decision"]

    # record には申告の文章やファイル名が入る。端末の文字コードで落ちないよう UTF-8 に固定する
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    print(json.dumps(provenance, ensure_ascii=False, indent=2, sort_keys=True))
    print(f"[arbiter] decision={decision} / {reason}", file=sys.stderr)

    return EXIT_CODES[decision]


if __name__ == "__main__":
    sys.exit(main())
