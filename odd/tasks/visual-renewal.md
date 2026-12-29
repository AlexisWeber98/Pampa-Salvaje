# Visual renewal — La Pampa, 1919

Locator: `odd/tasks/visual-renewal.md`

Existing Blender derivatives can be overwritten and the procedural pulpería has no editable master. Establish the art direction in a reusable scene before changing runtime assets. Target 45 FPS (22.22 ms/frame), to be measured in game, not from a still.

- [ ] VR01 — Author the pulpería exterior at dusk and stage the mounted rider for scale. Deliver a self-contained editable master, hero PNG, reproducible build, scene checks and reuse notes. Delegated direct: new Blender logic and multiple files. Scope: `art/masters/pulperia_1919/`, `tools/pilot_1919.py`, `tools/check_pilot_1919.py`. Preserve existing edits and generated sources. Accept when the saved scene reopens with named reusable collections, period materials, legible sign, warm lanterns, rider and horse, no missing dependencies and an inspected render. Check via Blender background validator, preview and git whitespace check.

Next: VR01. Engram mirror pending (ambiguous session). Subsequent work: refine character and horse masters and animation, integrate, benchmark and tune effects before expanding the set. No runtime changes in VR01.

Verification: `blender -b --factory-startup --python-exit-code 1 --python tools/pilot_1919.py` rendered the 1920×1080 preview and saved the master; the reopened master passed `tools/check_pilot_1919.py` (standalone pulpería, sign, lanterns, saddle contact, mounted scale, framing). `git diff --check` clean. Preview inspected: readable `PULPERÍA` sign, warm lantern wash, rider in scale.
Delivery: `feat/visual-renewal-pulperia` from `a4b52a5`; ask-on-risk, actual 592 authored lines across scripts, README and this file excluding binary art; committed 0. Review pending. Rollback: remove only the new pilot assets, tools and tracking file.
