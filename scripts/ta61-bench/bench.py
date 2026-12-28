"""Run from repository root. Linux, Python 3.10+, GNU date."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from time import monotonic

TEST = Path("tests/extras/ta-61-extra-contract.sh")


SHA = "73d7128b4f40abd529c091022e7109622e56434d"


def clone(dest):
    subprocess.run(["git", "clone", "-q", "--no-local", "--depth=1",
                    Path.cwd().as_uri(), dest], check=True)
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=dest).decode().strip() != SHA:
        raise ValueError("run from a checkout of " + SHA)
    for name in ("home", "tmp"):
        (dest.parent / name).mkdir()


def instrument(src, parallel):
    def mark(label):
        return f'if [ "$_T61_NO_RECURSE" != 1 ]; then echo "{label} $(date +%s.%N)" >> "$BENCH/times"; fi\n'

    def change(old, new):
        nonlocal src
        if src.count(old) != 1:
            raise ValueError(old)
        src = src.replace(old, new)

    start = '  t61_dispatch "$_T61_WORKER"'
    change(start, mark("dispatch") + start)
    end = 'for _t61_b in $_t61_queue; do\n  _t61_id="${_t61_b%.sh}"'
    change(end, mark("joined") + end)
    jobs = []
    for n, prefix in [(14, "PG_EXTRAS_INCLUDE="), (15, "env $(_t61_contam_args)")]:
        line, = [s for s in src.splitlines() if s.startswith("  _t61_out=$(" + prefix)]
        cmd = line.split("$(", 1)[1].split(" </dev/null")[0]
        if parallel:
            cmd = (f'cd "$BENCH/{n}/repo" || exit 125\n'
                   '_T61_RUNNER="$PWD/tests/run-tests.sh"\n'
                   f'export HOME="$BENCH/{n}/home" TMPDIR="$BENCH/{n}/tmp"\n' + cmd)
        job = (f'(\n{mark(n)}{cmd} </dev/null > "$BENCH/{n}.log" 2>&1\n'
               f'rc=$?\necho "$rc" > "$BENCH/{n}.rc"\n' + mark(f"end{n}") +
               'exit "$rc"\n)')
        if parallel:
            jobs.append(job + f' &\npid{n}=$!\n')
            job = f'wait "$pid{n}"'
        change(line, job + f' || _t61_rc=$?\n' +
               f'_t61_out=$(cat "$BENCH/{n}.log") || exit 125')
    if parallel:
        anchor = '  _T61_LAST=$(cd "$_T61_DIR"'
        change(anchor, ''.join(jobs) + anchor)
    return src


def run(out, degree, parallel):
    out = out.resolve()
    out.mkdir(mode=0o700)
    (out / "meta").write_text(f"{SHA} {degree} {parallel}\n")
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        root = Path(tmp)
        repo = root / "outer/repo"
        clone(repo)
        test = repo / TEST
        test.write_text(instrument(test.read_text(), parallel))
        env = {k: os.environ[k] for k in ("PATH", "LANG") if k in os.environ}
        env.update(HOME=str(root / "outer/home"), TMPDIR=str(root / "outer/tmp"),
                   PG_T61_PARALLEL=str(degree), BENCH=str(root))
        start = monotonic()
        if parallel:
            for n in ("14", "15"):
                clone(root / n / "repo")
        with (out / "outer.log").open("w") as log:
            rc = subprocess.call(["sh", TEST], cwd=repo, env=env, stdout=log,
                                 stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        (out / "result").write_text(f"{rc} {monotonic()-start:.3f}\n")
        for name in ("times", "14.log", "15.log", "14.rc", "15.rc"):
            if (root / name).exists():
                (root / name).rename(out / name)
            else:
                rc = 125
        return rc


if __name__ == "__main__":
    path, degree, mode = sys.argv[1:]
    if degree not in ("2", "4") or mode not in ("serial", "parallel"):
        raise SystemExit("OUT 2|4 serial|parallel")
    sys.exit(run(Path(path), degree, mode == "parallel"))
