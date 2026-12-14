# Corrections to the paper

`ARMS_Spatial_Memory_Young_2026.pdf` (January 2026) has no source in this repository, so
the PDF itself is not changed. Each statement below was compared with the code in this
repository at version 0.1.2. Page and section numbers are those of the PDF.

| Where | The paper says | What is true |
|---|---|---|
| Sec. 1.2, Fig. 1 | "No projection loss: states are stored in their original dimensionality"; traditional systems introduce "cumulative error" | The dimensionality is kept, but by default a point is scaled to length 1 when placed (`normalize_on_insert`), so its length is lost; `with_normalize(false)` keeps it. No experiment in this repository measures the loss in other systems. |
| Sec. 2.1 | "The same ARMS instance can store 768-dimensional BERT embeddings or 1536-dimensional OpenAI embeddings" | One `Arms` space has one fixed dimensionality, set by `ArmsConfig::new(n)`. Placing a point of another size returns an error. |
| Sec. 2.2, Table 2 | Euclidean and Manhattan are listed as proximity functions for retrieval | Through `Arms::new`, versions 0.1.0 and 0.1.1 returned the farthest points first for these (a distance). Fixed in 0.1.2; see `CHANGELOG.md`. |
| Sec. 2.3 | "Merge: Composition Without Loss" | Merge is lossy: `Mean`, `WeightedMean` and `MaxPool` each reduce several points to one, and the originals cannot be recovered from the result. |
| Sec. 3.3, Table 3 | `HatIndex` is an available `Near` adapter | This crate has only `FlatIndex`. `arms-hat` is a separate crate with its own copy of the core and ports; it does not depend on `arms-core`. |
| Sec. 3.3, Abstract, Sec. 5.2, Sec. 8 | HAT gives "superior performance", "O(log n) queries with 100% recall on hierarchical data", and "Performance: domain-specific adapters like HAT" | No code or result in this repository measures HAT. See the HAT repository for what it measured. |
| Sec. 5.1, Listing 4 | `use arms_core::{Arms, ArmsConfig, Point, Blob};` | The library is imported as `arms`: `use arms::{...}`. The package is `arms-core`. |
| Sec. 5.2, Table 6 | Flat-index query times: 0.3 ms (1,000 points), 3 ms (10,000), 30 ms (100,000), 768 dimensions | This repository holds no benchmark and no recorded result for these figures, so they are unsupported here. The flat index compares the query with every stored point, so query time grows in proportion to the number of points. |
| Sec. 6, Sec. 8 | ARMS "can store pre-computed attention states, avoiding recomputation"; "five operations cover all memory needs" | ARMS stores and returns vectors the caller supplies. It does not put a retrieved state back into a model, so recomputation is not avoided by this crate alone. Nothing here tests the second claim. |
| Sec. 5 | "Implemented in Rust for performance" | No performance comparison is in the repository. Storage is in memory only; nothing persists. |
| Sec. 3.2, Listing 3 | Shows `Place` and `Near` with a few methods | The traits in `src/ports/` have more methods (`contains`, `len`, `iter`, `clear`, `within`, `rebuild`, and others). The listing is abridged. |
| Abstract, Sec. 4.3 | ARMS "functions as an artificial hippocampus" | An analogy. No experiment compares ARMS with a hippocampus or tests memory consolidation; `Merge` is the only operation that corresponds to it. |
| Appendix A | Repository `https://github.com/automate-capture/arms` | That repository does not exist. The code is at `https://github.com/Lumi-node/ARMS`. |
