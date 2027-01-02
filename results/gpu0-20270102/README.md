# Qwen4-35B-A3B on GPU 0 · 2 January 2027

**The live seppia v0.8.2 service remained the better fit for this workload.** At the same 524,288-token window and 350 W power limit, v0.9.0 averaged 635.2 tok/s on short code against 684.5 for v0.8.2 (−7.2%). Four clients together got 895.4 against 1,075.7 tok/s (−16.8%). Long code was close at 479.2 and 476.9 tok/s. The default slot counts differed, so this measures the two deployment profiles. It does not isolate a change in CUDA kernels.

[Release tags, source revisions and SHA-256 digests](releases.json) · [All measured rows](../../benchmarks/results.json) · [Offline verifier](verify.py) · [vLLM responses](vllm.json)

## Measurements

The initial pass covered twelve projects. The follow-up added llama.cpp b13918, NInfer 2027-01-02.10 and MayaEngine v2.0.5. The two passes cover 22 downloaded assets checked against their SHA-256 digests, plus source builds, a package install and an existing checkout.

One RTX 3090 with 24 GiB VRAM, driver 580.196.07, Ubuntu 24.04.5, EPYC 7543 and 503 GiB usable RAM. Only physical GPU 0 was visible to each test process. All rates are tokens per second. The three short samples use the same prompt in order. **Compare the first short sample separately** when lookup can reuse prior output. The four-client column includes queue time. Weight formats, templates, drafting and slot counts vary by row.

| Profile and log | Weights | KV / context | Short 1 | Short 2 | Short 3 | Mean | 4 clients | B-tree | Syntax |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| [seppia 0.8.2 · live](baseline.txt) | UD-IQ4_XS | seal2 / 512K | 681.1 | 686.6 | 685.6 | 684.5 | 1075.7 | 476.9 | Split only |
| [seppia 0.9.0 · auto](seppia90.txt) | UD-IQ4_XS | seal2 / 512K | 636.0 | 634.8 | 634.9 | 635.2 | 895.4 | 479.2 | Split only |
| [seppia 0.9.0 · batch 4](seppia_batch4.txt) | UD-IQ4_XS | seal2 / 512K | 594.9 | 594.6 | 595.4 | 595.0 | 891.1 | 451.2 | Pass |
| [seppia 0.9.0 · int8](seppia90_int8.txt) | UD-IQ4_XS | int8 / 256K | 624.1 | 624.1 | 623.9 | 624.0 | 799.3 | 494.9 | Split only |
| [QEngine 2.7.3 B](qe_b.txt) | B INT4-DenseINT4 | FP8 (default) / 256K | 652.8 | 1238.4 | 1356.7 | 1082.6 | 1257.4 | 620.4 | Split only |
| [QEngine 2.7.3 A-KF](qe_a.txt) | A-KF KF4-DenseINT8 | FP8 (default) / 256K | 560.0 | 586.0 | 982.6 | 709.5 | 934.3 | 497.5 | Pass |
| [qwen4_fast 0.4.1](fast2.txt) | UD-IQ4_XS .q4iq | int8 / 64K | 632.0 | 633.6 | 634.7 | 633.4 | 568.2 | 467.1 | Pass |
| [llama.cpp b13917](llama.txt) | UD-IQ4_XS | default / 64K | 243.9 | 253.1 | 254.5 | 250.5 | 236.3 | 180.1 | Pass |
| [llama.cpp b13918](llama18.txt) | UD-IQ4_XS | default / 64K | 241.3 | 252.4 | 255.0 | 249.6 | 236.8 | 178.6 | Pass |
| [llamAmpere 0.9.7](amp97_repeat.txt) | UD-IQ4_XS | SJ-KVaRN 4/4 / 128K | 372.8 | 393.4 | 393.0 | 386.4 | 348.8 | 354.4 | Pass |
| [Strata 0.2.49 · auto](strata2.txt) | GSQ-RCO IQ3_XXS trunk40 | int8 / 64K | 210.8 | 210.7 | 210.5 | 210.6 | 200.0 | 239.3 | Split only |
| [Strata 0.2.49 · DFlash2](strata_df.txt) | GSQ-RCO IQ3_XXS trunk40 | int8 / 64K | 325.0 | 324.7 | 323.9 | 324.5 | 309.6 | 386.7 | Split only |
| [Tundra 0.3.2 · auto](tundra_auto.txt) | GSQ-RCO IQ3_XXS trunk40 | int8 / 64K | 228.1 | 235.4 | 235.1 | 232.9 | 217.7 | 238.6 | Pass |
| [Tundra 0.3.2 · DFlash2](tundra2.txt) | GSQ-RCO IQ3_XXS trunk40 | int8 / 64K | 445.6 | 444.8 | 446.2 | 445.5 | 406.5 | 382.3 | Pass |
| [Basalt-Ampere 0.12.0-ampere.4](basalt2.txt) | UD-IQ4_XS converted to .basalt | int8 / 32K | 395.7 | 479.3 | 477.9 | 451.0 | 463.1 | 373.2 | Pass |
| [NInfer 2027-01-02.8](nin1.txt) | UD-IQ4_XS converted to .ninfer | int8 / 64K | 384.1 | 404.9 | 404.5 | 397.8 | 404.5 | 348.3 | Split only |
| [NInfer 2027-01-02.10](nin10.txt) | UD-IQ4_XS converted to .ninfer | int8 / 64K | 388.3 | 404.1 | 404.3 | 398.9 | 404.2 | 349.0 | Split only |
| [RustingStrata 1.9.8](rust2.txt) | UD-IQ4_XS | f16 / 32K | 127.7 | 146.6 | 147.1 | 140.5 | 145.1 | 132.7 | Split only |
| [MayaEngine 2.0.3](maya_off2.txt) | UD-IQ4_XS | default / 32K | 224.5 | 226.1 | 225.3 | 225.3 | 222.1 | 201.6 | Pass |
| [MayaEngine 2.0.5](maya_off205.txt) | UD-IQ4_XS | default / 32K | 192.8 | 197.5 | 197.4 | 195.9 | 191.4 | 195.3 | Pass |

**Syntax** records Python compilation after the harness removes Markdown fences. “Split only” means the single output failed and each requested file compiled separately after splitting on a line containing only `---`. The JSON preserves `compiles: false` for that case. No generated code or generated tests were executed.

## What changed

- **seppia.** The live baseline had seven slots. v0.9.0 selected two with `seal2` and three with `int8` at 262,144 tokens. Setting `--max-batch 4` on `seal2` brought the last two clients’ time to first token from 0.93 s to 0.06 s. Aggregate throughput stayed close at 891.1 tok/s. The four-slot configuration pinned 16.58 GiB of expert data in host memory.
- **QEngine B.** The server reported a 1,048,576-token lookup corpus that accumulates completed replies. Mean acceptance length rose from 5.21 to 13.61 and 15.76 tokens. The first short sample reached 652.8 tok/s. The 1,082.6 mean includes two repeats. The four-client wave also reused the prompt. Neither number estimates fresh-prompt performance.
- **Strata and Tundra.** With a custom 40-layer trunk and no MTP sidecar, Auto displayed MTP while the native run used lookup. Selecting DFlash2 explicitly changed the short means from 210.6 to 324.5 and 232.9 to 445.5 respectively. Filed [Strata #13451](https://github.com/Niko1221/Strata/issues/13451) and [Tundra #129](https://github.com/alesha-pro/Tundra/issues/129) about the incorrect mode display. The archived alesha-pro Strata fork is tracked through Tundra.
- **MayaEngine.** On the packaged v2.0.3 build the nested flag alone produced a 49-token explanation for the arithmetic check. The B-tree response reached the 16,384-token cap with zero class declarations. Those results are excluded. Supplying `enable_thinking=false` at the request root as well as in `chat_template_kwargs` restored the exact answer. The prompts and token budgets stayed the same. The source-built v2.0.5 averaged 195.9 tok/s versus 225.3 for packaged v2.0.3. The build method changed along with the release.
- **llamAmpere.** The table uses a clean repeat after a wrapper error on the first attempt.

## Procedure

Each server ran alone on loopback. Before timing, a non-streaming request asked for just the sum of 17 and 25. Every listed profile returned exactly `42` after trimming whitespace. Temperature was zero and thinking was requested off. Server startup is excluded. File headers record the requested context limits. This stage did not exercise the full context windows, HumanEval, vision or additional GPUs.

1. [Short code](../../bench/short_code.py) streams the same LRU-cache request three times with a 600-token cap. The harness divides generated tokens by elapsed time after the first token.
2. [Batch](../../bench/batch.py) starts four clients with the same prompt and a 400-token cap each. Each row accounts for 1,600 tokens and zero request errors. A single-slot server can serialize the wave.
3. [B-tree](../../bench/btree.py) asks for two Python files and allows 16,384 tokens. The run copy used a separate output path for each profile. It reports decode speed, syntax and the number of unique class names.
4. To check the saved data from the repository root, run `python3 -B results/gpu0-20270102/verify.py`. This offline check compares the JSON with the sanitized logs and checks both vLLM outputs.

### Launch settings

- **seppia** used `--drafter hybrid --drafter-path "$DFLASH_RADIX" --quant kv=seal2,drafter=int8 --embed-host --ctx 524288`. The int8 variant changes the KV setting and halves the window.
- **QEngine** was built from the pinned revision for `sm_86` and ran B INT4-DenseINT4 and A-KF KF4-DenseINT8 with `--devices 0 --max-ctx 262144`, 32 slots and DFlash2 plus lookup. **qwen4_fast** was already on v0.4.1. It used the CUDA 12 runtime and `--track ud_iq4_xs --mode hybrid`.
- **llama.cpp** used `-np 1 -ngl 99 -fa on -c 65536 --spec-type draft-dflash2 -md "$DFLASH_BF16" --spec-draft-n-max 7 --reasoning-budget 0`. **llamAmpere** used `draft-dflash`, `-c 131072 -ctk sjkvarn4 -ctv sjkvarn4` with the same drafter and cap.
- **Strata and Tundra** used GSQ-RCO IQ3_XXS trunk40, Q8_0 PLE in RAM, a 10,240-expert cache and int8 KV. The explicit DFlash2 profile used the Q4_0 pack with `--draft-tap block-input --draft-conf 0.35 --spec 8`.
- **Basalt-Ampere** used a text-only conversion with `--compat-bf16 --no-vision` and a separate DFlash2 pack. The server placed 6.5 GiB of experts in RAM. **NInfer** used the text and MTP conversion with a separate IQ4_NL n-gram table, six proposal drafts and context lookup.
- **RustingStrata** ran `serve --gpu --backend cuda --device 0 --ctx 32768`. **MayaEngine** used `--dialect qwen4moe --backend cuda --gpus 0 --max-context 32768` with a separate data directory for each build. The v2.0.5 source build used CMake, `MAYA_ENABLE_CUDA=ON` and `Q4_CUDA_ARCHITECTURES=86`.

### vLLM single-card check

**vLLM 0.36.0** served the 42.58 GiB W4A16-FP8PLE checkpoint on GPU 0 using CPU weight offload and disk-backed Engram. The local checkpoint included a compatible tokenizer and chat template. The first launch mixed CUDA toolkit and header versions during FlashInfer sampler compilation. The successful run used the environment's own toolkit and disabled that sampler.

```bash
export CUDA_VISIBLE_DEVICES="$(nvidia-smi -i 0 --query-gpu=uuid --format=csv,noheader)"
export CUDA_HOME="$VIRTUAL_ENV/lib/python3.12/site-packages/nvidia/cu13"
export PATH="$VIRTUAL_ENV/bin:$CUDA_HOME/bin:$PATH"
export VLLM_USE_FLASHINFER_SAMPLER=0 VLLM_WORKER_MULTIPROC_METHOD=spawn
vllm serve "$MODEL" --served-model-name qwen4-35b-a3b \
  --tokenizer "$MODEL/tokenizer-compat" \
  --chat-template "$MODEL/tokenizer-compat/chat_template.jinja" \
  --tensor-parallel-size 1 --pipeline-parallel-size 1 --enforce-eager \
  --max-model-len 4096 --max-num-seqs 1 --max-num-batched-tokens 512 \
  --cpu-offload-gb 6 --gpu-memory-utilization 0.94 \
  --engram-config.disk_offload true --language-model-only \
  --host 127.0.0.1 --port 18192
```

The [non-streaming response](vllm.json) was `42` with a stop finish. The streamed output was `1,2,3,4,5`, followed by one `[DONE]` event. This validates two short requests at a 4,096-token limit. There is no single-card vLLM throughput measurement in the table.
