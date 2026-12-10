#!/usr/bin/env python3
"""Добавляет в benchmarks/results.json новые записи: дефолтный конфиг 512K,
миллион на стоке, тензор-параллель на трёх картах и глубину на реальном тексте."""
import json
from pathlib import Path

p = Path(__file__).resolve().parent.parent / "benchmarks" / "results.json"
d = json.loads(p.read_text(encoding="utf-8"))
res = d["results"]
have = {r["id"] for r in res}

NEW = [
    {
        "id": "single-3090-seppia-stock-512k-short-code-644",
        "date": "2026-12-10", "gpu_count": 1, "workload": "short_code",
        "prompt": "thread-safe LRU cache with TTL, hit metrics, unit tests (~600 tok out)",
        "weights": "stock UD-IQ4_XS (19.0 GiB)",
        "engine": "seppia", "engine_version": "main 2582038 (v0.6.4 + QSA fix #94), cu134, l2_hints ON",
        "drafter": "DFlash2 (Radix pack)", "kv": "seal2", "context_window": 524288,
        "decode_tps": 644.6, "ttft_ms": [50, 70], "vram_gib": 21.7, "runs": 3,
        "verified": True, "source": "docs/seppia-512k-tuning.md",
        "note": "steady-state runs 2-3; first run after boot reads ~1.5% low",
    },
    {
        "id": "single-3090-seppia-stock-512k-btree-477",
        "date": "2026-12-10", "gpu_count": 1, "workload": "long_code",
        "prompt": "B-tree + ThreadSafeLRUCache + 6 unittest classes (8 946 tok out)",
        "weights": "stock UD-IQ4_XS (19.0 GiB)",
        "engine": "seppia", "engine_version": "main 2582038, cu134",
        "drafter": "DFlash2", "kv": "seal2", "context_window": 524288,
        "decode_tps": 477.5, "ttft_ms": [70, 70], "vram_gib": 21.7, "runs": 1,
        "verified": True, "source": "docs/seppia-512k-tuning.md",
        "note": "code compiles, 10 classes; acceptance 4.07 tokens/round",
    },
    {
        "id": "single-3090-seppia-stock-depth-484k-realtext-231",
        "date": "2026-12-10", "gpu_count": 1, "workload": "long_context",
        "prompt": "484 266-token technical document (repo markdown), 300-token summary",
        "weights": "stock UD-IQ4_XS (19.0 GiB)",
        "engine": "seppia", "engine_version": "v0.6.4 cu134",
        "drafter": "DFlash2", "kv": "seal2", "context_window": 524288,
        "decode_tps": 231.0, "prefill_tps": 5478, "ttft_ms": [88245, 88245],
        "vram_gib": 21.7, "runs": 1, "verified": True,
        "source": "docs/seppia-512k-tuning.md",
        "note": "acceptance 1.82; the same depth on a synthetic needle prompt reads 179 tok/s / 1.11",
    },
    {
        "id": "single-3090-seppia-stock-1m-short-code-636",
        "date": "2026-12-10", "gpu_count": 1, "workload": "short_code",
        "prompt": "thread-safe LRU cache with TTL, hit metrics, unit tests (~600 tok out)",
        "weights": "stock UD-IQ4_XS (19.0 GiB)",
        "engine": "seppia", "engine_version": "v0.6.4 cu134",
        "drafter": "DFlash2", "kv": "seal2", "context_window": 1048576,
        "decode_tps": 636.0, "ttft_ms": [50, 70], "vram_gib": 23.4, "runs": 3,
        "verified": True, "source": "benchmarks/raw/logs/stock-1m.txt",
        "note": "ctx alone does not cost speed; depth does. B-tree 474.2, 974K needle 136 tok/s, needles 2/2",
    },
    {
        "id": "three-3090-qengine-tp3-eight-streams-1314",
        "date": "2026-12-10", "gpu_count": 3, "workload": "agent_batch",
        "prompt": "8 concurrent short-code streams",
        "weights": "bpx03/Qwen4-35B-A3B-KF4-DenseINT8-QEngine",
        "engine": "QEngine", "engine_version": "2.1.0 (7793da1), FLASH_PAR=tp",
        "drafter": "MTP + prompt lookup (no DFlash2 for Qwen4)", "kv": "fp8", "context_window": 262144,
        "decode_tps": 1313.5, "per_stream_tps": 164.4, "aggregate_tps": 1313.5,
        "ttft_ms": [160, 170], "vram_gib": 21.5, "runs": 1, "verified": True,
        "source": "docs/multi-card-3x3090.md",
        "note": "1 stream 458.7, 4 streams 935.1, 16 streams 1611.0",
    },
    {
        "id": "three-3090-strata-layersplit-eight-streams-829",
        "date": "2026-12-09", "gpu_count": 3, "workload": "agent_batch",
        "prompt": "8 concurrent short-code streams",
        "weights": "Unbound IQ3_XXS",
        "engine": "Strata fork", "engine_version": "ead3842",
        "drafter": "MTP (DFlash2 does not start under layer split)", "kv": "int8", "context_window": 262144,
        "decode_tps": 829.5, "per_stream_tps": 104.0, "aggregate_tps": 829.5,
        "ttft_ms": [30, 250], "vram_gib": 13.4, "runs": 1, "verified": True,
        "source": "README.md#benchmarks",
        "note": "same three cards; tensor parallel on the same hardware gives 1313.5",
    },
]

added = 0
for rec in NEW:
    if rec["id"] not in have:
        res.append(rec)
        added += 1

d["_meta"]["measured"] = "2026-12-08 / 2026-12-10"
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"results.json: добавлено {added}, всего {len(res)}")
