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
| `third_party/llm-serving-bench-UD-IQ4_XS.json` | `Francesco/llm-serving-bench` v3.3, run against seppia on UD-IQ4_XS | an outside harness's own schema (TTFT, per-request metrics) against this rig |
| `logs/vllm_bench.out` | vLLM TP2 bench script | 226.5 tok/s avg of three runs, 227.2 on B-tree, 204.5/337.8/745.2 over 1/4/8 streams |
| `logs/strata_batch.log` | Strata batch-slot run | per-stream lines behind the 4/8-stream aggregates |
| `logs/strata_3gpu.log`, `logs/strata_3gpu_mtp.log` | 3-card layer-split startup and run | the `DFlash2 → MTP` fallback and the 173 tok/s single-stream figure |
| `logs/depth_run.log` | `seppia-depth-probe.py` on seal2 KV | 262K and 512K depth rows, needles **not** found, 1M → `HTTP 400` |
| `logs/maya_gpu1.log` | Maya v1.2.8 on GPU 1 | the 155 tok/s row and its drafting-mode A/B |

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
| 8003 | seppia | Unbound v1.1 IQ4_XS + DFlash2 |
| 8095 | Strata (fork) | Unbound v1.1 IQ3_XXS, 262K or 512K |
| 8086 | llama.cpp b13004 | GSQ-RCO IQ3_XXS (stock profile) |
| 8092 | llama.cpp b13004 | Unbound v1.1 / alesha uncensored profiles |
| 8090 | Maya v1.2.8 | UD-IQ4_XS |

---

## What is deliberately absent

- **Per-request logs for the headline single-stream rows.** The 565 / 507.6 / 541.2 figures come from probe scripts in [`../../bench/`](../../bench), which print a per-run line to stdout; those stdout captures were not kept per run. Re-running a probe regenerates them in a minute.
- **Full engine stdout for each run.** Startup and batch logs are here; the multi-hour conversational logs are not.
- **Redactions.** None. These files contain `127.0.0.1` URLs, `/srv/models/...` paths and the models' own answers — no credentials, no public IPs, nothing from outside this host.
