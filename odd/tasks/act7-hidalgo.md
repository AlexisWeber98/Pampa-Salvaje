# Act 7: back to Don Hidalgo in Monte Nievas

Objective: play Act 7 of `historia`: after losing the milicada, Lisandro returns to Monte Nievas and Don Hidalgo questions him, refuses to shelter him, and sends him to Evaristo's ranch. Scope chosen by the user: dialogue only; no police searching for him in town. Evaristo and the ranch belong to Act 8.
Branch: the user commits (no agent commits). Tests: `cargo test` capped with `systemd-run --user --scope -p MemoryMax=<available − 4G>` and `--test-threads=2`; focused tests while iterating, one full check at the end. Delivery budget: one coherent unit, well under 400 authored changed lines.

## Specs

- **S1** (`historia` L70-L75, verbatim): "Acto 7: Don Hidalgo te espera en Monte Nievas. Al llegar:" / "Don Hidalgo: ¿que hizo m’hijo? Vino la policía buscándolo hace rato." / "Lisandro: Le juro que nuice nada Don Hidalgo, pero me persigue la policía y no se que hacer." / "Don Hidalgo: No se puede quedar conmigo, m’hijo, vuélvase pa’ lo de su madre en la ciudad, ¡más valiera que se quedara allá, en Pico!" / "Lisandro: No puedo volver todavía Don Hidalgo, si he de volver sin plata pal alquiler nos van echar a la calle, a la mama y a mi." / "Don Hidalgo: Bueno m’hijo, pero no se puede quedar en el pueblo, váyase pal rancho de mi primo Evaristo y escóndase allí unos días, èl le va dar trabajo y refugio."
- **S2** (user, 2026-12-01, verbatim choice): "la primera,.hasta que Lisandro llegue a Monte nievas va a llevar tiempo, el no necesita ver a los policias buscandolo". No police NPCs, no chase on arrival: the trip itself is the time gap.
- **S3** Decision: reuse `Goal::Talk(Npc::Hidalgo)` as a new step in `assets/dialogue/errand.ron`. `Errand::advance` picks the first pending step with that goal; the Act 2 step is already done, and `Errand::last_scene()` feeds `Talk::met`, so no enum, parser or input changes are needed. The map marker from `Errand::target()` already points at Hidalgo in Monte Nievas.
- **S4** Assumptions: the objective reads "Volvé a Monte Nievas a ver a Don Hidalgo"; the scene plays when Lisandro presses the interaction key near him, as in Act 2; after the last line the story is `Done`, leaving the hook for Act 8 (Evaristo's ranch, "La Esmeralda" is Bairoletto's separate offer).
- **S5** Text convention: keep the words of `historia` exactly (including "que" lowercase, "nuice", "èl" and "m’hijo"), using the typographic apostrophe `’` as the rest of `errand.ron` does. Long lines are split at commas without changing a word, per the dialogue README.

## Tasks

- T1 [S1, S3, S4, S5] Add the Act 7 step to `assets/dialogue/errand.ron` after `Hideout`: `Talk(Hidalgo)`, the objective, the nine `Say` beats split from the five source utterances, and update the chapter header comment (acts 2 to 7). Route: inline (one mechanical file).
- T2 [S1, S3] Core test: after Act 6, the pending stage is `Talk(Hidalgo)`, `target()` is Hidalgo's position in Monte Nievas, and talking plays the Act 7 scene. Route: inline (test beside existing helpers).
- T3 [S1, S5] Content test: the shipped file parses the new step in order, with the exact lines. Route: inline (small extension of the shipped-file test).
- T4 [S1, S3] Game test: after the escape, interacting near Hidalgo shows the nine Act 7 beats and leaves the story `Done`. Route: inline (extend the existing story test helpers).
- T5 Checks: focused tests, clippy on touched crates, one full check under the memory cap. Route: inline.

Route note: this runtime has no native sub-agent/delegation tool, so the work runs inline in bounded batches; documented here instead of silently skipping the routing check.

## Progress

- Status: T1-T5 complete; no commit (the user commits).
- Verification evidence:
  - RED before implementation: content test expected 7 steps and failed with 6; game test failed with "Act 7 must be in errand.ron" (`left: 6`, `right: 7`).
  - GREEN focused: `the_shipped_file_tells_acts_two_to_seven_in_order_and_amadeo_apart`, `talking_to_hidalgo_after_the_escape_plays_the_act_seven_scene_and_ends`, and `after_the_escape_don_hidalgo_says_act_seven_and_the_story_ends` passed.
  - Two game tests that assumed the story ended at Act 6 were updated to the new `Talk(Hidalgo)` stage: `at_night_bairoletto_rides_off_en_ancas_and_once_they_lose_the_milicada_pays_a_peso_and_leaves` and `farach_waits_inside_la_colonia_at_night_falls_at_the_shot_and_never_returns_to_his_door`. Farach now stays fallen inside La Colonia until the story is truly `Done` at the end of Act 7.
  - Full suites under `MemoryMax=8G` and `--test-threads=2`: `pampa-core` 566 passed, `pampa-content` 15 passed, `game` 272 passed, 0 failed.
  - Clippy: no warnings in touched files; pre-existing warnings remain in `crates/core/src/fence.rs`, `crates/render/src/character/gait.rs`, and `game/src/console.rs`, so `-D warnings` is blocked by unrelated code.
- Next step: user commits the work unit; Act 8 waits for explicit go-ahead.

## Log

- L1 (2026-12-01) User asked to start Act 7 and chose the dialogue-only scope (S2): "la primera,.hasta que Lisandro llegue a Monte nievas va a llevar tiempo, el no necesita ver a los policias buscandolo".
- L2 (2026-12-01) Mapping: `historia` L70-L75 is the text. `errand.ron` ends after Act 6 with the comment "Los actos siguientes se agregan aquí como pasos nuevos". `Errand::advance` (core/errand.rs:813) matches the pending step's `Goal`; `Errand::talk` (L754) calls it with `Goal::Talk(npc)`; `Errand::target` (L648) points at `standing(npc).position`; `Talk::met` (game/errand.rs:135) plays `errand.last_scene()`; `game/errand.rs:574` dispatches `Interaction::Event` from `errand.interact(at)`. Reusing `Talk(Hidalgo)` needs no changes to `GoalFile`, `ErrandStage`, `ErrandEvent` or the input systems. No sub-agent tool exists in this runtime.
- L3 (2026-12-01) Added the Act 7 step in `assets/dialogue/errand.ron`: nine `Say` beats from the five source utterances, split at commas without changing words. Extended content, core and game tests; observed RED first, then GREEN.
- L4 (2026-12-01) First full `game` run exposed two stale Act 6 expectations. Updated them to `ErrandStage::MeetHidalgo`: the HUD objective and map marker now point back to Hidalgo, and Farach remains fallen at the La Colonia counter while the story continues. Full `game` suite then passed 272/272.
- L5 (2026-12-01) Full checks passed under the memory cap: core 566/566, content 15/15, game 272/272. Clippy showed only pre-existing warnings outside the touched files.
