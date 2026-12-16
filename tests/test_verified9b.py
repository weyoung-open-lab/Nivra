"""Verify the published before/after comparison without access to any inference code."""
import csv
import hashlib
import re
import statistics
import unittest
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / 'benchmarks'
KEYS = ['baseline', 'first', 'verified']
LABELS = ['4.2 · 原版首答', '4.4 · 新首答', '4.4 · 验算后']
ALLOWED = {'pass', 'assertion', 'invalid', 'limit', 'runtime', 'timeout'}


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as fp:
        return list(csv.DictReader(fp))


def tenth(x):
    return Decimal(x).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)


def signed(d):
    return f'{d:+}' if d else str(abs(d))


class Verified(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.file = BENCH / 'verified-9b.csv'
        cls.rows = read(cls.file)
        cls.report = (BENCH / 'humaneval.md').read_text(encoding='utf-8')
        cls.html = (BENCH / 'report.html').read_text(encoding='utf-8')

    def test_paired_rows(self):
        names = [name for k in KEYS for name in (k, k + '_seconds')]
        self.assertEqual(list(self.rows[0]), ['task_id'] + names)
        self.assertEqual([r['task_id'] for r in self.rows],
                         [f'HumanEval/{i}' for i in range(164)])
        prior = read(BENCH / 'humaneval.csv')
        self.assertEqual(len(prior), 164)
        for row, base in zip(self.rows, prior):
            self.assertEqual(len(row), 7)
            self.assertEqual(row['task_id'], base['task_id'])
            self.assertEqual(row['baseline'], base['9B_before_status'])
            self.assertEqual(row['baseline_seconds'], base['9B_before_seconds'])
            for k in KEYS:
                self.assertIn(row[k], ALLOWED)
                sec = row[k + '_seconds']
                self.assertRegex(sec, r'^\d+\.\d{2}$')
                self.assertGreater(Decimal(sec), 0)
            self.assertGreaterEqual(Decimal(row['verified_seconds']), Decimal(row['first_seconds']))
        self.assertIn(hashlib.sha256(self.file.read_bytes()).hexdigest(), self.report)

    def test_totals_and_deltas(self):
        docs = [self.report] + [(root / 'README.md').read_text(encoding='utf-8')
                                for root in (ROOT, BENCH)]
        sets = {}
        for k, title in zip(KEYS, LABELS):
            hits = {i for i, row in enumerate(self.rows) if row[k] == 'pass'}
            sets[k] = hits
            p = tenth(Decimal(100) * len(hits) / 164)
            times = [Decimal(r[k + '_seconds']) for r in self.rows]
            med = tenth(statistics.median(times))
            gaps = [signed(p - Decimal(x)) for x in ('91.0', '90.2', '84.9')]
            fields = [title, f'{len(hits)} / 164', f'{p}%', *gaps, f'{med} 秒']
            for text in docs:
                self.assertIn('| ' + ' | '.join(fields) + ' |', text)
            self.assertIn(''.join(f'<td>{x}</td>' for x in fields), self.html)
        self.assertEqual(len(sets['baseline']), 140)
        for k, title in zip(KEYS[:2], LABELS[:2]):
            a, b = sets[k], sets['verified']
            pair = [title, len(a & b), len(b - a), len(a - b), 164 - len(a | b),
                    signed(len(b) - len(a))]
            self.assertIn('| ' + ' | '.join(map(str, pair)) + ' |', self.report)

    def test_rendered_cases(self):
        part = self.html.split('<section id="verify9b">', 1)[1].split('</section>', 1)[0]
        self.assertIn('GPT-4o', part)
        self.assertEqual(len(re.findall(r'<i class="(?:gain|lose|retain|other)" title="', part)), 164)
        body = part.split('<details class="cases9b">', 1)[1].split('</details>', 1)[0]
        self.assertEqual(body.count('<tr>'), 165)
        for token in ('2024-05-13', '2024-11-20', 'simple-evals/blob/', 'verified-9b.csv'):
            self.assertIn(token, part)


if __name__ == '__main__':
    unittest.main()
