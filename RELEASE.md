# TraceCheck v0.4.0 · One rule, two claims

Investigate whether a system can accept a correct duration and reject its alternative for the same signal. The [casebook](pairs/Pairs.html) places the two answers side by side after separate evaluations. The [protocol](pairs/protocol.md) specifies 16 synthetic families, 96 English and Portuguese claim pairs, two Qwen checkpoints, two option orders, two text selectors and exact arithmetic. [Replay instructions](pairs/replay.md) cover saved evidence and optional fresh inference.

Version 0.3.0 tested pairs requiring two rejections. This experiment also tests two acceptances and changes of verdict. The two studies have different tasks and denominators. The [previous experiments](P6/Final/README.md), their recorded outputs and the command-line calculator are unchanged. No model weights or new runtime dependencies are bundled.

## A shortcut that works on every pair

This limitation emerged after the protocol was fixed. Each trace makes one visit. Subtract the time of the first observation inside the band from the last one inside. That gives the lower duration. Hold exceeds it if there is an exit. In these constructed traces, linear exceeds it if a crossing contributes a partial interval. The requested rule therefore tells a reader which side to expect. Each claim can only be one of two durations. For a rule that takes the higher value, accepting anything different from the lower value suffices.

On F01 the lower duration is 59 − 29 = 30 s. Hold extends to 63 s and gives 34 s. The shortcut correctly accepts 34 and rejects 30. It would also accept **31 s**, which is false. The [executable counterexample](pairs/test_pairs.py) checks all 192 items and this out-of-design failure. The shortcut receives the rule, never the paired claim. It differs from the frozen any-gap diagnostic. No inference about which strategy a model actually used follows from this construction.

## Reading the uncertainty estimates

Both checkpoints belong to Qwen2.5. We score a single answer token with no generated reasoning. The false duration is always correct under a rival rule. The 17.1% illustration for zero successful families does not apply to 7B on A, which succeeded in one family.

A post hoc check explains a difference in the simulated bootstrap endpoints of two privileged controls. With the true label supplied, always calculating hold or always calculating linear gives four hits in 11 families and two in five. The family identities differ. For either control the exact resampling count is 32 + 2K with K binomial(16, 11/16). Its 97.5th percentile is 60/96 (62.5%). The fixed 10,000 draws give 62.5% and 64.58% respectively. The difference is Monte Carlo variation. The recorded estimates are preserved.
