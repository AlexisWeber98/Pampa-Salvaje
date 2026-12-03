# Act 8: Evaristo's ranch (first slice)

Objective: build and place Evaristo's ranch as a walk-in home in the world. Scope chosen by the user: a full walk-in interior now (doors, walls, floor, furniture, collision and camera), not only an exterior with an open door. The ranch is forced near Monte Nievas so the Act 7 hook has a physical destination. Evaristo himself, his dialogue, the Act 9 campfire and the tutorial missions stay out of this slice.
Branch: the user commits (no agent commits). Tests: `cargo test` capped with `systemd-run --user --scope -p MemoryMax=<available − 4G>` and `--test-threads=2`; focused tests while iterating, one full check at the end. Delivery budget: one coherent unit; keep it under the 400-authored-line heuristic unless the correct solution requires more, and say why if it does.

## Specs

- **S1** (`historia` L77-L98, verbatim): "Acto 8: |Sufridos del pago| Rancho de Evaristo. Evaristo es: Pampeano federal, nacido en 1849. Ciego hace 40 años por la campaña del Desierto. Vive sentado en un catre, siempre con el mismo poncho sobre las piernas. Bajo el poncho, escopeta doble caño (que no se descubre hasta una de las escenas finales del juego)... Vayase pal fondo que la muchachada le va mostrar el trabajo." The ranch has a campo, a house, a muchachada (workers), cattle and a place to eat and sleep.
- **S2** (user, 2026-12-01, verbatim choice): "1" to the question "¿Cuál querés para esta sesión?", i.e. "Interior caminable ahora".
- **S3** Decision: reuse the existing town-room system instead of inventing a second one. `Structure` gains `walks_in`; `Interior::house` builds the shell and furniture from the same `Shell` used by the pulpería. The adobe house gets the render's wall inset, thickness and door size (`AdobeThatch`: inset 0.55 m, wall 0.5 m, door 0.95 x 1.95 m) so collision, camera and mesh agree.
- **S4** Decision: place the ranch as a forced `SettlementKind::Farm` near Monte Nievas, before the seeded settlements, using the same gate search as the forced estancias. Convert its main house to `HouseStyle::AdobeThatch` and mark it `walks_in`. A farm already brings a barn, corral, water point and a worker house sometimes; it is the smallest settlement that reads as Evaristo's campo.
- **S5** Decision: the front door stays open (no movable leaves). The adobe front wall gets the existing `Opening.open` passage so the room is visible and walkable; `Structure::obstacles` returns the interior walls plus furniture instead of the full footprint, leaving the doorway free.
- **S6** Assumptions: the player reaches the ranch by riding through its gate, as with any settlement; the camera and indoor dimming treat the room like a town room; no NPC or interaction is placed inside yet.
- **S7** Text convention: no dialogue is added in this slice. Any comment or doc text stays in English, matching the codebase.

## Tasks

- T1 [S3, S4] Core placement: add `Structure.walks_in`, `placement` helpers and a `SpecialSettlement` request to `SettlementLayout` that forces a settlement near one town and converts its main house to the requested style with `walks_in`. Default behavior stays identical. Route: inline (core data/placement).
- T2 [S3] Core interior: add `Interior::house`, a house-specific `Shell` (inset/thickness/door size), `FurnitureKind::{Bed, Trunk, Stove}` and `Structure::room()` / `Structure::building()`. Make `Structure::obstacles` return walls and furniture for walk-in houses. Route: inline (one core module).
- T3 [S3, S5] Render exterior and room: pass the open-door passage into the adobe front, merge the room shape into the settlement house shape, and draw the new furniture. Route: inline (render modules).
- T4 [S3, S6] Camera and light: build occluders from the room walls and ceiling instead of the full footprint, block the camera at the doorway while inside, and include settlement rooms in `IndoorDim`. Route: inline (camera + render).
- T5 [S4] Game wiring: find Monte Nievas, request the special farm, warn if it is missing or unplaced, and keep the existing ranch forcing intact. Route: inline (one game file).
- T6 [S1, S5] Tests: core placement/interior/collision, render room mesh and furniture, camera occluders, dimming, and the shipped world has a walk-in farm near Monte Nievas. Route: inline (tests beside existing fixtures).
- T7 Checks: focused tests, clippy on touched crates, one full check under the memory cap. Route: inline.

Route note: this runtime has no native sub-agent/delegation tool, so the work runs inline in bounded batches; documented here instead of silently skipping the routing check.

## Progress

- Status: T1-T7 complete.
- Verification evidence: `pampa-core` 567 passed; `game` 272 passed; `pampa-render` settlement suite 38 passed, pulperia suite 4 passed, new walk-in house render test passed. Focused clippy on the touched crates is clean except pre-existing warnings in `game/src/console.rs` and `crates/render/src/character/gait.rs`. Full `pampa-render` has 5 pre-existing character/model failures unrelated to these changes (`character::horse`, `character::rider`, `character::rig`, `character::viewer`).
- Next step: review the diff; the user commits.

## Log

- L1 (2026-12-01) User chose the walk-in interior now. Mapping found no generic settlement-house interior: only `pulperia::Interior` for town pulperías/almacenes. The chosen route reuses that room shell and renders the settlement house room in the same local space as its walls.
- L2 (2026-12-01) Implemented T1-T6. The special farm is forced near Monte Nievas before the seeded mix, its main house becomes `AdobeThatch` and `walks_in`, its adobe front uses the open passage, the settlement shape merges `furnished`, camera occluders use the room walls and ceiling, and indoor dimming includes settlement rooms. The shipped-world test asserts the farm exists and the main house is walk-in.
- L3 (2026-12-01) Verification: core 567 passed, game 272 passed, render settlement 38 passed, render pulperia 4 passed, new walk-in house render test passed. Full render has 5 unrelated character/model failures. Clippy on touched crates leaves only pre-existing warnings.
