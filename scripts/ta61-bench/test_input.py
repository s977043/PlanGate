"""Exercise the generated child commands with a recording runner."""
import subprocess
import tempfile
import unittest
from pathlib import Path

from bench import TEST, instrument


class RunnerInput(unittest.TestCase):
    def test_probe(self):
        text = TEST.read_text()
        helper = '_t61_contam_args() {' + text.split('_t61_contam_args() {')[1].split('\n}')[0] + '\n}'
        for parallel in (False, True):
            script = instrument(text, parallel)
            subprocess.run(['sh', '-n'], input=script, text=True, check=True)
            for n in (14, 15):
                with self.subTest(parallel=parallel, runner=n), tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    repo = root / str(n) / 'repo' if parallel else root
                    runner = repo / 'tests/run-tests.sh'
                    runner.parent.mkdir(parents=True)
                    runner.write_text('env\n')
                    line, = [s for s in script.splitlines() if f'> "$BENCH/{n}.log"' in s]
                    start = script.rindex('\n(\n', 0, script.index(line))
                    end = script.index('\n)', script.index(line))
                    job = script[start:end+2]
                    env = dict(PATH='/usr/bin:/bin', BENCH=tmp, _T61_RUNNER=str(runner),
                               _T61_GUARDED_ENVS='PG_HARNESS_SOURCED MOCK_GUARD',
                               PG_EXTRAS_INCLUDE='leak', PG_EXTRAS_EXCLUDE='leak')
                    subprocess.run(['sh', '-c', helper + job], env=env, check=True)
                    data = dict(row.split('=', 1) for row in (root / f'{n}.log').read_text().splitlines())
                    for k in ('PG_EXTRAS_INCLUDE', 'PG_EXTRAS_EXCLUDE'):
                        self.assertEqual(data[k], '')
                    self.assertEqual(data['PG_T61_NO_RECURSE'], '1')
                    if parallel:
                        self.assertEqual(data['HOME'], str(repo.parent / 'home'))
                        self.assertEqual(data['TMPDIR'], str(repo.parent / 'tmp'))
                    for key, value in dict(PG_HARNESS_SOURCED='1', MOCK_GUARD='t61junk',
                                           PG_EXTRA_CONTRACT_PROBE='force-fail',
                                           PG_EXTRA_CONTRACT_TARGET='ta-26-plugin-sync').items():
                        self.assertEqual(data.get(key), value if n == 15 else None)


if __name__ == '__main__':
    unittest.main()
