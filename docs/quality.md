# Quality

The headline table uses completed 32K arithmetic/coding follow-ups where available. MMLU-Pro and needles remain at 8K output; agentbench is a separate 32K-output run. **Scores are not interchangeable across recipes or budgets.** A cut-off reply counts as a failure even if it contains a potentially useful partial answer.

## Frozen suite

- Arithmetic: 24 distinct evaluation tasks from `arithmetic-hard-v26`, single agent, single call; verified plan reaches the target. Last moves object used; strict JSON is a separate diagnostic.
- Coding: 16 distinct tasks (core half of `coding-hard-v1`, drawn from development and evaluation splits). pass@1 requires all 16 hidden holdout tests. Sandbox: no network, read-only filesystem, 256 MB, one CPU. The public [Swarm Lab](https://github.com/knapcio/spark-swarm-lab/tree/860550c) snapshot is `860550c`.
- MMLU-Pro: core half of the frozen 98-item selection, **49 distinct questions**, stratified across 14 categories (full selection seven per category, seed 20261126). [TIGER-Lab/MMLU-Pro](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro/tree/b189ec76) revision `b189ec76`. Zero-shot chain-of-thought; parse the last answer-is-(X). No GPQA result.
- Needles: three codes at 10/50/90% depth in three synthetic documents per seed. Score is codes recovered, hence 9 per seed, not three documents. Target lengths 32K/128K/240K; actual lengths depend on tokenizer.
- Agentbench mini: **12 tasks, one run** per tested recipe; Harbor 0.24.0 and Terminus-2, four parallel sessions, twice default time limits, context 131,072, output cap 32,768, model-specific high effort. Only aggregate solved/total is released. Its task texts, prompts, code, logs, task identifiers and private repository links are excluded.

Two seeds sample the same tasks twice, not a larger independent test set. The core lists were frozen before scoring. Arithmetic/coding sizes above are per seed; two seeds produce 48/32 attempts. MMLU-Pro produces 98 attempts. Small differences are not statistically decisive.

## Sampling

| model | quality effort | temperature | top-p / top-k | other |
|---|---|---:|---|---|
| Inkling | high | 1.0 | engine defaults | card has no explicit sampling recommendation |
| Qwen3.8 | xhigh | 1.0 | 0.95 / 20 | min-p 0, presence penalty 0 |
| GLM | high | 1.0 | 0.95 / default | explicit high in both supported request fields |
| Ornith | default thinking | 1.0; coding 0.6 | 0.95 / 20 | min-p 0, presence penalty 1.5; coding 0 |

REXL3 Qwen-27B sends xhigh only inside `chat_template_kwargs`; its server rejects the top-level effort field. No intended sampling change.

## Headline scores and truncation

A/C = arithmetic/coding maximum reply budget. Cut A/C/M = share stopped at the output cap, not an additional error count. MMLU always 8K. A dash means unmeasured. REXL3 Qwen-27B includes both completed 32K seeds. Inkling/pico MMLU and needles come from their 16K first-pass sessions, with the same 8K caps.

| model / recipe | A/C budget / seeds | arithmetic | cut A | coding | cut C | MMLU-Pro | cut M | needles | agent mini |
|---|---|---|---|---|---|---|---|---|---|
| Inkling-2-Mini · SGLang v2.9.7 | 32K / 2 seeds | 70.8% (34/48) | 27.1% | **71.9% (23/32)** | 15.6% | 77.6% (76/98) | 11.2% | **18/18** | **9/12** |
| Qwen3.8-Flash-Next · pico | 32K / 2 seeds | 75.0% (36/48) | 20.8% | 56.2% (18/32) | 40.6% | 79.6% (78/98) | 13.3% | **18/18** | **9/12** |
| Qwen3.8-Flash-Next · Mia exact | 32K / 1 seed | 75.0% (18/24) | 20.8% | 50.0% (8/16) | 43.8% | 79.6% (39/49) | 12.2% | 6/9† | — |
| Qwen3.8-Flash-Next · Mia FP8 | 32K / 2 seeds | **79.2% (38/48)** | 20.8% | 46.9% (15/32) | 40.6% | 82.7% (81/98) | 11.2% | **18/18** | — |
| Qwen3.8-Flash-Next · REXL3 3.05 bpw | speed only | — | — | — | — | — | — | — | — |
| Qwen3.8-27B · NVIDIA vLLM | 16K / 2 seeds | 60.4% (29/48) | 33.3% | 37.5% (12/32) | 59.4% | 78.6% (77/98) | 11.2% | **18/18** | 7/12 |
| Qwen3.8-27B · Mia TensorFold | 32K / 2 seeds | 75.0% (36/48) | 20.8% | 56.2% (18/32) | 25.0% | 81.6% (80/98) | 9.2% | **18/18** | — |
| Qwen3.8-27B · REXL3 4.00 bpw | 32K / 2 seeds | 72.9% (35/48) | 25.0% | 62.5% (20/32) | 18.8% | 80.6% (79/98) | 8.2% | **18/18** | — |
| Ornith-1.5-122B · Mia EXL3 4 bpw | 16K / 2 seeds | 68.8% (33/48) | 22.9% | 56.2% (18/32) | 31.2% | 80.6% (79/98) | 6.1% | **18/18** | 6/12 |
| Ornith-1.5-122B · NVFP4 / vLLM | speed only | — | — | — | — | — | — | — | — |
| GLM-5.3-Flash · EXLR8 bit201 | 16K / 2 seeds | 50.0% (24/48) | 31.2% | **71.9% (23/32)** | 3.1% | **88.8% (87/98)** | 2.0% | **18/18** | 6/12 |

† Mia exact Flash-Next: one seed, regraded coding, 6/9 needle codes recorded. The 240K request lost its connection; the valid 32K/128K documents scored 6/6. Missing seed 2 is not included. This cell is an incomplete measurement, not a recall verdict.

## Original 16K pass

Two seeds, pooled attempts. MMLU and needles use 8K output. These are retained for the budget comparison; Ornith EXL3 and GLM had no completed 32K follow-up. Ornith NVFP4 and REXL3 Flash-Next remain speed-only.

| model / recipe | arithmetic | cut A | coding | cut C | MMLU-Pro | cut M |
|---|---|---|---|---|---|---|
| Inkling-2-Mini · SGLang v2.9.7 | 54.2% (26/48) | 45.8% | 65.6% (21/32) | 18.8% | 77.6% (76/98) | 11.2% |
| Qwen3.8-Flash-Next · pico | 75.0% (36/48) | 20.8% | 15.6% (5/32) | 84.4% | 79.6% (78/98) | 13.3% |
| Qwen3.8-27B · NVIDIA vLLM | 60.4% (29/48) | 33.3% | 37.5% (12/32) | 59.4% | 78.6% (77/98) | 11.2% |
| Ornith-1.5-122B · Mia EXL3 4 bpw | 68.8% (33/48) | 22.9% | 56.2% (18/32) | 31.2% | 80.6% (79/98) | 6.1% |
| GLM-5.3-Flash · EXLR8 bit201 | 50.0% (24/48) | 31.2% | 71.9% (23/32) | 3.1% | 88.8% (87/98) | 2.0% |

## Frozen artifact hashes

SHA-256 of the original frozen full item lists (the core is their deterministic first half). These hashes document the selection without distributing task content.

| artifact | SHA-256 |
|---|---|
| arith.json | `c2a46ba632c2f24052689874465cad20a20ae2f5ce8b1bb3347aab8749450e9f` |
| coding.json | `b8428c003d9fe386524e2d2e17f120c43b8199a12f200b3bb5672d5906a70ddb` |
| mmlu.json | `b4569d91f835ef04c0b8f9a2a7ee24ca7632c148f2da5ae7b6f9c6884142210f` |
| needle.json | `1ce1cbffe8874fa8210998a0651f7c0dcc99bb308569c595946b4c37d4c4b868` |
| filler.json | `26fced2444e388a67593a054ed8b9e5d82f530ed932f450d781b2f8f93058220` |
