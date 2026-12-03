# Act 8: Evaristo's ranch — furnish and mark it (second slice)

Objective: make Evaristo's walk-in ranch read as a lived-in home instead of a bare room, and mark it on the map. Scope chosen by the user (2026-12-01, verbatim): "el rancho de Evaristo esta bastante desprovisto, falta amueblar, ademas no esta marcado en el mapa, debe tener una marca, un logo o algo que indique el rancho de Evaristo". Evaristo himself, his dialogue, the tutorial and the Act 9 campfire stay out of this slice.

Branch: the user commits (no agent commits; the worktree already holds unrelated in-progress changes). Tests: `cargo test` capped with `systemd-run --user --scope -p MemoryMax=<available − 4G>` and `--test-threads=2`; focused tests while iterating, one full check at the end. Delivery budget: one coherent unit; the 400-authored-line heuristic is advisory only.

## Specs

- **S1** (user, 2026-12-01): the ranch interior is too bare; furnish it.
- **S2** (user, 2026-12-01): the ranch is not on the map; add a mark/logo that identifies Evaristo's ranch.
- **S3** Decision: enrich the shared `pulperia::Interior::house` (the only walk-in house today is Evaristo's farm main house) rather than adding a second interior system. Add `FurnitureKind::{Cupboard, Pegs, Stool}` and place a second bench across the table, a cupboard and pegs on the left wall, a water barrel and sacks near the door, and a stool by the table. Keep every footprint inside the floor, clear of the doorway and of the other furniture.
- **S4** Decision: the house table gets a home setting (candle, plates, a mug) instead of the pulpería's bottle-and-glasses; infer a house from `BuildingKind::House`. The stove gets a pot and a kettle on top.
- **S5** Decision: mark the special settlement on the minimap from `SettlementLayout::special`, carried through `Overlay.special`. Draw a pennant-on-a-pole with the initial "E" over the ranch's main house; it appears in town and field layers alike.
- **S6** Text convention: comments and docs follow the surrounding Spanish of the codebase; no dialogue is added.

## Tasks

- T1 [S3] Core interior: add the new `FurnitureKind` variants and the extra house furniture in `Interior::house`, with footprints that fit the smallest farm main house (12 × 7 m) and stay clear of the door. Route: inline (one core module).
- T2 [S3, S4] Render furniture: draw the cupboard, pegs and stool; add the home tabletop and the stove pot/kettle; expose the wall-frame helpers to the house drawing. Route: inline (render modules).
- T3 [S5] Minimap mark: add `Overlay.special`, paint the pennant and "E" over the special settlement's main house, and thread `SettlementLayout::special` through the overlay. Route: inline (minimap modules).
- T4 [S3, S5] Tests: house furniture invariants and expected kinds (core), new surfaces in the walk-in house render, and the special marker appears while a plain overlay is unchanged (minimap). Route: inline (tests beside existing fixtures).
- T5 Checks: focused tests, clippy on touched crates, one full check under the memory cap. Route: inline.

Route note: this runtime has no native sub-agent/delegation tool, so the work runs inline in bounded batches; documented here instead of silently skipping the routing check.

## Progress

- Status: in progress.
- Next step: implement T1.

## Log

- L1 (2026-12-01) Mapped the existing Act 8 slice: `Interior::house` already places a bed, stove, table, bench and trunk; the minimap paints settlements by kind with no label for rural ones. Chosen route: extend the shared house interior and add a static minimap mark driven by `SettlementLayout::special`.
