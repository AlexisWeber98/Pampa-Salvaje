# Fuentes de Blender

Los `.blend` editables de la gente y de los animales del juego, generados a
partir de los GLB que ya usa `assets/`. Sirven para abrir un personaje en
Blender, tocar su malla, su esqueleto o sus clips, y volver a exportar sin
tocar el pipeline de origen.

**Son derivados y no se versionan** (ver `.gitignore`): `assets/` sigue siendo
la fuente de verdad. Cada carpeta se regenera con el script de abajo en unos
segundos.

## Generar los sources

Desde la raíz del repositorio, con Blender 5.x instalado:

```sh
blender -b --factory-startup --python blender/build_sources.py -- --people
blender -b --factory-startup --python blender/build_sources.py -- --animals
blender -b --factory-startup --python blender/build_sources.py -- --animations
```

Opcional: `--only <nombre>` limita la corrida a un asset (el nombre es el de
la carpeta, por ejemplo `evaristo`, `milico-criollo`, `henry-horse`).

Cada asset queda en su propia carpeta, así las texturas no se pisan:

```text
blender/
  people/<nombre>/<nombre>.blend   + textures/
  animals/<nombre>/<nombre>.blend  + textures/
  animations/humanoid/humanoid.blend
```

La gente sale de `assets/characters/<nombre>/model.gltf` (modelos MakeHuman
del conversor `tools/mh2gltf.py`); las imágenes PNG que trae el GLB se
desempacan en `textures/`. Los animales salen de cada `.glb` bajo
`assets/models/fauna/`; sus mapas KTX2 no están dentro del GLB, así que el
`.blend` trae geometría, esqueleto y clips, y los mapas siguen siendo los que
carga el juego. Los clips compartidos de la gente salen de
`assets/characters/animations/humanoid.glb`.

## Reutilizar

- **Abrir un personaje:** `blender blender/people/evaristo/evaristo.blend`.
  El esqueleto es `game_engine` (53 huesos). Los nombres y la jerarquía de los
  huesos no se cambian: el juego encuentra los huesos de cada clip por su ruta
  desde `Root`.
- **Los clips:** `animations/humanoid.blend` es `humanoid.glb` importado tal
  como lo guarda el juego: los 53 huesos como empties y los 21 clips como
  acciones sobre esos objetos, sin malla. Sirve para inspeccionar los datos,
  no para posar un personaje. Para agregar o retocar clips del juego se usa
  `tools/retarget.py --append` sobre los paquetes de Quaternius (ver
  `tools/README.md`); el `.blend` de cada personaje es para su malla y su
  esqueleto, y las poses se arman a mano o se importan del clip ya
  retargeteado.
- **Exportar de vuelta:** el juego carga `assets/characters/<nombre>/model.gltf`
  (o el `.glb` de fauna). Exportá desde Blender con glTF 2.0, Y arriba,
  esqueleto y clips incluidos, y respetá el nombre del archivo y las rutas de
  huesos.
- **Un personaje nuevo:** el camino estable sigue siendo MakeHuman
  (`assets/characters/<nombre>/<nombre>.mhm` + `tools/mh2gltf.py`); este
  `.blend` es para editarlo después. Ver `assets/characters/README.md`.

## Verificación

Cada corrida imprime cuántas mallas, huesos y acciones guardó. Un `.blend`
sano de la gente tiene un solo `game_engine` con 53 huesos, sus mallas
skinned y sus texturas al lado. Los `.blend` son deterministas: el mismo GLB
da el mismo archivo.
