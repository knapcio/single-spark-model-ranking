# Method

Measured 26–28 November 2026, Europe/Warsaw. Each run uses **one NVIDIA DGX Spark**, GB10 (ARM64, sm_121), 128 GB advertised / about 121.6 GiB unified memory. Two identical systems supplied the original measurements; these are independent single-system runs, never a combined memory or GPU pool.

## Controls

One serving container per system. Fresh boot preflight: GPU idle, no other serving container, at least 100 GiB MemAvailable. Model mounts read-only, API on loopback, no clock/driver/network changes. Recorded host clock cap: 2,200 MHz. A guard sampled MemAvailable every two seconds and stopped the container below 3.5 GiB. Downloads and image builds were separated from measured serving after the initial memory incident. Download cache pages were evicted per file before boot.

## One speed harness

All rows use the same cmpbench protocol and clients running locally on the serving Spark. [speedbench](https://github.com/knapcio/speedbench/tree/6733653) full: 73 frozen prompts, c1, temperature 0, 256 output tokens, template effort `low`; each category and ALL use geometric mean decode tok/s. The ALL value is the harness's aggregate over prompts, not an arithmetic average of the two displayed categories.

Thinking: seeded arithmetic prompts, temperature 0.8, high effort (Qwen: xhigh), c8 = 16 requests and c24 = 48 requests, 4,096 output-token cap. Values are output tokens / whole batch wall time. Slot-limited recipes queue offered requests. A dash means no c24 test; it does not mean zero throughput. REXL3 Qwen-27B c24 had four failed requests and is marked with an asterisk.

Long context: speedbench longctx, 8K/32K/128K contexts, two repetitions. Prefill is cold prompt tok/s; TTFT is seconds for the cached 32K request (lower is better). Engines can reuse different amounts of a prefix: this is the observed recipe behavior, not a guaranteed complete cache hit. Different tokenizers produce different actual prompt lengths.

The Inkling speed row is the same-day v2.9.7 reference run reused from the companion recipe comparison. Pico's c1/prefill/TTFT use its default three-lane profile; its c8/c24 use the separately measured `USERS16=1` profile (16 lanes, 32K each; long solo requests may reach 262K). The default three-lane c8 was 98.3 tok/s, versus 144.2 in the displayed 16-lane profile. No other cells are substituted between recipes.

## Quality and budgets

The item lists and core selection were frozen before the first quality score. Each seed reuses the same tasks with a different sampling seed; pooling two seeds doubles attempts, not the number of distinct tasks. See [quality.md](quality.md) for sizes, sampling, every score, and truncation rates.

The original pass used 16,384 reply tokens for arithmetic/coding. Follow-up runs used 32,768; MMLU-Pro and needles stay at 8,192. README cells select the completed 32K arithmetic/coding runs when available and retain 16K MMLU/needles for Inkling/pico. NVIDIA vLLM Qwen-27B, Ornith EXL3 and GLM retain their 16K arithmetic/coding results. Agentbench mini is a separate 32K-output protocol, not a rerun at either direct-suite budget.

Mia exact Flash-Next has one completed seed; its second seed was not run after the system was handed back. Its recorded 6/9 needle score includes a lost 240K connection; the two valid documents recovered 6/6 codes. This is an infrastructure gap, not evidence of a model recall failure. No score is borrowed across recipes.

REXL3 Qwen-27B includes both completed 32K arithmetic/coding seeds, with 8K MMLU-Pro/needles. Its `reasoning_effort=xhigh` is sent only via `chat_template_kwargs`, because the server rejects the top-level field; sampling and intended effort are unchanged. The earlier failed API-field run is excluded.

## Exclusions and recovery

Failed startup directories, invalid outage results, not-run jobs and cancelled jobs are excluded entirely. Startup problems involved incomplete downloads, snapshot symlinks, tokenizer placement, CUDA-library compatibility and an unsupported API/launch field. An initial memory-guard stop overlapped a download and was rerun. A network outage invalidated partial runs. The retained Mia exact coding replies were regraded with the unchanged sandbox and holdout tests; three lost Inkling seed-2 items were rerun and merged once. Retry summaries are not counted as additional seeds. GLM's one-time weight-fetch boot was writable; all measured boots were read-only.

Ornith EXL3 and GLM 32K follow-ups were skipped by decision after speed screens; their completed 16K results remain. Ornith NVFP4 and REXL3 Flash-Next are speed-only rows because they were slower than the selected recipe for the same model. Other candidates were skipped for download/time limits, lack of a public runnable ARM64 recipe, or inability to fit a useful cache on one Spark. No unmeasured author claims enter the ranking.

## Evidence and disclosure

[results/ranking.json](../results/ranking.json) is the table input. Per-row files contain small speedbench/long-context/thinking summaries and quality `summary.json` files only. [provenance.json](../results/provenance.json) stores SHA-256 hashes of the source artifacts before metadata removal. No server logs, prompts, completions, task texts, host identities or private agentbench source are included. Agentbench exports contain only solved/total.

The benchmark publisher also maintains the linked Inkling SGLang recipe. Recipe defaults differ in slot count, KV representation and numerical precision; this is a comparison of measured recipes, not an isolated architecture or quantization ablation. Green/bold highlights are column maxima (TTFT minimum), not claims of statistical significance.
