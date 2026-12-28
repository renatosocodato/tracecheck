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
        self.assertEqual(analysis.estimate({("A",0):1,("B",0):-1,("C",0):0}),
                         dict(n=3,pp=0,loo_pp=[-50,50]))

    def test_category(self):
        for x,y,name in [(1,2,"correct"),(2,1,"reversed"),(1,1,"early_twice"),
                         (2,2,"late_twice"),(None,1,"outside")]:
            self.assertEqual(analysis.classify(x,y,1,2),name)

    def test_archive(self):
        rows = [json.loads(l) for l in (run.HERE/"raw.jsonl").read_text().splitlines()]
        self.assertEqual(len({r["uid"] for r in rows}),128)
        episodes = defaultdict(set)
        stimuli = defaultdict(set)
        for row in rows:
            family,shifted,arm,word = row["uid"].split("-")
            p = row["prompt"]
            times = list(map(int,re.findall(r"time (\d+)",p)))
            signal = list(map(int,re.findall(r"signal (\d+)",p)))
            lo,hi = map(int,re.search(r"Closed band: \[(\d+), (\d+)\]",p).groups())
            target = int(re.search(r"signal value (\d+)",p).group(1))
            self.assertEqual(len(set(times)),8)
            self.assertEqual(len(signal),8)
            hits = [t for t,v in zip(times,signal) if v==target]
            self.assertEqual(len(hits),2)
            self.assertEqual(hits[0]>hits[1],"T" in arm)
            self.assertEqual((min(times),max(times)),(10+int(shifted),90-int(shifted)))
            data = sorted(zip(times,signal))
            diff = {i for i,t in enumerate(times) if t!=data[i][0]}
            expected = {0,1,6,7} if "E" in arm else set()
            if "T" in arm:
                expected.update(i for i,v in enumerate(signal) if v==target)
            self.assertEqual(diff,expected)
            occupied = [s for (t,x),(u,y) in zip(data,data[1:]) if lo<=x<=hi for s in range(t,u)]
            episodes[family].add((tuple(occupied),target,tuple(sorted(hits))))
            stimuli[family,shifted].add(tuple(data))
            self.assertIn(f"the {word} occurrence",p)
        self.assertEqual((len(episodes),len(stimuli)),(8,16))
        for groups in (episodes,stimuli):
            self.assertTrue(all(len(v)==1 for v in groups.values()))


if __name__=="__main__":
    unittest.main()
