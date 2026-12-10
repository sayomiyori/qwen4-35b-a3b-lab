# Three RTX 3090s: layer split vs tensor parallel

Measured 10 December 2026 on the same box as everything else: 3× RTX 3090 24 GiB (`sm_86`, 350 W, **no NVLink**), EPYC 7543, 503 GiB RAM, driver 580.178.04.

This page exists because the first multi-card result on this rig was a **layer split**, and a layer split is the wrong default for this model. It hides two different numbers in one config:

- `Strata --layer-split auto --batch N` — the batch leader, but **`DFlash2` never starts under a split**, so every slot drafts with built-in `MTP` and single-stream decode collapses.
- `QEngine --devices 0,1,2` with `FLASH_PAR=tp` — tensor parallel over the same three PCIe cards, `MTP` + prompt-lookup drafts intact.

Nothing here changes the single-card numbers; those live in [`single-rtx-3090-benchmarks.md`](single-rtx-3090-benchmarks.md).

---

## Results

Same three cards, same day, same prompt pair.

| Configuration | 1 stream | 4 streams | 8 streams | 16 streams |
| :--- | ---: | ---: | ---: | ---: |
| `Strata`, layer split, `--batch 4` (MTP) | 173.8 | 559.5 | 585.1 | — |
| `Strata`, layer split, `--batch 8` (MTP) | 173.5 | 560.6 | 829.5 | — |
| **`QEngine`, tensor parallel, 16 slots** | **458.7** | **935.1** | **1,313.5** | **1,611.0** |

That is **×2.64 on single stream** and **×1.58 at eight streams** for a topology change and no new hardware.

Single-stream detail on `QEngine` TP3 (`KF4-DenseINT8` checkpoint, 262 144 ctx, 16 slots, KV pool 2 985 984 tokens):

| Probe | Result | Conditions |
| :--- | ---: | :--- |
| Short code, 600 tok, ×3 | **451.0 / 462.7 / 462.5 → 458.7** | greedy, thinking off |
| B-tree, 11 345 tok out, cold | **400.0**, TTFT 0.08 s | compiles, 10 classes |
| B-tree, 11 345 tok out, warm | **400.0**, TTFT 0.14 s | same weights, second run |
| Per-stream at 16 slots | 100.8–101.1 tok/s | TTFT 0.34–0.51 s |
| Aggregate at 16 slots | **1 611.0 tok/s** | 0 errors |

Scaling from two cards to three on the same engine, same prompt pair:

| | TP2 (cards 0+1) | TP3 (cards 0+1+2) | Δ |
| :--- | ---: | ---: | ---: |
| Short code | 414.2 | **458.7** | +10.7 % |
| B-tree | 380.5 | **400.0** | +5.1 % |
| Aggregate @8 | 1 222 | **1 313.5** | +7.5 % |
| Aggregate @16 | 1 549 | **1 611.0** | +4.0 % |

The third card buys ~5–11 %. It buys **KV pool and context headroom**, not decode speed, which is the same conclusion the single-card depth table already implied.

---

## Cross-check on a foreign prompt set

To compare against the club-3090 table (which counts `temp=0.6` over an 800-word narrative and a quicksort implementation, 3 warmups + 5 runs), both engines were re-run on exactly those prompts. `bench/club_probe.py` is the harness; wall TPS is `completion_tokens / wall_clock`, which is the club's counting rule.

| Engine | Cards | Narrative (temp 0.6) | Code (temp 0.6) | Narrative (T=0) | Code (T=0) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `seppia` `seal2`, 512K | 1 | **240.35** | **402.67** | 251.34 | 414.40 |
| `QEngine` TP3, 262K | 3 | **372.71** | **433.56** | 378.68 | 427.49 |

Read that against the club's own single-card rows on their own rigs: QEngine `296.37 / 452.73` and `Strata` `206.81 / 242.77`.

Three things fall out, and two of them are uncomfortable for the headline in the main README:

1. **`565 tok/s` is a workload, not a ceiling.** On the club's narrative prompt the same card gives **240**, and on their code prompt **403**. Copy-heavy B-tree output is what the drafter loves; an 800-word essay is what it hates. Both numbers are true and neither is "the" speed.
2. **Three cards do not beat one card on their code prompt.** Their single-card QEngine row (with `DFlash2`) reads **452.73**; our three-card TP3 (MTP only) reads **433.56**. More silicon loses to a better drafter. `DFlash2` in QEngine is fixed to the 27B's shapes (`src/dflash.cpp`: hidden 5120, taps 5/19/33/47/61), so Qwen4 cannot use it there at all.
3. **Sampling costs 2.6–4.5 %**, not 10 %. Greedy is faster on both engines and both prompts, which matches the earlier A/B (482.7 vs 474.1 on seppia).

---

## Why layer split collapses, precisely

| Cause | Effect |
| :--- | :--- |
| `DFlash2` does not start under `--layer-split` | `Strata` falls back to `MTP` silently; single stream 565 → 173 |
| `--batch-groups` with `DFlash2` | does not start at all; batch lives on `MTP` |
| `Strata` needs all three cards free at start | otherwise it silently runs on two and the numbers describe something else |
| QEngine on PCIe without peer access | prefill exchanges are host-staged; measured +0.050 ms/token, +0.5 ms/step (host link 25.6 GB/s) |
| QEngine cold start | up to 25 %: the first B-tree run of a fresh boot is not a number, the second one is |

---

## Reproduce

```bash
# tensor parallel on all three cards; refuses to start if any card is busy
bash scripts/qe_tp3.sh

# measurements: short code, B-tree cold + warm, aggregate 4/8/16
bash scripts/qe_tp3_run.sh

# foreign prompt set (club-3090 canonical), on either endpoint
python3 bench/club_probe.py http://127.0.0.1:8080 qwen4-35b-a3b-qengine

# put the box back the way it was: seppia seal2/512K on GPU0, Strata 512K on GPU2
bash scripts/restore-standard.sh
```

`scripts/qe_tp3.sh` stops `seppia` and `Strata` first and exits `3` if any card still holds more than 800 MiB, because a split that quietly loses a card produces numbers that describe a two-card box.

---

## Limits of this page

| Limit | Detail |
| :--- | :--- |
| `DFlash2` on more than one card | not available for Qwen4 in QEngine (27B-shaped drafter); not available under a `Strata` split. Multi-card runs draft with `MTP` only |
| peer access | none between any pair (`nvidia-smi topo -p2p` → `CNS`), so prefill crosses host memory; a P2P-patched driver would move prefill, probably not decode |
| run count | single-stream cells are 3 runs (short) or 1 run (B-tree, cold + warm); aggregate is one wave per stream count |
| context | 262 144 served; KV pool 2 985 984 tokens. 512K on three cards was not re-tested here |
| quality | not re-measured in this configuration; the earlier 8-pack and refusal runs belong to their own rows |
| HumanEval / vision | still not run |

Raw artifacts: [`benchmarks/raw/logs/qe_tp3.txt`](../benchmarks/raw/logs/qe_tp3.txt), [`club_probe_qe_tp3.txt`](../benchmarks/raw/logs/club_probe_qe_tp3.txt), [`club_probe_seppia.json`](../benchmarks/raw/logs/club_probe_seppia.json), [`qe_tp3_startup.log`](../benchmarks/raw/logs/qe_tp3_startup.log).
