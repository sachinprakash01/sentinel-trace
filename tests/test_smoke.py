import unittest
from sentinel.feed import generate
from sentinel.agent import analyse, triage
class Smoke(unittest.TestCase):
    def test_schema_and_queue(self):
        vs = [analyse(i) for i in generate(60, seed=1)]
        for v in vs: self.assertIn(v.verdict, {"FAKE", "AUTHENTIC", "UNCERTAIN"}); self.assertTrue(0 <= v.p_fake <= 1)
        q = triage(vs); self.assertEqual([x.priority for x in q], sorted([x.priority for x in q], reverse=True))
    def test_planner_not_costlier_than_baseline(self):
        items = generate(100, seed=2)
        self.assertLessEqual(sum(analyse(i).cost for i in items), sum(analyse(i, "baseline").cost for i in items))
if __name__ == "__main__": unittest.main()
