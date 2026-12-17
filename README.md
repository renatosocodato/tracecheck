# TraceCheck

**Verifying AI decisions about time in a signal band**  
Renato Socodato · 0.3.0 · Scientific AI engineering and mathematical modeling

![Two exact paths through seven observations spend 6 and 16 seconds in the closed band.](TraceCheck.svg)

A reviewer says the signal spent six seconds in a range. Did it? Holding the last observation gives **6 s**, counting only gaps with both endpoints inside gives **2 s**, and straight-line interpolation gives **4.5 s**. TraceCheck shows which intervals each rule counted. When the rule is missing, it asks for clarification.

**Start locally.** Download and extract the archive, then open [the interactive demonstration](P6/Final/TraceCheck-Final.html) in a browser. Choose **Show 16 s** to see a second path through exactly the same observations. Open **AI benchmark** to inspect any of the 320 bilingual decisions. No account or network is needed for either exhibit.

## The same instructions across two checkpoints

Qwen2.5 7B identified the measurement rule more often than 0.5B in both menu orders. **Only 26 of 320 answers were correct in both orders with 7B**, compared with four for 0.5B. A correct answer requires both the rule and the verdict, including the reason to defer.

In an earlier design a reader ignoring the text could solve 184 of 192 defined cases by choosing the duration nearest the claim. It failed all 128 requests requiring clarification or refusal. The [matched design](P6/Final/Matched.md) gives five instructions the same signal, claim and options. A numerical shortcut can recover at most one rule per block. Menu B moves all answers four places.

| Direct answer | Joint hits | Rule hits | Change pairs | Retention pairs | Decisions that should have been deferred |
|---|---:|---:|---:|---:|---:|
| Qwen 0.5B · A | 31/320 | 59/320 | 0/32 | 0/32 | 112/128 |
| Qwen 0.5B · B | 36/320 | 64/320 | 0/32 | 0/32 | 113/128 |
| Qwen 7B · A | 59/320 | 140/320 | 4/32 | 0/32 | 109/128 |
| Qwen 7B · B | 56/320 | 142/320 | 2/32 | 0/32 | 105/128 |

Each pair requires two correct answers when the rule changes. The verdict must change in one stratum and stay the same in the other. Each contains 16 families in two languages. In A, the primary comparison on change pairs was +12.50 percentage points for 7B (95% family interval 0 to 31.25). Neither checkpoint completed a retention pair. On individual items, 7B gained 8.75 points in A (2.50 to 15.00) and 6.25 in B (0.94 to 11.25). A constant letter gets 40 joint hits in each menu.

Compared with 0.5B, 7B gained 28 joint hits in A and 20 in B, with no net gain on claims requiring rejection. All 32 retention pairs required two rejections, so 0/32 tells us nothing about pairs requiring two acceptances. In a post hoc subset where 7B selected the right rule in both orders, it accepted 56 of 73 incorrect claims (30 families) and 22 of 35 correct claims (19 families) twice. It rejected none twice. Agreement alone did not establish correctness.

## E5 + Ridge · learn the rule, calculate the duration

Multilingual E5 embeds the text alone. A ridge classifier fitted on 80 instructions from eight separate families picks the rule or reason to defer. The calculator then evaluates the claim. This route uses supervised examples and no answer menu. The lexical control uses a task-specific vocabulary.

| Exact calculation after rule selection | Joint hits | Change pairs | Retention pairs | Decisions that should have been deferred |
|---|---:|---:|---:|---:|
| E5 + Ridge | 217/320 | 15/32 | 12/32 | 24/128 |
| Lexical rules | 225/320 | 9/32 | 12/32 | 4/128 |
| Qwen 7B · A | 140/320 | 12/32 | 12/32 | 109/128 |
| Qwen 7B · B | 142/320 | 11/32 | 13/32 | 105/128 |

With the same calculator, joint hits equal correct rule selections. The calculator cannot fix a wrong rule. E5 solved six more change pairs than the lexical control while getting eight fewer individual answers right. The exploratory paired difference for change pairs was +18.75 points (−6.25 to 43.75). No reader is authorized to approve a measurement automatically.

The [comparison](P6/Final/Compare.md) reuses the same 32 evaluation families. It tests one permutation and two checkpoints, with no causal isolation of model size. [Scores](P6/Final/results/comparison.json) · [E5 contrasts](P6/Final/results/ridge_pairs.json) · [Additional diagnostics](P6/Final/results/review_deltas.json).

## Earlier experiment · What did a second reader change?

One Qwen 0.5B checkpoint supplied five separate contexts per instruction. The experiment used a different numerical design and compared an initial proposal, a blind reading, self-review, neutral review and a targeted challenge. A controller can request agreement, check arithmetic or ask for one clarification.

| Decision policy | Joint answers correct / 320 |
|---|---:|
| Targeted review alone | 29 |
| First proposal + exact calculation | 59 |
| Neutral review + exact calculation | 58 |
| Targeted review + exact calculation | 60 |
| Task-specific lexical rules + exact calculation | 225 |

A joint answer needs the right rule and verdict, including the reason to defer. Adding exact calculation to the critic improved the score by **9.69 percentage points** (95% paired interval 7.19 to 12.19). With calculation held fixed, the critic gained **0.63 points** over neutral review (−2.19 to 3.44). These additional calculator controls were exploratory. The lexical rules were written with knowledge of the vocabulary.

Asking an ideal user produced 289 correct answers but required 282 questions. Only **7 of 38** unqueried cases were correct. Nineteen received decisions despite missing or unsupported rules. A random set of 282 questions would yield 289.125 correct in expectation under the same perfect replies. This result gives little reason to trust agreement as a way to ration questions.

**Rule selection alone** is a separate task. Lexical rules scored 225, E5 with ridge regression 217, the portable classifier 195, Qwen 7B 168 and Qwen 0.5B 98 out of 320. Qwen averages five option orders. The two fitted classifiers used 80 labeled calibration examples. The Qwen study includes a [post hoc completion](P6/Final/results/recovery.json) of interrupted runs. All 18 repeated winners agreed. The 320 instructions represent 32 synthetic families. Intervals use 10,000 paired family resamples. No external language benchmark was conducted.

## Can one more reading resolve the claim?

With exact readings, a closed band and a speed limit of two units per second, the example admits every duration between 3 and 16 seconds. A path can dwell on the boundary or make hidden excursions with no minimum size or acceleration constraint. Under the [stated assumptions](P6/Final/Theorem.md), a finite series of point readings cannot guarantee a smaller range. A sensor that integrates in-band time with a bounded error can. Try **Sensor design** to change the measurement.

On 20 selected public tracks, 14 of the 16 unanimous cases were zero-duration claims. Only two of five nonzero claims were unanimous. The [public intensity examples](P6/Lab/examples/ATTRIBUTION.md) illustrate a measurement issue. They do not establish biological or clinical performance.

## Replay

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

P6/Lab preserves the earlier 0.2.0 workbench and its partial results. P6/Final contains the completed comparisons. The historical lock file stays under P5 to preserve study checksums. Run `python3 figure.py` to recreate the graphic.
