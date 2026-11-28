# ⚡ Which model is best on one DGX Spark?

One Spark, one harness: measured speed, reasoning, coding, knowledge and agentic results across eleven public recipe configurations.

## Best for what

| Best for what | Model / recipe | Measured reason |
|---|---|---|
| All-round use on one Spark | **Inkling-2-Mini / SGLang** | Fastest row: 73.33 all-73 tok/s; strong coding, 23/32 at 32K; best agentic score, tied at 9/12. |
| Hard arithmetic | **Qwen3.8 models** | Flash-Next Mia FP8 leads at 38/48 (79.2%); pico and Qwen-27B Mia reach 36/48 (75.0%), all at 32K. Slower than Inkling. |
| MMLU-Pro knowledge | **GLM-5.3-Flash / EXLR8** | 87/98 (88.8%), highest here, but 33.91 all-73 tok/s is too slow for the preferred interactive/agent-loop choice. |

Inkling-2-Mini is the best all-rounder in this snapshot: fastest, tied best agentic score, and strong coding. Qwen3.8 models lead hard arithmetic but are slower. GLM leads MMLU-Pro but is too slow for the preferred interactive choice. These are measured recipe results on a small suite; [budgets and caveats matter](docs/caveats.md).

## Main ranking

Measured **26–28 November 2026**, one NVIDIA DGX Spark per run (GB10, 128 GB unified memory). Sorted below in model/recipe groups. Speed, thinking and prefill in **tok/s**; cached TTFT in **seconds** (lower is better). Best measured value in each metric column is **bold**, ties included. No composite score.

A/C budget applies to arithmetic/coding; MMLU-Pro and needles always use 8K output. Seed count describes direct quality, not speed or agentbench. Agent mini has its own 32K output cap. Exact/lossy is relative to the released checkpoint; [precision details](docs/recipes.md). Dashes are unmeasured.

| Model / recipe | Numerics | A/C budget / seeds | All-73 | Prose | Code | Think c8 | Think c24 | Prefill 8K | Prefill 128K | Cached 32K TTFT | Arith | Coding | MMLU-Pro | Needles | Agent mini |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [Inkling-2-Mini · SGLang v2.9.7](docs/recipes.md#inkling) | exact | 32K / 2 seeds | **73.33** | **65.38** | **82.03** | **268.3** | **547.5** | **5,715** | **3,856** | 0.26 | 70.8% (34/48) | **71.9% (23/32)** | 77.6% (76/98) | **18/18** | **9/12** |
| [Qwen3.8-Flash-Next · pico](docs/recipes.md#qwen-fn-pico) | exact | 32K / 2 seeds | 60.53 | 52.66 | 61.88 | 144.2 | 211.8 | 2,381 | 2,310 | 14.08 | 75.0% (36/48) | 56.2% (18/32) | 79.6% (78/98) | **18/18** | **9/12** |
| [Qwen3.8-Flash-Next · Mia exact](docs/recipes.md#qwen-fn-mia) | exact | 32K / 1 seed | 51.08 | 44.51 | 52.21 | 92.0 | — | 2,138 | 1,961 | 8.54 | 75.0% (18/24) | 50.0% (8/16) | 79.6% (39/49) | 6/9† | — |
| [Qwen3.8-Flash-Next · Mia FP8](docs/recipes.md#qwen-fn-mia) | lossy KV | 32K / 2 seeds | 50.59 | 43.44 | 52.09 | 106.5 | — | 2,206 | 2,032 | 15.16 | **79.2% (38/48)** | 46.9% (15/32) | 82.7% (81/98) | **18/18** | — |
| [Qwen3.8-Flash-Next · REXL3 3.05 bpw](docs/recipes.md#rexl3) | lossy | speed only | 55.04 | 49.42 | 57.49 | 56.9 | — | 1,158 | 1,103 | 0.24 | — | — | — | — | — |
| [Qwen3.8-27B · NVIDIA vLLM](docs/recipes.md#qwen-27-vllm) | lossy KV / NVFP4 | 16K / 2 seeds | 34.52 | 27.82 | 36.45 | 170.5 | 183.5 | 2,661 | 1,218 | 8.16 | 60.4% (29/48) | 37.5% (12/32) | 78.6% (77/98) | **18/18** | 7/12 |
| [Qwen3.8-27B · Mia TensorFold](docs/recipes.md#qwen-27-mia) | lossy KV / prefill | 32K / 2 seeds | 48.31 | 39.01 | 53.46 | 193.7 | 214.0 | 1,833 | 1,131 | 21.43 | 75.0% (36/48) | 56.2% (18/32) | 81.6% (80/98) | **18/18** | — |
| [Qwen3.8-27B · REXL3 4.00 bpw](docs/recipes.md#rexl3) | lossy | 32K pending | 56.26 | 45.87 | 59.02 | 203.4 | 214.7* | 1,145 | 798 | **0.18** | pending | pending | pending | pending | — |
| [Ornith-1.5-122B · Mia EXL3 4 bpw](docs/recipes.md#ornith-exl3) | lossy | 16K / 2 seeds | 55.71 | 48.78 | 57.14 | 60.4 | — | 2,245 | 1,236 | 0.42 | 68.8% (33/48) | 56.2% (18/32) | 80.6% (79/98) | **18/18** | 6/12 |
| [Ornith-1.5-122B · NVFP4 / vLLM](docs/recipes.md#ornith-nvfp4) | lossy KV / NVFP4 | speed only | 36.81 | 29.16 | 38.81 | 84.6 | — | 2,768 | 1,242 | 8.01 | — | — | — | — | — |
| [GLM-5.3-Flash · EXLR8 bit201](docs/recipes.md#glm) | lossy | 16K / 2 seeds | 33.91 | 26.59 | 40.83 | 57.8 | — | 964 | 910 | 19.29 | 50.0% (24/48) | **71.9% (23/32)** | **88.8% (87/98)** | **18/18** | 6/12 |

- **Pico profile:** c8/c24 use 16 lanes; speedbench/prefill/TTFT use default three lanes. Other slot limits and queues differ across recipes.
- **\*** REXL3 Qwen-27B c24 has **4 failed requests**; the value is retained with this qualification. Its 32K quality is **pending** until both seed summaries complete.
- **†** Mia exact Flash-Next: one seed, regraded coding; the 240K needle connection was lost. **6/9 recorded, 6/6 valid codes**; missing results are not model failures.
- Inkling/pico use completed **32K arithmetic/coding** with their original **8K MMLU/needles**. NVIDIA Qwen-27B, Ornith EXL3 and GLM retain **16K arithmetic/coding**. Existing Ornith EXL3 quality is shown; Ornith NVFP4 and REXL3 Flash-Next are speed-only.
- Agentbench scores belong only to the tested recipe. Inkling and pico tie at 9/12; no score transfers to another engine. [All counts, 16K history and truncation rates](docs/quality.md).

![Single-Spark model ranking, speed and quality](docs/table-20261128.png)

## What was measured

Speedbench full: 73 prompts, one stream, temperature 0, 256 tokens, low effort. Thinking: aggregate throughput at offered concurrency 8/24 and model-specific high effort. Cold prefill at 8K/128K; observed cached-32K first-token latency. Quality: frozen core arithmetic, coding with hidden tests, MMLU-Pro, long-context needles, plus aggregate agentbench mini scores.

Different reply budgets, tokenizers, precision and slot counts make this a practical recipe comparison. Two quality seeds repeat the same small task set. A few percentage points do not establish a reliable quality winner. The publisher maintains the linked Inkling SGLang recipe. For alternative Inkling engines, see the [companion recipe comparison](https://github.com/knapcio/inkling-2-mini-spark-bench).

## Reproduce and inspect

[Method](docs/method.md) · [Recipes, pins, launch settings and credits](docs/recipes.md) · [Quality](docs/quality.md) · [Caveats](docs/caveats.md) · [Changelog](CHANGELOG.md)

Small result summaries are in [results/](results/); [ranking.json](results/ranking.json) drives both tables. Private agentbench content and server logs are excluded. Third-party recipes are linked, not copied. Repository-authored scripts/documentation: [MIT](LICENSE); linked engines, recipes, datasets and weights retain their own licenses.

```bash
python3 scripts/render.py
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --force-device-scale-factor=2 --hide-scrollbars --no-pdf-header-footer \
  --window-size=2420,1560 --screenshot="$PWD/docs/table-20261128.png" \
  "file://$PWD/docs/table.html"
```
