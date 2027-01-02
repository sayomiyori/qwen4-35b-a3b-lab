# Setup

The exact commands that produced the numbers, plus the launchers and how to put the rig back the way it was.

---

## What ships in this repository, and what you bring yourself

Nothing here is a turnkey install. The repo carries the commands, the launchers, the probes and the raw outputs; the weights and the engine binaries are large, licensed separately, and are yours to fetch.

| In the repo | Where |
| :--- | :--- |
| Every launch command, with the flags that mattered | this file |
| The launchers that produced the tables | [`scripts/`](../scripts) — `seppia-start-one-card.sh`, `strata-start-512k.sh`, `start-3gpu-batch.sh`, `qe_tp2.sh`, `qe_tp3.sh`, `qe_replicas3.sh`, `vllm-start-*.sh`, `restore-standard.sh` |
| Probe harness (TTFT, decode, prefill, needles, batch, refusals, 7-check panel) | [`bench/`](../bench) — stdlib Python, no deps |
| Raw measured output (panel JSONs, `c1json` runs, vLLM/Strata logs) | [`benchmarks/raw/`](../benchmarks/raw) |
| Engine startup logs and the rig snapshot | [`logs/`](../logs) |
| Curated numbers with conditions | [`benchmarks/results.json`](../benchmarks/results.json) |

| You prepare | Why it is not here |
| :--- | :--- |
| GGUF weights (19.3 GiB `IQ4_XS`, 19.0 GiB `UD-IQ4_XS`, 14.8 GiB `IQ3_XXS`) | license and size; links in [`weights.md`](weights.md) |
| `DFlash2` drafter pack (213 MiB `q4_0-sel4` or 754 MB Radix) | separate download from the weights |
| Engine binaries: `seppia` `v0.8.2` (`ddf065c` live) / `v0.8.5` / `v0.8.6-pre`, `QEngine` 2.5.0 / 2.4.0 / 2.2.0, `qwen4_fast` v0.4.1, `llamAmpere` v0.9.1.2, `Strata` `ead3842`, `llama.cpp` `b13413` / `b13004`, `Maya` v1.2.8 | each is its own build with its own `sm_86` flags; versions and dates in [`engines.md`](engines.md) |
| Strata "pack" built from your GGUF (`strata_pack.py`, GSQ-RCO `Q2_0` experts only) | derived data, ~15 GiB; build steps below |
| `tokenizer.json` + a chat template with `{% generation %}` stripped | the pack's tokenizer is llama.cpp format and is rejected by `tokenizers`; see the traps table |
| Linux + CUDA 12.8+, driver 580.178.04 or newer, 24 GiB per card | macOS/Windows were not tested |

If a command in this file names a path under `/srv/models/...`, that is the author's layout, not a requirement — substitute your own and keep the relative structure (`weights/<engine>/...`) so the launchers stay readable.

---

## Profiles and ports

| Port | Engine | Weights | Cards | Context |
|---:|---|---|---|---:|
| 8003 | seppia (`v0.8.2` `ddf065c`, CUDA 13.4, `Tree-DFlash2 int8 + Suffix`, `40/40` VRAM, `22.02 GiB`) | stock `UD-IQ4_XS` + `Tree-DFlash2` | 0 | 524 288 (`seal2`) |
| 8095 | Strata | Unbound v1.1 IQ3_XXS | 2 (512K) / 0,1,2 (batch) | 524 288 or 262 144 |

Day-to-day state is both servers up: `seppia v0.8.2` (`ddf065c`) on GPU 0 (kept on `v0.8.2` while `v0.8.6` finalizes `#605` / `#639`), Strata 512K on GPU 2, GPU 1 free for isolated benchmarks.

---

## seppia, one card

```bash
cd /srv/models/seppia134
export CUDA_DEVICE_ORDER=PCI_BUS_ID
export CUDA_VISIBLE_DEVICES=0

# Daily 512K speed profile (680.0 tok/s short code, 481.7 B-tree, 19.6 GiB idle VRAM)
./bin/seppia serve /srv/models/weights/coding/Qwen4-35B-A3B-UD-IQ4_XS/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf \
  --drafter dflash2 --drafter-path /srv/models/weights/coding/dflash2-radix \
  --quant kv=seal2 --embed-host --ctx 524288 --port 8003
```

Swap to `SC117/Qwen4-35B-A3B-abliterated-UD-GGUF` (`UD-IQ4_XS`, **652.8 tok/s** short code, **155/164 = 94.5 %** HumanEval, `0/10` refusals — uncensored winner) or `/srv/models/weights/coding/unbound/IQ4_XS/Qwen4-35B-A3B-Unbound-IQ4_XS-00001-of-00002.gguf` (`617.0 tok/s`) when you need an explicitly abliterated checkpoint, or `--quant kv=int8 --ctx 262144` for peak short-code speed (**691.2 tok/s**). Both `IQ4_XS` sets ship as two shards; the second shard is the engram table and must sit beside the first with the `-00002-of-00002` name (a symlink is enough).

For **1M context**, keep `--quant kv=seal2 --ctx 1048576` (**974 063** tokens verified on stock `UD-IQ4_XS`, `136 tok/s` decode, 2/2 needles, `22.8 GiB` VRAM). Do **not** run 1M with `--quant kv=int8`: `int8` KV loads at 1M and crashes during generation on `sm_86` (`qsa_indexer.cu:1409`).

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

That launcher stops everything on 8003 and 8095, rewrites `--batch` and `--max-context` in `configs/unbound-3gpu-mtp.json`, and starts the engine with `CUDA_VISIBLE_DEVICES=0,1,2`. Measured with it: **829.5 tok/s over 8 streams**, **559.5 over 4**. On the same three cards, `QEngine 2.4.0` beats layer split across every regime: **915.9 solo / 2,731.7 @16 / 2,818.0 @32** (`B`) and **769.6 solo / 1,908.8 @8 / 2,738.4 @16** (`A-KF`) with BAR1 P2P (`TP3`), **2,014.1 @8 / 2,781.4 @16** (`mixed 2+1`), or **4,729.0 tok/s @48** (`--replicas 3` `B`).

Rules that are easy to get wrong:

| Rule | What happens when you break it |
| :--- | :--- |
| Cards are set with `CUDA_VISIBLE_DEVICES` only | `serve` rejects `--gpus` with usage text and no explanation |
| `DFlash2` does not start under a layer split | the engine falls back to `MTP` silently, single-stream drops to 173.5 tok/s |
| Every card must be free when the split starts | the split drops the busy one and the run silently describes two cards |

---

## Restoring the day-to-day state

```bash
# If GPU 0 seppia is managed by a Restart=always systemd unit (e.g. hardpro-seppia-brain.service):
systemctl --user stop hardpro-seppia-brain.service
# For manual/orphan processes:
pkill -9 -f "build/strata"; pkill -9 -f "terminal/serve/server.py"; pkill -9 -f "bin/seppia"
sleep 3
# Then restart via systemctl --user start hardpro-seppia-brain.service (GPU 0)
# and Strata 512K on GPU 2 via the command above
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

## vLLM W4A16, TP2 and PP2

For a single card use the [v0.36.0 TP1 smoke test recipe](../results/gpu0-20270102/README.md#vllm-single-card-check) with CPU weight offload. The two-card procedure below is for v0.34.0. Without CPU weight offload the 42.58 GiB checkpoint occupied 23.08 GiB of a 23.56 GiB card at TP1 and left too little room for KV ([log](../logs/engines/vllm-tp1-oom.log)).

```bash
export CUDA_VISIBLE_DEVICES=1,2
export NCCL_P2P_DISABLE=1 NCCL_CUMEM_ENABLE=0
PY=$HOME/.local/share/ailab/vllm/bin/python

$PY -m vllm.entrypoints.openai.api_server \
  --model /srv/models/weights/vllm/qwen4-w4a16 \
  --served-model-name qwen4-35b-a3b-w4a16 \
  --trust-remote-code --chat-template /tmp/chat_template_c1.jinja \
  --tensor-parallel-size 2 --disable-custom-all-reduce \
  --engram-config.disk_offload true \
  --max-model-len 262144 --gpu-memory-utilization 0.94 \
  --max-num-seqs 8 --max-num-batched-tokens 8192 \
  --enable-prefix-caching --language-model-only \
  --speculative-config '{"method":"mtp","num_speculative_tokens":2,"index_share_for_mtp_iteration":true}' \
  --port 8017 --host 127.0.0.1
```

Before the first start, `config.json` must say `"model_type": "qwen4_exp"` — the checkpoint ships `qwen4_moe`, which neither transformers 5.22.2 nor vLLM 0.34.0 recognises. Keep the original as `config.json.orig`.

Measured with this launcher: **226.5 tok/s** single stream (three runs: 233.2 / 227.5 / 218.9), **227.2 tok/s** on the B-tree (`prompt=184 out=9401`, compiles), **204.5 / 337.8 / 745.2** over 1 / 4 / 8 streams. Full output: [`benchmarks/raw/logs/vllm_bench.out`](../benchmarks/raw/logs/vllm_bench.out).

For aggregate throughput instead of per-stream speed, PP2 with narrow context and many slots wins:

```bash
# scripts/vllm-start-pp2-24slots.sh 8192 24
# --pipeline-parallel-size 2 --max-model-len 8192 --max-num-seqs 24 --max-num-batched-tokens 8192
```

That configuration held **1,697 tok/s** over 24 concurrent requests (854.9 at 8, 1,423.7 at 16, 1,687.9 at 48). Two hard constraints found the hard way:

| Constraint | Detail |
| :--- | :--- |
| `--max-num-batched-tokens 32768` under PP2 | breaks KV planning on the last stage: `0 KV cache blocks fit`, the engine never starts. Keep 8192 |
| `--max-num-seqs` above 24 | does not crash and does not help: aggregate flattens near 1,700 tok/s and extra requests run at ~35 tok/s each |

For the 1M variant: `--kv-cache-dtype fp8 --max-model-len 1048576 --max-num-seqs 2 --max-num-batched-tokens 4096 --gpu-memory-utilization 0.95`. It does not fit: at 262,144 the KV cache capacity is 487,709 tokens, four times short of 1M.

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

---

## QEngine 2.4.0 / 2.5.0 + adaptive `DFlash2` (`TP2`, `TP3`, `mixed 2+1`, and `--replicas 3`)

`QEngine` (`bpx03/QEngine`, v2.4.0 `b6e103c` / v2.5.0, built against CUDA 13.5) supports `RadixArk/Qwen4-35B-A3B-Dflash2` natively on Qwen4-35B-A3B (`src/flash/flash_dfl.cuh`) across single-GPU, tensor-parallel (`TP2`, `TP3`), hybrid (`--replicas mixed`), and replica-parallel (`--replicas 3`) modes. Point `FLASH_DFLASH_MODEL` at `model.safetensors` (or symlink `<model_dir>/dflash2`) and verify the startup log prints `[flash] DFlash2 drafter: 0.27 GB per card` rather than `MTP drafts`:

```bash
# TP2 on GPUs 0,1 (262K ctx, adaptive DFlash2: 833.2 short / 2,829.8 @32 on B)
bash scripts/qe_tp2.sh

# TP3 on GPUs 0,1,2 (FLASH_PAR=tp, 262K ctx, 3.07M KV token pool: 915.9 short / 2,818.0 @32 on B)
bash scripts/qe_tp3.sh

# 3 independent 262K replicas sharing one 20.8 GB pinned host n-gram table (4,729.0 B @48 stock / 4,040.6 @64)
bash scripts/qe_replicas3.sh

# Switch any multi-GPU launcher to Checkpoint B (INT4-DenseINT4) via QE_MODEL override:
QE_MODEL=/srv/models/qengine-build/models/Qwen4-35B-A3B-INT4-DenseINT4-QEngine bash scripts/qe_tp3.sh
```

### Permanent bare-metal PCIe BAR1 P2P on 3× RTX 3090 (no NVLink)

Stock NVIDIA drivers disable GPU-to-GPU PCIe peer access on consumer RTX 3090 cards (`nvidia-smi topo -p2p` reports `CNS`). On a bare-metal Linux host with **3× 32 GiB Resizable BAR** enabled (BIOS + `Cinderella-Man/geforce-bar1-resize` on GPU 1, BMC VGA owning `boot_vga=1`), full 3-way BAR1 P2P (`OK` across all 6 directions, `26.30–26.40 GB/s` uni / `51.96–52.14 GB/s` bi / `1.03–1.06 us`) stays active across kernel/driver updates with four persistent pieces (plus [`scripts/nvidia-p2p-rebuild.sh`](../scripts/nvidia-p2p-rebuild.sh) for future major driver upgrades):

1. **BAR1 hardware unlock (`gpu-unlock` DKMS + `geforce-bar1-resize`)** with `gpu_unlock.targets=all iommu=pt` in `/etc/default/grub` and `softdep nvidia pre: gpu_unlock` in `/etc/modprobe.d/nvidia-p2p.conf`.
2. **Patched open kernel modules (`nvidia-open-p2p/<driver_ver>` DKMS)** built from `NVIDIA/open-gpu-kernel-modules` with `aikitoria`'s `580-p2p` static-BAR1 peer patch (`AUTOINSTALL="yes"`, installed into `/lib/modules/<kver>/updates/dkms/`). After a manual major NVIDIA driver upgrade, run `sudo /usr/local/sbin/nvidia-p2p-rebuild.sh --driver <ver> --reload` (or `--check` to verify DKMS + ACS + `topo -p2p`).
3. **Root-port PCIe ACS disable (`nvidia-p2p-acs.service`)** running `setpci -s <root_port> ECAP_ACS+0x6.w=0000` on each GPU's upstream PCIe root port (`80:01.1`, `80:03.1`, `c0:03.1`) plus `nvidia-smi -pm 1` at boot.
4. **`unattended-upgrades` package blacklist** (`/etc/apt/apt.conf.d/99-nvidia-p2p-blacklist`) preventing background apt upgrades from silently replacing the DKMS modules or desyncing userland `libnvidia-compute` from the loaded kernel module.
