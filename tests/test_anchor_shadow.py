"""#1761: synthetic pre-C-3 references, never read or update an approval."""
import hashlib
import json
import subprocess
import sys
import unittest

REV = "f6fa421f514fa90106799843ba3ad1f3abe6e493"
# Independent expectations for the synthetic exercise, not derived from the source.
ORACLE = {"M9": "unconfirmed-only", "W1": "dirty"}
# One row per relationship. A term may occur in multiple ACs and vice versa.
# If pending, ask the owner which outcome is required for this input.
# No exceptions in this sample. Any future exception needs a reason, reviewer
# and recheck trigger, and must never turn a pending result into confirmation.
REFERENCES = [
    ("M9", "mixed-fail", "FAIL + unknown independence", "src/lib/qa-completion.mjs",
           "classifyQaAudit", "criterion.reasonCodes.every((code) => FAILURE_REASON_CODES.has(code));",
           "tests/qa-completion.test.mjs", "a FAIL under unknown independence is unconfirmed"),
    ("W1", "tracked-change", "one tracked modification", "src/cli/commands/run.mjs",
           "writeQaEvidenceAudit", "dirty: trackedChanges === null ? null : trackedChanges.length > 0,",
           "tests/cli-qa-evidence-intake.test.mjs", "assert.equal(audit.revision.dirty, true);"),
]


def inspect_anchor(key, fragment, revision, bodies, expected, observed):
    matches = sum(line.strip() == fragment for body in bodies for line in body.splitlines())
    resolution = ("stale" if revision != REV else "missing" if not matches
                  else "ambiguous" if len(bodies) != 1 or matches != 1 else "resolved")
    meaning = "pending"
    if resolution == "resolved" and expected is not None and observed is not None:
        meaning = "consistent" if expected == observed == ORACLE[key] else "conflict"
    return resolution, meaning


def export(repo):
    rows = []
    for key, term, boundary, path, symbol, fragment, test, test_fragment in REFERENCES:
        def read(name):
            return subprocess.check_output(["git", "-C", repo, "show", REV + ":" + name], text=True)

        source = read(path)
        bodies = [part.split("\n}", 1)[0] for part in source.split("function " + symbol + "(")[1:]]
        resolution, meaning = inspect_anchor(key, fragment, REV, bodies, ORACLE[key], None)
        if resolution != "resolved" or read(test).count(test_fragment) != 1:
            raise ValueError(key + ": unresolved reference")
        row = dict(workRef="anchor-shadow", repoRef="s977043/river-review", fullRevision=REV,
                   criterionRef=key, termRef=term, boundary=boundary, expected=ORACLE[key],
                   path=path, symbol=symbol, fragment=fragment, test=test,
                   resolution=resolution, meaning=meaning)
        row["specDigest"] = hashlib.sha256(json.dumps(row, sort_keys=True,
                                                     separators=(",", ":")).encode()).hexdigest()
        rows.append(row)
    return rows


class AnchorShadow(unittest.TestCase):
    def test_examples(self):
        for key, _, _, _, _, text, _, _ in REFERENCES:
            expected = ORACLE[key]
            cases = [
                (REV, [text], expected, expected, "resolved", "consistent"),
                (REV, ["// " + text], expected, expected, "missing", "pending"),
                (REV, [], expected, expected, "missing", "pending"),
                (REV, [text, text], expected, expected, "ambiguous", "pending"),
                ("0" * 40, [text], expected, expected, "stale", "pending"),
                (REV, [text], None, expected, "resolved", "pending"),
                (REV, [text], "wrong", "wrong", "resolved", "conflict"),
            ]
            for revision, bodies, claim, actual, ref, semantic in cases:
                with self.subTest(key=key, ref=ref, semantic=semantic):
                    self.assertEqual(inspect_anchor(key, text, revision, bodies, claim, actual),
                                     (ref, semantic))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--export"]:
        print(json.dumps(export(sys.argv[2]), sort_keys=True))
    else:
        unittest.main()
