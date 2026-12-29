# Act 8: Evaristo's ranch — the outhouse (third slice)

Objective: give the ranch exterior the outhouse it had in 1919: a small wooden closet with a latrine, standing about five metres away from the house. Evaristo himself, his dialogue, the tutorial and the Act 9 campfire stay out of this slice.

Branch: the user commits (no agent commits; the worktree already holds unrelated in-progress changes). Tests: `cargo test` capped with `systemd-run --user --scope -p MemoryMax=<available − 4G>` and `--test-threads=2`; focused tests while iterating, one full check at the end. Delivery budget: one coherent unit; the 400-authored-line heuristic is advisory only.

## Specs

- **S1** (user, 2026-12-02, verbatim): "sigamos con lo del rancho de Evaristo, dandole vida, el baño debe estar afuera , en aquella epoca se usaba asi, una cuartito de madera con una letrina a unos 5 metros de la casa apox".
- **S2** Decision: add `StructureKind::Latrine` and place one beside the main house of every hut, farm and ranch, about five metres from a wall, so the countryside reads period-correct beyond Evaristo's farm. The special farm gets it through the same path.
- **S3** Decision: the outhouse is procedural (no third-party model slot): plank walls, a plank door with a dark vent, a low plank floor and a shallow overhanging plank roof. It is a solid obstacle, not walk-in, and has no branch track: the family crosses the yard on foot.
- **S4** Decision: placement is deterministic and consumes no extra placement roll before the rest of the farm: it is attempted at the end of `hut`, `farm` and `ranch`, preferring the house side chosen by its variant, then the other side, then behind. Failure to fit is not fatal to the settlement.
- **S5** Text convention: comments and docs follow the surrounding Spanish of the codebase; no dialogue is added.

## Tasks

- [x] T1 [S2, S4] Core placement: add the `Latrine` kind, `Settlement::LATRINE_REACH` and a `place_latrine` helper; call it at the end of `hut`, `farm` and `ranch`, and cover the special farm in a core test. Route: inline (one core module).
- [x] T2 [S3] Render prop: build the wooden outhouse in `props::prop` with plank walls, door, vent, floor and roof; wire the triangle budget and thin-occluder tests. Route: inline (render modules).
- [x] T3 [S2] Minimap: paint the latrine with the shed colour so the settlement picture stays complete. Route: inline (one match arm).
- [x] T4 [S2, S3] Tests: core distance/overlap invariant, render surface and triangle checks, minimap kind tolerance. Route: inline (tests beside existing fixtures).
- [x] T5 Checks: focused tests, clippy on touched crates, one full check under the memory cap. Route: inline.

Route note: this runtime has no native sub-agent/delegation tool, so the work runs inline in bounded batches; documented here instead of silently skipping the routing check.

## Progress

- Status: implementation and checks complete; awaiting the user's review and commit.
- Touched: `crates/core/src/settlement.rs`, `crates/core/src/flora.rs`, `crates/render/src/settlement/props.rs`, `crates/render/src/settlement/tests.rs`, `crates/render/src/minimap/raster.rs`, plus the unfinished pulperia helpers the previous slice left behind (`crates/render/src/facade/town_buildings/pulperia.rs`).
- Evidence: `cargo check -p pampa-render` clean; `the_excusado_is_a_little_wooden_closet` green; `settlement::tests` green in core (23) and render (31); pulperia suites green (17 core, 13 render); clippy only pre-existing warnings; full `cargo test` under `MemoryMax=7G` green (272 + 34 + 568 + 713, 5 ignored).
- Golden note: adding the latrine widens the settlement keep-out, so the shipped-world flora golden moved to `(60252, 0xcb34_2db0_10e6_518e)`, the same kind of update `a108450` made for field tracks.
- Next step: the user decides whether to commit the latrine together with the pulperia furnishing WIP or split them.

## Log

- L1 (2026-12-02) Mapped the existing slice: the special farm's main house is placed by `Builder::farm` before the seeded mix; settlement props render through `props::prop`, and the minimap colours every structure by kind. Chosen route: a new procedural `Latrine` kind placed deterministically beside the main house, keeping the rest of each layout untouched.
- L2 (2026-12-02) Core done: `Latrine` kind, `LATRINE_REACH = 5.0`, `place_latrine` with side/behind candidates and no extra roll; wired at the end of `hut`, `farm` and `ranch`. The special-farm test now also checks distance, non-overlap and a single obstacle.
- L3 (2026-12-02) Render done: plank closet with recessed door, vent, Z braces, handle, gable ends and a shallow roof; shed colour on the minimap; triangle and thin-occluder fixtures cover the kind.
- L4 (2026-12-02) The previous slice's furnishing WIP blocked `pampa-render` compilation (missing `home_table_things`, `cupboard`, `pegs`, `stool`, and `stove` needing a `home` flag). Implemented those so the new furniture matches core's placements, then fixed two temporary-borrow errors in the latrine gables.
- L5 (2026-12-02) Full suite found only the flora golden hash changed; verified it comes from the latrine's keep-out, updated the constant and documented why. Everything else is green.
