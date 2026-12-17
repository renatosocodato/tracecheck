# TraceCheck 0.3.0 • Evidence for scientific AI decisions

Renato Socodato | Scientific AI verification | English and Portuguese experiments

[Open the interactive exhibit](TraceCheck-Final.html) · [Results in Portuguese](Resultados.md) · [Sampling proof](Theorem.md) · [Experiment design](experiment.md) · [Prior workbench](../Lab/TraceCheck-Lab.html)

**Can an AI reviewer decide whether a signal spent six seconds inside a band?** A rule for interpreting the instruction, a mathematical check of the calculation and a model of what happens between readings answer three different questions. This demonstration lets you change one at a time.

## Two-minute tour

1. **Evidence**. Read the three durations. Switch between 6 and 16 seconds and inspect the knots. Both paths interpolate every observation. The slider replays 53 exact constructions in quarter-second steps.
2. **Sensor design**. At 7.5 seconds the one-step uniform scenario gives a mean reduction of 2.4 seconds. A feasible reading still leaves the entire uncertainty interval. Change the error of an ideal duration sensor and observe when a guarantee disappears.
3. **Transfer**. Inspect the feasible range for exponential decay or a missing measurement. Case 5 has incompatible data. The numerical tolerance applies to the synthetic checks only.
4. **AI benchmark**. Select any of 320 instructions. Trace the first decision through self-review, a neutral message, a targeted challenge, arithmetic verification and an ideal user reply.

The exhibit embeds the recorded results. The command line solves new JSON requests. The prior workbench has live text inference using a portable classifier. No secret, model download or account is required for replay.

## Reproduce

Extract the complete archive. Use CPython 3.12 in P6/Final. All commands below assume this directory. Keep the adjacent Lab folder in place. The core duration and transfer commands use the standard library.

```sh
export PYTHONPATH=.:../Lab
python3 -m frontier < examples/duration.json > /tmp/tracecheck-example.json
python3 -m frontier replay < /tmp/tracecheck-example.json
python3 -m frontier < examples/missing.json
python3 -m frontier < examples/decay.json
```

For offline scoring use an environment with NumPy and pytest installed. The original environment versions are in ../../P5/requirements.lock. No neural weights are loaded. Replay takes the recorded logits, recomputes choices and checks, and regenerates the interactive exhibit. Use ordinary Python with assertions enabled.

```sh
python3 reproduce.py
```

Browser smoke tests are optional. With Playwright installed for Node and CHROMIUM set to a compatible executable, run `node check.cjs` on macOS. The test saves temporary screenshots in /tmp. Recorded latency is replayed, never benchmarked by this command.

## Data contract

* For duration, provide strictly increasing times, a scalar signal, a closed band, a time unit and a nonnegative claim in a compatible unit. Use integers or quoted decimals or fractions. The explicit method controls the original verdict. Use ambiguous when the rule is missing. Restrict the optional modes array to a nonempty subset of hold, span and linear. Support together with contradiction takes precedence. Any remaining uncertainty prevents unanimity. Out-of-scope requests are rejected.
* A positive speed bound enables continuous path construction. A zero bound requires a constant signal. Observations must be exact for this model. Optional slots are individual times inside gaps. A sensor object accepts a nonnegative epsilon per gap or a common bound, plus an integer budget. All durations use the trace time unit. Open-band diagnostics measure the same concrete paths with the edges removed.
* Missing values use triples of time, signal and absolute error. Decay assumes x(t) = x₀ exp(−kt), a known positive initial state, a bounded nonnegative rate and independent bounded measurement errors. Use the ordinary-scale domain in [the frozen plan](transfer-plan.md). Decimal calculations use 60 digits and outward padding. Rate endpoints are numerical witnesses to the stated tolerance. Borderline cases need higher precision before interpretation.
* A replay compares the full recalculated bundle including its request. Its checksum detects accidental edits. It does not authenticate the author.

## Engineering decisions

The [recovery](recovery.py) reads the old journals without writing them. The 1,053 supplemental keys and 18 controls are listed in [the frozen selection](seal.json). A repeat never replaces a valid historical choice. This extension follows the interrupted study and uses its calibration thresholds. It is exploratory.

[Agents](frontier/agents.py) exchange typed claims, candidate answers, challenge prompts, arithmetic checks and questions. A single shared checkpoint supplies isolated contexts. A deterministic controller routes disagreement. The targeted critic receives a fixed challenge, without a generated rationale. The blind reader changes the option order. Agreement requires an exact match. An isolated process reads a method-only lookup for the simulated reply. The method is the semantic answer, so this is a privileged information condition. The controller also accepts a reply callback. The solver checks every arithmetic alternative but cannot make an incorrect semantic choice correct.

[New inference](agents_run.py) is optional. It requires the exact local 0.5B GGUF at ../../P5/model.gguf, checked against ../Lab/studies/commit.json and the original llama-cpp-python runtime. In a separate scratch copy with an empty results directory run agents_run.py, then score_agents.py. The release keeps the original journals for replay. Do not mix fresh logits with this release. The historical workers have closed. The recovery script documents the original local paths for the 7B shards.

## What has been tested

Nine cases written by Fable 5.2 after the transfer freeze test two scalar problems. Independent calculations check rate inversion, dense grid containment and path feasibility. The same reviewer advised on the design. This provides a separate source of test cases, with no external laboratory validation. For the sampling theorem, the proof carries the universal statement. Finite tests try to falsify the construction.

The recorded families are synthetic and bilingual, paired by authoring family. The data do not establish clinical validity, performance on arbitrary new text, deployment readiness or an advantage across model families. No pretrained language model weights are included. See the [distribution notes](../../NOTICE.md).

## Optional live review

With the pinned local checkpoint and runtime installed, run `python3 review_claim.py examples/duration.json`. Use a short undecided instruction, a trace in seconds, exact readings and zero tolerance. When prompted, supply the intended rule or choose ambiguous or unsupported. This route uses the person at the keyboard, without the experimental label lookup. The JSON retains the original clarification request alongside any proposed decision.

## Matched instructions

The [matched experiment](Matched.md) holds the trace and claim fixed across five instructions. The [shortcut controls](Controls.md) distinguish numerical shortcuts from lexical classification. Open **AI benchmark** to inspect all 64 language blocks, or run the following from this folder with the same environment as above.

```sh
python3 paired.py
python3 matched_score.py
```

The first command validates the block structure and prints the controls. The second uses only the saved logits. The design file blocks.json fixes the two focal methods in each family, the claimed value and the permutation of the eight options in frontier/agents.py. The request fingerprint covers the rendered prompt and runtime configuration. The recorded model is Qwen2.5 0.5B Instruct Q4_K_M. Each new context evaluates one letter distribution. A deterministic rerun using the same inputs tests numerical reproducibility. It supplies no additional independent cases.

For optional new inference make a separate scratch copy without results/matched.jsonl. With the pinned runtime and matching local weight file, run `python3 matched_run.py /path/to/model.gguf` there. A fresh run has its own timings and may show platform-specific numerical differences. Never merge its rows into the published log.

JSON requests and replay certificates reject duplicate keys at every depth and nonfinite numbers. The fourth decay example has a singleton rate ln(2). No grid point hits that rate. The reference is checked by inversion and endpoint residuals to an absolute tolerance of 1e-9.

## Reading the controls

The matched numerical case has three distinct durations. A deterministic choice from the numbers alone yields the same answer across all five instructions. At most one instruction in that block can match it. In particular the nearest-duration reader gets both the rule and verdict right once, yet it can never recover both different rules in the focal pair. This ceiling relies on identical inputs and no access to the text, item identifiers or row order.

In the earlier joint study, 52 of 64 linear examples and zero of 256 other cases had a denominator greater than two. The targeted critic selected letters C or D 277 times out of 320. These observations motivated the redesign. Neither demonstrates which shortcut a model actually used. Holding the numbers fixed also changes the composition of true and false claims. Never treat a difference from the earlier task as a model improvement.

### Exploratory analysis of answer positions

After scoring, position.py checks every constant letter and computes a reference distribution under 10,000 random permutations of predicted answers across the five meanings in each family. The same permutation applies to both languages and both presentations. It preserves the observed letter frequencies within blocks. Observed counts of 31 and 36 fall within the central ranges of 26–42 and 29–43. This does not exclude positional bias. The direct A/B comparison measures sensitivity to one specific permutation. Exact reruns are reproducibility checks, not independent samples. All protocol hashes were recorded locally without an external timestamp.

## Two checkpoints and a supervised reader

The [local amendment](Compare.md) fixes the paired analysis before new 7B inference. The 0.5B results and E5 predictions were already known. The original 0.5B journal stores token counts and a digest over the prompt and configuration. Before 7B inference, we reconstructed those prompts, verified all original hashes and lengths, and compared the two local tokenizers. All 704 reconstructed token sequences matched, including special tokens. The original token IDs were not logged. The aggregate record is in [token_check.json](results/token_check.json).

Run `python3 compare.py` from this folder to rebuild the paired analysis. The 0.5B and 7B journals contain eight raw logits per call. A and B label the original reader, LA and LB the larger checkpoint. The suffix exact delegates arithmetic after selecting the rule. The primary change and retention comparisons use joint responses in A. The 64 same-menu repeats per checkpoint test numerical consistency. They are excluded from accuracy estimates. Reported timings include them and exclude loading. Both checkpoints used the same Q4_K_M format and CPU backend.

E5 uses the earlier query embeddings. The 384-dimensional vectors are centered using calibration data, normalized and classified by ridge regression with penalty 0.3. We use the highest score without a confidence threshold. compare.py refits the classifier and verifies all 320 labels. check_e5.py separately re-encoded eight examples selected by hash, two per language per split, with zero observed absolute difference. That optional check requires the historical retrieval environment and the local encoder directory. It does not enter offline scoring.

After scoring, `python3 ridge_pairs.py` compares E5 and the lexical approach, with family-level swaps in each pair stratum. `python3 review_deltas.py` measures category and deferral differences. Both are exploratory. Each family contributes five examples in each language, including four requests requiring clarification or refusal. Unsafe means issuing a verdict on such a request. It is a scoring category for this benchmark.

For an optional new local 7B run, use a separate working copy without results/large.jsonl and results/token_check.json. Run `python3 compare_run.py /path/to/0.5B.gguf /path/to/7B-shard-folder` in the pinned inference environment. The two shard names and hashes are in ../Lab/studies/commit.json. Archive the resulting log separately. Inference is unnecessary for normal replay.
