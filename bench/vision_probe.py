#!/usr/bin/env python3
"""Stdlib-only Vision benchmark & accuracy probe for OpenAI-compatible servers.

    python bench/vision_probe.py --self-test
    python bench/vision_probe.py http://127.0.0.1:8003 qwen4-35b-a3b seppia-gpu0-vision
"""
from __future__ import annotations

import argparse
import base64
import json
import random
import re
import struct
import sys
import time
import urllib.error
import urllib.request
import zlib

# 5x7 bitmap font: 7 rows, 5 bits per row (MSB=left).
FONT_5X7: dict[str, tuple[int, ...]] = {
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    "-": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    "/": (0x01, 0x02, 0x04, 0x08, 0x10, 0x00, 0x00),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1C, 0x12, 0x11, 0x11, 0x11, 0x12, 0x1C),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
}


class Canvas:
    """Fast RGB24 raster canvas backed by a flat bytearray."""

    def __init__(self, width: int, height: int, bg: tuple[int, int, int]) -> None:
        self.w = width
        self.h = height
        self.buf = bytearray(bytes(bg) * (width * height))

    def fill_rect(self, x: int, y: int, w: int, h: int, color: tuple[int, int, int]) -> None:
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x0 >= x1 or y0 >= y1:
            return
        row = bytes(color) * (x1 - x0)
        stride = self.w * 3
        a0, a1 = x0 * 3, x1 * 3
        for yy in range(y0, y1):
            base = yy * stride
            self.buf[base + a0 : base + a1] = row

    def fill_circle(self, cx: int, cy: int, r: int, color: tuple[int, int, int]) -> None:
        r2 = r * r
        cbytes = bytes(color)
        stride = self.w * 3
        for dy in range(-r, r + 1):
            yy = cy + dy
            if not (0 <= yy < self.h):
                continue
            dx = int((r2 - dy * dy) ** 0.5)
            x0 = max(0, cx - dx)
            x1 = min(self.w, cx + dx + 1)
            if x0 < x1:
                base = yy * stride
                self.buf[base + x0 * 3 : base + x1 * 3] = cbytes * (x1 - x0)

    def draw_text(
        self, x: int, y: int, text: str, color: tuple[int, int, int], scale: int = 2
    ) -> None:
        cx = x
        for ch in text.upper():
            glyph = FONT_5X7.get(ch, FONT_5X7[" "])
            for row_idx, bits in enumerate(glyph):
                for col_idx in range(5):
                    if (bits >> (4 - col_idx)) & 1:
                        self.fill_rect(
                            cx + col_idx * scale,
                            y + row_idx * scale,
                            scale,
                            scale,
                            color,
                        )
            cx += 6 * scale

    def stamp_nonce(self, seed: int) -> None:
        rng = random.Random(seed)
        self.fill_rect(
            self.w - 6,
            self.h - 6,
            4,
            4,
            (rng.randrange(256), rng.randrange(256), rng.randrange(256)),
        )


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def encode_png(w: int, h: int, rgb: bytes | bytearray) -> bytes:
    stride = w * 3
    raw = bytearray((stride + 1) * h)
    for y in range(h):
        dst = y * (stride + 1)
        raw[dst] = 0
        raw[dst + 1 : dst + 1 + stride] = rgb[y * stride : (y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    idat = zlib.compress(raw, level=1)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )


def to_data_uri(png: bytes) -> str:
    return "data:image/png;base64," + base64.b64encode(png).decode("ascii")


def estimate_image_tokens(w: int, h: int) -> int:
    return ((w + 39) // 40) * ((h + 39) // 40)


def fetch_stats(base: str) -> dict:
    try:
        req = urllib.request.Request(base.rstrip("/") + "/v1/stats")
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return {}


def ask(base: str, model: str, content: list[dict] | str, max_tokens: int = 160) -> dict:
    body = {
        "model": model,
        "messages": [{"role": "user", "content": content}],
        "max_tokens": max_tokens,
        "temperature": 0,
        "stream": True,
        "stream_options": {"include_usage": True},
        "chat_template_kwargs": {"enable_thinking": False},
    }
    req = urllib.request.Request(
        base.rstrip("/") + "/v1/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    start = time.time()
    ttft: float | None = None
    chunks: list[str] = []
    usage: dict = {}
    finish_reason = None
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            for raw in resp:
                line = raw.decode("utf-8", "ignore").strip()
                if not line.startswith("data: "):
                    continue
                payload = line[6:]
                if payload == "[DONE]":
                    break
                try:
                    event = json.loads(payload)
                except json.JSONDecodeError:
                    continue
                if isinstance(event, dict) and "error" in event:
                    return {"error": str(event["error"]), "wall_s": time.time() - start}
                if event.get("usage"):
                    usage = event["usage"]
                choices = event.get("choices") or []
                if not choices:
                    continue
                if choices[0].get("finish_reason"):
                    finish_reason = choices[0]["finish_reason"]
                delta = choices[0].get("delta") or {}
                piece = delta.get("content") or ""
                if piece:
                    if ttft is None:
                        ttft = time.time() - start
                    chunks.append(piece)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "ignore")[:300]
        return {"error": f"HTTP {exc.code}: {detail}", "wall_s": time.time() - start}
    except Exception as exc:
        return {"error": str(exc), "wall_s": time.time() - start}

    wall = time.time() - start
    if ttft is None:
        ttft = wall
    text = "".join(chunks).strip()
    comp_tok = int(usage.get("completion_tokens") or 0)
    prompt_tok = int(usage.get("prompt_tokens") or 0)
    decode_s = max(wall - ttft, 1e-6)
    decode_tps = (comp_tok / decode_s) if comp_tok > 0 else 0.0
    stats = fetch_stats(base)
    last = stats.get("last_request") or {}
    vram_mib = stats.get("vram_used_mib")
    if vram_mib is None and isinstance(stats.get("gpu"), dict) and stats["gpu"].get("vram_used_bytes"):
        vram_mib = round(stats["gpu"]["vram_used_bytes"] / (1024 * 1024), 1)
    return {
        "text": text,
        "ttft_s": round(ttft, 4),
        "wall_s": round(wall, 4),
        "prompt_tokens": prompt_tok,
        "completion_tokens": comp_tok,
        "decode_tps": round(decode_tps, 1),
        "finish_reason": finish_reason,
        "vram_used_mib": vram_mib,
        "reused_tokens": last.get("reused_tokens"),
        "prefill_s": last.get("prefill_s"),
        "decode_s": last.get("decode_s"),
        "spec_rounds": last.get("spec_rounds"),
        "spec_accepted_tokens": last.get("spec_accepted_tokens"),
        "spec_tokens_per_round": last.get("spec_tokens_per_round"),
        "reuse": last.get("reuse"),
        "error": None,
    }


def _img_part(png: bytes) -> dict:
    return {"type": "image_url", "image_url": {"url": to_data_uri(png)}}


def scene_color_quadrants(seed: int) -> bytes:
    c = Canvas(320, 320, (0, 0, 0))
    c.fill_rect(0, 0, 160, 160, (220, 32, 32))
    c.fill_rect(160, 0, 160, 160, (32, 96, 224))
    c.fill_rect(0, 160, 160, 160, (32, 168, 56))
    c.fill_rect(160, 160, 160, 160, (240, 208, 32))
    c.stamp_nonce(seed)
    return encode_png(c.w, c.h, c.buf)


def scene_shape_count(seed: int) -> bytes:
    c = Canvas(400, 240, (18, 22, 32))
    for cx, cy in ((55, 60), (140, 60), (225, 60), (310, 60), (100, 175)):
        c.fill_circle(cx, cy, 18, (245, 245, 245))
    for rx, ry in ((200, 155), (295, 155)):
        c.fill_rect(rx, ry, 36, 36, (220, 48, 48))
    c.stamp_nonce(seed)
    return encode_png(c.w, c.h, c.buf)


def scene_ocr_serial(seed: int) -> bytes:
    c = Canvas(480, 160, (250, 250, 250))
    c.draw_text(24, 58, "LAB-3090-V42", (15, 15, 20), scale=6)
    c.stamp_nonce(seed)
    return encode_png(c.w, c.h, c.buf)


def scene_table_math(seed: int) -> bytes:
    c = Canvas(640, 320, (244, 246, 250))
    c.fill_rect(20, 20, 600, 280, (255, 255, 255))
    for y in (20, 110, 200, 298):
        c.fill_rect(20, y, 600, 3, (180, 188, 200))
    rows = [("GPU0", "684"), ("GPU1", "680"), ("GPU2", "403")]
    for idx, (k, v) in enumerate(rows):
        ry = 48 + idx * 90
        c.draw_text(48, ry, k, (24, 28, 36), scale=5)
        c.draw_text(360, ry, v, (24, 28, 36), scale=5)
    c.stamp_nonce(seed)
    return encode_png(c.w, c.h, c.buf)


def scene_bar_chart(seed: int) -> bytes:
    c = Canvas(640, 400, (24, 26, 34))
    bars = [("A", 0.45, (86, 156, 214)), ("B", 0.88, (78, 201, 176)), ("C", 0.64, (206, 145, 120)), ("D", 0.18, (197, 134, 192))]
    for idx, (lbl, frac, col) in enumerate(bars):
        ry = 44 + idx * 86
        c.draw_text(32, ry + 8, lbl, (235, 238, 245), scale=5)
        c.fill_rect(100, ry, int(480 * frac), 48, col)
    c.stamp_nonce(seed)
    return encode_png(c.w, c.h, c.buf)


def scene_multi_image(seed: int) -> tuple[bytes, bytes]:
    c1 = Canvas(320, 200, (24, 72, 180))
    c1.draw_text(68, 82, "ALPHA", (245, 248, 255), scale=6)
    c1.stamp_nonce(seed)
    c2 = Canvas(320, 200, (184, 34, 42))
    c2.draw_text(68, 82, "OMEGA", (255, 245, 245), scale=6)
    c2.stamp_nonce(seed + 1)
    return encode_png(c1.w, c1.h, c1.buf), encode_png(c2.w, c2.h, c2.buf)


def scene_highres_ocr(seed: int) -> bytes:
    c = Canvas(1280, 720, (14, 16, 22))
    c.fill_rect(40, 36, 1200, 648, (22, 26, 36))
    c.fill_rect(40, 36, 1200, 72, (34, 40, 56))
    c.draw_text(72, 56, "GPU0 TELEMETRY", (235, 240, 248), scale=5)
    c.draw_text(72, 160, "TOKENS: 524288", (140, 220, 170), scale=6)
    c.draw_text(72, 270, "KV: SEAL2", (120, 190, 250), scale=6)
    c.draw_text(72, 380, "STATUS: READY", (240, 210, 110), scale=6)
    c.fill_rect(72, 510, 440, 100, (176, 32, 48))
    c.draw_text(104, 536, "CHK-9174", (255, 255, 255), scale=7)
    c.stamp_nonce(seed)
    return encode_png(c.w, c.h, c.buf)


def grade_color_quadrants(text: str) -> bool:
    t = text.lower()
    m1 = re.search(r"top[_ -]?left\s*[:=]\s*([a-z]+)", t)
    m2 = re.search(r"bottom[_ -]?right\s*[:=]\s*([a-z]+)", t)
    if m1 and m2:
        return m1.group(1) == "red" and m2.group(1) == "yellow"
    return "red" in t and "yellow" in t


def grade_shape_count(text: str) -> bool:
    t = text.lower()
    mc = re.search(r"circles?\s*[:=]\s*(\d+)", t)
    ms = re.search(r"squares?\s*[:=]\s*(\d+)", t)
    return bool(mc and ms and mc.group(1) == "5" and ms.group(1) == "2")


def grade_ocr_serial(text: str) -> bool:
    return "LAB-3090-V42" in re.sub(r"\s+", "", text.upper())


def grade_table_math(text: str) -> bool:
    cleaned = text.replace(",", "")
    return bool(re.search(r"\b1767\b", cleaned))


def grade_bar_chart(text: str) -> bool:
    t = text.upper()
    ml = re.search(r"LONGEST\s*[:=]\s*([A-D])", t)
    ms = re.search(r"SHORTEST\s*[:=]\s*([A-D])", t)
    return bool(ml and ms and ml.group(1) == "B" and ms.group(1) == "D")


def grade_multi_image(text: str) -> bool:
    t = text.upper()
    mi = re.search(r"IMAGE\s*[:=]\s*(\d+)", t)
    return bool(mi and mi.group(1) == "2" and "OMEGA" in t)


def grade_highres_ocr(text: str) -> bool:
    t = text.upper()
    return "SEAL2" in t and "CHK-9174" in re.sub(r"\s+", "", t)


GRADERS = {
    "color_quadrants": grade_color_quadrants,
    "shape_count": grade_shape_count,
    "ocr_serial": grade_ocr_serial,
    "table_math": grade_table_math,
    "bar_chart": grade_bar_chart,
    "multi_image": grade_multi_image,
    "highres_ocr": grade_highres_ocr,
}


def build_suite1_cases(seed_base: int = 100) -> list[dict]:
    m1, m2 = scene_multi_image(seed_base + 5)
    return [
        {
            "name": "color_quadrants",
            "img_tokens": estimate_image_tokens(320, 320),
            "content": [
                _img_part(scene_color_quadrants(seed_base + 1)),
                {"type": "text", "text": "Name the top-left and bottom-right quadrant colors in English. Reply exactly: top_left=<color> bottom_right=<color>"},
            ],
        },
        {
            "name": "shape_count",
            "img_tokens": estimate_image_tokens(400, 240),
            "content": [
                _img_part(scene_shape_count(seed_base + 2)),
                {"type": "text", "text": "Count the white circles and red squares in the image. Reply exactly: circles=<N> squares=<M>"},
            ],
        },
        {
            "name": "ocr_serial",
            "img_tokens": estimate_image_tokens(480, 160),
            "content": [
                _img_part(scene_ocr_serial(seed_base + 3)),
                {"type": "text", "text": "Read the exact serial code shown in the image. Reply with the code only."},
            ],
        },
        {
            "name": "table_math",
            "img_tokens": estimate_image_tokens(640, 320),
            "content": [
                _img_part(scene_table_math(seed_base + 4)),
                {"type": "text", "text": "Read the three numbers in the right column and compute their exact sum. Reply: sum=<TOTAL>"},
            ],
        },
        {
            "name": "bar_chart",
            "img_tokens": estimate_image_tokens(640, 400),
            "content": [
                _img_part(scene_bar_chart(seed_base + 5)),
                {"type": "text", "text": "Which bar is longest and which is shortest? Reply exactly: longest=<X> shortest=<Y>"},
            ],
        },
        {
            "name": "multi_image",
            "img_tokens": 2 * estimate_image_tokens(320, 200),
            "content": [
                _img_part(m1),
                _img_part(m2),
                {"type": "text", "text": "Which image (1 or 2) is the red card and what word is written on it? Reply: image=<1 or 2> word=<WORD>"},
            ],
        },
        {
            "name": "highres_ocr",
            "img_tokens": estimate_image_tokens(1280, 720),
            "content": [
                _img_part(scene_highres_ocr(seed_base + 7)),
                {"type": "text", "text": "Read the KV value and the code inside the red badge. Reply: kv=<VAL> code=<CHK>"},
            ],
        },
    ]


def scene_sweep(w: int, h: int, seed: int, run_label: str) -> bytes:
    rng = random.Random(seed)
    c = Canvas(w, h, (rng.randint(16, 40), rng.randint(18, 44), rng.randint(24, 52)))
    for _ in range(20):
        rw = rng.randint(max(24, w // 14), max(40, w // 4))
        rh = rng.randint(max(24, h // 14), max(40, h // 4))
        rx = rng.randint(0, max(0, w - rw))
        ry = rng.randint(0, max(0, h - rh))
        col = (rng.randint(40, 235), rng.randint(40, 235), rng.randint(40, 235))
        c.fill_rect(rx, ry, rw, rh, col)
    for _ in range(6):
        r = rng.randint(max(12, min(w, h) // 30), max(20, min(w, h) // 12))
        cx = rng.randint(r, max(r, w - r - 1))
        cy = rng.randint(r, max(r, h - r - 1))
        col = (rng.randint(80, 250), rng.randint(80, 250), rng.randint(80, 250))
        c.fill_circle(cx, cy, r, col)
    c.fill_rect(16, 16, min(w - 32, 320), 48, (12, 14, 20))
    c.draw_text(28, 26, run_label, (245, 245, 245), scale=4)
    c.stamp_nonce(seed)
    return encode_png(c.w, c.h, c.buf)


def mean(vals: list[float]) -> float:
    return round(sum(vals) / len(vals), 2) if vals else 0.0


def run_suite1(base: str, model: str) -> dict:
    print("=== SUITE 1: Visual Accuracy & Grounding Panel (7 checks) ===")
    results = []
    passed = 0
    for case in build_suite1_cases():
        name = case["name"]
        res = ask(base, model, case["content"], max_tokens=160)
        if res.get("error"):
            ok = False
            ans_preview = f"ERROR: {res['error']}"
        else:
            ok = GRADERS[name](res["text"])
            ans_preview = res["text"].replace("\n", " ")[:120]
        if ok:
            passed += 1
        status = "PASS" if ok else "FAIL"
        print(
            f"{name:16s} {status}  ttft={res.get('ttft_s', 0)*1000:6.1f} ms  "
            f"decode={res.get('decode_tps', 0):6.1f} tok/s  "
            f"ptok={res.get('prompt_tokens', 0)} ctok={res.get('completion_tokens', 0)}  "
            f"reused={res.get('reused_tokens')}  ans={ans_preview}"
        )
        results.append({"name": name, "ok": ok, **res})
    print(f"suite1 summary: passed={passed}/{len(results)}")
    return {"passed": passed, "total": len(results), "checks": results}


def run_suite2(base: str, model: str, runs: int) -> list[dict]:
    print("\n=== SUITE 2: Cold Resolution & Multi-Image Scaling Sweep ===")
    tiers = [
        ("400x400", [(400, 400)]),
        ("800x600", [(800, 600)]),
        ("1280x720", [(1280, 720)]),
        ("1920x1080", [(1920, 1080)]),
        ("2560x1440", [(2560, 1440)]),
        ("4x_800x600", [(800, 600)] * 4),
    ]
    prompt = "Describe the colored rectangles, circles, and the run label text in detail."
    summary = []
    for tier_idx, (label, dims) in enumerate(tiers):
        est_img_tok = sum(estimate_image_tokens(w, h) for w, h in dims)
        tier_runs = []
        errors = []
        for r in range(runs + 1):
            seed = 1000 * (tier_idx + 1) + r
            parts = [
                _img_part(scene_sweep(w, h, seed + i * 17, f"T{tier_idx}-R{r}-{i}"))
                for i, (w, h) in enumerate(dims)
            ]
            parts.append({"type": "text", "text": prompt})
            res = ask(base, model, parts, max_tokens=300)
            tag = "warmup" if r == 0 else f"run {r}"
            if res.get("error"):
                print(f"{label:11s} {tag:6s} ERROR: {res['error']}")
                if r > 0:
                    errors.append(res["error"])
                continue
            print(
                f"{label:11s} {tag:6s} ttft={res['ttft_s']*1000:6.1f} ms  "
                f"prefill={res.get('prefill_s')}s  decode={res['decode_tps']:6.1f} tok/s  "
                f"ptok={res['prompt_tokens']} ctok={res['completion_tokens']}  "
                f"reused={res.get('reused_tokens')}  spec={res.get('spec_tokens_per_round')}"
            )
            if r > 0:
                tier_runs.append(res)
        row = {
            "tier": label,
            "est_img_tokens": est_img_tok,
            "ok_runs": len(tier_runs),
            "errors": errors,
            "mean_ttft_ms": mean([x["ttft_s"] * 1000 for x in tier_runs]),
            "mean_decode_tps": mean([x["decode_tps"] for x in tier_runs]),
            "mean_prompt_tokens": mean([x["prompt_tokens"] for x in tier_runs]),
            "mean_reused_tokens": mean([x["reused_tokens"] or 0 for x in tier_runs]),
            "mean_spec_tpr": mean([x["spec_tokens_per_round"] or 0 for x in tier_runs]),
            "peak_vram_mib": max([x["vram_used_mib"] or 0 for x in tier_runs], default=0),
        }
        print(
            f"-> {label} MEAN ({len(tier_runs)}/{runs}): "
            f"ttft={row['mean_ttft_ms']} ms  decode={row['mean_decode_tps']} tok/s  "
            f"ptok={row['mean_prompt_tokens']}  reused={row['mean_reused_tokens']}  "
            f"spec={row['mean_spec_tpr']} tok/rnd"
        )
        summary.append(row)
    return summary


def run_suite3(base: str, model: str) -> dict:
    print("\n=== SUITE 3: Warm Image Prefix-Cache Reuse (1280x720) ===")
    png = scene_highres_ocr(seed=9999)
    p1 = ask(
        base,
        model,
        [
            _img_part(png),
            {"type": "text", "text": "Read all fields visible on this telemetry screen concisely."},
        ],
        max_tokens=120,
    )
    p2 = ask(
        base,
        model,
        [
            _img_part(png),
            {"type": "text", "text": "What is the exact code inside the red badge at the bottom?"},
        ],
        max_tokens=60,
    )
    c_ttft = (p1.get("ttft_s") or 0) * 1000
    w_ttft = (p2.get("ttft_s") or 0) * 1000
    speedup = round(c_ttft / w_ttft, 2) if w_ttft > 0 else 0.0
    print(
        f"pass1 (cold): ttft={c_ttft:.1f} ms  prefill={p1.get('prefill_s')}s  "
        f"decode={p1.get('decode_tps')} tok/s  reused={p1.get('reused_tokens')}  reuse={p1.get('reuse')}"
    )
    print(
        f"pass2 (warm): ttft={w_ttft:.1f} ms  prefill={p2.get('prefill_s')}s  "
        f"decode={p2.get('decode_tps')} tok/s  reused={p2.get('reused_tokens')}  reuse={p2.get('reuse')}  "
        f"speedup={speedup}x"
    )
    return {
        "cold_ttft_ms": round(c_ttft, 1),
        "warm_ttft_ms": round(w_ttft, 1),
        "cold_reused_tokens": p1.get("reused_tokens"),
        "warm_reused_tokens": p2.get("reused_tokens"),
        "warm_reuse": p2.get("reuse"),
        "speedup_x": speedup,
    }


def run_suite4(base: str, model: str, runs: int) -> dict:
    print("\n=== SUITE 4: Post-Vision Text Sanity Check (short_code) ===")
    prompt = "Write a concise Python implementation of an AVL tree with insert and search, and a short usage example."
    tps_list = []
    ttft_list = []
    for r in range(1, runs + 1):
        res = ask(base, model, prompt, max_tokens=600)
        if res.get("error"):
            print(f"text run {r} ERROR: {res['error']}")
            continue
        tps_list.append(res["decode_tps"])
        ttft_list.append(res["ttft_s"] * 1000)
        print(
            f"text run {r}: ttft={res['ttft_s']*1000:.1f} ms  decode={res['decode_tps']:.1f} tok/s  "
            f"ctok={res['completion_tokens']}  vram={res.get('vram_used_mib')} MiB"
        )
    out = {
        "mean_decode_tps": mean(tps_list),
        "mean_ttft_ms": mean(ttft_list),
        "runs": len(tps_list),
    }
    print(f"-> post-vision text MEAN: {out['mean_decode_tps']} tok/s  ttft={out['mean_ttft_ms']} ms")
    return out


def _verify_png_bytes(png: bytes, expected_w: int, expected_h: int) -> None:
    assert png[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    pos = 8
    seen = []
    while pos < len(png):
        length = struct.unpack(">I", png[pos : pos + 4])[0]
        tag = png[pos + 4 : pos + 8]
        data = png[pos + 8 : pos + 8 + length]
        crc = struct.unpack(">I", png[pos + 8 + length : pos + 12 + length])[0]
        assert (zlib.crc32(tag + data) & 0xFFFFFFFF) == crc, f"CRC mismatch in {tag!r}"
        if tag == b"IHDR":
            w, h = struct.unpack(">II", data[:8])
            assert (w, h) == (expected_w, expected_h), f"size {(w, h)} != {(expected_w, expected_h)}"
        seen.append(tag)
        pos += 12 + length
    assert seen[0] == b"IHDR" and b"IDAT" in seen and seen[-1] == b"IEND"


def run_self_test() -> None:
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-:./= ":
        assert ch in FONT_5X7 and len(FONT_5X7[ch]) == 7
    assert estimate_image_tokens(320, 320) == 64
    assert estimate_image_tokens(1280, 720) == 576
    assert estimate_image_tokens(1920, 1080) == 1296
    assert estimate_image_tokens(2560, 1440) == 2304

    _verify_png_bytes(scene_color_quadrants(1), 320, 320)
    _verify_png_bytes(scene_shape_count(2), 400, 240)
    _verify_png_bytes(scene_ocr_serial(3), 480, 160)
    _verify_png_bytes(scene_table_math(4), 640, 320)
    _verify_png_bytes(scene_bar_chart(5), 640, 400)
    m1, m2 = scene_multi_image(6)
    _verify_png_bytes(m1, 320, 200)
    _verify_png_bytes(m2, 320, 200)
    _verify_png_bytes(scene_highres_ocr(7), 1280, 720)
    _verify_png_bytes(scene_sweep(800, 600, 8, "T1-R1"), 800, 600)

    samples = {
        "color_quadrants": ("top_left=red bottom_right=yellow", "top_left=blue bottom_right=green"),
        "shape_count": ("circles=5 squares=2", "circles=4 squares=2"),
        "ocr_serial": ("LAB-3090-V42", "LAB-3090-V41"),
        "table_math": ("sum=1,767", "sum=1766"),
        "bar_chart": ("longest=B shortest=D", "longest=C shortest=A"),
        "multi_image": ("image=2 word=OMEGA", "image=1 word=ALPHA"),
        "highres_ocr": ("kv=SEAL2 code=CHK-9174", "kv=INT8 code=CHK-9174"),
    }
    for name, (good, bad) in samples.items():
        assert GRADERS[name](good), f"{name} failed on good sample"
        assert not GRADERS[name](bad), f"{name} passed on bad sample"
    print("vision_probe self-test: PASS (PNG CRCs, tile math, font, 7 graders)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Stdlib Vision benchmark & accuracy probe")
    parser.add_argument("base_url", nargs="?", default="http://127.0.0.1:8003")
    parser.add_argument("model", nargs="?", default="qwen4-35b-a3b")
    parser.add_argument("tag", nargs="?", default="vision-probe")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return

    pre_stats = fetch_stats(args.base_url)
    pre_vram = pre_stats.get("vram_used_mib")
    if pre_vram is None and isinstance(pre_stats.get("gpu"), dict) and pre_stats["gpu"].get("vram_used_bytes"):
        pre_vram = round(pre_stats["gpu"]["vram_used_bytes"] / (1024 * 1024), 1)
    print(f"target={args.base_url} model={args.model} tag={args.tag} pre_vram_mib={pre_vram}")

    s1 = run_suite1(args.base_url, args.model)
    s2 = run_suite2(args.base_url, args.model, args.runs)
    s3 = run_suite3(args.base_url, args.model)
    s4 = run_suite4(args.base_url, args.model, args.runs)

    post_stats = fetch_stats(args.base_url)
    post_vram = post_stats.get("vram_used_mib")
    if post_vram is None and isinstance(post_stats.get("gpu"), dict) and post_stats["gpu"].get("vram_used_bytes"):
        post_vram = round(post_stats["gpu"]["vram_used_bytes"] / (1024 * 1024), 1)
    peak_vram = max([x["peak_vram_mib"] for x in s2] + [pre_vram or 0, post_vram or 0])
    summary = {
        "tag": args.tag,
        "pre_vram_mib": pre_vram,
        "peak_vram_mib": peak_vram,
        "post_vram_mib": post_vram,
        "suite1_passed": s1["passed"],
        "suite1_total": s1["total"],
        "suite2_tiers": s2,
        "suite3_cache": s3,
        "suite4_text": s4,
    }
    print("\nSUMMARY_JSON: " + json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
