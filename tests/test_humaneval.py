"""Check the public measurement artifact without accessing private runs."""
import csv
import hashlib
import re
import statistics
import unittest
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / 'benchmarks'
KEYS = ['4B_before', '4B_after', '9B_before', '9B_after']
STATUS = {'pass', 'invalid', 'limit', 'assertion', 'runtime', 'timeout'}


def tenth(x):
    return D(x).quantize(D('0.1'), rounding=ROUND_HALF_UP)


def signed(d):
    return f'{d:+}' if d else str(abs(d))


class Measurement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.file = BENCH / 'humaneval.csv'
        with cls.file.open(encoding='utf-8', newline='') as stream:
            cls.rows = list(csv.DictReader(stream))
        cls.md = (BENCH / 'humaneval.md').read_text(encoding='utf-8')
        cls.html = (BENCH / 'report.html').read_text(encoding='utf-8')

    def test_public_fields(self):
        names = [f'{key}_{col}' for key in KEYS for col in ('status', 'seconds')]
        self.assertEqual(list(self.rows[0]), ['task_id'] + names)
        self.assertEqual([r['task_id'] for r in self.rows],
                         [f'HumanEval/{i}' for i in range(164)])
        for row in self.rows:
            self.assertEqual(len(row), 9)
            for key in KEYS:
                self.assertIn(row[key + '_status'], STATUS)
                sec = row[key + '_seconds']
                self.assertRegex(sec, r'^\d+\.\d{2}$')
                self.assertGreater(D(sec), 0)
        self.assertIn(hashlib.sha256(self.file.read_bytes()).hexdigest(), self.md)
        self.assertIn('b796127e635a67f93fb35c04f4cb03cf06f38c8072ee7cee8833d7bee06979ef', self.md)

    def test_rates_and_differences(self):
        docs = [self.md] + [(root / 'README.md').read_text(encoding='utf-8')
                            for root in (ROOT, BENCH)]
        sets = {}
        for key in KEYS:
            hits = {i for i, row in enumerate(self.rows) if row[key + '_status'] == 'pass'}
            sets[key] = hits
            p = tenth(D(100) * len(hits) / 164)
            times = [D(row[key + '_seconds']) for row in self.rows]
            med = tenth(statistics.median(times))
            title = key[:2] + (' · 调整前' if key.endswith('before') else ' · 调整后')
            gaps = [signed(p - D(x)) for x in ('84.9', '90.2', '91.0')]
            fields = [title, f'{len(hits)} / 164', f'{p}%', *gaps, f'{med} 秒']
            for text in docs:
                self.assertIn('| ' + ' | '.join(fields) + ' |', text)
            self.assertIn(''.join(f'<td>{x}</td>' for x in fields), self.html)
        for size in ('4B', '9B'):
            a, b = (sets[size + '_' + k] for k in ('before', 'after'))
            pair = [size, len(a & b), len(b - a), len(a - b), 164 - len(a | b),
                    signed(len(b) - len(a))]
            self.assertIn('| ' + ' | '.join(map(str, pair)) + ' |', self.md)

    def test_repair(self):
        with (BENCH / 'repair.csv').open(encoding='utf-8', newline='') as fp:
            rows = list(csv.DictReader(fp))
        self.assertEqual(len(rows), 8)
        self.assertEqual(len({r['task'] for r in rows}), 8)
        names = ('4.2 · 4B 模型修复', '4.3 · 仅预演', '4.3 · 预演后按需调用 4B')
        for mode, name in zip(('legacy', 'rehearsal', 'hybrid'), names):
            flags = [int(r[mode + '_passed']) for r in rows]
            times = [D(r[mode + '_seconds']) for r in rows]
            self.assertTrue(set(flags) <= {0, 1})
            self.assertGreater(min(times), 0)
            fields = [name, f'{sum(flags)} / 8', f'{statistics.median(times):.2f} 秒',
                      f'{sum(times):.2f} 秒']
            self.assertIn('| ' + ' | '.join(fields) + ' |', self.md)
            self.assertIn(''.join(f'<td>{x}</td>' for x in fields), self.html)


    def test_report_and_sources(self):
        for doc in (self.md, self.html):
            for token in ('GPT-4o', 'Claude 3 Opus', '2024-11-20', '2024-05-13',
                          '90.2%', '84.9%', '91.0%', '656', 'simple-evals/blob/',
                          'human-eval/blob/', 'humaneval_eval.py'):
                self.assertIn(token, doc)
        for table in re.findall(r'(?:^\|.*\n)+', self.md, re.M):
            self.assertIn('GPT-4o', table)
            self.assertEqual(len({line.count('|') for line in table.splitlines()}), 1)
        self.assertEqual(len(re.findall(r'<i class="(?:up|down|keep|miss)" title="', self.html)), 328)
        detail = self.html.split('<details class="rowlist">', 1)[1].split('</details>', 1)[0]
        self.assertEqual(detail.count('<tr>'), 165)


if __name__ == '__main__':
    unittest.main()
