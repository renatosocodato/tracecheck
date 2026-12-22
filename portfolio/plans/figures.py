"""Draw the five starting observations. Run with CPython 3.12 and -B."""
import json
import sys
from fractions import Fraction
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "P6" / x) for x in ("Final", "Lab")]
from frontier import identify
from frontier.witness import challenge

INK, TEAL, ORANGE, LIGHT = "#183048", "#00746e", "#b74721", "#e7eef1"


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class Chart:
    def __init__(self, name, title, caption):
        self.name = name
        self.parts = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="390" viewBox="0 0 900 390">',
            f'<title>{escape(title)}</title><desc>{escape(caption)}</desc>',
            '<rect width="900" height="390" fill="white"/>',
        ]
        self.text(32, 34, name + "    /    TRACECHECK", 15, TEAL, True)
        self.text(32, 72, title, 26, bold=True)
        self.text(32, 365, caption, 16)

    def text(self, x, y, value, size=17, color=INK, bold=False, align="start"):
        self.parts.append(f'<text x="{x}" y="{y}" text-anchor="{align}" fill="{color}" '
                          f'font-family="Arial, sans-serif" font-size="{size}" '
                          f'font-weight="{700 if bold else 400}">{escape(str(value))}</text>')

    def bar(self, y, label, n, total, color, suffix=""):
        self.text(32, y, label)
        for width, fill in [(430, LIGHT), (430*n/total, color)]:
            self.parts.append(f'<rect x="260" y="{y-15}" width="{width:.3f}" height="16" fill="{fill}"/>')
        self.text(710, y, str(n).replace(".", ",") + f"/{total}" + suffix, bold=True)

    def save(self):
        out = HERE / "figures" / (self.name + ".svg")
        out.parent.mkdir(exist_ok=True)
        out.write_text("\n".join(self.parts + ["</svg>", ""]), encoding="utf-8")


def models():
    m = read("pairs/scores.json")["methods"]
    c = Chart("VELMA", "Pares corretos antes e depois do cálculo exato",
              "Qwen2.5 7B  ·  16 famílias  ·  A e B usam as mesmas afirmações em duas ordens de resposta.")
    for i, menu in enumerate("AB"):
        key = "large" + menu
        c.bar(130 + i*118, menu + "   Direto", m[key]["pairs"], 96, INK)
        c.bar(176 + i*118, menu + "   Regra + cálculo", m[key+"_exact"]["pairs"], 96, TEAL)
    c.save()
    c = Chart("TESSA", "A vantagem muda de sentido entre regras",
              "Pares corretos com execução exata  ·  Abstenções contam como erros  ·  Mesmas 16 famílias.")
    for i, (rule, label) in enumerate([("hold", "Manter"), ("span", "Extremos"), ("linear", "Linear")]):
        for j, (key, method, color) in enumerate([("e5", "E5 + ridge", TEAL), ("lexical", "Lexical", INK)]):
            c.bar(114+i*82+j*34, label+"   ·   "+method, *m[key]["by_rule"][rule], color)
    c.save()


def paths():
    req = read("P6/Final/examples/duration.json")
    record = req["record"]
    witnesses = challenge(record, req["speed"])["witnesses"]
    c = Chart("LIMEN", "As mesmas sete leituras admitem duas durações distintas",
              "Faixa fechada [3, 6]  ·  Velocidade máxima de 2 unidades/s  ·  Trajetórias sintéticas admissíveis.")
    t = record["trace"]
    for i, k in enumerate(["support", "refute"]):
        w = witnesses[k]
        color = [TEAL, ORANGE][i]
        left = 64 + 434*i
        c.text(left, 107, w["duration"]+" s na faixa", 18, color, True)

        def xy(a, b):
            return left+(float(Fraction(a))-1)*18, 310-float(Fraction(b))*20

        c.parts.append(f'<rect x="{left}" y="190" width="342" height="60" fill="{LIGHT}"/>')
        points = " ".join(f"{x:g},{y:g}" for x, y in (xy(*p) for p in w["path"]))
        c.parts.append(f'<polyline points="{points}" stroke="{color}" stroke-width="3" fill="none"/>')
        for a,b in zip(t["time"],t["signal"],strict=True):
            x,y = xy(a,b)
            c.parts.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{INK}"/>')
            c.text(x, 318, a, 15, align="middle")
        for b in t["band"]:
            c.text(left-22, xy(1,b)[1]+5, b, 15)
        c.text(left+171, 339, "Tempo (s)", 15, align="middle")
    c.save()


def decisions():
    rows = read("P6/Lab/examples/tracks.json")
    groups = [[], []]
    for row in rows:
        rec = row["record"]
        groups[int(Fraction(rec["claim"]["value"]) != 0)].append(identify(rec)["decision"])
    c = Chart("SIEVE", "Apoio unânime das três regras por duração alegada",
              "Exemplos públicos adaptados  ·  20 afirmações avaliáveis  ·  Contagem descritiva por afirmação.")
    for i, label in enumerate(["Zero", "Diferente de zero"]):
        group = groups[i]
        c.bar(140+i*65, label, group.count("all-supported"), len(group), [TEAL, ORANGE][i])
    c.bar(294, "Conjunto", sum(g.count("all-supported") for g in groups), len(rows), INK)
    c.save()
    rows = read("P6/Final/results/decisions.json")
    n = len(rows)
    asked = [r for r in rows if r["question"]]
    rest = [r for r in rows if not r["question"]]
    prior = sum(r["correct"]["verified"] for r in rows)
    expected = len(asked) + len(rest)*prior/n
    assert expected == read("P6/Final/results/controls.json")["random_expected"]
    c = Chart("CIRCE", "O que sobra depois de 282 respostas ideais?",
              "320 pedidos  ·  A referência aleatória tem o mesmo orçamento e a mesma resposta perfeita.")
    for y, label, subset, color in [(133,"Com consulta",asked,TEAL), (187,"Sem consulta",rest,ORANGE)]:
        c.bar(y, label, sum(r["correct"]["active"] for r in subset), len(subset), color)
    c.bar(261, "Acertos totais", sum(r["correct"]["active"] for r in rows), n, INK)
    c.bar(310, "Ao acaso (esperança)", expected, n, INK)
    c.save()


if __name__ == "__main__":
    models()
    paths()
    decisions()
