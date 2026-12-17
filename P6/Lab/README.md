> Historical workbench 0.2.0. For the completed comparisons open the [0.3.0 overview](../../README.md).

# TraceCheck Lab • Scientific AI Engineering

**Renato Socodato** · Local research demonstration · 0.2.0

[Open the offline workbench](TraceCheck-Lab.html) · [Technical brief](TraceCheck-Brief.pdf) · [Two-minute walkthrough](studies/field_guide.md) · [Portuguese findings](Resultados.md) · [Mathematical argument](math/Residence.md) · [AI benchmark](reports/metrics.json)

Can an AI reviewer tell which quantity a scientific claim is about? The lab separates free-text interpretation from a deterministic interval solver, an independent numerical check and an explicit human choice. It covers English and Portuguese instructions. The browser never transmits inputs.

## Start here

Open the HTML file directly in a modern browser and choose **Quick tour** for a four-step walkthrough. No installation or API key. Under **AI benchmark**, use **Inspect the 7 s claim**. The assigned meaning gives 4 s. Select Hold and the same claim passes. The portable classifier and two other interpreters all chose this incorrect rule. Every recorded question opens its own numerical simulation. Explore **Bounds** to see two paths through the same observations with different possible durations.

The embedded word and character classifier runs live. E5 and Qwen results are recorded. The Python CLI also supports a live optional GGUF route. No model can execute code or change the selected convention.

## Install the local CLI

Use Python 3.10+ and a fresh environment. The wheel has no mandatory dependencies. From this directory use

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --no-index dist/tracecheck_lab-0.2.0-py3-none-any.whl
.venv/bin/tracecheck suggest examples/portugues.json
.venv/bin/tracecheck verify examples/claim.json > evidence.json
.venv/bin/tracecheck replay evidence.json
.venv/bin/tracecheck verify examples/uncertain.json
.venv/bin/tracecheck bounds examples/claim.json --rate 2
```

The same commands run as `python3 -m tracecheck` from source. Use `batch input.jsonl` for one input per line. A mismatch on replay returns exit status 1. Invalid input returns 2. A certificate binds a record and its recomputed evidence to hashes. It is not a digital signature. With llama-cpp-python 0.3.16, `route examples/portugues.json --weights PATH` evaluates five rotations of the instruction using a trusted local Qwen2.5 Instruct GGUF. No weights are bundled.

## Input and output

- [Claim](examples/claim.json) illustrates conversion between milliseconds and seconds. Use integers or quoted decimal or fractional values with up to 12 digits per part. Frame indices cannot be converted without metadata. Input supports 2–256 strictly increasing timestamps and equally many amplitude readings.
- Use hold, span, linear, ambiguous or unsupported. The method is authoritative. Free text is advisory. Positive-duration subintervals carry zero-based gap indices. Isolated contacts contribute zero. Fractional results stay exact. The browser approximates long display values.
- Tolerance is expressed in the claim unit. Absolute amplitude error is in signal units. Shrinking and expanding the band provides a conservative envelope. Only exact observations are supported in the separate speed scenarios. The real maximum rate is unknown.
- [Public data](examples/ATTRIBUTION.md) and [track interpretation](studies/empirical_notes.md) use the original frame units. Cases on these data demonstrate the software, not biological generalization.

## Reproduce the local research run without model downloads

The archive retains the small dependency records under P5 and the source under P6/Lab. Use Python 3.12 with NumPy 2.5.5 and pytest 9.2.0. From P6/Lab in the extracted package

```sh
python3 -m pytest -q tests
python3 -m studies.limited
python3 -m studies.counterfactual
python3 -m studies.consensus
python3 -m retrieval.summary
python3 -m studies.build_app
```

The original full-run scorer refuses an incomplete journal. The deadline-aware reader validates recorded prompts, calibration cutoffs, model score remapping, held-out split and embedding readout. It omits unobserved rotations from descriptive summaries and never estimates the primary difference between checkpoint sizes. [Primary plan](studies/protocol.md), [portable model](studies/portable.md), [retrieval plan](retrieval/plan.md), [source context](studies/REFERENCES.md). The machine stopped during collection. Time limits, original journals and missing observations remain visible. Inference scripts contain fixed deadlines for this run. Re-execution with new timings requires a new study directory and commitment. The timestamp is local.

The 400 E5 vectors are included to refit the readout without network calls. Optional re-encoding uses retrieval/fetch.py and retrieval/compat.py in a new working copy with fresh outputs. The tokenizer 1.0 wrapper calls compile before encode. Install the supplied CLI wheel before using retrieval/requirements.txt. Public model weights and development environments are excluded.

The browser checks use Playwright with Chromium, run as `node tests/ui.cjs TraceCheck-Lab.html` followed by `PYTHONPATH=. python3 tests/check_browser.py` with a local/ output directory. Set CHROMIUM for a non-default executable. The Lean arithmetic requires Lean 4.32.0 with Std. Run `lean -j1 math/Residence.lean`. Numerical parity with the RhoDyn release uses `python3 -m studies.empirical --external` with RHODYN set to a checkout containing the pinned revision.

## Limits

The bilingual prompts and assigned categories were authored together. Key phrases recur across families. The lexical baseline author knew the task vocabulary. The dense and portable models use labels from the eight calibration families. Local model runs are conditional on checkpoint and prompt. No claim is made about frontier model performance, autonomous scientific discovery or readiness for deployment. No public release, DOI or institutional affiliation is implied.

## Produce a live three-way advisory report

The optional multilingual encoder uses about 470 MB of public weights plus a tokenizer. Install the wheel first, then the pinned retrieval environment, and run from P6/Lab. Only the download step uses the network. The three-way comparison uses the 80 calibration rows. A method explicitly supplied by the user governs the numerical certificate even when every model disagrees.

```sh
.venv/bin/python -m pip install -r retrieval/requirements.txt
.venv/bin/python -m retrieval.fetch local/e5
.venv/bin/python -m retrieval.review examples/disagreement.json --weights local/e5 --html > review.html
```

[Saved three-way report](reports/Review.html) · [Case study figure](TraceCheck-Case.pdf) · [New paired selector probe](challenge/plan.md). The selector probe can be replayed offline using the saved embeddings and results with `python3 -m challenge.score`. Figure regeneration uses Matplotlib and `python3 -m studies.figure`. Running the browser check creates only files inside local/.
