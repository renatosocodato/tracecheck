"""Standard library checks for the archived development experiment."""
import unittest
import json
import re
from collections import defaultdict
import run
import analysis


class Checks(unittest.TestCase):
    def test_parser(self):
        self.assertEqual(run.parse(" 42\n","eog"), (42,"integer"))
        for raw in ("42 s","42.0","4 2","","-42"):
            self.assertIsNone(run.parse(raw,"eog")[0])
        self.assertIsNone(run.parse("42","limit")[0])

    def test_contrast(self):
        pairs = [(dict(family=f,correct=a),dict(family=f,correct=b))
                 for f,a,b in zip("ABC",[1,0,1],[0,1,1])]
        self.assertEqual(analysis.contrast(pairs),dict(n=3,gains=1,losses=1,pp=0,loo_pp=[-50,50]))

    def test_archive(self):
        rows = [json.loads(l) for l in (run.HERE/"raw.jsonl").read_text().splitlines()]
        self.assertEqual(len({r["uid"] for r in rows}),384)
        episodes = defaultdict(set)
        prompts = defaultdict(set)
        tlast = defaultdict(set)
        for row in rows:
            family,last,advance,inside,task = row["uid"].split("-")
            p = row["prompt"]
            times = list(map(int,re.findall(r"normal (\d+)",p)))
            signal,(lo,hi) = map(json.loads,re.findall(r"\[[\d, ]+\]",p))
            occupied = [s for i,v in enumerate(signal[:-1]) if lo <= v <= hi
                        for s in range(times[i],times[i+1])]
            j = int(last)-1
            self.assertEqual(occupied,list(range(times[j-2],times[j+1])))
            self.assertEqual(signal[j] in (lo,hi),inside=="0")
            episodes[family].add(tuple(occupied))
            tlast[family].add(times[j]+int(advance))
            prompts[family,last,advance,inside].add(p.split("indices start at 1.")[0])
            k = j if task.startswith("last") else j-2
            if task.endswith("_index"):
                self.assertIn(f"at reading index {k+1}?",p)
            if task.endswith("_amplitude"):
                self.assertEqual(signal.count(signal[k]),1)
                self.assertIn(f"at signal value {signal[k]}?",p)
        self.assertEqual(len(episodes),8)
        self.assertEqual(len(prompts),64)
        for groups in (episodes,prompts,tlast):
            self.assertTrue(all(len(v)==1 for v in groups.values()))


if __name__=="__main__":
    unittest.main()
