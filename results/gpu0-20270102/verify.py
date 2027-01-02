"""Cross-check Stage 37 against the saved harness output. No GPU required."""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def verify(row):
    source = ROOT / row["source"]
    assert source.parent == HERE and source.suffix == ".txt", source
    log = source.read_text(encoding="utf-8")
    assert row["gpu_count"] == 1 and row["verified"], source
    assert "0, NVIDIA GeForce RTX 3090," in log or "GPU 0, RTX 3090," in log, source
    assert "exact 42 = true" in log, source
    assert row["id"] == "stage37-" + source.stem.replace("_", "-") + "-gpu0", source
    expected = [
        row["engine"] + " " + row["engine_version"],
        row["weights"], row["drafter"], row["kv"], f'ctx {row["context_window"]}',
    ]
    assert log.splitlines()[0].split(" | ") == expected, source
    speeds = re.findall(r"прогон [123]: ([\d.]+) tok/s \(600 ток", log)
    assert len(speeds) == row["runs"] == 3, source
    assert [float(x) for x in speeds] == row["short_runs_tps"], source
    assert f'средний декод {row["decode_tps"]:.1f} tok/s' in log, source
    # The harness rounds each displayed sample and the mean independently.
    assert abs(sum(row["short_runs_tps"]) / 3 - row["decode_tps"]) <= 0.10001, source
    batch = next(x for x in log.splitlines() if "[4]:" in x)
    assert "[4]: 1600 ток." in batch and batch.endswith("ошибок 0"), source
    assert f'агрегат {row["batch4_aggregate_tps"]:.1f} tok/s' in batch, source
    tree = row["btree"]
    summary = next(x for x in log.splitlines() if "prompt=" in x)
    assert f'out={tree["tokens"]} ' in summary and tree["tokens"] > 0, source
    assert f'декод {tree["decode_tps"]:.1f} tok/s' in summary, source
    assert f'компилируется={tree["compiles"]} ' in summary, source
    assert summary.endswith(f'классов {tree["classes"]}'), source
    assert tree["compiles"] == ("Python compile: ok" in log), source
    assert tree.get("both_parts_compile", False) == ("standalone --- line: ok" in log), source


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so assertions are active")
    data = json.loads((ROOT / "benchmarks/results.json").read_text(encoding="utf-8"))
    rows = [r for r in data["results"] if r["id"].startswith("stage37-")]
    assert rows and len({r["id"] for r in rows}) == len(rows)
    assert {ROOT / r["source"] for r in rows} == set(HERE.glob("*.txt"))
    for row in rows:
        verify(row)
    smoke = json.loads((HERE / "vllm.json").read_text(encoding="utf-8"))
    assert smoke["gpu"].startswith("0, NVIDIA GeForce RTX 3090,")
    assert smoke["nonstream"]["output"] == "42"
    assert smoke["nonstream"]["finish_reason"] == "stop"
    assert smoke["stream"]["output"] == "1,2,3,4,5"
    assert smoke["stream"]["done_events"] == 1
    assert all(smoke[key]["completion_tokens"] > 0 for key in ("nonstream", "stream"))
    print(f"Verified {len(rows)} profiles and two vLLM responses")


if __name__ == "__main__":
    main()
