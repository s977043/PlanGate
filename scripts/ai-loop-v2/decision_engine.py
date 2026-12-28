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
# Pure Decision Engine of ai-loop V2 (#1393). Rule ids (I-*, P-*, step n) are those of
# docs/working/TASK-1393/plan.md.
#
# Guaranteed: a Decision follows from its DecisionInput, and every rule that can be checked
# on the DecisionInput alone holds. The byte limit of I-11 covers the whole event only while
# run_id, event_seq and revision stay within what ENVELOPE_OVERHEAD was measured with (a run_id
# of 68 ASCII characters that need no JSON escape, a seq and a revision of 4 digits).
# Not guaranteed: that the DecisionInput reflects the event stream. A result, FailureRecord
# or DENIED verdict that the caller leaves out, or copies wrongly, is not detected here; that
# is #1422 B-1 to B-13 and the #1395 audit. Loops are bounded by the #1395 budget, not here.
#
# No caller is connected yet. decision_core.py stays the provisional core of
# delivery_runtime.py until #1395 S4, and of ratchet.py until #1393 S4.
from __future__ import annotations

from dataclasses import InitVar, dataclass, fields
from enum import Enum
from re import fullmatch

from limits import (
    DECISION_FIXED_OVERHEAD, ENVELOPE_OVERHEAD, MAX_DECISION_EVENT_BYTES, MAX_INPUT_REFS,
    MAX_REF_CHARS, MAX_REQUIRED_VERIFIERS,
)

KINDS = frozenset({"deterministic", "specification", "independent_model", "policy"})
STATUSES = frozenset({"pass", "fail", "unavailable", "inconclusive"})
VERDICTS = frozenset({"pass", "fail", "unavailable"})
REPAIRABILITIES = frozenset({"repairable", "replan_required"})
FAILURE_RESULTS = frozenset({"open", "repeated", "resolved"})
POLICY_VERDICTS = frozenset({"AUTO_APPROVED", "HUMAN_REQUIRED", "DENIED"})
STATES = frozenset({"VERIFYING", "DIAGNOSING", "PR_CONVERGING"})
OUTCOMES = frozenset({"MERGE_READY", "HUMAN_ESCALATED", "BLOCKED"})
STOP_REASONS = frozenset({
    "NO_PROGRESS", "REPEATED_FAILURE", "OSCILLATION", "BUDGET_EXHAUSTED", "POLICY_DENIED",
    "VERIFIER_UNAVAILABLE", "REQUIREMENT_CONFLICT", "STATE_CONFLICT", "HUMAN_REJECTED",
})
CONVERGENCE_DOMAINS = {
    "ci": frozenset({"pass", "fail", "pending"}),
    "required_reviews": frozenset({"pass", "fail"}),
    "scope": frozenset({"pass", "fail"}),
}
TRANSITIONS = frozenset({
    ("VERIFYING", "continue"), ("VERIFYING", "repair"),
    ("DIAGNOSING", "repair"), ("DIAGNOSING", "replan"),
    ("PR_CONVERGING", "continue"), ("PR_CONVERGING", "repair"),
})

_FACTORY = object()


class DecisionInputError(ValueError):
    pass


class _Progress(Enum):
    FIRST_ITERATION = "first_iteration"


FIRST_ITERATION = _Progress.FIRST_ITERATION


def _require(condition, message):
    if not condition:
        raise DecisionInputError(message)


def _member(value, domain):
    return type(value) is str and value in domain


def _require_present(value):
    for field in fields(value):
        _require(getattr(value, field.name) is not None, f"{field.name}: required")


def _strings(value, label):
    _require(
        type(value) in (list, tuple, set, frozenset)
        and all(type(item) is str and item for item in value),
        f"{label}: collection of non-empty strings",
    )
    return tuple(value)


def _require_factory(token):
    if token is not _FACTORY:
        raise TypeError("only the factory functions of decision_engine build this type")


@dataclass(frozen=True)
class VerificationResult:
    verification_ref: str
    verifier_id: str
    kind: str
    status: str
    bound_artifact_ref: str
    event_ref: str
    observed_seq: int
    evidence_refs: tuple

    def __post_init__(self):
        _require_present(self)
        _require(_member(self.kind, KINDS), "kind")
        _require(_member(self.status, STATUSES), "status")
        _require(type(self.evidence_refs) is tuple, "evidence_refs: tuple")


@dataclass(frozen=True)
class FailureRecord:
    failure_ref: str
    verification_ref: str
    observation: str
    fingerprint: str
    evidence_refs: tuple
    cause_hypothesis: str
    repairability: str
    result: str
    event_ref: str
    observed_seq: int

    def __post_init__(self):
        _require_present(self)
        _require(_member(self.repairability, REPAIRABILITIES), "repairability")
        _require(_member(self.result, FAILURE_RESULTS), "result")
        _require(type(self.evidence_refs) is tuple, "evidence_refs: tuple")


@dataclass(frozen=True)
class PolicyVerdict:
    verdict: str
    event_ref: str
    observed_seq: int

    def __post_init__(self):
        _require_present(self)


@dataclass(frozen=True)
class PrConvergence:
    ci: str
    required_reviews: str
    blocking_threads: int
    conflict: bool
    scope: str
    observed_artifact_ref: str
    event_ref: str
    observed_seq: int

    def __post_init__(self):
        _require_present(self)


@dataclass(frozen=True)
class PreviousDecision:
    decided_in_state: str
    previous_artifact_ref: str
    previous_fingerprints: frozenset
    previous_verdicts: frozenset
    event_ref: str
    observed_seq: int

    def __post_init__(self):
        _require_present(self)
        _require(_member(self.decided_in_state, {"DIAGNOSING", "PR_CONVERGING"}),
                 "previous decision: decided_in_state")
        _require(type(self.previous_artifact_ref) is str and self.previous_artifact_ref,
                 "previous decision: artifact_ref")
        _require(type(self.previous_fingerprints) is frozenset and self.previous_fingerprints,
                 "previous decision: failure_fingerprints")
        _require(type(self.previous_verdicts) is frozenset and self.previous_verdicts,
                 "previous decision: verdicts")


@dataclass(frozen=True)
class ProgressAssessment:
    _token: InitVar[object]
    current_artifact_ref: str
    current_failure_refs: frozenset
    current_verdicts: frozenset
    previous_decision_ref: str
    previous_decision_seq: int
    no_progress: bool

    def __post_init__(self, _token):
        _require_factory(_token)


@dataclass(frozen=True)
class DecisionInput:
    _token: InitVar[object]
    lifecycle_state: str
    current_artifact_ref: str
    input_last_event_seq: int
    loop_contract_ref: str
    contract_bound_seq: int
    required_verifiers: frozenset
    verification_results: tuple
    failure_records: tuple
    progress: object
    pr_convergence: object
    policy_verdicts: tuple

    def __post_init__(self, _token):
        _require_factory(_token)


@dataclass(frozen=True)
class Decision:
    _token: InitVar[object]
    decided_in_state: str
    action: str
    outcome: object
    stop_reasons: tuple
    policy_verdicts: tuple
    loop_contract_ref: str
    required_verifiers: frozenset
    input_last_event_seq: int
    contract_bound_seq: int
    current_artifact_ref: str
    verdicts: frozenset
    failure_fingerprints: tuple
    input_refs: tuple

    def __post_init__(self, _token):
        _require_factory(_token)
        _require(_member(self.decided_in_state, STATES), "Decision: decided_in_state")
        _require(self.outcome is None or _member(self.outcome, OUTCOMES), "Decision: outcome")
        _require((self.outcome is not None) == (self.action == "stop"),
                 "Decision: outcome if and only if stop")
        _require(self.action == "stop" or (self.decided_in_state, self.action) in TRANSITIONS,
                 "Decision: action not allowed in this state")
        _require(all(_member(reason, STOP_REASONS) for reason in self.stop_reasons),
                 "Decision: stop_reasons")
        if self.outcome is not None:
            _require((self.outcome == "MERGE_READY") == (not self.stop_reasons),
                     "Decision: MERGE_READY has no stop reason, any other outcome has one")


def make_verification_result(
    *, verification_ref, verifier_id, kind, status, bound_artifact_ref, event_ref,
    observed_seq, evidence_refs,
):
    return VerificationResult(
        verification_ref=verification_ref, verifier_id=verifier_id, kind=kind, status=status,
        bound_artifact_ref=bound_artifact_ref, event_ref=event_ref, observed_seq=observed_seq,
        evidence_refs=_strings(evidence_refs, "evidence_refs"),
    )


def make_failure_record(
    *, failure_ref, verification_ref, observation, fingerprint, evidence_refs,
    cause_hypothesis, repairability, result, event_ref, observed_seq,
):
    return FailureRecord(
        failure_ref=failure_ref, verification_ref=verification_ref, observation=observation,
        fingerprint=fingerprint, evidence_refs=_strings(evidence_refs, "evidence_refs"),
        cause_hypothesis=cause_hypothesis, repairability=repairability, result=result,
        event_ref=event_ref, observed_seq=observed_seq,
    )


def make_policy_verdict(*, verdict, event_ref, observed_seq):
    return PolicyVerdict(verdict=verdict, event_ref=event_ref, observed_seq=observed_seq)


def make_pr_convergence(
    *, ci, required_reviews, blocking_threads, conflict, scope, observed_artifact_ref,
    event_ref, observed_seq,
):
    return PrConvergence(
        ci=ci, required_reviews=required_reviews, blocking_threads=blocking_threads,
        conflict=conflict, scope=scope, observed_artifact_ref=observed_artifact_ref,
        event_ref=event_ref, observed_seq=observed_seq,
    )


def make_previous_decision(*, decision, event_ref, observed_seq):
    """`decision` is event["payload"]["decision"] of a decision_made event, not its payload."""
    _require(type(decision) is dict and {
        "decided_in_state", "artifact_ref", "failure_fingerprints", "verdicts",
    } <= decision.keys(), "previous decision: decided_in_state, artifact_ref, "
                          "failure_fingerprints and verdicts are required")
    verdicts = decision["verdicts"]
    # The event has no kind; I-3 and I-4 make every recorded verifier deterministic.
    _require(type(verdicts) is dict and all(type(key) is str for key in verdicts),
             "previous decision: verdicts")
    return PreviousDecision(
        decided_in_state=decision["decided_in_state"],
        previous_artifact_ref=decision["artifact_ref"],
        previous_fingerprints=frozenset(
            _strings(decision["failure_fingerprints"], "previous decision: failure_fingerprints")),
        previous_verdicts=_verdict_pairs(
            {(key, "deterministic"): verdict for key, verdict in verdicts.items()},
            "previous decision: verdicts"),
        event_ref=event_ref, observed_seq=observed_seq,
    )


def _verdict_pairs(verdicts, label):
    _require(
        type(verdicts) is dict and verdicts
        and all(_verifier_pair(key) and _member(value, VERDICTS)
                for key, value in verdicts.items()),
        f"{label}: non-empty map of (verifier_id, kind) to pass, fail or unavailable",
    )
    return frozenset(verdicts.items())


def _verifier_pair(value):
    return type(value) is tuple and len(value) == 2 and all(type(item) is str for item in value)


def _latest_failures(
    required_verifiers, verification_results, current_artifact_ref, contract_bound_seq
):
    """Map each required FAIL verifier to its bound FAIL with the highest observed_seq."""
    latest = {}
    for value in _bound(verification_results, current_artifact_ref, contract_bound_seq):
        verifier = (value.verifier_id, value.kind)
        if value.status == "fail" and verifier in required_verifiers:
            if verifier not in latest or value.observed_seq > latest[verifier].observed_seq:
                latest[verifier] = value
    return latest


def _bound(verification_results, current_artifact_ref, contract_bound_seq):
    # A FAIL crosses the contract boundary; any other status does not (R-042 / R-047).
    return [
        value for value in verification_results
        if value.bound_artifact_ref == current_artifact_ref
        and (value.status == "fail" or value.observed_seq > contract_bound_seq)
    ]


def artifact_verdicts(
    *, required_verifiers, verification_results, current_artifact_ref, contract_bound_seq
):
    """Verdict of each required (verifier_id, kind): any FAIL, else any PASS, else unavailable."""
    bound = _bound(verification_results, current_artifact_ref, contract_bound_seq)
    verdicts = {}
    for verifier in required_verifiers:
        statuses = {
            value.status for value in bound if (value.verifier_id, value.kind) == verifier
        }
        verdicts[verifier] = next(
            (status for status in ("fail", "pass") if status in statuses), "unavailable")
    return verdicts


def assess_progress(
    *, previous_decision, current_records, current_artifact_ref, current_verdicts,
    resolved_blockers, introduced_blockers,
):
    _require(type(previous_decision) is PreviousDecision, "previous_decision")
    _require(
        type(current_records) in (list, tuple) and current_records
        and all(type(record) is FailureRecord and type(record.failure_ref) is str
                and type(record.fingerprint) is str for record in current_records),
        "current_records: non-empty list of FailureRecord with string refs",
    )
    verdicts = _verdict_pairs(current_verdicts, "current_verdicts")
    blockers = (
        *_strings(resolved_blockers, "resolved_blockers"),
        *_strings(introduced_blockers, "introduced_blockers"),
    )
    return ProgressAssessment(
        _FACTORY,
        current_artifact_ref=current_artifact_ref,
        current_failure_refs=frozenset(record.failure_ref for record in current_records),
        current_verdicts=verdicts,
        previous_decision_ref=previous_decision.event_ref,
        previous_decision_seq=previous_decision.observed_seq,
        no_progress=(
            previous_decision.previous_fingerprints
            == {record.fingerprint for record in current_records}
            and previous_decision.previous_artifact_ref == current_artifact_ref
            and previous_decision.previous_verdicts == verdicts
            and not blockers
        ),
    )


def _effective(failure_records):
    latest = {}
    for record in failure_records:
        known = latest.get(record.verification_ref)
        if known is None or record.observed_seq > known.observed_seq:
            latest[record.verification_ref] = record
    return tuple(latest.values())


def _events(verification_results, failure_records, policy_verdicts, pr_convergence, progress):
    """(event_ref, observed_seq) of every event the input was built from."""
    events = [
        (value.event_ref, value.observed_seq)
        for value in (*verification_results, *failure_records, *policy_verdicts)
    ]
    if pr_convergence is not None:
        events.append((pr_convergence.event_ref, pr_convergence.observed_seq))
    if type(progress) is ProgressAssessment:
        events.append((progress.previous_decision_ref, progress.previous_decision_seq))
    return events


def _tuple_of(value, expected, label):
    _require(
        type(value) in (list, tuple) and all(type(item) is expected for item in value),
        f"{label}: list of values made by its factory function",
    )
    return tuple(value)


def _check_required_verifiers(required_verifiers):
    _require(
        type(required_verifiers) in (set, frozenset, list, tuple) and required_verifiers
        and all(_verifier_pair(item) for item in required_verifiers),
        "I-3: required_verifiers is a non-empty set of (verifier_id, kind)",
    )
    _require(all(kind == "deterministic" for _, kind in required_verifiers),
             "I-3: every required verifier is deterministic")
    _require(len({verifier_id for verifier_id, _ in required_verifiers}) == len(required_verifiers),
             "I-3: a verifier_id appears twice")
    _require(len(required_verifiers) <= MAX_REQUIRED_VERIFIERS,
             "I-11: required_verifiers exceeds MAX_REQUIRED_VERIFIERS")
    return frozenset(required_verifiers)


def _check_forms(refs, verifier_ids):
    for value in refs:
        # The form fixes the length to MAX_REF_CHARS.
        _require(type(value) is str and fullmatch("sha256:[0-9a-f]{64}", value) is not None,
                 "I-11: ref or fingerprint is not sha256:<64 lowercase hex>")
    for value in verifier_ids:
        _require(type(value) is str and value.isascii() and 0 < len(value) <= MAX_REF_CHARS,
                 "I-11: verifier_id is not ASCII of 1 to MAX_REF_CHARS characters")


def _encoded_size(value):
    """Bytes of run_event.canonical_bytes(value) for ASCII strings, integers, lists and dicts."""
    if type(value) is int:
        try:
            return len(str(value))
        except ValueError:  # Python limits the digits of str(int); #1391 cannot encode it either.
            return MAX_DECISION_EVENT_BYTES + 1
    if type(value) is str:
        return 2 + sum(
            2 if char in '"\\\b\t\n\f\r' else 6 if char < " " else 1 for char in value)
    if type(value) is dict:
        items = [_encoded_size(key) + 1 + _encoded_size(item) for key, item in value.items()]
    else:
        items = [_encoded_size(item) for item in value]
    return 2 + sum(items) + max(len(items) - 1, 0)


def _check_sequences(events, contract_bound_seq, input_last_event_seq):
    sequences = [seq for _, seq in events]
    _require(type(input_last_event_seq) is int, "I-9: input_last_event_seq is not an integer")
    _require(all(type(seq) is int and seq >= 1 for seq in sequences),
             "I-9: observed_seq is not an integer >= 1")
    _require(
        type(contract_bound_seq) is int and 1 <= contract_bound_seq < input_last_event_seq,
        "I-10: contract_bound_seq is not in 1 .. input_last_event_seq - 1",
    )
    _require(len({*sequences, contract_bound_seq}) == len(sequences) + 1,
             "I-5: two events share an observed_seq")
    _require(all(seq <= input_last_event_seq for seq in sequences),
             "I-9: an observed_seq is after input_last_event_seq")
    _require(len({event_ref for event_ref, _ in events}) == len(events),
             "I-9: event_ref is not unique")


def _check_convergence(value, current_artifact_ref, contract_bound_seq):
    for name, domain in CONVERGENCE_DOMAINS.items():
        _require(_member(getattr(value, name), domain), f"pr_convergence {name}")
    _require(type(value.blocking_threads) is int and value.blocking_threads >= 0,
             "pr_convergence blocking_threads")
    _require(type(value.conflict) is bool, "pr_convergence conflict")
    _require(value.observed_artifact_ref == current_artifact_ref,
             "P-2: pr_convergence was observed on another artifact")
    _require(value.observed_seq > contract_bound_seq,
             "P-2: pr_convergence was observed under a previous contract")


def _check_failure_records(failure_records, latest_failures, contract_bound_seq):
    failed_seq = {value.verification_ref: value.observed_seq for value in latest_failures.values()}
    for record in failure_records:
        _require(record.verification_ref in failed_seq,
                 "I-7: FailureRecord does not point to the latest FAIL of a required verifier")
        _require(record.observed_seq > failed_seq[record.verification_ref],
                 "I-7: FailureRecord was recorded before its FAIL")
        _require(record.observed_seq > contract_bound_seq,
                 "I-7: FailureRecord was recorded under a previous contract")
    return failed_seq.keys() == {record.verification_ref for record in failure_records}


def make_decision_input(
    *, lifecycle_state, current_artifact_ref, input_last_event_seq, loop_contract_ref,
    contract_bound_seq, required_verifiers, verification_results, failure_records=(),
    progress=None, pr_convergence=None, policy_verdicts=(),
):
    _require(_member(lifecycle_state, STATES), "I-1: unsupported lifecycle_state")
    _require(current_artifact_ref != "", "I-2: current_artifact_ref is empty")
    _require(loop_contract_ref != "", "I-8: loop_contract_ref is empty")
    required = _check_required_verifiers(required_verifiers)
    results = _tuple_of(verification_results, VerificationResult, "verification_results")
    records = _tuple_of(failure_records, FailureRecord, "failure_records")
    policies = _tuple_of(policy_verdicts, PolicyVerdict, "policy_verdicts")

    # State table: what each state carries.
    if lifecycle_state == "PR_CONVERGING":
        _require(type(pr_convergence) is PrConvergence, "PR_CONVERGING: pr_convergence is required")
    else:
        _require(pr_convergence is None, f"{lifecycle_state}: pr_convergence is not allowed")
    diagnosed = progress is FIRST_ITERATION or type(progress) is ProgressAssessment
    _require(diagnosed or progress is None, f"{lifecycle_state}: progress")

    events = _events(results, records, policies, pr_convergence, progress)
    _check_forms(
        [
            current_artifact_ref, loop_contract_ref, *(event_ref for event_ref, _ in events),
            *(ref for value in results for ref in (value.verification_ref, value.bound_artifact_ref)),
            *(ref for value in records
              for ref in (value.failure_ref, value.verification_ref, value.fingerprint)),
            *([pr_convergence.observed_artifact_ref] if pr_convergence is not None else []),
        ],
        [verifier_id for verifier_id, _ in required] + [value.verifier_id for value in results],
    )
    verifiers = required | {(value.verifier_id, value.kind) for value in results}
    _require(len({verifier_id for verifier_id, _ in verifiers}) == len(verifiers),
             "I-4: a verifier_id has two kinds")
    _require(all(_member(value.verdict, POLICY_VERDICTS) for value in policies),
             "I-6: unknown policy verdict")
    _check_sequences(events, contract_bound_seq, input_last_event_seq)
    _require(len({value.verification_ref for value in results}) == len(results),
             "I-5: verification_ref is not unique")
    if pr_convergence is not None:
        _check_convergence(pr_convergence, current_artifact_ref, contract_bound_seq)

    failures = _latest_failures(required, results, current_artifact_ref, contract_bound_seq)
    if lifecycle_state == "VERIFYING":
        _require(not records and not diagnosed, "VERIFYING: no FailureRecord and no progress")
    elif failures:
        _require(_check_failure_records(records, failures, contract_bound_seq),
                 f"{lifecycle_state}: a required FAIL has no FailureRecord")
        _require(diagnosed, f"{lifecycle_state}: progress is required")
    else:
        _require(lifecycle_state != "DIAGNOSING", "DIAGNOSING: there is no required FAIL")
        _require(not records and not diagnosed,
                 "PR_CONVERGING: no FailureRecord and no progress without a required FAIL")

    effective = _effective(records)
    verdicts = artifact_verdicts(
        required_verifiers=required, verification_results=results,
        current_artifact_ref=current_artifact_ref, contract_bound_seq=contract_bound_seq)
    if type(progress) is ProgressAssessment:
        _require(progress.current_artifact_ref == current_artifact_ref,
                 "P-1: progress was assessed on another artifact")
        _require(progress.current_failure_refs == {record.failure_ref for record in effective},
                 "P-1: progress was assessed on other FailureRecords")
        _require(progress.current_verdicts == frozenset(verdicts.items()),
                 "P-3: progress was assessed on other verdicts")
    fingerprints = {record.fingerprint for record in effective}
    _require(len(events) + len(fingerprints) <= MAX_INPUT_REFS,
             "I-11: input refs and fingerprints exceed MAX_INPUT_REFS")
    # The keys of decision_made that the input fixes. The enclosing braces are part of
    # ENVELOPE_OVERHEAD, and the comma before the other keys is part of DECISION_FIXED_OVERHEAD.
    input_part = _encoded_size({
        "decided_in_state": lifecycle_state,
        "input_last_event_seq": input_last_event_seq,
        "contract_bound_seq": contract_bound_seq,
        "artifact_ref": current_artifact_ref,
        "verdicts": {verifier_id: verdict for (verifier_id, _), verdict in verdicts.items()},
        "failure_fingerprints": list(fingerprints),
        "inputs": [event_ref for event_ref, _ in events],
    }) - 2
    _require(input_part + DECISION_FIXED_OVERHEAD + ENVELOPE_OVERHEAD <= MAX_DECISION_EVENT_BYTES,
             "I-11: the decision_made event can exceed MAX_DECISION_EVENT_BYTES")

    return DecisionInput(
        _FACTORY, lifecycle_state=lifecycle_state, current_artifact_ref=current_artifact_ref,
        input_last_event_seq=input_last_event_seq, loop_contract_ref=loop_contract_ref,
        contract_bound_seq=contract_bound_seq, required_verifiers=required,
        verification_results=results, failure_records=records, progress=progress,
        pr_convergence=pr_convergence, policy_verdicts=policies,
    )


def _converged(value):
    return (
        value.ci == "pass" and value.required_reviews == "pass" and value.blocking_threads == 0
        and value.conflict is False and value.scope == "pass"
    )


def decide(decision_input):
    if type(decision_input) is not DecisionInput:
        raise TypeError("decide accepts only a DecisionInput")
    state = decision_input.lifecycle_state
    verdicts = artifact_verdicts(
        required_verifiers=decision_input.required_verifiers,
        verification_results=decision_input.verification_results,
        current_artifact_ref=decision_input.current_artifact_ref,
        contract_bound_seq=decision_input.contract_bound_seq,
    )
    found = set(verdicts.values())
    effective = _effective(decision_input.failure_records)
    policies = {value.verdict for value in decision_input.policy_verdicts}
    progress = decision_input.progress
    no_progress = type(progress) is ProgressAssessment and progress.no_progress
    denied = "DENIED" in policies

    def decision(action, outcome=None, stop_reasons=()):
        return Decision(
            _FACTORY, decided_in_state=state, action=action, outcome=outcome,
            stop_reasons=stop_reasons, policy_verdicts=decision_input.policy_verdicts,
            loop_contract_ref=decision_input.loop_contract_ref,
            required_verifiers=decision_input.required_verifiers,
            input_last_event_seq=decision_input.input_last_event_seq,
            contract_bound_seq=decision_input.contract_bound_seq,
            current_artifact_ref=decision_input.current_artifact_ref,
            verdicts=frozenset(verdicts.items()),
            failure_fingerprints=tuple(sorted({record.fingerprint for record in effective})),
            input_refs=tuple(sorted(event_ref for event_ref, _ in _events(
                decision_input.verification_results, decision_input.failure_records,
                decision_input.policy_verdicts, decision_input.pr_convergence, progress))),
        )

    def stop():
        reasons = [
            reason for reason, applies in (
                ("NO_PROGRESS", no_progress),
                ("VERIFIER_UNAVAILABLE", "unavailable" in found),
                ("POLICY_DENIED", denied),
            ) if applies
        ]
        return decision("stop", "BLOCKED" if denied else "HUMAN_ESCALATED",
                        tuple(reasons or ["VERIFIER_UNAVAILABLE"]))

    if no_progress or denied:  # steps 1 and 2
        return stop()
    if "fail" in found:  # step 3
        replan = any(record.repairability == "replan_required" for record in effective)
        if replan and state == "PR_CONVERGING":
            raise DecisionInputError(
                "step 3: PR_CONVERGING has no transition to REPLANNING (replan_required)")
        return decision("replan" if replan else "repair")
    if "unavailable" in found:  # step 4
        return stop()
    if "HUMAN_REQUIRED" in policies:  # step 5
        raise DecisionInputError("step 5: HUMAN_REQUIRED cannot be decided in the first slice")
    if found == {"pass"}:  # steps 6 and 7
        if state == "PR_CONVERGING" and _converged(decision_input.pr_convergence):
            return decision("stop", "MERGE_READY")
        if state in ("VERIFYING", "PR_CONVERGING"):
            return decision("continue")
    return stop()  # step 8: unreachable for a validated input
