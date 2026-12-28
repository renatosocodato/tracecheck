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

    def test_effects(self):
        x = analysis.effects(dict(A3=-1,A4=0,B3=-1,B4=0))
        self.assertEqual((x["position"],x["identity"],x["interaction"]),(-1,0,0))
        y = analysis.effects(dict(A3=0,A4=0,B3=-1,B4=-1))
        self.assertEqual((y["position"],y["identity"],y["interaction"]),(0,1,0))

    def test_archive(self):
        rows = [json.loads(l) for l in (run.HERE/"raw.jsonl").read_text().splitlines()]
        self.assertEqual(len({r["uid"] for r in rows}),128)
        series = defaultdict(set)
        stimuli = defaultdict(set)
        targets = defaultdict(set)
        for row in rows:
            family,arm,q,word = row["uid"].split("-")
            p = row["prompt"]
            times = list(map(int,re.findall(r"time (\d+)",p)))
            signal = list(map(int,re.findall(r"signal (\d+)",p)))
            target = int(re.search(r"signal value (\d+)",p).group(1))
            self.assertEqual(len(set(times)),8)
            self.assertEqual(len(signal),8)
            hits = [t for t,v in zip(times,signal) if v==target]
            self.assertEqual(len(hits),2)
            self.assertEqual(hits[0]>hits[1],q in arm)
            positions = [i for i,v in enumerate(signal,1) if v==target]
            self.assertIn(positions,[[3,5],[4,6]])
            series[family].add(tuple(sorted(zip(times,signal))))
            stimuli[family,arm].add(p.split("What is the time")[0])
            targets[family,q].add(target)
            self.assertIn(f"the {word} occurrence",p)
        self.assertEqual((len(series),len(stimuli),len(targets)),(8,32,16))
        for groups in (series,stimuli,targets):
            self.assertTrue(all(len(v)==1 for v in groups.values()))
        for f in series:
            self.assertNotEqual(targets[f,"A"],targets[f,"B"])


if __name__=="__main__":
    unittest.main()
