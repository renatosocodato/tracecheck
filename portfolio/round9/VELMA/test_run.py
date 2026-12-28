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
        pairs = [(dict(family=f,both=a),dict(family=f,both=b)) for f,a,b in zip("ABC",[1,0,1],[0,1,1])]
        self.assertEqual(analysis.contrast(pairs),dict(n=3,gains=1,losses=1,pp=0,loo_pp=[-50,50]))

    def test_category(self):
        j = dict(truth=15,other=40,chronological=11,textual=12,old=10,shifted=1,permuted=1)
        for k in ("truth","other","chronological","textual","old"):
            self.assertEqual(analysis.classify(j,j[k]),k)
        j.update(shifted=0,chronological=10)
        self.assertEqual(analysis.classify(j,10),"chronological+old")

    def test_archive(self):
        rows = [json.loads(l) for l in (run.HERE/"raw.jsonl").read_text().splitlines()]
        self.assertEqual(len({r["uid"] for r in rows}),128)
        episodes = defaultdict(set)
        stimuli = defaultdict(set)
        for row in rows:
            family,shifted,permuted,rule = row["uid"].split("-")
            p = row["prompt"]
            times = list(map(int,re.findall(r"time (\d+)",p)))
            signal = list(map(int,re.findall(r"signal (\d+)",p)))
            lo,hi = map(int,re.search(r"Closed band: \[(\d+), (\d+)\]",p).groups())
            target = int(re.search(r"signal value (\d+)",p).group(1))
            self.assertEqual(len(set(times)),8)
            self.assertEqual(len(signal),8)
            hits = [t for t,v in zip(times,signal) if v==target]
            self.assertEqual(len(hits),2)
            self.assertEqual(hits[0]>hits[1],bool(int(permuted)))
            self.assertEqual((min(times),max(times)),(10+int(shifted),90-int(shifted)))
            self.assertEqual(times[0],min(times)+int(permuted))
            self.assertEqual(times[-1]==max(times),permuted=="0")
            data = sorted(zip(times,signal))
            occupied = [s for (t,x),(u,y) in zip(data,data[1:]) if lo<=x<=hi for s in range(t,u)]
            episodes[family].add((tuple(occupied),target,tuple(sorted(hits))))
            stimuli[family,shifted,permuted].add((tuple(times),tuple(signal)))
            self.assertIn(f"the {rule} occurrence",p)
        self.assertEqual((len(episodes),len(stimuli)),(8,32))
        for groups in (episodes,stimuli):
            self.assertTrue(all(len(v)==1 for v in groups.values()))


if __name__=="__main__":
    unittest.main()
