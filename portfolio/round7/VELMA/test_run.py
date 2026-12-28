"""Reconstruct the occupation and compare data directly in the saved prompts."""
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
        rows = {(k,3,2):v for k,v in zip("ABC",[-1,0,1])}
        self.assertEqual(analysis.estimate(rows),dict(n=3,pp=0,loo_pp=[-50,50]))

    def test_archive(self):
        rows = [json.loads(l) for l in (run.HERE/"raw.jsonl").read_text().splitlines()]
        self.assertEqual(len({r["uid"] for r in rows}),384)
        episodes = defaultdict(set)
        stimuli = defaultdict(set)
        questions = defaultdict(set)
        for row in rows:
            family,entry,count,layout,task = row["uid"].split("-")
            i,n = int(entry)-1,int(count)
            p = row["prompt"]
            times = list(map(int,re.findall(r"time (\d+)",p)))
            signal = list(map(int,re.findall(r"signal (\d+)",p)))
            lo,hi = map(int,re.search(r"Closed band: \[(\d+), (\d+)\]",p).groups())
            self.assertEqual(len(times),8)
            self.assertEqual(len(signal),8)
            self.assertEqual([j for j,v in enumerate(signal) if lo<=v<=hi],list(range(i,i+n)))
            occupied = [s for j,v in enumerate(signal[:-1]) if lo<=v<=hi
                        for s in range(times[j],times[j+1])]
            episodes[family].add((tuple(occupied),times[i+n-1],signal[i],signal[i+n-1]))
            stimuli[family,i,n].add((tuple(times),tuple(signal),lo,hi))
            questions[family,i,n,task].add((p.split("indices start at 1.")[1],len(row["input_ids"])))
            tags = re.findall(r"(time|signal) \d+",p)
            self.assertEqual(tags,["time","signal"]*8 if layout=="pairs" else ["time"]*8+["signal"]*8)
            k = i+n-1 if task.startswith("last") else i
            if task.endswith("_index"):
                self.assertIn(f"at reading index {k+1}?",p)
            if task.endswith("_amplitude"):
                self.assertEqual(signal.count(signal[k]),1)
                self.assertIn(f"at signal value {signal[k]}?",p)
        self.assertEqual((len(episodes),len(stimuli),len(questions)),(8,32,192))
        for groups in (episodes,stimuli,questions):
            self.assertTrue(all(len(v)==1 for v in groups.values()))


if __name__=="__main__":
    unittest.main()
