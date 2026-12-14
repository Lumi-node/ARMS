# ARMS

ARMS (Attention Reasoning Memory Store) is a Rust library that stores vectors, such as the
hidden states a model computes, each with data attached, and returns the stored vectors
nearest to a query vector.

[![crates.io](https://img.shields.io/crates/v/arms-core.svg)](https://crates.io/crates/arms-core) [![DOI](https://zenodo.org/badge/1132385062.svg)](https://doi.org/10.5281/zenodo.18263613) [![License](https://img.shields.io/badge/License-MIT-blue.svg)](https://github.com/Lumi-node/ARMS/blob/master/LICENSE)

**Status: research prototype.** It has been tried only on small synthetic tests (GPT-2,
fewer than 100 stored states). This repository holds no benchmark scripts or recorded
results. Points are kept in memory only, and the one index compares a query with every
stored point.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Lumi-node/ARMS/master/docs/assets/figures/primitives-dark.svg">
    <img src="https://raw.githubusercontent.com/Lumi-node/ARMS/master/docs/assets/figures/primitives-light.svg" alt="Three points are placed with their data: cat at 0.9, 0.2, dog at 0.6, 0.6 and car at 0.1, 0.9. A query asks for the two points nearest to 0.8, 0.4. Proximity, cosine similarity by default, scores every stored point, and the ids of cat (0.970) and dog (0.949) come back, best first; car (0.543) does not. Merge combines points into one, for example the mean of cat and dog." width="792">
  </picture>
</p>

A state a model computes is a vector: a position in a space of many dimensions. ARMS
stores it at that position, with any data attached, and treats things stored near each
other as related. The paper calls this "position is relationship". There are no links
between items to declare or keep up to date: to find what relates to a state, ask what is
stored near it. Everything goes through five primitives: a **Point** (a position),
**Proximity** (how near two points are), **Merge** (several points into one), **Place**
(store a point with its data and get an id) and **Near** (the ids of the stored points
nearest a query). ARMS does not compute the vectors; the caller supplies them.

## Try it

Add the crate. The package is `arms-core`; the library you import is `arms`.

```toml
[dependencies]
arms-core = "0.1"
```

This is the case in the figure. In a new binary crate (`cargo new arms-demo`), put it in
`src/main.rs`:

```rust
use arms::{Arms, ArmsConfig, Blob, Point};

fn main() {
    // A space of two-dimensional points. Proximity is cosine similarity by default.
    let mut arms = Arms::new(ArmsConfig::new(2));

    // Place: store a point with its data. Each call returns an id.
    arms.place(Point::new(vec![0.9, 0.2]), Blob::from_str("cat")).unwrap();
    arms.place(Point::new(vec![0.6, 0.6]), Blob::from_str("dog")).unwrap();
    arms.place(Point::new(vec![0.1, 0.9]), Blob::from_str("car")).unwrap();

    // Near: the two stored points closest to a query point, best first.
    let query = Point::new(vec![0.8, 0.4]);
    for hit in arms.near(&query, 2).unwrap() {
        let data = arms.get(hit.id).unwrap().blob.as_str().unwrap();
        println!("{}  {}  {:.3}", hit.id, data, hit.score);
    }

    // Merge: combine points into one (the mean, by default).
    let mean = arms.merge(&[Point::new(vec![0.9, 0.2]), Point::new(vec![0.6, 0.6])]);
    println!("merged: {:?}", mean.dims());
}
```

`cargo run` prints:

```text
01a2675613a10000edcb750a1693524d  cat  0.970
01a2675613a10001edcb750a1693524e  dog  0.949
merged: [0.75, 0.4]
```

The ids differ on every run: an id is 128 bits that begin with the time it was made. Real
points have as many dimensions as the model's state, for example 768; set it with
`ArmsConfig::new(768)`.

## How it works

### The five primitives

| Primitive | In the code | What it does |
|---|---|---|
| **Point** | `Point::new(Vec<f32>)` | A position. Any number of dimensions, fixed per space by `ArmsConfig::new(dimensionality)` |
| **Proximity** | trait `Proximity`: `proximity(&a, &b) -> f32` | How near two points are. `Cosine` is the default |
| **Merge** | trait `Merge`: `merge(&[Point]) -> Point`; `Arms::merge` | Combines points into one. `Mean` is the default |
| **Place** | `Arms::place(point, blob) -> Result<Id, PlaceError>` | Stores a point with its data and returns its id |
| **Near** | `Arms::near(&query, k) -> Result<Vec<SearchResult>, NearError>` | The k nearest stored points, best first, as ids with scores |

Three things the table does not show:

- **Points are scaled to length 1 when placed**, and so is the query
  (`normalize_on_insert`, on by default). A stored point keeps its direction but not its
  length. `ArmsConfig::new(n).with_normalize(false)` stores it exactly as given.
- **The data is opaque bytes.** A `Blob` holds whatever you give it (text, tensor bytes, a
  serialised state) and ARMS never reads it. Make one with `Blob::from_str`, `Blob::new`
  (from a `Vec<u8>`), or `.into()` from a `Vec<u8>`, `&str` or `String`.
- **`Arms::new` ranks by the proximity's direction.** Each proximity type says whether a
  higher score is nearer (`higher_is_nearer()`). `Cosine` and `DotProduct` rank the
  highest score first; `Euclidean`, `EuclideanSquared` and `Manhattan` rank the lowest
  first, so `near` returns the closest points first with any of them. Up to version 0.1.1,
  `Arms::new` ranked every measure highest first, so a distance returned the farthest
  points first; see the [changelog](CHANGELOG.md). A custom `Proximity` that is a distance
  must override `higher_is_nearer` to return `false`.

### Why store the state itself

This is the paper's design argument, not a measured result. Memory systems built around
language models project, compress or discard the states the model computes, and keep text
or a search embedding instead. Retrieval-augmented generation (RAG), for example, keeps
text, and the model computes the state again when the text comes back. The paper argues
that each of these steps loses information, and that storing the state itself, at its own
coordinates, avoids the loss. This repository does not measure what other approaches lose.
ARMS stores and finds states; putting a retrieved state back into a model is left to the
caller.

### Core, ports, adapters, engine

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Lumi-node/ARMS/master/docs/assets/figures/layers-dark.svg">
    <img src="https://raw.githubusercontent.com/Lumi-node/ARMS/master/docs/assets/figures/layers-light.svg" alt="The Arms engine holds one storage adapter behind the Place port and one index adapter behind the Near port. This crate provides MemoryStorage and FlatIndex; NVMe storage and an HNSW index are planned and not written. The Latency port is a trait with no adapter, and the engine does not use it yet. Every layer uses the core types: Point, Id, Blob, Proximity and Merge, which do no I/O." width="792">
  </picture>
</p>

The code is laid out as ports and adapters (also called hexagonal architecture), so that
storage and indexing can be swapped without touching the core.

- The **core** (`src/core`) holds the types and the math and does no I/O.
- The **ports** (`src/ports`) are traits: `Place` for storage, `Near` for the index, and
  `Latency` for timing storage tiers, which nothing implements or calls yet.
- The **adapters** (`src/adapters`) implement the ports. `MemoryStorage` keeps points in a
  hash map in RAM, so nothing survives the process. `FlatIndex` compares the query with
  every stored point, so its answers are exact and a query takes time in proportion to the
  number of points stored.
- The **engine** (`src/engine`), `Arms`, holds one storage adapter and one index adapter.
  `Arms::new` uses `MemoryStorage` and `FlatIndex`; `Arms::with_adapters` takes your own.

`ArmsConfig` also carries a `TierConfig` (sizes for hot and warm storage tiers) for tiered
storage that is not written yet; nothing reads it.

## Reference

Documentation for the published version: [docs.rs/arms-core](https://docs.rs/arms-core).

### `Arms` methods

| Method | What it does |
|---|---|
| `Arms::new(config)` | A space with `MemoryStorage` and `FlatIndex` |
| `Arms::with_adapters(config, storage, index)` | A space with your own `Place` and `Near` adapters |
| `place(point, blob)` | Store a point with its data; returns its `Id` |
| `place_batch(items)` | `place` for each `(Point, Blob)` in a `Vec` |
| `get(id)` | The stored `PlacedPoint` (its `id`, `point` and `blob`), if any |
| `remove(id)`, `contains(id)`, `len()`, `is_empty()` | Manage what is stored |
| `near(&query, k)` | The k nearest points as `SearchResult { id, score }`, best first |
| `near_with_data(&query, k)` | The same, with each `PlacedPoint` and its score |
| `within(&query, threshold)` | Every point that scores at least `threshold` (at most, for a distance measure) |
| `merge(&points)` | Combine points with the configured `Merge` |
| `proximity(&a, &b)` | Score two points with the configured `Proximity` |
| `size_bytes()` | Estimated size of what is stored |

### Proximity functions

| Type | Score | Nearer is | Import |
|---|---|---|---|
| `Cosine` (default) | Cosine of the angle, −1 to 1 | Higher | `arms::Cosine` |
| `DotProduct` | Dot product | Higher | `arms::DotProduct` |
| `Euclidean` | Straight-line distance | Lower | `arms::Euclidean` |
| `EuclideanSquared` | Squared straight-line distance | Lower | `arms::core::proximity::EuclideanSquared` |
| `Manhattan` | Sum of absolute differences | Lower | `arms::core::proximity::Manhattan` |

Set one with `ArmsConfig::new(n).with_proximity(...)`. `Arms::new` ranks a distance lowest first; see
[the five primitives](#the-five-primitives).

### Merge functions

| Type | What it does | Import |
|---|---|---|
| `Mean` (default) | Average of the points | `arms::Mean` |
| `WeightedMean` | Weighted average: `WeightedMean::new(weights)`, `::uniform(n)`, `::recency(n, decay)` | `arms::WeightedMean` |
| `MaxPool` | Largest value in each dimension | `arms::MaxPool` |
| `MinPool` | Smallest value in each dimension | `arms::core::merge::MinPool` |

Set one with `ArmsConfig::new(n).with_merge(...)`.

### Related crate: arms-hat

[`arms-hat`](https://crates.io/crates/arms-hat) adds a Hierarchical Attention Tree index.
It is experimental; its repository, [Lumi-node/HAT](https://github.com/Lumi-node/HAT), has
the benchmark details and limitations. It is a separate crate with its own copy of the ARMS
core and ports, not a plug-in for this one: it does not depend on `arms-core`.

### Planned, not started

None of these exists in this repository yet.

- `arms-nvme`: persistent storage in memory-mapped files
- `arms-distributed`: storage sharded across machines
- `arms-gpu`: similarity search on the GPU with CUDA
- `arms-py`: Python bindings

An HNSW index adapter is also planned (`src/adapters/index/mod.rs`).

### Repository layout

| Path | Contents |
|---|---|
| `src/core/` | `Point`, `Id`, `Blob`, `Proximity`, `Merge`, `ArmsConfig` |
| `src/ports/` | The `Place`, `Near` and `Latency` traits |
| `src/adapters/` | `MemoryStorage` and `FlatIndex` |
| `src/engine/` | `Arms` |
| `paper/` | The paper (PDF), its figures and references |
| `docs/assets/figures/` | The figures in this README; `src/figures.py` rebuilds them |

## Paper

**ARMS: A Spatial Memory Fabric for AI Systems**, Andrew Young, January 2026:
[`paper/ARMS_Spatial_Memory_Young_2026.pdf`](https://github.com/Lumi-node/ARMS/blob/master/paper/ARMS_Spatial_Memory_Young_2026.pdf)
(46 MB). It sets out the five primitives and the design argument above, and compares ARMS
with the hippocampus. The PDF has no source in this repository, so it could not be
corrected; [`paper/CORRECTIONS.md`](https://github.com/Lumi-node/ARMS/blob/master/paper/CORRECTIONS.md)
lists the statements in it that the code or this repository does not support.

## License

MIT. See [LICENSE](https://github.com/Lumi-node/ARMS/blob/master/LICENSE).

## Citation

```bibtex
@software{young2026arms,
  author = {Young, Andrew},
  title  = {ARMS: A Spatial Memory Fabric for AI Systems},
  year   = {2026},
  doi    = {10.5281/zenodo.18263613},
  url    = {https://github.com/Lumi-node/ARMS}
}
```

## Author

Andrew Young - [andrew@automate-capture.com](mailto:andrew@automate-capture.com)
