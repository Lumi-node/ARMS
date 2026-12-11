#!/usr/bin/env python3
"""README figures for ARMS. Run: python3 docs/assets/figures/src/figures.py

Writes <stem>-light.svg and <stem>-dark.svg into docs/assets/figures/.
The numbers in `primitives` are the output of the README's "Try it" example
(cosine similarity of 2-D points); `layers` follows src/{core,ports,adapters,engine}.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figkit import Fig  # noqa: E402

OUT = Path(__file__).resolve().parent.parent

# The "Try it" example: three points with data, one query, k = 2.
STORED = {"cat": (0.9, 0.2), "dog": (0.6, 0.6), "car": (0.1, 0.9)}
QUERY = (0.8, 0.4)


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.hypot(*a) * math.hypot(*b))


def primitives() -> Fig:
    """The five primitives on one concrete case: place three points, ask what is near."""
    scores = {name: cosine(QUERY, p) for name, p in STORED.items()}
    hits = sorted(scores, key=scores.get, reverse=True)[:2]
    f = Fig(
        760, 378,
        "Three points are placed with their data: cat at 0.9, 0.2, dog at 0.6, 0.6 and car "
        "at 0.1, 0.9. A query asks for the two points nearest to 0.8, 0.4. Proximity, cosine "
        f"similarity by default, scores every stored point, and the ids of cat "
        f"({scores['cat']:.3f}) and dog ({scores['dog']:.3f}) come back, best first; car "
        f"({scores['car']:.3f}) does not. Merge combines points into one, for example the "
        "mean of cat and dog.",
    )

    # Left: the two calls.
    f.box(24, 34, 240, 122, id="place")
    f.text(40, 58, "Place: a Point and its data", "name", owner="place")
    for i, (name, (x, y)) in enumerate(STORED.items()):
        f.text(40, 84 + i * 20, f'place([{x}, {y}], "{name}")', "code", owner="place")
    f.text(40, 144, "each call returns an id", "note", owner="place")

    f.box(24, 186, 240, 80, id="near")
    f.text(40, 210, "Near: what is close to this?", "name", owner="near")
    f.text(40, 238, f"near([{QUERY[0]}, {QUERY[1]}], k = 2)", "code", owner="near")

    # Middle: the space, drawn to scale.
    f.group(292, 34, 236, 232, "the space", id="space")
    ox, oy, ux, uy = 316, 246, 170, 160

    def at(p):
        return ox + p[0] * ux, oy - p[1] * uy

    f.raw(f'<line class="g-axis" x1="{ox}" y1="{oy}" x2="{ox + 1.12 * ux:.1f}" y2="{oy}"/>')
    f.raw(f'<line class="g-axis" x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy - 1.0 * uy:.1f}"/>')
    qx, qy = at(QUERY)
    for name in hits:
        px, py = at(STORED[name])
        f.leader([(qx, qy), (px, py)])
    for name, p in STORED.items():
        f.dot(*at(p), role="accent" if name in hits else "control", r=6)
    f.raw(f'<circle class="m-reference" cx="{qx:.1f}" cy="{qy:.1f}" r="6.5"/>')
    cx, cy = at(STORED["cat"])
    f.text(cx, cy + 22, "cat", "label", "middle")
    dx, dy = at(STORED["dog"])
    f.text(dx - 12, dy + 4, "dog", "label", "end")
    rx, ry = at(STORED["car"])
    f.text(rx + 12, ry + 4, "car", "label")
    f.text(qx + 13, qy + 4, "query", "label")

    # Right: how near is decided, and what comes back.
    f.box(556, 34, 180, 122, id="prox")
    f.text(572, 58, "Proximity", "name", owner="prox")
    f.text(
        572, 82,
        f"Scores every stored point against the query. Cosine similarity by default: "
        f"car scores {scores['car']:.3f}.",
        "note", width=150, owner="prox",
    )
    f.box(556, 186, 180, 80, kind="soft", id="result")
    f.text(572, 210, "ids back, best first", "name", owner="result")
    for i, name in enumerate(hits):
        f.text(572, 234 + i * 20, f"id of {name}   {scores[name]:.3f}", "code", owner="result")

    f.arrow((264, 95), (292, 95))
    f.arrow((264, 226), (292, 226))
    f.arrow((528, 226), (556, 226), accent=True)
    f.link("prox", "result", dashed=True)

    a, b = STORED["cat"], STORED["dog"]
    mx = [round((a[i] + b[i]) / 2, 3) for i in (0, 1)]
    f.box(24, 290, 712, 44, id="merge")
    f.text(40, 317, "Merge: combine points into one", "name", owner="merge")
    f.text(
        292, 317, f"merge([{a[0]}, {a[1]}], [{b[0]}, {b[1]}]) = [{mx[0]:g}, {mx[1]:g}]",
        "code", owner="merge",
    )
    f.text(720, 317, "the mean, by default", "note", "end", owner="merge")
    f.text(24, 368, "Things stored near each other are treated as related. No links are declared.", "say")
    return f


def layers() -> Fig:
    """Core, ports, adapters and engine, as in src/."""
    f = Fig(
        760, 384,
        "The Arms engine holds one storage adapter behind the Place port and one index "
        "adapter behind the Near port. This crate provides MemoryStorage and FlatIndex; "
        "NVMe storage and an HNSW index are planned and not written. The Latency port is a "
        "trait with no adapter, and the engine does not use it yet. Every layer uses the "
        "core types: Point, Id, Blob, Proximity and Merge, which do no I/O.",
    )
    aw, ah = 140, 46  # adapter boxes
    ax = [40, 196, 372, 528]  # MemoryStorage, NVMe, FlatIndex, HNSW

    f.group(24, 20, 712, 80, "engine", id="g_engine")
    f.box(272, 46, 180, 46, "Arms", "place, near, get, merge", kind="accent", id="arms")

    f.group(24, 116, 712, 80, "ports: traits", id="g_ports")
    f.box(118, 142, 160, 46, "Place", "store and fetch", id="place")
    f.box(450, 142, 160, 46, "Near", "rank by proximity", id="near")
    f.box(626, 142, 98, 46, "Latency", "unused", kind="surface", id="lat")

    f.group(24, 212, 712, 80, "adapters", id="g_adapters")
    f.box(ax[0], 238, aw, ah, "MemoryStorage", "in RAM only", id="mem")
    f.box(ax[1], 238, aw, ah, "NVMe storage", "planned", kind="ghost", id="nvme")
    f.box(ax[2], 238, aw, ah, "FlatIndex", "exact, scans all", id="flat")
    f.box(ax[3], 238, aw, ah, "HNSW index", "planned", kind="ghost", id="hnsw")

    f.group(24, 308, 712, 66, "core: no I/O", id="g_core")
    f.box(170, 334, 420, 30, "Point · Id · Blob · Proximity · Merge", id="core")

    f.link("arms", "place", a_side="b", b_side="t", a_at=0.25)
    f.link("arms", "near", a_side="b", b_side="t", a_at=0.75)
    f.link("mem", "place", a_side="t", b_side="b", b_at=0.25)
    f.link("nvme", "place", a_side="t", b_side="b", b_at=0.75, dashed=True)
    f.link("flat", "near", a_side="t", b_side="b", b_at=0.25)
    f.link("hnsw", "near", a_side="t", b_side="b", b_at=0.75, dashed=True)
    return f


if __name__ == "__main__":
    for stem, fn in [("primitives", primitives), ("layers", layers)]:
        print(fn().save(OUT / stem))
