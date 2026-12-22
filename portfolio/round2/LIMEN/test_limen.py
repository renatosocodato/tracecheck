"""Independent replay of the sensitivity witness, without importing either solver."""
import csv
import json
import unittest
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


class TestLimen(unittest.TestCase):
    def test_domain(self):
        with (HERE/'cases.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len({(r['times'],r['nodes'],r['origin'],r['catalog']) for r in rows}),53248)
        self.assertTrue(all(r['fixed']==r['adaptive'] for r in rows))
        self.assertEqual(sum(int(r['local'])>0 for r in rows),24)
        with (HERE/'sensitivity.csv').open() as stream:
            gains = [r for r in csv.DictReader(stream) if int(r['gain'])]
        self.assertEqual(len(gains),40)
        self.assertEqual(len({r['thresholds'] for r in gains}),20)

    def test_witness(self):
        ex = json.loads((HERE/'certificates.json').read_text())['sensitivity']
        self.assertEqual(ex['times'],[1,4,2])
        self.assertEqual(ex['nodes'],[3]*4)
        self.assertEqual(ex['origin'],0.5)
        self.assertEqual(ex['catalog'],['C','AB','BC'])
        # Quarter-second mesh includes all half-second extrema. For each
        # observable, test closed cell membership by direct comparison.
        obs = {x:{} for x in ex['catalog']}
        for a,b,c in product(range(5),range(17),range(9)):
            values = {'C':c,'AB':a+b,'BC':b+c}
            answers = {x:[i for i in range(-1,6) if 4*i+2<=v<=4*i+6]
                       for x,v in values.items()}
            for x in obs:
                for i in answers[x]:
                    for y in obs.keys()-{x}:
                        for j in answers[y]:
                            obs[x].setdefault(i,{}).setdefault(y,{}).setdefault(j,set()).add((a+b+c)/4)
        def cost(values):
            return sum(len({v>=t for v in values})==2 for t in ex['thresholds'])
        for x,rows in obs.items():
            alternatives = sorted(set(obs)-{x})
            costs = {i:{y:max(map(cost,answers.values())) for y,answers in row.items()}
                     for i,row in rows.items()}
            tree = min(max(costs[i][y] for i,y in zip(rows,policy))
                       for policy in product(alternatives,repeat=len(rows)))
            fixed = min(max(row[y] for row in costs.values()) for y in alternatives)
            self.assertEqual([tree,fixed], ex['roots'][x])
            self.assertEqual({str(i):row for i,row in costs.items()},ex['costs'][x])
        self.assertEqual(min(v[0] for v in ex['roots'].values()),1)
        self.assertEqual(min(v[1] for v in ex['roots'].values()),2)
        for b in ex['branches']+ex['fixed_worst']:
            values=obs[b['x']][b['i']][b['y']][b['j']]
            self.assertEqual((min(values),max(values),cost(values)),(b['L'],b['U'],b['M']))


if __name__ == '__main__':
    unittest.main()
