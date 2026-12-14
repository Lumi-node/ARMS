# Changelog

## 0.1.2

### Changed (behaviour change)

- `Arms::new` now ranks results by the configured proximity's direction. With a distance
  measure (`Euclidean`, `EuclideanSquared`, `Manhattan`), `near`, `near_with_data` and
  `within` previously returned the farthest stored points first, and `within` kept points
  whose distance was at least the threshold. They now return the nearest first, and
  `within` keeps points at or below the threshold. Code that relied on the old order with
  a distance measure gets the reverse order. Results with `Cosine` and `DotProduct` are
  unchanged.
- New `Proximity::higher_is_nearer()` method (default `true`; `false` for the three
  distances). A custom `Proximity` that is a distance should override it. Existing
  implementations still compile.

### Fixed

- `Arms::clear()` emptied storage but left every point in the index, so `index_len()`
  stayed unchanged and `near` and `within` kept returning ids that no longer existed.
  It now empties both.
- The Quick Start in the crate documentation did not compile (it was marked `ignore`).
  It is now a tested example.
- `Cargo.toml`: `repository` and `homepage` pointed at a repository and a site that do
  not exist; `documentation` pointed at the wrong crate. All three now point at the right
  place, and the description says what the crate does.

## 0.1.0

First release.
