"""Standard library tests independent of model and raw outputs."""
import unittest
import run
import analysis


class Checks(unittest.TestCase):
    def test_parser(self):
        self.assertEqual(run.parse(" 42\n", "eog"), (42, "integer"))
        for raw in ("42 s", "42.0", "4 2", "", "-42"):
            self.assertIsNone(run.parse(raw, "eog")[0])
        self.assertIsNone(run.parse("42", "limit")[0])

    def test_matching(self):
        jobs = [dict(source="s", arm=a) for a in run.MARKS]
        ids = [[int(i in m) for i in range(1, 7)] for m in run.MARKS.values()]
        self.assertEqual(run.check_tokens(jobs, ids)["s-target"], [2, 5])
        ids[2][4] = 9
        with self.assertRaises((AssertionError, ValueError)):
            run.check_tokens(jobs, ids)
        ids[2].append(0)
        with self.assertRaises(AssertionError):
            run.check_tokens(jobs, ids)

    def test_paired(self):
        hit = dict(correct=True, error_s=0)
        miss = dict(correct=False, error_s=-10)
        invalid = dict(correct=False, error_s=None)
        blocks = [dict(target=hit, early=miss, late=hit),
                  dict(target=invalid, early=hit, late=hit)]
        contrast = analysis.contrast(blocks, ["early", "late"])
        self.assertEqual(contrast, dict(delta_pp=-25, gains=.5, losses=1,
                                        common=1, delta_mae_s=-5))


if __name__ == "__main__":
    unittest.main()
