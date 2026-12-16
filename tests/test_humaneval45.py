"""Recompute the public 4.5 scores, paired changes and timings from the two result files."""
import csv
import hashlib
import re
import statistics
import unittest
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / 'benchmarks'
STATUS = {'pass', 'invalid', 'limit', 'assertion', 'runtime', 'timeout'}


def read(file):
    with (BENCH / file).open(encoding='utf-8-sig', newline='') as fp:
        return list(csv.DictReader(fp))


def tenth(num):
    return D(num).quantize(D('0.1'), rounding=ROUND_HALF_UP)


def signed(d):
    return f'{d:+}' if d else '0'


def markdown(values):
    return '| ' + ' | '.join(map(str, values)) + ' |'


class DualSize(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read('humaneval-45.csv')
        cls.old = read('verified-9b.csv')
        cls.md = (BENCH / 'humaneval.md').read_text(encoding='utf-8')
        cls.html = (BENCH / 'report.html').read_text(encoding='utf-8').split(
            '<section id="overview">', 1)[1].split('</section>', 1)[0]
        cls.docs = [cls.md] + [(p / 'README.md').read_text(encoding='utf-8')
                              for p in (ROOT, BENCH)]

    def test_population(self):
        names = ['task_id']
        for model in ['9B', '4B']:
            for stage in ['first', 'verified']:
                col = f'{model}_{stage}'
                names.extend([col, col + '_seconds'])
        self.assertEqual(list(self.rows[0]), names)
        self.assertEqual([x['task_id'] for x in self.rows],
                         [f'HumanEval/{i}' for i in range(164)])
        for row, ref in zip(self.rows, self.old):
            self.assertEqual(row['task_id'], ref['task_id'])
            self.assertEqual(len(row), 9)
            for k in names[1::2]:
                self.assertIn(row[k], STATUS)
                sec = row[k + '_seconds']
                self.assertRegex(sec, r'^\d+\.\d{2}$')
                self.assertGreater(D(sec), 0)
            for m in ['9B', '4B']:
                self.assertGreaterEqual(D(row[m + '_verified_seconds']),
                                        D(row[m + '_first_seconds']))
        self.assertIn(hashlib.sha256((BENCH / 'humaneval-45.csv').read_bytes()).hexdigest(),
                      self.md)

    def test_summary(self):
        hits = {}
        for label, rows, prefix in [('9B · 4.4', self.old, ''), ('9B · 4.5', self.rows, '9B_'),
                                     ('4B · 4.5', self.rows, '4B_')]:
            fields = [label]
            for stage in ['first', 'verified']:
                key = prefix + stage
                passing = {i for i, row in enumerate(rows) if row[key] == 'pass'}
                hits[key] = passing
                score = tenth(D(100) * len(passing) / 164)
                fields.append(f'{len(passing)} 题（{score}%）')
                times = sorted(D(row[key + '_seconds']) for row in rows)
                median = tenth(statistics.median(times))
                gap = signed(score - D('91.0'))
                tag = label.replace(' · ', ' ') + (' 首答' if stage == 'first' else ' 验算后')
                full = [tag, f'{len(passing)} / 164（{score}%）', median,
                        tenth(statistics.mean(times)), tenth(times[155]), gap]
                self.assertIn(markdown(full), self.md)
                self.assertIn(''.join(f'<td>{x}</td>' for x in full), self.html)
            fields.extend([f'{median} 秒', gap])
            for doc in self.docs:
                self.assertIn(markdown(fields), doc)
        for label, old, new in [
                ('9B · 4.4 验算 → 4.5 验算', 'verified', '9B_verified'),
                ('9B · 4.5 首答 → 验算', '9B_first', '9B_verified'),
                ('4B · 4.5 首答 → 验算', '4B_first', '4B_verified')]:
            a, b = hits[old], hits[new]
            gap = signed(tenth(D(100) * len(b) / 164) - D('91.0'))
            self.assertIn(markdown([label, len(b - a), len(a - b), signed(len(b) - len(a)), gap]),
                          self.md)

    def test_public_references(self):
        refs = read('humaneval-references.csv')
        self.assertEqual(len(refs), 16)
        self.assertEqual(len({(r['model'], r['version']) for r in refs}), 16)
        self.assertEqual([r['humaneval_percent'] for r in refs if r['model'] == 'GPT-4o'],
                         ['91.0', '90.2'])
        for r in refs:
            self.assertTrue(r['source'].startswith(('https://github.com/openai/simple-evals/',
                                                    'https://github.com/deepseek-ai/DeepSeek-Coder-V2/')))
            self.assertGreater(D(r['humaneval_percent']), 0)
            self.assertLessEqual(D(r['humaneval_percent']), 100)
            for doc in [self.md, self.html]:
                for item in [r['model'], r['humaneval_percent'] + '%', r['source']]:
                    self.assertIn(item, doc)
        self.assertEqual(self.html.count('class="refitem"'), len(refs))

    def test_per_task(self):
        section = self.html.split('<details class="perquestion">')[1].split('</details>')[0]
        rows = re.findall(r'<tr>(.*?)</tr>', section)[1:]
        self.assertEqual(len(rows), 164)
        labels = dict(limit='截断', runtime='异常', timeout='超时',
                      assertion='未过', invalid='格式', **{'pass': '通过'})
        for i, row in enumerate(self.rows):
            expected = [str(i)]
            for size in ['9B', '4B']:
                for stage in ['first', 'verified']:
                    key = f'{size}_{stage}'
                    expected.extend([labels[row[key]], row[key + '_seconds']])
            actual = [re.sub(r'<[^>]+>', '', value)
                      for value in re.findall(r'<td>(.*?)</td>', rows[i])]
            self.assertEqual(actual, expected)


if __name__ == '__main__':
    unittest.main()
