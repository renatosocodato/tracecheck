# TraceCheck

**Can an AI reviewer tell a correct duration from a wrong one?**  
Renato Socodato · v0.4.0 · Scientific AI engineering and mathematical modeling

In the first trace, a signal enters a closed band at 29 s. Its last sample inside is at 59 s. The next reading is outside at 63 s. Carry each reading forward and the visit lasts **34 s**. Count only gaps with both ends inside and it lasts **30 s**.

Asked in English to carry readings forward, Qwen2.5 7B selected the right rule and accepted **both** numbers in both option orders. We presented each claim separately.

[Explore all 96 pairs offline](pairs/Pairs.html) · [Resultados em português](pairs/Resultados.md) · [Protocol](pairs/protocol.md) · [Scores](pairs/scores.json)

## Keep the selected rule. Recalculate the verdict.

On menu A the 7B checkpoint got **1 of 96 pairs** right. Replacing only the verdict with exact calculation took that to **71 of 96**. The calculator cannot rescue a wrong rule. It also exposes a risk when the instruction is misread. The resulting system still accepted 15 of 96 false claims.

| Method | Correct pairs / 96 | True accepted / 96 | False accepted / 96 | Deferrals / 192 |
|---|---:|---:|---:|---:|
| Qwen 0.5B · A | 0 | 52 | 52 | 8 |
| Qwen 0.5B · B | 0 | 55 | 53 | 10 |
| Qwen 7B · A | 1 | 75 | 76 | 0 |
| Qwen 7B · B | 0 | 82 | 83 | 0 |
| 0.5B · A + exact | 22 | 45 | 44 | 8 |
| 0.5B · B + exact | 35 | 55 | 30 | 10 |
| 7B · A + exact | 71 | 81 | 15 | 0 |
| 7B · B + exact | 66 | 76 | 20 | 0 |
| E5 + Ridge + exact | 63 | 72 | 11 | 26 |
| Lexical + exact | 64 | 65 | 0 | 62 |

A pair requires the right rule and verdict twice. Acceptance columns count every acceptance regardless of rule. Every instruction here specifies a rule, so deferrals count as errors. E5 + Ridge uses 80 earlier labeled examples. Both text selectors see the instruction alone. Qwen sees the full item. The lexical control deferred more often and accepted no false claim in this set. E5 recovered more span pairs (26 vs 18 of 32) and fewer hold pairs (14 vs 20). Its overall difference from lexical was −1.04 percentage points (95% family bootstrap range −16.67 to +15.63).

## What changes with the menu?

The primary direct 7B minus 0.5B contrast was +1.04 percentage points on A (95% family bootstrap range 0 to +3.13). Removing one family at a time gave 0 to +1.11. The sole success was F16, English, span. Rotating the options by four places erased it. The selected answer changed on 91/192 items for 7B and 169/192 for 0.5B. Each checkpoint reproduced the logits on its 16 identical repeats.

In [57 pairs](pairs/conditional.json) 7B chose the correct rule on both claims in both orders. It accepted both claims in both orders on 46 of them. This selected subset describes behavior after successful rule recognition. It cannot isolate arithmetic errors from how the model uses the answer options.

Holding the number fixed and changing the rule asks another question. On menu A, direct 7B completed 14/32 double acceptances, 0/32 double rejections and 4/128 verdict changes. On B these counts were 16, 0 and 6. The earlier [0.3.0 comparison](P6/Final/Compare.md) had only double rejections among its unchanged verdicts. Its 320 decisions, including deferrals, remain separate.

## Where the test stops

The 16 designed families each contribute three rules in two languages. Uncertainty resamples whole families. Zero successes across 16 families gives a degenerate bootstrap. Under hypothetical independent, identically sampled families the one-sided 95% upper bound for any success within a family would be 17.1%. These families are constructed.

A [shortcut](RELEASE.md) can solve every pair given the rule without calculating the higher duration. These results measure discrimination on the supplied claims. They cannot establish internal arithmetic, general safety or the actual trajectory between samples. The [interactive sampling exhibit](P6/Final/TraceCheck-Final.html) shows how two paths through the same observations spend different times in a band.

## Replay

Download and extract the archive to open the HTML exhibits locally. [Optional model reruns](pairs/replay.md) use separate environments.


For a single calculation use CPython 3.12 from the repository root on macOS or Linux.

```sh
PYTHONPATH=P6/Final:P6/Lab python3 -m frontier < P6/Final/examples/duration.json
```

For the full check install the two pinned packages into a clean environment. Once installed, verification runs offline, in a temporary directory, using recorded scores. The original measurements of runtime are retained. The check compares regenerated files byte for byte and can expose platform-dependent differences.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-replay.txt
.venv/bin/python verify.py
```

[Technical guide](P6/Final/README.md) · [Experimental design](P6/Final/experiment.md) · [Results in Portuguese](P6/Final/Resultados.md) · [Release notes](RELEASE.md) · [Attribution](NOTICE.md)

P6/Lab preserves the earlier 0.2.0 workbench and its partial results. P6/Final contains the completed comparisons. The historical lock file stays under P5 to preserve study checksums. Run `python3 figure.py` to recreate the [earlier graphic](TraceCheck.svg).
