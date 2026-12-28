"""Offline unit tests and independent checks of archived prompts."""
import json
import re
import unittest
from collections import defaultdict

import run
import analysis


class Checks(unittest.TestCase):
    def test_parser(self):
        self.assertEqual(run.parse(" 42\n","eog"), (42,"integer"))
        for raw in ("42 s", "42.0", "4 2", "", "-42"):
            self.assertIsNone(run.parse(raw,"eog")[0])
        self.assertIsNone(run.parse("42","limit")[0])

    def test_pairs(self):
        a = {"A-1":True,"B-1":False,"C-1":True}
        b = {"A-1":False,"B-1":True,"C-1":True}
        self.assertEqual(analysis.paired(a,b),
                         dict(n=3,gained=1,lost=1,delta_pp=0,loo_pp=[-50,50]))

    def test_tokens(self):
        items = [dict(source="s",task="entry",arm=a) for a in run.ARMS]
        ids = [[0,0,0],[1,0,1],[2,0,3]]
        run.check_tokens(items,ids)
        for bad in ([2,3,0],[2,0,2],[2,0,3,4]):
            with self.assertRaises(AssertionError):
                run.check_tokens(items,ids[:2]+[bad])

    def test_archive(self):
        rows = [json.loads(l) for l in (run.HERE/"raw.jsonl").read_text().splitlines()]
        self.assertEqual(len(rows),320)
        self.assertEqual(len({r["uid"] for r in rows}),320)
        groups = defaultdict(set)
        tokens = defaultdict(set)
        for r in rows:
            key,arm,task = r["uid"].rsplit("-",2)
            p = r["prompt"]
            labels = re.findall(r"(normal|marked|entry|exit) (\d+)",p)
            self.assertEqual(len(labels),6)
            tags = ["normal"]*6
            if arm == "explicit":
                tags[1],tags[4] = "entry","exit"
            if arm == "marked":
                tags[1],tags[4] = "marked","marked"
            self.assertEqual([x for x,t in labels], tags)
            groups[key].add(re.sub(r"(entry|exit|marked) (?=\d)", "normal ",p.rsplit("\n",3)[0]))
            tokens[key,task].add(len(r["input_ids"]))
            if task == "subtraction":
                self.assertIn(f"What is {labels[4][1]} minus {labels[1][1]}?",p)
        self.assertEqual(len(groups),32)
        self.assertTrue(all(len(v)==1 for v in groups.values()))
        self.assertTrue(all(len(v)==1 for v in tokens.values()))


if __name__ == "__main__":
    unittest.main()
