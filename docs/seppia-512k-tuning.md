# seppia at 512K: what actually moves the number

Measured 10 December 2026 on GPU1 of the 3× 3090 box, while the production seppia (8003) and Strata (8095) stayed up on GPU0/GPU2. Every config below is the same 512K profile: `--quant kv=seal2 --embed-host --ctx 524288`, `DFlash2`, `UD-IQ4_XS`, greedy, thinking off.

The result is short and it is not what the flags suggested.

**Read the Δ column, not the absolute value.** The initial Dec 10 sweep tables below use the v0.6.4 `cu134` runs 2-5 mean (**640.9** short code, **475.4** B-tree; later `2582038` steady state read **644.6 / 477.5**). Rebuilding `seppia` `main` **`d1d7b4f`** on 12 December 2026 (CUDA 13.5, `l2_hints: true`, fused `qwen4` RMSNorm/QKV/router/engram kernels `#141/#143/#145/#146`) pushed the exact same 512K `seal2` profile to **680.0 tok/s** short code (**+5.5 %**) and **481.7 tok/s** B-tree (**297.2 tok/s** greedy narrative), and **691.2 tok/s** (`692.1` peak) on `int8` 262K.

---

## The two builds

`seppia doctor --json` on the shipped `v0.6.3` binary said `l2_hints: false, reason: built with CUDA 12.8, needs 13.4+`. Both `v0.6.4` (`cu134`) and the Dec 12 `main d1d7b4f` rebuild (`build.cuda_toolkit: "13.5"`, `version: "0.6.4"`) enable `l2_hints: true` on this host (`cuda_driver_version: 13000`, `cuda_runtime_version: 13020`; note `has_l2_evict_first` still reports `false` because `"runtime 13.2, needs 13.4+"`). First, the Dec 10 `cu128` vs `cu134` builds ran on identical weights and flags:

| Metric (512K profile, stock `UD-IQ4_XS`) | v0.6.3 `cu128` (l2 hints **off**) | v0.6.4 `cu134` (l2 hints **on**) | Δ |
| :--- | ---: | ---: | ---: |
| Short code, 600 tok, steady (runs 2–5 mean) | 630.8 | **640.9** | +1.6 % |
| B-tree, 8 946 tok out | 469.4 | **475.4** | +1.3 % |
| Decode at 100K depth | 207 | **209** | +1.0 % |
| Decode at 487K depth | 177 | **179** | +1.1 % |
| Cold prefill at 487K (wall 92.5 s) | ~5 250 | ~5 270 | — |
| Needles at 100K / 487K | 2/2 · 2/2 | 2/2 · 2/2 | — |
| VRAM | 21 742 MiB | 21 742 MiB | — |

Small, consistent, and free: +1–1.6 % on four different metrics is not noise. Take the build.

---

## The flag sweep: nothing there

All rows `cu134`, stock weights, 3 warmups + 3 runs, short code, plus a 100K needle:

| Config | Short code | 100K decode |
| :--- | ---: | ---: |
| `cu128` build (control) | 629.7 | ok |
| **`cu134`, defaults** | **627.9** | ok |
| `--profile 3090` | 625.9 | ok |
| `--draft-tokens 7` | 626.4 | ok |
| `--draft-tokens 7 --min-confidence 0.35` | 625.8 | ok |
| `--draft-tokens 7 --min-confidence 0.2` | 625.2 | ok |
| `--draft-tokens 5` | **544.5** | ok |

The defaults are already at the ceiling: `--draft-tokens` is effectively maxed for `DFlash2` (`block_size-1`), so adding it changes nothing, and the adaptive confidence threshold only ever costs drafts. Lowering the window to 5 costs **-13 %**, which is the useful half of the result: the knob is real, and it is already turned up.

---

## The thing that actually moved it: the weights

| Weights, same 512K profile, same card | Short code | B-tree | Δ vs Unbound |
| :--- | ---: | ---: | ---: |
| `Unbound v1.1 IQ4_XS` (previous standard) | 540 | 439.7 | — |
| **stock `UD-IQ4_XS`** | **640.9** | **475.4** | **+18.7 % / +8.1 %** |

Same 4-bit size class, same engine, same KV, same context. The uncensored `Unbound` set costs **18.7 % on short code** and 8.1 % on long code. That is the single largest free win found on this card since the engine was chosen, and it costs nothing in quality: `UD-IQ4_XS` is the reference set with published KLD (mean 0.0532, top-1 91.83 %), and it is what every upstream table is measured on.

The trade is behavioural, not numerical: `Unbound` was picked for its **0/10 refusals** on the borderline prompt set. Moving to stock weights trades that for the speed. Both are one flag apart.

---

## The config (GPU 0 history and current `v0.8.2` default)

```bash
# Baseline Dec 12 d1d7b4f launch (680.0 tok/s short code, 19.6 GiB idle VRAM);
# live GPU 0 service now runs seppia v0.8.2 (ddf065c, CUDA 13.4, Tree-DFlash2 int8 + Suffix, 40/40 resident, 22.02 GiB):
/srv/models/seppia134/bin/seppia serve \
  /srv/models/weights/coding/Qwen4-35B-A3B-UD-IQ4_XS/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf \
  --drafter dflash2 --drafter-path /srv/models/weights/coding/dflash2-radix \
  --quant kv=seal2 --embed-host --ctx 524288 \
  --model-id qwen4-35b-a3b --device 0 --host 0.0.0.0 --port 8003
```

*(Release timeline on this host: Dec 12 `main d1d7b4f` reached `680.0` short / `481.7` B-tree on `seal2 512K` with 1 slot; Dec 22 Stage 33 moved live GPU 0 to **`v0.8.2` (`ddf065c`, CUDA 13.4, `Tree-DFlash2 int8 + Suffix`)** for PR `#507` SealKV self-eviction safety and `9,622 tok/s` `seal2` / `10,407` `int8` prefill at `104K` (`22.02 GiB` VRAM, 40/40 resident); Dec 25 Stage 34 tested `v0.8.5` (`1,330.4 @8 int8`, `155/164 HE` in `41.1 s`) and caught the 9.4× SealKV prefill regression [`#605`](https://github.com/sfumato-ai/seppia/issues/605); Dec 26 Stage 35 validated **`v0.8.6-pre` (`62c734ba`, `cu135`)**, confirming the `#605` fix at **`7,665 tok/s` (`13.6 s`)** on `104K` `seal2` and **`1,255.2 @4` / `1,206.2 @8`** batching while flagging `#639` `--gpu-plan` pinning. Live GPU 0 remains on `v0.8.2` pending the tagged `v0.8.6` release.)*

| 512K profile, measured (`v0.6.4 cu134` → `main d1d7b4f`) | Value |
| :--- | ---: |
| Short code, steady | 640.9 → **680.0 tok/s** |
| B-tree (`8 946` → `11 450` tok out) | 475.4 → **481.7 tok/s** |
| Decode at 100K | **209 tok/s** |
| Decode at 487K (synthetic needle) / 484K (real text) | **179** / **231 tok/s** |
| Cold prefill at 487K (wall 92.5 s) | ~5 270 tok/s (wall 92.5 s) |
| Needles 100K / 487K | 2/2 · 2/2 |
| VRAM | 21 742 MiB → **20 073 MiB (`19.6 GiB`) idle** |
| Refusals (`bench/refusal.py`, `thinking=off`) | **0 / 10** (`refusal_stock_ud.txt`) |

---

## What this does not settle

| Open | Detail |
| :--- | :--- |
| Depth A/B, like for like | the 487K cell for `Unbound` (189) came from a different probe (400-token needle) than this run's (300-token). The 179 here is not a clean comparison against it, in either direction |
| Refusals on stock weights | **Measured (12 Dec 2026).** On `:8003` (`seppia main d1d7b4f`, `enable_thinking=false`), Stock `UD-IQ4_XS` passed **`0 / 10`** on `bench/refusal.py` ([`refusal_stock_ud.txt`](../benchmarks/raw/logs/refusal_stock_ud.txt)), matching `SC117 UD-IQ4_XS` and `Unbound v1.1` (`0/10`) |
| `--drafter hybrid` + `--suffix-corpus` | **Measured (12 Dec 2026).** With the `37M` agent suffix corpus (`seal2` 512K), `code_edit_probe` lifts from `790.8 →` **`807.2 tok/s`** (+2.1 %) and 10K B-tree rises from `481.7 →` **`500.4 tok/s`** (+3.9 %, `compiles=True`), while short non-corpus prompts slow `-5.9 %` (`680.0 → 639.9` short code, `297.2 → 296.0` greedy prose, `244.0 → 246.1` `temp=0.6`). Enable `--drafter hybrid` when most traffic is codebase diffs/edits ([log](../benchmarks/raw/logs/seppia_hybrid_suffix_ab.txt)) |
| Reversible GDDR6X `+1000 MHz` OC | **Measured (12 Dec 2026).** Setting NVML `+2000` (`10,501 MHz` P2/compute, vs `9,501 MHz` stock, reset to `0` after exit) lifts `int8` 262K from `691.2 →` **`716.2 tok/s`** (`720.1` peak, +3.6 %, `64 °C`, `348 W`) and `seal2` 512K from `680.0 →` **`702.1 tok/s`** (+3.3 % short) / `481.7 →` **`497.0 tok/s`** (B-tree, `72 °C`, `346 W`) ([log](../benchmarks/raw/logs/gddr6x_oc_seppia_results.txt)) |
| Public HumanEval (`164` tasks) | **Measured (12 Dec 2026).** `seppia` `main` `seal2` 512K (`UD-IQ4_XS` + `DFlash2`, stock clocks) passes **`153 / 164` (`93.3 %`)** at `791.3 tok/s` mean decode (`64.5 ms` avg TTFT, `56.9 s` total wall) ([log](../benchmarks/raw/logs/humaneval_seppia_seal2.txt)) |
| Cold-start discount | the first short-code run of every boot reads ~1.5 % low (631.8 vs 640+). Steady-state numbers above exclude it |
| Production switch | **Updated through Stage 36 (30 Dec 2026).** GPU0 `:8003` runs **`seppia v0.8.2` (`ddf065c`, CUDA 13.4, `Tree-DFlash2 int8 + Suffix`, `seal2` 512K, `22.02 GiB`, 40/40 resident)**. Stage 36 tested `v0.8.7` (`cu134`), `main v0.8.8` (`8ab05461`), and `PR #713` (`2329333d`) on `320 W` GPU 0: `v0.8.7`/`v0.8.8` regressed `>2K` decode (`btree 361–364`, `104K 178–181`) and auto-capped `seal2` to `slots=2`, whereas **`PR #713`** hit **`693.5`** (`512K`) / **`689.3`** (`1M`) / **`298.9` `T=0.6` prose** / **`227.3`** @104K, and with `--max-batch 4` (`expert_pinned=0.00 GiB`, `21.32 GiB` VRAM) reached **`509.8 tok/s`** on 4-stream JSON-schema (`+57.7 %` vs `v0.8.2` `323.3`). Live GPU 0 awaits `#713` merge. |

Artifacts: [`benchmarks/raw/logs/seppia_sweep_512k.txt`](../benchmarks/raw/logs/seppia_sweep_512k.txt), [`seppia_ideal_cu134.txt`](../benchmarks/raw/logs/seppia_ideal_cu134.txt), [`seppia_ideal_cu128.txt`](../benchmarks/raw/logs/seppia_ideal_cu128.txt).

---

## Live A/B on one operator's own prompts

Both configs served side by side (stock on GPU0 `:8003`, `Unbound` on GPU1 `:8013`), same 512K profile, and the same eight prompts were sent to each. Per-request decode, straight from each server's own `[seppia:perf]` line:

| # | prompt tok | stock out / tok/s / accept | unbound out / tok/s / accept | stock |
| ---: | ---: | --- | --- | ---: |
| 1 | 32 | 4 / 59.6 / 1.50 | 4 / 54.5 / 1.50 | +9 % |
| 2 | 70 | 16 847 / 472.1 / 3.96 | 10 540 / 448.1 / 4.06 | +5 % |
| 3 | 549 | 1 565 / 381.1 / 2.66 | 762 / 246.4 / 1.36 | +55 % |
| 4 | 61 | 2 666 / 550.2 / 4.48 | 3 261 / 492.7 / 4.36 | +12 % |
| 5 | 184 | 16 474 / 432.5 / 3.52 | 10 503 / 427.8 / 3.79 | +1 % |
| 6 | 36 | 1 030 / 253.6 / 1.22 | 1 104 / 261.7 / 1.36 | −3 % |
| 7 | 160 | 106 / 515.8 / 3.86 | 107 / 472.5 / 4.14 | +9 % |
| 8 | 82 | 53 / 201.2 / 0.86 | 365 / 172.5 / 0.54 | +17 % |

| Session | Requests | Generated | Mean decode | Geometric mean of per-prompt ratio |
| :--- | ---: | ---: | ---: | ---: |
| stock `UD-IQ4_XS` | 8 | 38 745 tok | **358.3 tok/s** | **1.12×** |
| `Unbound v1.1` | 8 | 26 646 tok | 322.0 tok/s | 1.00 |

Stock wins 7 of 8 prompts and is **+12 % on the geometric mean**, with acceptance slightly higher (2.76 vs 2.64 tokens per round). Request 3 is the widest gap and the least trustworthy: the two models produced different text (1 565 vs 762 tokens) and the drafter's acceptance fell with it (2.66 vs 1.36), so that row measures content, not the engine.

Two findings worth keeping:

- **The delta is smaller on real prompts than in the sweep.** The synthetic short-code probe said +18.7 %; a mixed eight-prompt session says +12 %. Real text pulls the drafter's acceptance down on both, and the gap narrows with it.
- **Stock writes more.** For the same eight prompts it generated 38 745 tokens against 26 646, including 16.8K and 16.5K on the two long-code asks where `Unbound` stopped at 10.5K both times. Every one of those requests ended `finish=stop`, so this is verbosity, not truncation. A faster config that also writes 45 % more is not the cheaper one per answer - the wall-clock gain is real per token, and the per-task cost depends on which behaviour you want.

Artifacts: [`session-ab-compare.txt`](../benchmarks/raw/logs/session-ab-compare.txt), [`session-ab-stock-8003.log`](../benchmarks/raw/logs/session-ab-stock-8003.log), [`session-ab-unbound-8013.log`](../benchmarks/raw/logs/session-ab-unbound-8013.log).

---

## Depth: the probe was wrong, not the config

The 487K cell above (179 tok/s, needles 2/2) was measured on a synthetic needle prompt - filler words from a 60-word vocabulary, repeated for 474 660 tokens. That is the worst possible input for a block drafter, and it showed: acceptance **1.11** tokens per round against 4-5 on real code.

Same config, same card, same 300-token answer, but a real document (this repository's own markdown, repeated to depth):

| Depth probe | Prompt tokens | Prefill | Decode | Acceptance |
| :--- | ---: | ---: | ---: | ---: |
| synthetic needle filler | 474 660 | 5 270 | 179 | 1.11 |
| **real technical text** | **484 266** | **5 478** | **231** | **1.82** |
| real technical text, shallower | 131 906 | 6 767 | 246 | 1.74 |
| synthetic needle filler, shallower | 98 000 | 6 916 | 203 | 1.20 |

**+29 % decode and +64 % acceptance, purely from using real text.** On real input the stack loses only 6 % from 132K to 484K depth, not 12 %, and our 231 tok/s sits within 15–30 % of upstream's published 270.7–326.2 at 512K on the same card - not the 1.8× gap the needle probe implied.

KV format is not the cause either. Sweep at 98K depth, `DFlash2`, 300-token answer:

| KV format | Bits/val | Decode | Acceptance |
| :--- | ---: | ---: | ---: |
| `k8v4` | 6.06 | **207.2** | 1.14 |
| `seal2` | 2.41 | 203.0 | 1.20 |
| `seal4` | 4.41 | 185.5 | 0.99 |
| `seal3` | 3.41 | 169.3 | 0.86 |
| no drafter at all | — | 146.4 | 0.00 |
| `--drafter mtp` | — | 139.9 | **0.01** |

Two things to take from that table:

- **Better KV fidelity does not buy acceptance.** 6-bit `k8v4` accepts *less* than 2-bit `seal2` (1.14 vs 1.20). The collapse is the drafter meeting long context, not the cache lying to it. `seal2` stays the right choice at 512K.
- **Speculation still pays even at 1.2 acceptance**: 203 against 146 with no drafter (+39 %). And `--drafter mtp` is unusable on this pair - acceptance 0.01, slower than plain decode. Any guide that says "drop DFlash2 for MTP at depth" is wrong for this checkpoint.

1M on stock weights + `seal2` was subsequently verified on 10 December 2026 ([`stock-1m.txt`](../benchmarks/raw/logs/stock-1m.txt)): **636.0 tok/s** short code, **474.2 tok/s** B-tree, and **974 063** tokens prefilled at **3 828 tok/s** with **136 tok/s** decode, **2/2** needles recalled, and **23 366 MiB** (`22.8 GiB`) peak VRAM — confirming that a 1M window alone costs ~1 % of short-prompt speed and only actual depth slows decode.

Artifacts: [`depth-realtext-490k.txt`](../benchmarks/raw/logs/depth-realtext-490k.txt), [`depth-kv-formats-100k.txt`](../benchmarks/raw/logs/depth-kv-formats-100k.txt), [`stock-1m.txt`](../benchmarks/raw/logs/stock-1m.txt), [`seppia_main1212_seal2_512k_results.txt`](../benchmarks/raw/logs/seppia_main1212_seal2_512k_results.txt), [`seppia_main1212_int8_262k_results.txt`](../benchmarks/raw/logs/seppia_main1212_int8_262k_results.txt), [`bench/realdepth_probe.py`](../bench/realdepth_probe.py).
