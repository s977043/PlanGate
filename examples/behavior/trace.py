"""#1771 合成例。python3 trace.py で RR 向けの JSON を標準出力へ。"""

import json
from copy import deepcopy


def spec(key, role, expected, tasks, previous=None):
    # 例示専用。実際の承認状態は外部の承認記録で照会する。
    return dict(key=key, given=role, when="update", then=expected,
                note="応答と保存後の値を両方確認", previous=previous,
                approval=f"fixture/spec/{key}", prs=tasks,
                links=[dict(task=f"TASK-{n:04}", ac="AC-1", tc="TC-2" if role == "admin" else "TC-1")
                       for n in tasks])


def inspect_trace(data):
    seen = set()
    errors = []
    owners = set()
    for row in data["specs"]:
        key = row["key"]
        if key in seen or not row["approval"] or not row["links"]:
            errors.append(key)
        if row["previous"] and row["previous"] not in seen:
            errors.append(key)
        for link in row["links"]:
            ref = (link["task"], link["ac"], link["tc"])
            if not all(ref) or ref in owners:
                errors.append(key)
            owners.add(ref)
        seen.add(key)
    for case in data["cases"]:
        errors.extend(set(case["active"]) - seen)
    return errors


def fixture():
    denied = ["denied", "unchanged"]
    allowed = ["allowed", "updated"]
    specs = [spec("user@1", "user", denied, [1, 2]),
             spec("admin@1", "admin", allowed, [2]),
             spec("user@2", "user", allowed, [3], "user@1"),
             spec("user@3", "user", denied, [4], "user@2")]
    cases = []
    for n in range(1, 11):
        head = f"{n:040x}"
        active = [{6: "user@2", 10: "user@3"}.get(n, "user@1")]
        if n == 9:
            active.append("admin@1")
        tests = []
        for key in active:
            role = key.split("@")[0]
            result = allowed if role == "admin" else denied
            tests.append(dict(key=key, given=role, when="update",
                              expected=result, observed=result, sha=head,
                              link=next(s for s in specs if s["key"] == key)["links"][-1]))
        case = dict(id=f"{n:02}", repo="fixture/settings", base="0"*40,
                    head=head, tree=f"{n+100:040x}", path="settings/update",
                    active=active, tests=deepcopy(tests), independent=n != 8)
        test = case["tests"][0]
        if n in (2, 4, 9):
            test["observed"] = allowed
        if n in (3, 4):
            test["expected"] = allowed
        if n == 5:
            case["tests"] = []
        if n in (6, 10):
            test["link"] = specs[0]["links"][-1]
            test["key"] = "user@1"
        if n == 7:
            test["sha"] = "f"*40
        cases.append(case)
    return dict(format="behavior-fixture-v1", specs=specs, cases=cases)


if __name__ == "__main__":
    data = fixture()
    if inspect_trace(data):
        raise ValueError("invalid trace")
    print(json.dumps(data, ensure_ascii=False, indent=2))
