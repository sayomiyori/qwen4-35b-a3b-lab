# Raw benchmark artifacts

Primary evidence behind the numbers in [`../results.json`](../results.json) and the README tables. Files are copied from the benchmarking host **unedited** — filenames, paths and Russian prompt text are kept as they were, because renaming them would break the link to the run that produced them.

Two rules this directory follows:

1. **Nothing is recomputed.** If a probe recorded `ttft_ms`, that is what is in the file. If it recorded nothing, the field is absent and [`runs.csv`](runs.csv) leaves the cell empty — empty means *not recorded*, never *zero*.
2. **Failed runs stay in.** `sp_ub_panel.json` is a **6/7** panel from before a validator bug was fixed; `sp_ub_panel2.json` is the same panel after the fix. Both are here. The `logs/` subfolder contains a 1M-context run that dies with `HTTP 400` and a `TP1` run that dies with `CUDA out of memory` — those are the point of publishing raw data.

---

## What is here

| File | Produced by | Backs this claim |
| :--- | :--- | :--- |
| `panels/q4sp_light.json` | 7-check panel against seppia on 8003 | 7/7 panel, per-check TTFT and tok/s |
| `panels/q4st_light.json` | same panel, Strata on 8095 | 7/7 |
| `panels/q4gsq_light.json`, `panels/qwen4-35b-gsq_light.json` | same panel, llama.cpp + GSQ-RCO IQ3_XXS on 8086 | 7/7, stock quant baseline |
| `panels/qwen4-unbound_light.json` | llama.cpp + Unbound v1.1, port 8092 | 0/10 refusals row's speed half |
| `panels/qwen4-alesha-unc_light.json` | llama.cpp + alesha uncensored, port 8092 | the 30 % slowdown of the older MTP head |
| `panels/sp_ub_panel.json` | seppia + Unbound, **before** the validator fix | 6/7 — kept as the honest pre-fix state |
| `panels/sp_ub_panel2.json` | seppia + Unbound, after the fix | 7/7 |
| `panels/sp_ub_catalog.json` | single `catalog` check | the "row is missing ≠ stock is unknown" answer |
| `panels/ub_strata_panel.json` | panel, Strata + Unbound | 7/7 on the second engine |
| `sweeps/gsq_n1.json`, `gsq_n3.json`, `gsq_n4.json` | MTP depth sweep (`n=1,3,4`) | "163/162/162 tok/s at depth 1/3, n=4 chosen" |
| `sweeps/q4mtp_final.json`, `q4n4c.json`, `q4combo.json` | final MTP config and quant/KV combinations | the 213 tok/s llama.cpp row |
| `sweeps/q4df_5.json`, `q4df_8.json` | DFlash2 drafter at two spec depths | DFlash2 vs MTP comparison |
| `c1json/c1_unbound_1k.json` | third-party `c1json` harness, 7 prompt kinds at ~1K | `decode_tps` 553.9 max / 205.3 min, `prefill_tps`, `decode_ms`, output token ids |
| `c1json/c1_unbound_8k.json` | same harness at ~8K | the 8K column of the `c1json` table |
| `third_party/llm-serving-bench-UD-IQ4_XS.json` | upstream `sfumato-ai/seppia` reference dataset (`Francesco/llm-serving-bench` v3.3, Dec 5–7) | archived third-party reference figures (`rtx_3090` / `rtx_4090`) compared against our local measurements |
| `logs/vllm_bench.out` | vLLM TP2 bench script | 226.5 tok/s avg of three runs, 227.2 on B-tree, 204.5/337.8/745.2 over 1/4/8 streams |
| `logs/strata_batch.log` | Strata batch-slot run | per-stream lines behind the 4/8-stream aggregates |
| `logs/strata_3gpu.log`, `logs/strata_3gpu_mtp.log` | 3-card layer-split startup and run | the `DFlash2 → MTP` fallback and the 173 tok/s single-stream figure |
| `logs/depth_run.log` | `seppia-depth-probe.py` on seal2 KV | 262K and 512K depth rows, needles **not** found, 1M → `HTTP 400` |
| `logs/maya_gpu1.log` | Maya v1.2.8 on GPU 1 | the 155 tok/s row and its drafting-mode A/B |
| `logs/seppia_sweep_512k.txt`, `logs/seppia_ideal_cu128.txt`, `logs/seppia_ideal_cu134.txt` | `seppia` 512K `cu128` vs `cu134` build & flag sweeps | the +1.6 % `cu134` L2-hint gain and +18.7 % stock vs `Unbound` weight delta |
| `logs/session-ab-compare.txt`, `logs/session-ab-stock-8003.log`, `logs/session-ab-unbound-8013.log` | 8-prompt live operator session A/B | stock `UD-IQ4_XS` beating `Unbound` by +12 % geometric mean |
| `logs/depth-realtext-490k.txt`, `logs/depth-kv-formats-100k.txt` | real-text depth vs synthetic needle & KV format sweep | 246 → 231 tok/s decode at 132K → 484K on real text (`seal2`) |
| `logs/stock-1m.txt` | 1M context verification on stock `UD-IQ4_XS` + `seal2` | 974,063-token needle prompt (2/2 recalled, 3,828 prefill, 136 decode, 23,366 MiB = 22.8 GiB VRAM) |
| `logs/qe_tp3_startup.log`, `logs/qe_tp3.txt`, `logs/club_probe_qe_tp3.txt`, `logs/club_probe_seppia.json` | QEngine 2.1.0 TP3 (MTP fallback) & `club-3090` cross-checks | baseline MTP-only 3-card TP3 run prior to enabling `DFlash2` and bare-metal P2P |
| `logs/seppia_main1212_int8_262k_results.txt`, `logs/seppia_main1212_seal2_512k_results.txt`, `logs/club_probe_seppia_stock_seal2.txt` | `seppia` `main` `d1d7b4f` (CUDA 13.5) short code, B-tree & `club-3090` probes | **691.2 tok/s** (`int8` 262K), **680.0 / 481.7 tok/s** (`seal2` 512K), **297.2 tok/s** greedy narrative |
| `logs/qe_1gpu_dflash2_results.txt`, `logs/qe_tp2_dflash2_results.txt`, `logs/qe_tp3_dflash2_results.txt`, `logs/qe_rep3_dflash2_results.txt` | `QEngine` 2.2.0 (`ad5e020`) + `DFlash2` without P2P (`CNS`) & `--replicas 3` | 1-card `508.6 / 470.7 / 1,004.1 @8`; no-P2P TP2 `557.6` & TP3 `588.8`; `--replicas 3` **3,026.8 @24 / 3,425.6 tok/s @32** |
| `logs/p2p_owner_verify.txt`, `logs/p2p_bandwidth.txt` | bare-metal BAR1 P2P DMA & bandwidth probes (`nvidia-open-p2p/580.196.07` DKMS) | `PASS` (`delta=0`) and **26.31–26.37 GB/s** `cudaMemcpyPeerAsync` across all 6 GPU pairs `0↔1↔2` |
| `logs/qe_tp2_p2p_boot_lines.txt`, `logs/qe_tp2_p2p_dflash2_results.txt`, `logs/qe_tp3_p2p_boot_lines.txt`, `logs/qe_tp3_p2p_dflash2_results.txt` | `QEngine` 2.2.0 + `DFlash2` + native BAR1 P2P (`P2P SM stores`) | TP2 **686.0** short / **591.6** B-tree / **2,308.1** @16; TP3 **734.6** short / **571.8** B-tree / **1,889.7** @8 / **2,610.3** @16 |
| `logs/club_probe_qe_1gpu_dflash2.txt`, `logs/club_probe_qe_tp2_dflash2.txt`, `logs/club_probe_qe_tp2_p2p_dflash2.txt`, `logs/club_probe_qe_tp3_dflash2.txt`, `logs/club_probe_qe_tp3_p2p_dflash2.txt` | canonical `club-3090` 800-word essay + quicksort probe (`temp=0.6` & `T=0`, 3 warmups + 5 runs) | Issue #1 verification: TP2 P2P **601.6 wall (`613.8` dec) code / 398.7 prose** reproducing upstream `607.7 / 396.3`; TP3 P2P **625.7 wall (`636.9` dec) / 422.2** |
| `logs/humaneval_seppia_seal2.txt`, `logs/humaneval_qe_akf_tp3.txt`, `logs/humaneval_qe_b_tp3.txt` | 164-task OpenAI HumanEval (`bench/humaneval_probe.py`, isolated `python -I`) | **153/164 (93.3 %)** on `seppia` (`791.3` dec) and `QEngine A-KF TP3` (`813.0` dec); **151/164 (92.1 %)** on `QEngine B TP3` (`848.2` dec) |
| `logs/seppia_hybrid_suffix_ab.txt`, `logs/club_probe_seppia_hybrid.txt` | `seppia` `--drafter hybrid --suffix-corpus` (`37M` agent corpus, `seal2` 512K) vs `dflash2` | **807.2 tok/s** code-edit (+2.1 %) & **500.4 tok/s** B-tree (+3.9 %), `-5.9 %` on short code (`639.9`) |
| `logs/qe_b_1gpu_boot_lines.txt`, `logs/qe_b_1gpu_dflash2_results.txt`, `logs/club_probe_qe_b_1gpu.txt`, `logs/qe_b_tp2_p2p_boot_lines.txt`, `logs/qe_b_tp2_p2p_results.txt`, `logs/club_probe_qe_b_tp2_p2p.txt`, `logs/qe_b_tp3_p2p_boot_lines.txt`, `logs/qe_b_tp3_p2p_results.txt`, `logs/club_probe_qe_b_tp3_p2p.txt`, `logs/qe_b_rep3_results.txt` | `QEngine` 2.2.0 Checkpoint `B` (`INT4-DenseINT4`) + `DFlash2` + BAR1 P2P across `1×`, `TP2`, `TP3`, `--replicas 3` | 1× **522.7 / 1,134.5 @8**; TP2 **666.5 / 689.5 B-tree / 2,084.0 @16**; TP3 **714.4 / 586.6 B-tree / 2,704.3 @16**; `--replicas 3` **3,703.4 @32 / 4,037.5 @48** |
| `logs/nvml_unit_check.txt`, `logs/gddr6x_oc_seppia_results.txt`, `logs/gddr6x_oc_qe_b_1gpu_results.txt`, `logs/gddr6x_oc_qe_b_tp3_results.txt`, `logs/club_probe_qe_b_tp3_oc1000.txt`, `logs/gddr6x_oc_qe_b_rep3_results.txt` | NVML `2×` clock-offset unit probe + reversible `+1000 MHz` real GDDR6X OC (`10,501 MHz`, NVML `+2000`, reset to `0`) | `seppia`: **716.2 / 702.1**; `QEngine B`: **543.5** (1×), **737.5** (TP3), **4,441.0 @48** (`--replicas 3`, +10.0 %) |
| `logs/refusal_stock_ud.txt`, `logs/stock_gpu1_parity.txt`, `logs/uncensored_unbound_v11_results.txt`, `logs/club_probe_unbound_v11.txt`, `logs/humaneval_unbound_v11.txt`, `logs/seppia_unbound_v11_perf.txt` | `Unbound v1.1 IQ4_XS` full suite on GPU 1 (`:8013`, `seppia main d1d7b4f`, `seal2` 512K) vs Stock `UD-IQ4_XS` (`:8003` / GPU 1 parity) | GPU 1 parity **679.6** vs `680.0`; Unbound v1.1 **617.0** short (`-9.3 %`), **712.2** edit (`-9.9 %`), **153/164 HumanEval** (`707.8` dec, `-10.6 %`), **0/10** refusals (both) |
| `logs/uncensored_sc117_ud_results.txt`, `logs/club_probe_sc117_ud.txt`, `logs/humaneval_sc117_ud.txt`, `logs/seppia_sc117_ud_perf.txt` | `SC117/Qwen4-35B-A3B-abliterated-UD-GGUF` (`UD-IQ4_XS`) full suite on GPU 1 (`:8013`, `seppia main d1d7b4f`, `seal2` 512K) | Uncensored winner: **652.8** short (`-4.0 %`), **770.7** edit (`-2.5 %`), **155/164 (94.5 %) HumanEval** (`775.6` dec), `club_probe` greedy **317.7 / 521.3**, **0/10** refusals |
| `logs/seppia_main1213_gpu0_verify.txt` | Live GPU 0 (`:8003`, `seppia main d1d7b4f`) verification via `bench/{short_code,btree,refusal,panel}.py` | **684.5** short (`681.9 / 686.6 / 684.9`), **484.5** B-tree (`11,450` tok, `compiles=True`, `10` classes), **0/10** refusals, standalone `panel.py` `4/7` |
| `logs/seppia_main1215_vision_gpu0.txt` | Live GPU 0 (`:8003`, `seppia main d1d7b4f` + `mmproj-BF16.gguf`) Vision benchmark via `bench/vision_probe.py` | **6/7** visual panel (`ocr_serial` misread `LAB-3090-V42` as `LAB-3890-U42`), cold sweep **374.6 → 334.2 tok/s** (`400×400`..`2560×1440`), `4×800×600` **380.7 tok/s**, image prefix reuse `none` (`0.97×`), post-vision text **678.2 tok/s** (`20.0 GiB` peak) |

`runs.csv` is generated, not authored:

```bash
python bench/parse_raw.py    # 137 rows, one per measured request
```

Columns: `source_file, base, model, port, workload, prompt_tokens, completion_tokens, ttft_ms, wall_s, decode_tps, prefill_tps, ok, note`.

---

## Port map

The probes recorded the port they talked to, not the engine name. To keep that honest, `runs.csv` carries the port as recorded instead of an inferred engine label:

| Port | Engine | Weights |
| ---: | :--- | :--- |
| 8003 | seppia | Stock `UD-IQ4_XS` (Dec 10–12) or `Unbound v1.1 IQ4_XS` (Dec 8–9) + `DFlash2` |
| 8013 | seppia (GPU 1 A/B) | Isolated A/B harness on GPU 1 (`Stock` parity `679.6`, `Unbound v1.1 IQ4_XS`, uncensored candidates) |
| 8080 | QEngine 2.2.0 / 2.1.0 | `KF4-DenseINT8` (`A-KF`) & `INT4-DenseINT4` (`B`) + `DFlash2` (`1×`, `TP2`, `TP3`, `--replicas 3`) |
| 8095 | Strata (fork) | Unbound v1.1 IQ3_XXS, 262K or 512K |
| 8086 | llama.cpp b13004 | GSQ-RCO IQ3_XXS (stock profile) |
| 8092 | llama.cpp b13004 | Unbound v1.1 / alesha uncensored profiles |
| 8090 | Maya v1.2.8 | UD-IQ4_XS |

---

## What is deliberately absent

- **Per-request logs for the headline single-stream rows.** The 565 / 507.6 / 541.2 figures come from probe scripts in [`../../bench/`](../../bench), which print a per-run line to stdout; those stdout captures were not kept per run. Re-running a probe regenerates them in a minute.
- **Full engine stdout for each run.** Startup and batch logs are here; the multi-hour conversational logs are not.
- **Redactions.** None. These files contain `127.0.0.1` URLs, `/srv/models/...` paths and the models' own answers — no credentials, no public IPs, nothing from outside this host.
