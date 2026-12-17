# TraceCheck 0.3.0 · Verifying AI decisions about time in a signal band

Can a second AI reader spot a measurement error? TraceCheck lets you inspect the proposed rule, replay the calculation and construct a counterexample through the same observations.

## Matched instructions

Qwen2.5 7B identified more rules than 0.5B on identical inputs. With the original option order it recovered both joint answers in 4 of 32 pairs requiring a change of verdict and none of 32 requiring retention. Shifting every answer four places changed 209 of its 320 decisions. Only 26 answers were correct in both orders.

Compared with 0.5B, 7B gained 28 joint hits in A and 20 in B, with no net gain on claims requiring rejection. All 32 retention pairs required two rejections, so 0/32 tells us nothing about pairs requiring two acceptances. In a post hoc subset where 7B selected the right rule in both orders, it accepted 56 of 73 incorrect claims (30 families) and 22 of 35 correct claims (19 families) twice. It rejected none twice. Agreement alone did not establish correctness.

A supervised alternative uses multilingual E5 and ridge regression to choose the rule, then calculates the verdict exactly. It recovered 217 rules out of 320, compared with 225 for task-specific lexical rules. E5 completed 15 change pairs and the lexical approach completed nine. Each completed 12 retention pairs. These exploratory results use 32 synthetic families and do not establish superiority on new instructions.

## Highlights

- Explore 53 exact trajectories through the same seven samples, then compare point sampling with an ideal duration sensor.
- Inspect 320 English and Portuguese instructions and 1,600 recorded calls across five roles, plus 704 matched and repeat calls per checkpoint. Review corrections, regressions, deferrals, tokens and latency.
- Compare two scalar transfer problems against nine separately authored synthetic cases.
- Replay the earlier workbench and the completed comparisons with one command.

In the earlier study, with exact calculation, targeted and neutral review scored 60 and 58 out of 320 joint decisions. The paired difference was +0.63 percentage points (95% interval −2.19 to +3.44). The task-specific lexical baseline plus calculation scored 225. No advantage of targeted review was established.

## Getting started

Extract the ZIP and open P6/Final/TraceCheck-Final.html locally. For full replay, follow README.md. Pretrained model weights are excluded. The 0.2.0 workbench is retained for comparison. The new exhibit and the JSON command line use the 0.3.0 distribution. The historical pip package remains at 0.2.0.

## Scope

All language families are synthetic. Public intensity tracks illustrate numerical conventions. Prior runs were completed post hoc while preserving the original journals. The test cases supplied by a model reviewer are not an independent field study. This software is intended for research and education.
