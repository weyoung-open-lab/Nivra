"""Audit the full, independently timed 9B review using the public data only."""
import csv
import hashlib
import re
import statistics
import unittest
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / 'benchmarks'
CSV = BENCH / 'humaneval-45-review.csv'
STAGES = ('first', 'base', 'final')
LABELS = dict(limit='截断', runtime='异常', timeout='超时',
              assertion='未过', invalid='格式', **{'pass': '通过'})


def read(file):
    with file.open(encoding='utf-8', newline='') as fp:
        return list(csv.DictReader(fp))


def tenth(value):
    return D(value).quantize(D('0.1'), rounding=ROUND_HALF_UP)


def signed(n):
    return f'{n:+}' if n else '0'


def markdown(values):
    return '| ' + ' | '.join(map(str, values)) + ' |'


class FullReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = read(CSV)
        cls.old = read(BENCH / 'verified-9b.csv')
        cls.md = (BENCH / 'humaneval.md').read_text(encoding='utf-8')
        cls.html = (BENCH / 'report.html').read_text(encoding='utf-8').split(
            '<section id="overview">', 1)[1].split('</section>', 1)[0]
        cls.docs = [cls.md] + [(p / 'README.md').read_text(encoding='utf-8')
                              for p in (ROOT, BENCH)]

    def test_population(self):
        columns = ['task_id']
        for key in STAGES:
            columns.extend([key, key + '_seconds'])
        self.assertEqual(list(self.data[0]), columns)
        self.assertEqual(len(self.data), 164)
        self.assertEqual(len(self.old), 164)
        self.assertIn(hashlib.sha256(CSV.read_bytes()).hexdigest(), self.md)
        for i, row in enumerate(self.data):
            self.assertEqual(row['task_id'], f'HumanEval/{i}')
            self.assertEqual(self.old[i]['task_id'], row['task_id'])
            self.assertEqual(len(row), 7)
            elapsed = D(0)
            for key in STAGES:
                self.assertIn(row[key], LABELS)
                value = row[key + '_seconds']
                self.assertRegex(value, r'^\d+\.\d{2}$')
                self.assertGreater(D(value), 0)
                self.assertGreaterEqual(D(value), elapsed)
                elapsed = D(value)

    def test_aggregates(self):
        summary = ['9B · 4.5 复核']
        hits = {}
        for key, label in zip(STAGES, ['复核版首答', '复核版中间结果', '复核版最终提交']):
            hits[key] = {i for i, row in enumerate(self.data) if row[key] == 'pass'}
            n = len(hits[key])
            times = sorted(D(row[key + '_seconds']) for row in self.data)
            score = tenth(D(100) * n / 164)
            gap = signed(score - D('91.0'))
            median = tenth(statistics.median(times))
            columns = [label, f'{n} / 164（{score}%）', median,
                       tenth(statistics.mean(times)), tenth(times[155]), gap]
            self.assertIn(markdown(columns), self.md)
            self.assertIn(''.join(f'<td>{x}</td>' for x in columns), self.html)
            if key != 'base':
                summary.append(f'{n} 题（{score}%）')
        summary.extend([f'{median} 秒', gap])
        for doc in self.docs:
            self.assertIn(markdown(summary), doc)
            self.assertIn(CSV.name, doc)
        self.assertIn(f'{n} / 164 题', self.html.split('</article>')[0])
        self.assertIn(f'{score}%', self.html.split('</article>')[0])
        self.assertIn(f'{median} 秒', self.html.split('</article>')[0])
        older = {i for i, row in enumerate(self.old) if row['verified'] == 'pass'}
        for label, before in [('9B · 4.4 验算 → 4.5 复核', older),
                              ('9B · 复核版首答 → 最终提交', hits['first'])]:
            diff = [label, len(hits['final'] - before), len(before - hits['final']),
                    signed(n - len(before)), gap]
            self.assertIn(markdown(diff), self.md)
            self.assertIn(''.join(f'<td>{x}</td>' for x in diff), self.html)

    def test_details(self):
        section = self.html.split('<details class="fresh">', 1)[1].split('</details>', 1)[0]
        self.assertIn('GPT-4o', section)
        rows = re.findall(r'<tr>(.*?)</tr>', section)[1:]
        self.assertEqual(len(rows), 164)
        for i, row in enumerate(self.data):
            expected = [str(i)]
            for stage in STAGES:
                expected.extend([LABELS[row[stage]], row[stage + '_seconds']])
            cells = [re.sub(r'<[^>]+>', '', value)
                     for value in re.findall(r'<td>(.*?)</td>', rows[i])]
            self.assertEqual(cells, expected)


if __name__ == '__main__':
    unittest.main()
