"""Independent checks of the archived presentation and numeric contrasts."""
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
        rows = [dict(family=f,a=a,b=b) for f,a,b in zip("ABC",[1,0,1],[0,1,1])]
        self.assertEqual(analysis.contrast(rows,"a","b"),
                         dict(n=3,gains=1,losses=1,pp=0,loo_pp=[-50,50]))

    def test_patterns(self):
        for x,y,name in [(1,2,"correct"),(2,1,"reversed"),(1,1,"always_first"),
                         (2,2,"always_last"),(1,None,"other")]:
            self.assertEqual(analysis.classify(x,y,1,2),name)

    def test_archive(self):
        rows = [json.loads(l) for l in (run.HERE/"raw.jsonl").read_text().splitlines()]
        self.assertEqual(len({r["uid"] for r in rows}),384)
        episodes = defaultdict(set)
        stimuli = defaultdict(set)
        for row in rows:
            family,entry,cond,order,distance,rule = row["uid"].split("-")
            p = row["prompt"]
            times = list(map(int,re.findall(r"time (\d+)",p)))
            signal = list(map(int,re.findall(r"signal (\d+)",p)))
            lo,hi = map(int,re.search(r"Closed band: \[(\d+), (\d+)\]",p).groups())
            target = int(re.search(r"signal value (\d+)",p).group(1))
            self.assertEqual(len(times),8)
            self.assertEqual(len(signal),8)
            idx = int(entry)-1
            self.assertEqual([i for i,v in enumerate(signal) if v==target],
                             {"A":[idx],"B":[idx+2],"AB":[idx,idx+2]}[cond])
            occupied = [s for j,v in enumerate(signal[:-1]) if lo<=v<=hi
                        for s in range(times[j],times[j+1])]
            episodes[family].add((tuple(occupied),target))
            stimuli[family,entry,cond].add((tuple(times),tuple(signal)))
            self.assertIn(f"the {rule} occurrence",p)
            fields = ["time","signal"] if order=="time_first" else ["signal","time"]
            fields.insert(1 if distance=="far" else 2,"sample status valid")
            self.assertEqual(re.findall(r"\b(time|signal|sample status valid)\b",
                             p.split("seconds): ")[1].split(". Closed")[0]),fields*8)
        self.assertEqual((len(episodes),len(stimuli)),(8,48))
        for groups in (episodes,stimuli):
            self.assertTrue(all(len(v)==1 for v in groups.values()))


if __name__=="__main__":
    unittest.main()
