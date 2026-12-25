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

__doc__ = """pre_pr_check.py — ai-loop の PR 作成前チェック（TASK-1733 / #1733）。

目的は、手順の飛ばし忘れと、古い証跡・別の裁定の取り違えを見つけること。

使い方（リポジトリの直下で実行。git 2.31 以上）:
  python3 <このファイルのパス> --record <record.json> --grader <証跡> \\
    --self-review <証跡> [--base origin/main] [--records <パス>]...

exit 0 の条件（すべて）:
  1. record が `AUTO_APPROVED` で、`policy_ref` が現行の版
  2. `target_sha` が 7 桁以上で、HEAD と base の merge-base を指す。base は remote の追跡枝か
     40 桁の SHA で渡す（ローカルの枝は、未 push の commit を見落とすので exit 1）
  3. 追跡ファイルに未 commit の変更が無く、merge-base からの差分が空でなく、
     運用記録を除いて record の `changed_files` に収まる
  4. grader とセルフレビューの証跡に `head_sha:` と `verdict:` が 1 行ずつあり、
     値が `pass` / `PASS`。`head_sha` は HEAD か、HEAD との差分が運用記録だけの commit
  5. `declarations` の `source` がリポジトリ内のファイルとして実在する

exit 2 = 条件を満たさない（理由をすべて stderr に出す。証跡が読めない、証跡の `head_sha` を
HEAD と比べられない場合を含む）/ exit 1 = record が読めない、使い方の誤り、git の失敗。

運用記録の定義は ai-loop-cycle スキルの「PR 作成前チェック」。ここでは、保存先
（既定は `docs/working/TASK-*/` と `docs/working/ai-loop-runs/`。`--records` で追加）に
ある文書・データ形式のファイルとし、`approvals/` は除かない。保存先にある TASK 文書
（`plan.md`・`pbi-input.md`・`todo.md`・`test-cases.md`）は運用記録ではないが、実装と同じ PR に
入れる run があるので、宣言外でも止めずに別の一覧に出す。証跡の後に変わったときは、証跡を古いと
みなす。`changed_files` に宣言されたファイルは作業対象なので、どちらにも数えない。

守れないこと（多層防御の 1 層にすぎず、最後は C-4 の Human レビューで見る）:
  - 実行しなければ止まらない。`gh pr create` は塞がない
  - 偽造は検出しない。record と証跡は maker も書け、`--base` と `--records` も選べる
  - 根拠・証跡の中身の正しさは見ない
  - 渡された record が最後の裁定かは分からない（後の裁定が `BLOCKED` でも、前の record なら通る）
  - 運用記録がこの run のものかは見分けない。保存先の中の宣言外の変更は、一覧に出すだけで止めない
  - 裁定の後に TASK 文書を書き換えても、証跡より前なら一覧に出すだけで止めない
  - `--base` が PR 先かは確かめない。SHA で渡すと、ローカルの枝の SHA でも通る
  - sparse checkout などで `.gitmodules` が作業ツリーに無いと、`ignore = all` の submodule の更新は見えない
  - 未追跡のファイル（`git add` の忘れ）は見ない
"""

import argparse
import json
import os
import pathlib
import posixpath
import re
import sys

import gh_exec

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_UNMET = 2

POLICY_REF = "auto-approve-lite-clean@v5"
DECLARATION_KEYS = ("no_new_design", "follows_pattern", "reversible", "c1")

DEFAULT_RECORDS_RE = re.compile(r"docs/working/(?:TASK-[^/]+|ai-loop-runs)/.")
RECORD_SUFFIXES = frozenset({
    ".md", ".json", ".jsonl", ".txt", ".log", ".csv", ".patch", ".diff", ".png", ".jpg"})
PLAN_INPUTS = frozenset({"pbi-input.md", "plan.md", "todo.md", "test-cases.md"})

#: rename の旧ファイルと submodule の変更を、利用者の設定に関係なく出させる。
#: quotePath=true は出力を ASCII にし、端末の文字コードで復号が変わるのを防ぐ（unquote で戻す）。
GIT_CONFIG = (
    ("diff.renames", "false"),
    ("core.quotePath", "true"),
    ("diff.ignoreSubmodules", "untracked"),
)
C_ESCAPES = {"a": 7, "b": 8, "t": 9, "n": 10, "v": 11, "f": 12, "r": 13, '"': 34, "\\": 92}


class CheckError(Exception):
    """判定に進めない（exit 1）。"""


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        # argparse の既定は exit 2 で、「条件を満たさない」と区別できない
        raise CheckError(f"使い方の誤り: {message}")


def submodule_config() -> list[tuple[str, str]]:
    """submodule ごとの ignore は diff.ignoreSubmodules より優先されるため、個別に上書きする。"""
    try:
        text = pathlib.Path(".gitmodules").read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as exc:
        raise CheckError(f".gitmodules を読めません: {exc}") from exc
    names = re.findall(r'(?im)^[ \t]*\[submodule[ \t]+"((?:[^"\\\n]|\\.)+)"\]', text)
    if len(names) != len(re.findall(r"(?im)^[ \t]*\[submodule", text)):
        raise CheckError('.gitmodules に `[submodule "名前"]` の形ではない節があり、ignore を上書きできません')
    names = [re.sub(r"\\(.)", r"\1", name) for name in names]
    return [(f"submodule.{name}.ignore", "untracked") for name in names]


def pin_git_config() -> None:
    try:
        count = int(os.environ.get("GIT_CONFIG_COUNT") or 0)
    except ValueError as exc:
        raise CheckError(f"GIT_CONFIG_COUNT が不正: {exc}") from exc
    # `git -c` の alias などから起動すると設定され、GIT_CONFIG_COUNT より優先される。
    # safe.directory なども引き継がないので、要るときは global の設定か GIT_CONFIG_COUNT で渡す
    os.environ.pop("GIT_CONFIG_PARAMETERS", None)
    config = [*GIT_CONFIG, *submodule_config()]
    for index, (key, value) in enumerate(config, start=count):
        os.environ[f"GIT_CONFIG_KEY_{index}"] = key
        os.environ[f"GIT_CONFIG_VALUE_{index}"] = value
    os.environ["GIT_CONFIG_COUNT"] = str(count + len(config))


def git(*args: str) -> str:
    try:
        proc = gh_exec.run_git(list(args))
    except Exception as exc:  # 拒否・起動失敗・timeout・復号失敗のどれでも判定に進まない
        raise CheckError(f"git {args[0]} を実行できません: {exc}") from exc
    if proc.returncode != 0:
        raise CheckError(f"git {' '.join(args)} が失敗しました: {proc.stderr.strip()}")
    return proc.stdout


def unquote(name: str) -> str:
    """git が C 形式で引用したファイル名を戻す。"""
    if not name.startswith('"'):
        return name
    raw = re.sub(
        r'\\([0-7]{3}|.)',
        lambda m: chr(int(m[1], 8) if len(m[1]) == 3 else C_ESCAPES[m[1]]),
        name[1:-1])
    return raw.encode("latin-1").decode("utf-8", errors="surrogateescape")


def diff_names(old: str, new: str) -> list[str]:
    return [unquote(name) for name in git("diff", "--name-only", old, new).split("\n") if name]


def resolve_base(base: str) -> str:
    """ローカルの枝を base にして、PR に入る未 push の commit を見落とすのを防ぐ。"""
    if re.fullmatch(r"[0-9a-f]{40}", base):
        return base
    try:
        return git("rev-parse", "--verify", "refs/remotes/" + base.removeprefix("refs/remotes/")).strip()
    except CheckError as exc:
        raise CheckError(f"--base {base} を remote の追跡枝として読めません。origin/main のように渡すか"
                         f"（fork からの PR では upstream/ など）、追跡枝の 40 桁の SHA を渡してください: {exc}") from exc


def require_repository_root() -> None:
    if not os.path.exists(".git") or git("rev-parse", "--is-inside-work-tree").strip() != "true":
        raise CheckError("リポジトリの直下で実行してください")


def load_record(path: str) -> dict:
    try:
        record = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError) as exc:
        raise CheckError(f"record を読めません: {path}: {exc}") from exc
    if not isinstance(record, dict):
        raise CheckError(f"record が JSON の object ではありません: {path}")
    return record


def normalize_records_path(path: str) -> str:
    norm = posixpath.normpath(path)
    if not path or os.path.isabs(path) or norm.split("/")[0] in (".", "..", ""):
        raise CheckError(f"--records はリポジトリ内のパスを相対で指定してください: {path!r}")
    return norm


def classify(path: str, extra: list[str]) -> str:
    """`record`（運用記録）/ `plan`（TASK 文書）/ `work`（作業対象）に分ける。"""
    parts = path.lower().split("/")
    if "approvals" in parts[:-1] or not (
            DEFAULT_RECORDS_RE.match(path)
            or any(path == root or path.startswith(root + "/") for root in extra)):
        return "work"
    if parts[-1] in PLAN_INPUTS:
        return "plan"
    return "record" if posixpath.splitext(parts[-1])[1] in RECORD_SUFFIXES else "work"


def source_exists(source: object) -> bool:
    if not isinstance(source, str) or not source.strip():
        return False
    root = pathlib.Path.cwd().resolve()
    try:
        path = (root / source).resolve()
        return path.is_relative_to(root) and path.is_file()
    except (OSError, ValueError, RuntimeError):
        return False


def record_problems(record: dict, merge_base: str) -> list[str]:
    problems = []
    if record.get("decision") != "AUTO_APPROVED":
        problems.append(f"record の decision が AUTO_APPROVED ではない: {record.get('decision')!r}")
    if record.get("policy_ref") != POLICY_REF:
        problems.append(f"record の policy_ref が {POLICY_REF} ではない: {record.get('policy_ref')!r}")
    target = record.get("target_sha")
    if not (isinstance(target, str) and len(target) >= 7 and merge_base.startswith(target)):
        problems.append(
            f"record の target_sha が base との merge-base（{merge_base}）と一致しない: {target!r}。"
            "target_sha は分岐元の commit。--base が PR 先か確かめ、合っていれば裁定からやり直す")
    declarations = record.get("declarations")
    for key in DECLARATION_KEYS:
        entry = declarations.get(key) if isinstance(declarations, dict) else None
        source = entry.get("source") if isinstance(entry, dict) else None
        if not source_exists(source):
            problems.append(f"declarations.{key}.source がリポジトリ内のファイルとして実在しない: {source!r}")
    return problems


def declared_files(record: dict) -> set[str]:
    files = record.get("changed_files")
    if not isinstance(files, list) or not all(isinstance(f, str) and f for f in files):
        return set()
    return {posixpath.normpath(f) for f in files}


def _field(text: str, name: str) -> list[str]:
    return [m.strip() for m in re.findall(rf"(?im)^[ \t]*{name}[ \t]*:(.*)$", text)]


def evidence_problems(label: str, path: str, expected: str, head: str, makes_stale) -> list[str]:
    try:
        text = pathlib.Path(path).read_text(encoding="utf-8-sig")
    except (OSError, ValueError) as exc:
        return [f"{label}の証跡を読めない: {path}: {exc}"]
    problems = []
    verdicts = _field(text, "verdict")
    if verdicts != [expected]:
        problems.append(f"{label}の証跡に `verdict: {expected}` が 1 行だけある形ではない: {verdicts}")
    shas = _field(text, "head_sha")
    if len(shas) != 1 or not re.fullmatch(r"[0-9a-f]{40}", shas[0]):
        problems.append(f"{label}の証跡に `head_sha: <40 桁>` が 1 行だけある形ではない: {shas}")
    elif shas[0] != head:
        try:
            stale = [name for name in diff_names(shas[0], head) if makes_stale(name)]
        except CheckError as exc:
            problems.append(f"{label}の証跡の head_sha と HEAD を比べられない: {shas[0]}: {exc}")
        else:
            if stale:
                problems.append(f"{label}の証跡が古い。{shas[0]} の後に変わったファイル: {', '.join(stale)}")
    return problems


def run(args: argparse.Namespace) -> int:
    extra = [normalize_records_path(path) for path in args.records]
    record = load_record(args.record)
    require_repository_root()
    pin_git_config()
    head = git("rev-parse", "--verify", "HEAD").strip()
    merge_base = git("merge-base", resolve_base(args.base), head).strip()
    changed = diff_names(merge_base, head)
    dirty = [unquote(line[3:]) for line in git("status", "--porcelain").split("\n")
             if line and not line.startswith("?? ")]

    declared = declared_files(record)

    def kind(path: str) -> str:
        return "work" if path in declared else classify(path, extra)

    def makes_evidence_stale(path: str) -> bool:
        return kind(path) != "record"

    problems = record_problems(record, merge_base)
    if not declared:
        problems.append("record の changed_files が空か、ファイル名の一覧ではない")
    if dirty:
        problems.append(f"追跡ファイルに未 commit の変更がある: {', '.join(dirty)}")
    if not changed:
        problems.append("base からの差分が空")
    undeclared = [path for path in changed if kind(path) == "work" and path not in declared]
    if undeclared:
        problems.append(f"record の changed_files に無い変更がある: {', '.join(undeclared)}")
    problems += evidence_problems("grader ", args.grader, "pass", head, makes_evidence_stale)
    problems += evidence_problems("セルフレビュー", args.self_review, "PASS", head, makes_evidence_stale)

    print(f"[pre_pr_check] HEAD={head} merge-base={merge_base}")
    for label, name in (("運用記録として除いたファイル", "record"), ("宣言外の TASK 文書", "plan")):
        paths = [path for path in changed if kind(path) == name]
        print(f"[pre_pr_check] {label}: {len(paths)} 件")
        for path in paths:
            print(f"  {path}")
    if changed and all(kind(path) != "work" for path in changed):
        print("[pre_pr_check] 注意: 差分は運用記録と TASK 文書だけ。実装の commit 漏れでないか確かめる")
    if problems:
        for problem in problems:
            print(f"[pre_pr_check] NG: {problem}", file=sys.stderr)
        return EXIT_UNMET
    print("[pre_pr_check] OK")
    return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = _Parser(description="ai-loop の PR 作成前チェック", allow_abbrev=False)
    parser.add_argument("--record", required=True, help="裁定 record（JSON）")
    parser.add_argument("--grader", required=True, help="grader の証跡")
    parser.add_argument("--self-review", required=True, help="強化セルフレビューの証跡")
    parser.add_argument("--base", default="origin/main", help="PR 先の remote の追跡枝か、その 40 桁の SHA（既定: origin/main）")
    parser.add_argument("--records", action="append", default=[], metavar="PATH",
                        help="運用記録の保存先を足す（複数回指定できる）")
    try:
        return run(parser.parse_args(argv))
    except CheckError as exc:
        print(f"[pre_pr_check] エラー: {exc}", file=sys.stderr)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
