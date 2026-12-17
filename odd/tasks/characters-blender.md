# Personajes y animales con fuentes de Blender

## Objetivo (usuario, 2026-12-15)

"Necesito que me des los personajes y sus animaciones para este juego basado
en los matreros de La Pampa argentina del siglo XX, gauchos, peones
estancieros, etc. Necesito que uses Blender para mejorar al máximo nivel
posible dentro del juego, no solo los personajes sino también los animales
con sus respectivas animaciones; tenés los archivos de historia y todo.md.
Dejá en una carpeta los archivos de Blender para los personajes y
reutilizarlos."

En corto: el reparto completo (gente y animales) con sus animaciones, editable
y reutilizable en Blender, con una carpeta de fuentes en el repositorio.

## Estado actual (2026-12-15)

- **Gente (MakeHuman + `tools/mh2gltf.py`)**: ya existen `protagonist`,
  `hidalgo`, `farach`, `bairoletto`, cinco atuendos de vecino (`townsfolk_*`)
  y tres milicos (`milico/criollo`, `gringo`, `viejo`). Los clips viven en un
  único `assets/characters/animations/humanoid.glb` (Quaternius UAL 1 y 2,
  CC0, más el trote y el sprint de `tools/run_cycle.py`). No hay fuentes de
  Blender: el pipeline es MakeHuman → conversor Python propio.
- **Animales (Blender por script)**: ya existen `cattle.py` (vaca, toro, buey),
  `fox.py`, `felid.py` (gato montés, puma, yaguareté), `hare.py`, `rhea.py`,
  `raptor.py` (chimango, carancho), `pigeon.py`, `sparrow.py` y
  `henry_horse.py`; todos generan GLB con Blender headless. Tampoco hay
  `.blend` guardados: cada corrida los reconstruye.
- **Blender**: 5.3.1 instalado (`/usr/bin/blender`), importa los GLB del juego
  y guarda `.blend` comprimidos.
- **Datos de MakeHuman**: `~/.local/opt/makehuman-1.3.0/makehuman/data`
  (sistema) y `~/Documents/makehuman/v1py3/data` (usuario); `mh2gltf.py`
  convierte en 8 s.

## Reparto de la historia que falta

Los que nombra `historia` y no tienen modelo propio (hoy son vecinos
genéricos): **Evaristo** (Acto 8, ciego, boina, poncho sobre las piernas),
**Viejo Amadeo** (Acto 5, puestero de quesos; hoy `Townsfolk(0)`), **la madre
de Lisandro** (Acto 10), **el intendente** (Actos 10-11), **el pulpero**
(Acto 13; hoy lo elige el aspecto de la gente del pueblo), **Juan de la Cruz y
Anacleto** (peones del Acto 9), y **el agente de la ley** del Acto 1. Los
animales de la historia (caballo, vaca, toro, puma, liebre, zorro, aves) ya
tienen modelo y clips.

## Plan (una unidad de trabajo por sesión)

- **T1. Carpeta `blender/` de fuentes reutilizables.** Un script bpy que
  importa cada GLB, desempaca las texturas junto al `.blend` y guarda
  `.blend` comprimidos para todas las personas y todos los animales, más un
  `animations.blend` con los clips. Documentar cómo regenerarlos y cómo
  appendear clips a un personaje. Los `.blend` y las texturas son
  regenerables: van al `.gitignore`.
- **T2. Evaristo.** `.mhm` propio (viejo, flaco, curtido, boina, poncho),
  `model.gltf` con `mh2gltf.py`, `FigureKind::Evaristo` con su respaldo
  rígido y su modelo, y prueba de triángulos. El poncho sobre las piernas y la
  escopeta debajo quedan para la escena que los necesita.
- **T3. Viejo Amadeo.** Modelo propio en lugar de `Townsfolk(0)`, con delantal
  de puestero y su puesto.
- **T4. La madre de Lisandro y el intendente.** Dos modelos para los Actos
  10-11 (la mujer mayor de pollera y chal; el intendente de traje y galera).
- **T5. El pulpero y los peones.** Modelos fijos donde la historia los nombra
  (pulpero del Acto 13; Juan de la Cruz y Anacleto del Acto 9), en lugar de un
  aspecto al azar.
- **T6. Animaciones nuevas si hacen falta.** Comer, dormir, agacharse, nadar,
  lazo, disparar y pelear: se suman con `retarget.py --append` y se prueban
  contra el esqueleto `game_engine`.

## Restricciones

- El esqueleto `game_engine` (53 huesos, nombres y jerarquía) no se toca: los
  clips encuentran los huesos por ruta.
- Reconstruir un modelo obliga a reconstruir los clips que dependen de su
  pecho (brazos cruzados y manos que hablan); si no, se documenta.
- El `.gitignore` no versiona `.blend` ni texturas desempacadas: son
  derivados de `assets/`.

## Ruta y evidencia

- **Delegación**: esta sesión no tiene mecanismo de sub-agentes disponible;
  el trabajo se hace inline con lecturas acotadas. Se documenta como
  limitación, no como decisión.
- **Verificación T1**: `blender -b --factory-startup --python
  blender/build_sources.py -- --people` (o `--animals`, `--animations`) deja
  los `.blend`; abrir uno y comprobar que el armature y las texturas están.
- **Verificación T2**: `python3 -I tools/mh2gltf.py
  assets/characters/evaristo/evaristo.mhm -o assets/characters/evaristo` y
  `python3 -I tools/mh2gltf.py --check ...`; `cargo test -p pampa-render
  character` en verde; la suite de `game` en verde.

## Registro

- 2026-12-15: documento creado.
- 2026-12-15: **T1 hecho.** `blender/build_sources.py` genera las fuentes:
  13 personas (con Evaristo), 17 animales y los clips, en 235 MB, con las
  texturas desempacadas al lado de cada `.blend`. Los `.blend`, sus texturas
  y los `.blend1` van al `.gitignore`; `blender/README.md` explica cómo
  regenerarlos y qué es cada cosa. Evidencia: cada corrida imprime mallas,
  huesos y acciones; `blender/people/evaristo/evaristo.blend` tiene 53 huesos.
- 2026-12-15: **T2 hecho.** `assets/characters/evaristo/` con `.mhm`, tres
  `.mhmat` grises y el `model.gltf` (5.853 triángulos, 53 huesos, 1,53 m).
  `FigureKind::Evaristo` con su respaldo rígido, su modelo y su fuente de
  Blender. Evidencia: `cargo check --workspace --all-targets` limpio;
  `cargo test -p pampa-render character:: -- --test-threads=2` → 155 pasan,
  0 fallan, 2 ignorados.
- 2026-12-15: comando de consola `evaristo` para verlo sin esperar al Acto 8
  (lo pone a pie, quieto, junto al jugador). Evidencia: `cargo test -p game
  console:: -- --test-threads=2` → 24 pasan; `evaristo_stands_on_foot_alongside_the_player`
  pasa; `cargo check -p game` limpio.
