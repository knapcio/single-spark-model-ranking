# Recipes, pins and credits

All recipes run on **Linux ARM64 / GB10**. These are commands/settings for the measured snapshots, not instructions to modify a live system. Start with an idle Spark and at least 100 GiB MemAvailable. Keep model mounts read-only and APIs on loopback. Upstream recipes and model weights are linked, not vendored; their own licenses apply. This repository's scripts and documentation are MIT.

`git clone URL DIR; git -C DIR checkout COMMIT` selects a pinned recipe; run the following commands inside its directory after following its pinned download/preparation instructions. The command examples describe the measured launch settings; host-specific cache paths have been replaced with `$MODEL_DIR` and `$DRAFT_DIR`. No host identities are needed. Local image content IDs below identify measured builds; they are not pullable registry digests.

## Inkling

Credit: **knapcio** for the [single-Spark SGLang recipe](https://github.com/knapcio/Inkling-2-Mini-1x-DGX-Spark/tree/v2.9.7); Thinking Machines Lab for [Inkling-2-Mini](https://huggingface.co/thinkingmachines/Inkling-2-Mini/tree/ed40e7da); **incoai** for [DFlash2](https://huggingface.co/incoai/Inkling-2-Mini-DFlash2/tree/4f9088ea); SGLang and the recipe's linked contributors for its engine/kernels.

- Recipe **v2.9.7**, default text path (`SPEC=dflash2`, `CTX=262144`, packed exact global KV, default lanes). v2.9.8 leaves the default text path unchanged; this row retains the actual v2.9.7 measurement.
- Official target NVFP4/MXFP8 checkpoint `ed40e7da`; drafter `4f9088ea`.
- SGLang image `lmsysorg/sglang@sha256:efac853b46811ccb760545b7b29e7119bdf907537ccf6e863fac3011fe8b98de`.

```bash
git clone https://github.com/knapcio/Inkling-2-Mini-1x-DGX-Spark inkling
cd inkling
git checkout v2.9.7
scripts/download.sh
SPEC=dflash2 CTX=262144 scripts/launch.sh up
# cleanup after measurement:
scripts/launch.sh down
```

Deviation: reused the same-day single-system speed run; independent two-seed quality. No additional lossy target or KV transformation relative to the official checkpoint.

## Qwen-FN-pico

Credit: **Picom-code** for [pico-dgx-qwen38](https://github.com/Picom-code/pico-dgx-qwen38/tree/ba679439e8e87994223f15bca572376557061fea), **MiaAI-Lab** for its recipe base, **ashhart/TensorFold** for the engine, NVIDIA/Qwen for the checkpoint.

- Recipe `ba679439e8e87994223f15bca572376557061fea`; TensorFold v1.1.4 `eab8582819688325e371907e4706e1c602b8a273`; Mia base `20e15e41f2f514a0d287710f4665ee1b5009ba41`; pico patches 0101–0129.
- [NVIDIA FP4-Local](https://huggingface.co/nvidia/Qwen3.8-Flash-Next-FP4-Local/tree/b9ce18a6887e18c089fdea8509a33e63429a3300) `b9ce18a6887e18c089fdea8509a33e63429a3300` (QAD release), built-in MTP plus two-stage draft head (`fce7c913` recorded head2 SHA prefix).
- Base image `nvcr.io/nvidia/pytorch:26.07-py3@sha256:2140e699b3beaf7f96a0081fd9c9406bc3832b435cdb60dfa2d261f7d2f34a1c`; BF16 KV.

```bash
git clone https://github.com/Picom-code/pico-dgx-qwen38 pico
cd pico
git checkout ba679439e8e87994223f15bca572376557061fea
cd tensorfold
./recipe.sh prepare
HOST=127.0.0.1 PORT=8888 ./recipe.sh start
./recipe.sh stop
# separate boot for the displayed thinking c8/c24 and quality:
USERS16=1 HOST=127.0.0.1 PORT=8888 ./recipe.sh start
./recipe.sh stop
```

Deviation: host loopback; three lanes at 262K for speedbench/prefill/TTFT, 16-lane profile for thinking/quality. Exact is relative to NVIDIA's QAD release, not BF16.

## Qwen-FN-Mia

Credit: **MiaAI-Lab** for [Qwen3.8-Flash-Next-Single-DGX-Spark-TensorFold](https://github.com/MiaAI-Lab/Qwen3.8-Flash-Next-Single-DGX-Spark-TensorFold/tree/b956dba8a468f1cf376d60bbbd9b9ed51ff2f0a9), **ashhart/TensorFold**, NVIDIA/Qwen.

- Recipe `b956dba8a468f1cf376d60bbbd9b9ed51ff2f0a9`; TensorFold v1.2.7 `93a2e93ecebff8aa52b88e58c5dd222516e69c5f`, five recipe patches (`8c6d4102` patch-set hash prefix). Same NVIDIA FP4-Local `b9ce18a6` as pico. Built locally from public pinned sources; no prebuilt image existed for this patch set.
- Exact: BF16 KV, **PARALLEL=3** (five full BF16 lanes did not fit). Default FP8: **PARALLEL=5**, lossy KV. Context 262,144. Default checkpoint, no optional model modification.

```bash
git clone https://github.com/MiaAI-Lab/Qwen3.8-Flash-Next-Single-DGX-Spark-TensorFold mia-fn
cd mia-fn
git checkout b956dba8a468f1cf376d60bbbd9b9ed51ff2f0a9
./scripts/prepare.sh
HOST=127.0.0.1 PORT=8888 KV_DTYPE=bf16 PARALLEL=3 ./start.sh
./stop.sh
HOST=127.0.0.1 PORT=8888 KV_DTYPE=fp8 PARALLEL=5 ./start.sh
./stop.sh
```

Deviations: loopback, reduced exact-mode lanes, offline preparation against an already verified checkpoint. Exact quality seed 1 coding regraded with identical tests after grader transport timeouts; seed 2 not run. The 240K needle connection was lost. FP8 quality has two completed seeds.

## Qwen-27-vLLM

Credit: **NVIDIA** for [local-ai-inference-recipes](https://github.com/NVIDIA/local-ai-inference-recipes/tree/bb515086841e7a81e7d51925561338e7dee35023/models/qwen/qwen3.8-27b/dgx-spark/linux/vllm/128gb/nvfp4), Qwen, vLLM, **z-lab** for DFlash2.

- Recipe `bb515086841e7a81e7d51925561338e7dee35023`.
- [NVIDIA NVFP4 target](https://huggingface.co/nvidia/Qwen3.8-27B-NVFP4/tree/482ca0f3832238542f8f5295dde86b5f22711d80) `482ca0f3832238542f8f5295dde86b5f22711d80`; [z-lab DFlash2](https://huggingface.co/z-lab/Qwen3.8-27B-DFlash2/tree/50307d4c4cde6860d4eee73e2547cd786fe8e8a4) `50307d4c4cde6860d4eee73e2547cd786fe8e8a4`.
- Image `nvcr.io/nvidia/vllm@sha256:cb38bbefdbc3e9fe045f931dd72cbd58cd48985c7e09916bcc6c15c10f39b929` (26.10.pre1, ARM64); FP8 KV, 8 sequences, 262K context.

Inside the pinned image, with the pinned target/draft mounted read-only:

```bash
vllm serve "$MODEL_DIR" --served-model-name nvidia/Qwen3.8-27B-NVFP4 \
  --host 127.0.0.1 --port 8000 --kv-cache-dtype fp8 --max-model-len 262144 \
  --max-num-seqs 8 --async-scheduling --enable-flashinfer-autotune \
  --gpu-memory-utilization 0.60 \
  --kernel-config '{"linear_backend":"nvfp4_dynamic","nvfp4_dynamic_max_tokens":16,"unquantized_linear_backend":"flashinfer_cudnn","linear_backend_per_quant":{"fp8_w8a8":"cutlass"}}' \
  --speculative-config "{\"method\":\"dflash\",\"model\":\"$DRAFT_DIR\",\"num_speculative_tokens\":7,\"draft_sample_method\":\"probabilistic\",\"rejection_sample_method\":\"standard\"}" \
  --compilation-config '{"pass_config":{"fuse_act_quant":true},"max_cudagraph_capture_size":64}' \
  --reasoning-parser qwen3 --tool-call-parser qwen3_xml --enable-auto-tool-choice
```

Deviations: digest/revision pins, offline read-only cache, loopback, no container restart policy. A mistakenly added `--enable-metrics` was removed before the valid run; measured serve flags match the upstream recipe otherwise. Direct quality is 16K, not the Mia recipe's 32K.

## Qwen-27-Mia

Credit: **MiaAI-Lab** for [Qwen3.8-27B-DGX-Spark-TensorFold](https://github.com/MiaAI-Lab/Qwen3.8-27B-DGX-Spark-TensorFold/tree/c11ff138871cf43d12898d79dbfa4dc952d17ca4), **ashhart/TensorFold**, NVIDIA/Qwen, **z-lab**.

- Recipe `c11ff138871cf43d12898d79dbfa4dc952d17ca4`; TensorFold v0.6.0 plus five patches.
- Same pinned NVIDIA target and z-lab drafter as NVIDIA vLLM. Prebuilt image `ghcr.io/miaai-lab/qwen3.8-27b-dgx-spark-tensorfold@sha256:043d192b9e1725f55c5439fc9672055de891433e5b31448ed8963918e3c460e9`.
- FP8 KV and prefill, eight lanes, 262K, vision off (documented NVIDIA-weight mode).

```bash
git clone https://github.com/MiaAI-Lab/Qwen3.8-27B-DGX-Spark-TensorFold mia-27
cd mia-27
git checkout c11ff138871cf43d12898d79dbfa4dc952d17ca4
MODEL_ID=nvidia/Qwen3.8-27B-NVFP4 VISION=0 ./scripts/prepare.sh
MODEL_ID=nvidia/Qwen3.8-27B-NVFP4 VISION=0 PREPARE=0 HOST=127.0.0.1 PORT=8888 ./start.sh
./stop.sh
```

Deviation: offline `PREPARE=0` after pinned image and checkpoint verification avoided a redundant download. Two-seed 32K direct quality; agentbench not measured.

## REXL3

Credit: **REXL3** for [v0.1.3](https://github.com/REXL3/REXL3/releases/tag/v0.1.3), **r0b0tlab** and **turboderp** for the linked quantized packs, Qwen for the models. Public prebuilt `rexl3-serve-0.1.3-0c8bc43c-linux-aarch64-sm121`, SHA-256 `bd77b14795db2c758a5761783533875a73aff01961d3d701bc7cb484f3e670bb`.

- Qwen-27B profile `qwen38-27b-dflash2-exl3-4.00` v5, `qwen38-single-262k`: [target](https://huggingface.co/r0b0tlab/Qwen3.8-27B-EXL3-4.00bpw/tree/3f1771b8c21f83cbb8e82169559ced9f38ca04e5) `3f1771b8c21f83cbb8e82169559ced9f38ca04e5`, [draft](https://huggingface.co/r0b0tlab/Qwen3.8-27B-DFlash2-EXL3-4.00bpw/tree/265b5240592907d2d55ff0dc4d5f66569692604d) `265b5240592907d2d55ff0dc4d5f66569692604d`.
- Flash-Next profile `qwen38-flash-next-exl3-3.05` v4, `qwen38-flash-next-single-262k`: [turboderp target](https://huggingface.co/turboderp/Qwen3.8-Flash-Next-exl3/tree/69e33439ae950f17bcbe95c98f117d80f759ab6d) `69e33439ae950f17bcbe95c98f117d80f759ab6d`, branch `3.05bpw_h5_ng5`; MTP used. The lock also lists [r0b0tlab DFlash2-EXL3](https://huggingface.co/r0b0tlab/Qwen3.8-Flash-Next-DFlash2-EXL3-4.00bpw/tree/846786415744bf40a70f6c274d1ff3a7c1fe64ee) `846786415744bf40a70f6c274d1ff3a7c1fe64ee`, fetched but not used in this profile.
- Container base `nvidia/cuda@sha256:7d2f6a8c2071d911524f95061a0db363e24d27aa51ec831fcccf9e76eb72bc92` (13.0.1). Installed host cuBLAS **13.1.1.3** and cudart **13.0.96** mounted read-only with `LD_LIBRARY_PATH`; older base cuBLAS could not admit the pinned GEMM. Binary/model mounts read-only. Full snapshot symlink closure must resolve; shared blob store was separately mounted read-only. Working directory was the target snapshot. Qwen-27B draft directory combined draft files with copied target tokenizer files.

Inside that environment:

```bash
rexl3-serve --model "$MODEL_DIR" --draft "$DRAFT_DIR" --host 127.0.0.1 --port 8889 \
  --slots 6 --max-model-len 262144 --spec auto --prefix-cache on \
  --prefix-cache-mib 40960 --default-reasoning-effort low --served-model-name qwen38-27b-exl3
# separate Flash-Next run:
REXL3_NGRAM_WARM=0 rexl3-serve --model "$MODEL_DIR" --max-model-len 262144 \
  --spec mtp --prefix-cache on --prefix-cache-mib 22528 --no-vision \
  --served-model-name default --slots 2 --queue-timeout 1500 --host 127.0.0.1 --port 8899
```

Deviations: containerized instead of the host installer, read-only library/blob mounts, complete draft tokenizer view, loopback. Quality Qwen-27B requests set only `chat_template_kwargs.reasoning_effort=xhigh` (the API rejects the top-level field); sampling unchanged. Qwen-27B c24 had four failures. Flash-Next at 55.04 all-73 did not beat pico 60.53, so quality was skipped. No failed-start or HTTP-400 zero scores are published.

## Ornith-EXL3

Credit: **MiaAI-Lab** for [Ornith-1.5-122B-TensorFold](https://github.com/MiaAI-Lab/Ornith-1.5-122B-TensorFold/tree/0c8fd6a0d1e2ece7557978a7d8c3d96d137eb075), **Mia-AiLab** for the EXL3 pack, **incoai** for DFlash2, **ashhart/TensorFold**, Ornith model authors.

- Recipe `0c8fd6a0d1e2ece7557978a7d8c3d96d137eb075`; engine `d1018b318fb51981c4a18f12e40269a4d3ee9713`.
- [EXL3 EAQv1 4-bpw](https://huggingface.co/Mia-AiLab/Ornith-1.5-122B-EXL3-EAQv1-4-bpw/tree/9c5c913b) `9c5c913b`; [DFlash2](https://huggingface.co/incoai/Ornith-1.5-122B-DFlash2/tree/a5ed7396f5f9e5b1abf7ff50b7899a3186961432) `a5ed7396f5f9e5b1abf7ff50b7899a3186961432`.
- Prebuilt `ghcr.io/miaai-lab/ornith-1.5-122b-tensorfold:zig-d1018b3-f5683f4c5651`. FP8 KV, 4 lanes, 262K, DFlash2, default thinking.

```bash
git clone https://github.com/MiaAI-Lab/Ornith-1.5-122B-TensorFold ornith-exl3
cd ornith-exl3
git checkout 0c8fd6a0d1e2ece7557978a7d8c3d96d137eb075
./scripts/prepare.sh
HOST=127.0.0.1 PORT=8888 ./start.sh
./stop.sh
```

Deviation: loopback. Existing two-seed 16K quality retained; 32K follow-up skipped after the speed screen.

## Ornith-NVFP4

Credit: **Sherlock-Comms** for the [NVFP4 DFlash2 pack/card flags](https://huggingface.co/Sherlock-Comms/Ornith-1.5-122B-NVFP4-DFlash2-RTX-Spark/tree/5c45c807ff15a76acd5e6a4c0a681ede6ddd0dcf), **incoai** for the same pinned Ornith drafter above, vLLM, Ornith model authors.

- Target `5c45c807ff15a76acd5e6a4c0a681ede6ddd0dcf`; LM head dequantized to BF16 for drafter compatibility.
- ARM64 vLLM 0.32.0 `vllm/vllm-openai@sha256:6ff5ff0ddf3658d2c2d677dac5ca2d4726ce0156b4371166d918181b210bd4bc`.

Inside the image with read-only target/drafter mounts:

```bash
vllm serve "$MODEL_DIR" --served-model-name ornith-1.5-122b --host 127.0.0.1 --port 8000 \
  --max-model-len 262144 --max-num-seqs 4 --max-num-batched-tokens 8192 \
  --kv-cache-dtype fp8 --kv-cache-memory-bytes 12884901888 --enable-prefix-caching \
  --prefix-cache-retention-interval 17344 \
  --speculative-config "{\"method\":\"dflash\",\"model\":\"$DRAFT_DIR\",\"num_speculative_tokens\":7}" \
  --moe-backend marlin --no-async-scheduling --mm-encoder-attn-backend TORCH_SDPA \
  --limit-mm-per-prompt '{"image":4,"video":0}' --mm-processor-cache-gb 1 --skip-mm-profiling \
  --enable-auto-tool-choice --tool-call-parser qwen3_coder --reasoning-parser qwen3 --trust-remote-code
```

Deviations: four sequences instead of card's one, matching the EXL3 row's slots; loopback and pinned offline cache. Speed only: 36.81 all-73 versus EXL3 55.71, so no new quality run.

## GLM

Credit: **KindlingAI** for [glm-5.3-flash-exlr8-1x-spark](https://github.com/kindlingai/glm-5.3-flash-exlr8-1x-spark/tree/fd5a440c8ac4ebc8dd95b3e7fa10d133b1c83c87), gr8 and the EXLR8 pack; **incoai** for DFlash2; Z.ai for GLM.

- Recipe `fd5a440c8ac4ebc8dd95b3e7fa10d133b1c83c87`; gr8 `d598965`.
- [EXLR8 K2/K3/K4 pack](https://huggingface.co/kindlingai/glm-5.3-flash-exlr8-k2-k3-k4/tree/901ad084) `901ad084`, `bit201` (~2.01 bits per routed weight, K2 plus 124 tool-call experts at K3), int4 KV. DFlash2 [incoai/GLM-5.3-Flash-DFlash2](https://huggingface.co/incoai/GLM-5.3-Flash-DFlash2/tree/bf582e4e) `bf582e4e` plus MTP.
- Image `ghcr.io/kindlingai/glm-5.3-flash-exlr8-1x-spark@sha256:1c128561ac8ca82e7b23d72839bad45fb4433b02d732c09577a41fdb80f5b5f0`.
- Launch environment: `VARIANT=bit201`, `CAP=700032`, max request 262K, four sessions, adaptive DFlash2. Upstream [compose configuration](https://github.com/kindlingai/glm-5.3-flash-exlr8-1x-spark/blob/fd5a440c8ac4ebc8dd95b3e7fa10d133b1c83c87/compose.yaml) documents remaining settings.

```bash
git clone https://github.com/kindlingai/glm-5.3-flash-exlr8-1x-spark glm
cd glm
git checkout fd5a440c8ac4ebc8dd95b3e7fa10d133b1c83c87
# Apply the measured environment and network/mount adjustments described below:
VARIANT=bit201 CAP=700032 IMAGE=ghcr.io/kindlingai/glm-5.3-flash-exlr8-1x-spark@sha256:1c128561ac8ca82e7b23d72839bad45fb4433b02d732c09577a41fdb80f5b5f0 docker compose up -d
docker compose down
```

Measured deviations: gr8's frontend listens on all container interfaces, so the measured boot used a bridge published only as `127.0.0.1:8100`, rather than host networking. One-time recipe fetch wrote 85.6 GB into a dedicated cache; measured boots mounted it read-only. The Compose invocation requires those network/mount changes before use. Two-seed 16K quality retained; 32K follow-up skipped. GLM's larger NVFP4 checkpoints did not fit one Spark with a useful cache.

## Measured image identities

The following are Docker content IDs read from the successful startup receipts, with host metadata removed. For local builds, use source pins above; do not treat a content ID as a registry manifest digest.

| row | content ID |
|---|---|
| pico | `sha256:c44a7f6d7fc7582b4d2a59587592ceeb46d882aaf7e327c604a43d7a69158a07` |
| Mia Flash-Next exact | `sha256:4eccbe55821f813e233470ada16eb38049ca063e1862f35b1d20e5849cf69ce9` |
| Mia Flash-Next FP8 | `sha256:70d1a38a974533faca366a52e3648e70ea3dd4c638a7949a4f5540cca31d6364` |
| Mia Qwen-27B | `sha256:043d192b9e1725f55c5439fc9672055de891433e5b31448ed8963918e3c460e9` |
| Ornith EXL3 | `sha256:56c064d22327a6d0ce09d0de3930084b11841918072e9467a2dd9039b3d92b82` |
