"""Read-only local plan projection for synthetic JSON values."""
from copy import deepcopy
from graphlib import TopologicalSorter
import re


def names(values, optional=False):
    return (isinstance(values, list) and (optional or bool(values))
            and all(isinstance(v, str) and v.strip() for v in values)
            and len(set(values)) == len(values))


def project(plan):
    if (not isinstance(plan, dict) or set(plan) != {"source","version","approver","stages"}
            or not names([plan["source"]]) or plan["approver"] != "human"
            or not isinstance(plan["version"], str)
            or not re.fullmatch(r"v[1-9][0-9]*", plan["version"])
            or not isinstance(plan["stages"], list) or not plan["stages"]):
        raise ValueError("invalid plan")
    graph = {}
    for stage in plan["stages"]:
        if (not isinstance(stage, dict) or set(stage) != {"id","needs","done","checks"}
                or not names([stage["id"]]) or stage["id"] in graph
                or not names(stage["needs"], optional=True)
                or not names(stage["done"]) or not names(stage["checks"])):
            raise ValueError("invalid stage")
        graph[stage["id"]] = stage["needs"]
    if any(dep not in graph for deps in graph.values() for dep in deps):
        raise ValueError("missing dependency")
    tuple(TopologicalSorter(graph).static_order())
    return deepcopy(plan)


def observe(reference, effective):
    try:
        base, actual = project(reference), project(effective)
    except ValueError as exc:
        return {"shadow":"HOLD","reason":str(exc)}
    drift = [k for k in base if base[k] != actual[k]]
    return {"shadow":"HOLD" if drift else "MATCH","drift":drift,"projection":actual}
