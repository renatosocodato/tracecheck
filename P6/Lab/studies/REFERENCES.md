# Design context

- [Gao et al., PAL, 2022](https://arxiv.org/abs/2211.10435) motivates separating language interpretation and execution. Our interpreter may only choose a label. It cannot generate executable instructions.
- [Pezeshkpour & Hruschka, NAACL Findings 2024](https://aclanthology.org/2024.findings-naacl.130/) motivate checking option order. Five cyclic arrangements balance each label over positions, without exhausting all 120 permutations.
- [ScienceAgentBench](https://arxiv.org/abs/2410.05080) provides context for task-level evaluation of scientific agents. TraceCheck is a narrow measurement task with explicit evidence, not a score on ScienceAgentBench.
- [Qwen2.5 7B Instruct GGUF](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF/tree/bb5d59e06d9551d752d08b292a50eb208b07ab1f) and [0.5B Instruct GGUF](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/tree/9217f5db79a29953eb74d5343926648285ec7e67) are related checkpoints. A comparison cannot isolate parameter count from training.
- [Seiffarth et al., Zenodo record 7260137](https://zenodo.org/records/7260137), via [RhoDyn v0.1.0](https://github.com/renatosocodato/rhodyn/tree/4b1211cadd1fb3af34a1ec3e21f62383ffd9e368) for the application. The paper's tracking task differs from the duration claims constructed here.
