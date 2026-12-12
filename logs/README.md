# Engine logs

Startup and runtime output, copied from the benchmarking host unedited except for the file name. These are here because a tok/s figure is not reproducible without the flags, the weight layout and the drafter the engine actually chose — and engines are honest about that only in their startup banner.

| File | What it shows |
| :--- | :--- |
| `engines/seppia-262k-startup.log` | seppia v0.6.3 banner: `dense=int8 expert=iq4_xs`, **`kv fp8`**, 262,144 tokens, `DFlash2 drafter`, 5.1 s to ready, plus one request with `decode_graph=ON spec_graph=ON l2_hints=OFF(built with CUDA 12.8, needs 13.4+)` |
| `engines/strata-512k-startup.log` | Strata `unbound-512.json`: `drafting: DFlash2 alone`, 11.28 GiB of experts at 34.20 GiB/s, context 524288 — the 512K single-card depth profile |
| `engines/strata-unbound-512k-startup.log` | Strata Unbound pack startup + 262,144-context panel and B-tree validation runs (file name retained from host capture) |
| `engines/vllm-tp2-startup.log` | vLLM 0.34.0 TP2: Marlin W4A16, PLE disk offload, chat template required, 262,144 context (`kv_cache_dtype=auto` BF16) |
| `engines/vllm-pp2-startup.log` | PP2 at 32768 context, 8 slots |
| `engines/vllm-pp2-24slots-startup.log` | PP2 at 8192 context (`max_num_seqs=48` ceiling sweep confirming plateau around 24 active streams / 1,697 tok/s) |
| `engines/vllm-tp1-oom.log` | **the run that cannot work**: 23.08 GiB of weights on a 23.56 GiB card, `CUDA out of memory`. Kept because it is the reason vLLM needs two cards here |

Two details worth knowing before reading a number off these logs:

- **seppia reports `kv fp8` while the launch flag is `--quant kv=int8`.** The flag is what the tables cite; the banner is what the engine thinks it is doing. If you compare against a third-party figure, match on the flag *and* the banner.
- **Strata's card choice comes from `CUDA_VISIBLE_DEVICES` only.** `serve` has no `--gpus` flag, and a card that is busy at split time is dropped without failing the run — the log says so, and afterwards the numbers describe fewer cards than you think.

Rig snapshots with driver, PCIe link state, topology, DKMS status and P2P support: [`rig/rig-snapshot-2026-12-12-p2p.txt`](rig/rig-snapshot-2026-12-12-p2p.txt) (driver `580.196.07` + `nvidia-open-p2p` & `gpu-unlock` DKMS, `nvidia-smi topo -p2p r/w` → `OK` across all 3 cards) and [`rig/rig-snapshot-2026-12-09.txt`](rig/rig-snapshot-2026-12-09.txt) (initial stock `580.178.04` `CNS` baseline).

Benchmark outputs, panel JSONs and the machine-readable table live in [`../benchmarks/raw/`](../benchmarks/raw/).
