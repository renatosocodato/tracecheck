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

    def test_position(self):
        t = [10,11,14,18,23,29,30,90]
        for unit,value,expected in [("time",18,4),("time",4,None),("index",4,4),
                                    ("index",9,None),("time",None,None),("index",None,None)]:
            self.assertEqual(analysis.decode(dict(unit=unit,times=t),value),expected)

    def test_contrast(self):
        rows = [dict(family=f,d=d) for f,d in zip("ABC",[-1,0,1])]
        self.assertEqual(analysis.contrast(rows,"d"),dict(n=3,delta_pp=0,loo_pp=[-50,50]))

    def test_archive(self):
        rows = [json.loads(l) for l in (run.HERE/"raw.jsonl").read_text().splitlines()]
        self.assertEqual(len({r["uid"] for r in rows}),384)
        episodes = defaultdict(set)
        prompts = defaultdict(set)
        for row in rows:
            family,side,last,kind,event,unit = row["uid"].split("-")
            p = row["prompt"]
            times = list(map(int,re.findall(r"normal (\d+)",p)))
            signal,(lo,hi) = map(json.loads,re.findall(r"\[[\d, ]+\]",p))
            occupied = [s for i,v in enumerate(signal[:-1]) if lo <= v <= hi
                        for s in range(times[i],times[i+1])]
            self.assertEqual(occupied,list(range(times[int(last)-3],times[int(last)])))
            self.assertEqual(signal[int(last)-3] in (lo,hi),kind=="boundary")
            episodes[family,side].add(tuple(occupied))
            prompts[family,side,last,kind].add(p.split("\nAt what")[0])
            self.assertIn("reading index" if unit=="index" else "time in seconds",p)
            self.assertIn("first enter" if event=="entry" else "first exit",p)
        self.assertEqual(len(episodes),16)
        self.assertEqual(len(prompts),96)
        self.assertTrue(all(len(v)==1 for v in episodes.values()))
        self.assertTrue(all(len(v)==1 for v in prompts.values()))


if __name__=="__main__":
    unittest.main()
