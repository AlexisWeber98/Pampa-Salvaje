#!/usr/bin/env python3
"""Build the reusable Blender sources for the game's people and animals.

Run headless from the repository root:

    blender -b --factory-startup --python blender/build_sources.py -- --people
    blender -b --factory-startup --python blender/build_sources.py -- --animals
    blender -b --factory-startup --python blender/build_sources.py -- --animations

Each command imports the shipped GLB into an empty scene, unpacks the packed
textures next to the .blend (under its own ``textures/`` folder) and saves a
compressed ``.blend`` under ``blender/<group>/<slug>/<slug>.blend``. The
sources are derivative: ``assets/`` stays the source of truth and the folders
are regenerated at will (they are in ``.gitignore``).

``--people`` reads ``assets/characters/<name>/model.gltf`` (MakeHuman models
built by ``tools/mh2gltf.py``). ``--animals`` reads every ``.glb`` under
``assets/models/fauna``. ``--animations`` reads the shared people clips
``assets/characters/animations/humanoid.glb``.

The animals built by the Blender scripts in ``tools/`` carry their colour,
normal and roughness maps as KTX2 next to the GLB, not inside it, so their
``.blend`` has the geometry, rig and clips but no packed textures; the maps
stay the ones the game loads. The people carry PNGs inside the GLB, so those
are unpacked and editable.

Everything is deterministic: the same GLB gives the same .blend.
"""

import os
import re
import sys

try:
    import bpy
except ImportError:  # pragma: no cover - only meaningful under Blender
    sys.exit("run this with Blender: blender -b --factory-startup --python "
             "blender/build_sources.py -- --people")


ROOT = os.path.abspath(os.getcwd())

PEOPLE_DIR = os.path.join(ROOT, "assets", "characters")
FAUNA_DIR = os.path.join(ROOT, "assets", "models", "fauna")
ANIMATIONS_GLB = os.path.join(
    ROOT, "assets", "characters", "animations", "humanoid.glb")
OUT_DIR = os.path.join(ROOT, "blender")


def slug(rel):
    """A filesystem-safe name for a relative asset path."""
    return re.sub(r"[^A-Za-z0-9._-]+", "-", rel).strip("-")


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_glb(path):
    if not os.path.isfile(path):
        raise SystemExit(f"missing input: {path}")
    bpy.ops.import_scene.gltf(filepath=path)


def save_with_unpacked_textures(out):
    """Save ``out`` and move its packed images to ``//textures/`` first.

    The save has to happen before unpacking so the relative ``//`` paths point
    at the .blend's own folder.
    """
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    if any(image.packed_file for image in bpy.data.images):
        try:
            bpy.ops.file.unpack_all(method="WRITE_LOCAL")
        except RuntimeError as error:  # pragma: no cover - exotic images
            print(f"  unpack failed: {error}")
    bpy.ops.wm.save_mainfile(compress=True)


def build(src, group, name):
    out = os.path.join(OUT_DIR, group, slug(name), slug(name) + ".blend")
    print(f"== {group}/{name} <- {os.path.relpath(src, ROOT)}")
    reset()
    import_glb(src)
    bones = len(bpy.data.armatures[0].bones) if bpy.data.armatures else 0
    actions = len(bpy.data.actions)
    meshes = len(bpy.data.meshes)
    save_with_unpacked_textures(out)
    print(f"  {meshes} meshes, {bones} bones, {actions} actions -> "
          f"{os.path.relpath(out, ROOT)}")


def build_people(only):
    """Every character folder under assets/characters with a model.gltf."""
    if not os.path.isdir(PEOPLE_DIR):
        raise SystemExit(f"missing people folder: {PEOPLE_DIR}")
    for base, _dirs, files in os.walk(PEOPLE_DIR):
        if "model.gltf" not in files:
            continue
        name = os.path.relpath(base, PEOPLE_DIR)
        if only and slug(name) != slug(only):
            continue
        build(os.path.join(base, "model.gltf"), "people", name)


def build_animals(only):
    if not os.path.isdir(FAUNA_DIR):
        raise SystemExit(f"missing fauna folder: {FAUNA_DIR}")
    for base, _dirs, files in os.walk(FAUNA_DIR):
        for file in sorted(files):
            if not file.endswith(".glb"):
                continue
            src = os.path.join(base, file)
            rel = os.path.relpath(src, FAUNA_DIR)
            name = rel[:-len(".glb")]
            if only and slug(name) != slug(only):
                continue
            build(src, "animals", name)


def build_animations():
    build(ANIMATIONS_GLB, "animations", "humanoid")


def main(argv):
    args = argv[argv.index("--") + 1:] if "--" in argv else []
    only = None
    if "--only" in args:
        at = args.index("--only")
        only = args[at + 1] if at + 1 < len(args) else None
    if "--people" in args:
        build_people(only)
    if "--animals" in args:
        build_animals(only)
    if "--animations" in args:
        build_animations()
    if not ({"--people", "--animals", "--animations"} & set(args)):
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
