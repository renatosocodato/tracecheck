"""Generate development graphics from the published tables, without inference."""
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent/"plans"))
sys.path.insert(0, str(ROOT/"pilot"))
from figures import Chart, TEAL, INK, ORANGE
from margins import compare


def save(chart, name):
    (ROOT/name/"result.svg").write_text("\n".join(chart.parts+["</svg>", ""]),encoding="utf-8")


def table(path):
    with (ROOT/path).open() as f:
        return list(csv.DictReader(f))


def limen():
    c = Chart("LIMEN", "A posição da grelha muda a ordenação das políticas",
              "1 024 configurações por origem  ·  Em ambas, uma dupla fixa atinge os dois ótimos em cada caso.")
    for i, prefix in enumerate(["","shifted_"]):
        rows = table("LIMEN/"+prefix+"cases.csv")
        assert len(rows)==1024 and all(int(r["fixed_joint"]) for r in rows)
        label = ("0 s","0,5 s")[i]
        c.bar(122+46*i,"Inversão   ·   "+label, sum(int(r["inversion"]) for r in rows),1024,TEAL)
        c.bar(244+46*i,"Desempate   ·   "+label,
              sum(r["M_at_W"] != r["M_worst_at_W"] for r in rows),1024,ORANGE)
    save(c,"LIMEN")


def sieve():
    rows = table("SIEVE/summary.csv")
    c = Chart("SIEVE", "Séries decididas sem calcular a interpolação",
              "1 200 sinais sintéticos por tolerância  ·  As quatro medições reutilizam os mesmos sinais.")
    for j,tau in enumerate("0248"):
        subset = [r for r in rows if r["tau"]==tau and r["cadence"]!="fixed"]
        assert sum(int(r["total"]) for r in subset)==1200
        c.bar(125+j*56, "Tolerância "+tau, 1200-sum(int(r["refine"]) for r in subset),
              1200,TEAL if tau=="4" else INK)
    save(c,"SIEVE")


def velma():
    c = Chart("VELMA", "Pares completos nas duas séries de cada família",
              "32 famílias  ·  Dois valores por série  ·  Regra de retenção fornecida  ·  Métodos determinísticos.")
    rows = json.loads((ROOT/"VELMA/summary.json").read_text())["inversion"]["hold"]
    for i,(label,key) in enumerate([("Atalho original","shortcut"),("Rejeitar L + 1","reject_plus_one"),
                                     ("Classes de saída","bucket"),("Cálculo exato","exact")]):
        c.bar(125+i*56,label,rows[key]["pairs"],64,TEAL if key=="exact" else INK)
    save(c,"VELMA")


def pilot():
    data = compare()
    c = Chart("VELMA    /    QWEN 7B", "A resposta foi negativa em todos os pares",
              "Logit de aceitação menos logit de rejeição  ·  16 pares por ordem  ·  Mesmas oito famílias.")
    for i, order in enumerate("01"):
        pairs = data["original","trace","0",order]
        x = 70+i*431
        c.text(x,108,"Verdadeiro em "+("A" if i==0 else "B"),18,bold=True)
        for j,key in enumerate(sorted(pairs)):
            scores = pairs[key]
            xx = x+20*j
            for truth, color in [(False,ORANGE),(True,TEAL)]:
                y = 132-6*scores[truth]
                assert 132 <= y <= 309
                c.parts.append(f'<circle cx="{xx+(4 if truth else -4)}" cy="{y:.2f}" r="3.6" fill="{color}"/>')
        for v in (0,-10,-20):
            y = 132-6*v
            c.text(x-13,y+4,v,14,align="end")
            c.parts.append(f'<path d="M{x-8} {y}h320" stroke="{INK}" stroke-opacity=".22"/>')
        for j in range(8):
            c.text(x+10+40*j,311,f"D{j+1:02d}",13,align="middle")
    c.text(32,340,"●  Alegação falsa",16,ORANGE,True)
    c.text(216,340,"●  Alegação verdadeira",16,TEAL,True)
    c.text(525,340,"Duas séries irmãs por família",16)
    save(c,"pilot")


if __name__ == "__main__":
    limen()
    sieve()
    velma()
    pilot()
