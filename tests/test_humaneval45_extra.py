"""Verify the supplementary checkpoint evaluation separately from regular full runs."""
import csv
import statistics
import unittest
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "benchmarks"


def rows(file):
    with (BENCH / file).open(encoding="utf-8", newline="") as fp:
        return list(csv.DictReader(fp))


def tenth(value):
    return D(value).quantize(D(".1"), rounding=ROUND_HALF_UP)


class Continuation(unittest.TestCase):
    def test_supplement(self):
        main = rows("humaneval-45.csv")
        more = rows("humaneval-45-extra.csv")
        self.assertEqual(list(more[0]), ["task_id", "extended", "extra_seconds", "cumulative_seconds"])
        self.assertEqual(len(main), 164)
        self.assertEqual([r["task_id"] for r in more], [r["task_id"] for r in main])
        before, after = set(), set()
        times = []
        extra = []
        for i, (a, b) in enumerate(zip(main, more)):
            self.assertIn(b["extended"], {"pass", "assertion", "limit", "timeout", "runtime", "invalid"})
            self.assertEqual(len(b), 4)
            if a["9B_verified"] == "pass":
                before.add(i)
            if b["extended"] == "pass":
                after.add(i)
            times.append(D(b["cumulative_seconds"]))
            extra.append(D(b["extra_seconds"]))
            self.assertGreaterEqual(extra[-1], 0)
            if not extra[-1]:
                self.assertEqual(a["9B_verified"], b["extended"])
            diff = times[-1] - extra[-1] - D(a["9B_verified_seconds"])
            self.assertLessEqual(abs(diff), D(".01"))
        self.assertEqual(sum(x > 0 for x in extra), 22)
        label = (f"9B 追加复核后通过 {len(after)}/164 题（{tenth(D(100) * len(after) / 164)}%）。"
                 f"与 4.5 原结果相比，改对 {len(after-before)} 题，改错 {len(before-after)} 题。")
        costs = (f"共追加 {tenth(sum(extra) / 60)} 分钟，累计每题中位数 {tenth(statistics.median(times))} 秒，"
                 f"平均 {tenth(statistics.mean(times))} 秒，P95 {tenth(sorted(times)[155])} 秒。")
        for doc in [ROOT / "README.md", BENCH / "README.md", BENCH / "humaneval.md", BENCH / "report.html"]:
            s = doc.read_text(encoding="utf-8")
            self.assertIn(label, s)
            self.assertIn("humaneval-45-extra.csv", s)
            if doc.name != "README.md":
                self.assertIn(costs, s)
                self.assertIn("未从头重新计时", s)


if __name__ == "__main__":
    unittest.main()
