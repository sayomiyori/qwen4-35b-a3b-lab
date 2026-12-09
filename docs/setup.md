# Setup

The exact commands that produced the numbers, plus the launchers and how to put the rig back the way it was.

---

## Profiles and ports

| Port | Engine | Weights | Cards | Context |
|---:|---|---|---|---:|
| 8003 | seppia | Unbound v1.1 IQ4_XS + DFlash2 | 0 | 262 144 |
| 8095 | Strata | Unbound v1.1 IQ3_XXS | 2 (512K) / 0,1,2 (batch) | 524 288 or 262 144 |

Day-to-day state is both servers up: seppia on GPU 0, Strata 512K on GPU 2, GPU 1 free.

---

## seppia, one card

```bash
cd /srv/models/weights/seppia
export CUDA_DEVICE_ORDER=PCI_BUS_ID
export CUDA_VISIBLE_DEVICES=0

./bin/seppia serve /srv/models/weights/coding/unbound/IQ4_XS/Qwen4-35B-A3B-Unbound-IQ4_XS-00001-of-00002.gguf \
  --drafter dflash2 --drafter-path /srv/models/weights/coding/dflash2-radix \
  --quant kv=int8 --embed-host --ctx 262144 --port 8003
```

The Unbound IQ4_XS set ships as two shards; the second is the engram table and must sit beside the first with the `-00002-of-00002` name (a symlink is enough).

For deeper context, swap `--ctx 524288` and `--quant kv=seal2`. For 1M, `--quant kv=seal2 --ctx 1048576 --kv-grow` works at load and then crashes during generation on sm_86 — recover with `nvidia-smi -r -i 2`.

---

## Strata, one card, 512K

```bash
cd /srv/models/strata-build/Strata
export LD_LIBRARY_PATH="/srv/models/strata-build/cf/lib:$LD_LIBRARY_PATH"
export PATH="/srv/models/strata-build/cf/bin:$PATH"
export CUDA_DEVICE_ORDER=PCI_BUS_ID
export CUDA_VISIBLE_DEVICES=2

/srv/models/strata-build/venv/bin/python3 terminal/serve/server.py --engine strata \
  --config /srv/models/weights/strata/qwen4-gsq/configs/unbound-512.json
```

The config carries the engine arguments; `unbound-v1.json` is the 262K variant.

---

## Strata, three cards, batch slots

```bash
BATCH=8 CTX=262144 bash /srv/models/strata-build/start-3gpu-batch.sh
```

That launcher stops everything on 8003 and 8095, rewrites `--batch` and `--max-context` in `configs/unbound-3gpu-mtp.json`, and starts the engine with `CUDA_VISIBLE_DEVICES=0,1,2`. Measured with it: **829.5 tok/s over 8 streams**, **559.5 over 4**.

Rules that are easy to get wrong:

```text
cards        CUDA_VISIBLE_DEVICES only — `serve` rejects --gpus with usage text
drafter      DFlash2 does not start under a layer split; batch runs MTP
all three    the split needs every card free at start, otherwise it silently
             runs on two and the numbers describe something else
```

---

## Restoring the day-to-day state

```bash
pkill -9 -f "build/strata"; pkill -9 -f "terminal/serve/server.py"; pkill -9 -f "bin/seppia"
sleep 3
# seppia on GPU 0
# Strata 512K on GPU 2 via the command above
```

Both servers take 40–90 s to come up (weights read from NVMe, expert cache warm-up, DFlash2 graph capture).

---

## Maya, one card

```bash
cd /srv/models/project-maya
export CUDA_VISIBLE_DEVICES=1          # NOT --gpus, that flag breaks here too
export MAYA_Q4_GPU_SCALE=auto
./.venv/bin/python maya.py --config maya-qwen4-ud-iq4_xs-gpu1.json --port 8090
```

The engine binary `build/maya-qwen4moe` speaks a stdin/stdout protocol; `maya.py` is what exposes HTTP.

---

## vLLM W4A16, TP2 (staged, not yet benchmarked)

```bash
export CUDA_VISIBLE_DEVICES=1,2
export NCCL_P2P_DISABLE=1 NCCL_CUMEM_ENABLE=0
PY=$HOME/.local/share/ailab/vllm/bin/python

$PY -m vllm.entrypoints.openai.api_server \
  --model /srv/models/weights/vllm/qwen4-w4a16 \
  --served-model-name qwen4-35b-a3b-w4a16 \
  --trust-remote-code --tensor-parallel-size 2 --disable-custom-all-reduce \
  --engram-config.disk_offload true \
  --max-model-len 262144 --gpu-memory-utilization 0.94 \
  --max-num-seqs 8 --max-num-batched-tokens 8192 \
  --enable-prefix-caching --language-model-only \
  --speculative-config '{"method":"mtp","num_speculative_tokens":2,"index_share_for_mtp_iteration":true}' \
  --port 8017 --host 127.0.0.1
```

Before the first start, `config.json` must say `"model_type": "qwen4_exp"` — the checkpoint ships `qwen4_moe`, which neither transformers 5.22.2 nor vLLM 0.34.0 recognises. Keep the original as `config.json.orig`.

For the 1M variant: `--kv-cache-dtype fp8 --max-model-len 1048576 --max-num-seqs 2 --max-num-batched-tokens 4096 --gpu-memory-utilization 0.95`.

---

## Third-party harness (c1json)

```bash
cd /srv/models/strata-build/Strata/tools/bench/c1json
PY=$HOME/.local/share/ailab/vllm/bin/python        # has tokenizers

$PY c1json_run.py --prompts prompts \
  --tokenizer /srv/models/weights/strata/tokenizer/tokenizer.json \
  --template /tmp/chat_template_c1.jinja \
  --label unbound_1k --out /tmp/c1_unbound_1k.json --sizes 1k --reps 1 \
  -- ../../build/strata --serve --pack ../../packs/unbound-iq3xxs \
     --native ../../unbound/unbound-trunk40.gguf --ple-io ram --kv int8 \
     --max-context 16384 --spec 8 --draft dflash2 \
     --draft-model ../../qwen4-gsq/dflash2-q4_0-sel4.pack
```

The template copy at `/tmp/chat_template_c1.jinja` is the same file with `{% generation %}` / `{% endgeneration %}` stripped — jinja2 does not know those tags.

---

## Building a Strata pack from a stock GGUF

Only GSQ-RCO (`Q2_0` experts) works today:

```bash
PY=$HOME/.local/share/ailab/vllm/bin/python
$PY terminal/tools/qwen4_split_gguf.py --gguf <shard1>.gguf --out <trunk40>.gguf
$PY terminal/tools/strata_pack.py build --gguf <trunk40>.gguf --out packs/<name>
```

For IQ-family quants the generic path is `terminal/tools/iq_pack.py --compat-bf16`, but the resulting pack fails to load in this build:

```text
native dense: duplicate tensor blk.0.ffn_down_shexp.weight
native_experts.txt: layer 0 blob is 1769472 B but its formats make 1703936
```

Unresolved; IQ4_XS packs are not usable yet.
