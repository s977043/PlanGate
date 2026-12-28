"""Compare complete, pinned benchmark runs. Reject incomplete evidence."""
from pathlib import Path
import hashlib
import math
import re
import sys

from bench import SHA


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse(path):
    lines = path.read_text().splitlines()
    if path.name == 'outer.log':
        require(lines[-1] == 'TA-61 standalone: 190 passed, 0 failed', path)
        for key in ('TC-14: harness regression', 'TC-15: contaminated-env', 'TC-36:'):
            require(sum('[PASS] ' + key in line for line in lines) == 1, key)
    else:
        require(lines[-1] == 'Results: 1705 passed, 0 failed', path)
        markers = [line.split()[1:3] for line in lines if line.startswith('[extras] ' )
                   and line.split()[1] in ('>>>', '<<<')]
        names = [name for op, name in markers if op == '>>>']
        require(names == sorted(names), path)
        require(len(set(names)) == len(names) == 120, path)
        require(markers == [[op, name] for name in names for op in ('>>>', '<<<')], path)
        require(all(line.endswith('(new failures: 0)') for line in lines
                    if line.startswith('[extras] <<<')), path)
    scope = 'base'
    events = []
    for line in lines:
        if line.startswith('[extras] >>>'):
            scope = line.split()[2]
            events.append(scope)
        line = line.strip()
        require(not line.startswith('[FAIL]'), line)
        if line.startswith(('[PASS]', '[SKIP]')):
            if line.startswith('[PASS] TC-35: dispatcher'):
                control = re.search(r"without exclusive overlaps='([0-9]+) 0'\)$", line)
                require(control and int(control[1]) >= 3, line)
                line = line[:control.start()] + 'control OK)'
            if scope == 'ta-65-eh3-ho-task-context.sh' and line.startswith('[PASS] TC-09c (#1101 Step 7)'):
                line = re.sub(r'worst case は [0-9]+s で完了$', 'worst case は Ns で完了', line)
            line = re.sub(r'PG_T61_PARALLEL=[24]; overlaps/missing=0 0',
                          'degree; overlaps/missing=0 0', line)
            line = re.sub(r'/[^ ]+/(outer|14|15)/repo/scripts/check-dispatch-preflight.sh$',
                          'ROOT/scripts/check-dispatch-preflight.sh', line)
            events.append(scope + ' ' + line)
    return sorted(events)


def digest(events):
    return hashlib.sha256('\n'.join(events).encode()).hexdigest()


def check(d):
    sha, degree, parallel = (d / 'meta').read_text().split()
    require(sha == SHA and degree in ('2', '4') and parallel in ('True', 'False'), d)
    rc, total = (d / 'result').read_text().split()
    require(rc == '0' and math.isfinite(float(total)) and float(total) > 0, d)
    rows = (d / 'times').read_text().splitlines()
    t = {a: float(b) for a, b in (line.split() for line in rows)}
    require(len(rows) == 6 and set(t) == set('dispatch joined 14 end14 15 end15'.split()), d)
    require(t['dispatch'] < t['joined'] < min(t['14'], t['15']), d)
    for n in ('14', '15'):
        require((d / (n + '.rc')).read_text() == '0\n' and t[n] < t['end' + n], d)
    overlap = min(t['end14'], t['end15']) - max(t['14'], t['15'])
    require(overlap > 0 if parallel == 'True' else t['end14'] <= t['15'], d)
    require(max(t['end14'], t['end15']) - t['dispatch'] <= float(total), d)
    outer = parse(d / 'outer.log')
    require(any('TC-36:' in e and f'PG_T61_PARALLEL={degree}; overlaps/missing=0 0' in e
                for e in (d / 'outer.log').read_text().splitlines()), d)
    require((d / '14.log').read_bytes() != (d / '15.log').read_bytes(), d)
    for n in ('14', '15'):
        clone = n if parallel == 'True' else 'outer'
        require(f'/{clone}/repo/scripts/check-dispatch-preflight.sh' in
                (d / (n + '.log')).read_text(), d)
    clean = parse(d / '14.log')
    require(clean == parse(d / '15.log'), f'{d}: runner mismatch')
    print(d.name, degree, parallel, *(round(x, 3) for x in (
        t['joined']-t['dispatch'], t['end14']-t['14'], t['end15']-t['15'],
        max(0, overlap), float(total))), digest(outer), digest(clean))
    return outer, clean


if __name__ == '__main__':
    require(len(sys.argv) > 2, 'provide baseline and candidates')
    baseline = check(Path(sys.argv[1]))
    for arg in sys.argv[2:]:
        require(check(Path(arg)) == baseline, arg)
