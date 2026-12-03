//! Las casas y los galpones de los asentamientos, construidos de forma
//! procedural a partir de la lista de edificios de 1919 (`odd/setting-1919.md`)
//! con las paredes y los techos del kit de fachadas ([`crate::facade::walls`]).
//!
//! Cada edificio se arma en su propio espacio: `x` a lo largo de su frente, `z`
//! hacia afuera del frente (la cara exterior de la pared del frente en `+depth
//! / 2`), `y` hacia arriba desde el suelo en su centro. Las paredes bajan hasta
//! `-drop` para encontrarse con el suelo en una pendiente.
//!
//! - El rancho de adobe: paredes gruesas revocadas con barro bajo un techo de
//!   paja empinado y grueso con un alero profundo, o bajo una sola caída de
//!   chapa acanalada vieja que baja hacia el frente, con las paredes levantadas
//!   hasta alcanzarla.
//! - La casa de chacra y las casas de ladrillo de los trabajadores: encalado o
//!   ladrillo visto, una azotea plana detrás de un parapeto con cornisa,
//!   aberturas altas con puertas y postigos de madera.
//! - El casco de estancia: una casa italianizante larga y encalada con
//!   pilastras, un parapeto y una galería al frente sobre postes de madera o de
//!   hierro.
//! - El galpón: paredes y techo a dos aguas de chapa acanalada sobre postes
//!   esquineros de madera, con grandes portones de tablones.

use bevy::prelude::*;
use pampa_core::{HouseStyle, Structure, StructureKind};

use super::materials::Surface;
use super::shape::{Shape, Weather};
use crate::facade::walls::{Walls, barn, chimney, lean_to, parapet_roof, slab, spread};

/// El tamaño de `structure` en su propio espacio: ancho a lo largo de su frente
/// y profundidad hacia afuera de él.
pub(crate) fn local_size(structure: &Structure) -> Vec2 {
    let s = structure.footprint.size();
    match structure.front {
        pampa_core::Side::North | pampa_core::Side::South => Vec2::new(s.x, s.y),
        _ => Vec2::new(s.y, s.x),
    }
}

/// La casa o el galpón `structure` en su propio espacio, con las paredes
/// bajando `drop` metros por debajo del suelo en su centro.
pub(crate) fn building(structure: &Structure, drop: f32) -> Shape {
    let size = local_size(structure);
    let (w, d, h) = (size.x, size.y, structure.height);
    let v = structure.variant;
    let mut shape = Shape::default();
    match structure.kind {
        StructureKind::MainHouse(style) | StructureKind::WorkerHouse(style) => {
            let main = matches!(structure.kind, StructureKind::MainHouse(_));
            house(&mut shape, style, main, (w, d, h), drop, v, structure.walks_in);
        }
        StructureKind::Barn => barn(
            &mut shape,
            (Surface::OldIron, Surface::OldIron),
            (w, d, h),
            drop,
            v,
            1,
        ),
        _ => return shape,
    }
    if let Some(room) = structure.room() {
        let room = crate::facade::town_buildings::furnished(
            &structure.building(),
            structure.variant,
            &room,
        );
        shape.merge(room, Transform::default());
    }
    let wear = wear(structure);
    shape.weather(Weather {
        wear,
        damp: damp(structure),
    });
    shape.fade(Surface::Grime, 0.6 + 0.4 * wear);
    shape
}

/// Cuánta humedad le sube del suelo a la casa `structure`, de 0 a 1, o 0 si no
/// le sube: a casi todos los ranchos, a muchas casas de peones y a pocos
/// cascos, unas seis de cada diez casas del campo; a los galpones de chapa,
/// nunca.
pub(crate) fn damp(structure: &Structure) -> f32 {
    let chance = match structure.kind {
        StructureKind::MainHouse(HouseStyle::GalleryHouse) => 0.3,
        StructureKind::MainHouse(HouseStyle::BrickParapet) => 0.45,
        StructureKind::WorkerHouse(HouseStyle::BrickParapet | HouseStyle::GalleryHouse) => 0.55,
        StructureKind::MainHouse(_) | StructureKind::WorkerHouse(_) => 0.65,
        _ => 0.0,
    };
    let roll = |shift: u32| {
        ((structure.variant.rotate_right(shift) ^ 0x5bd1_e995).wrapping_mul(0x2c1b_3c6d) >> 16)
            as f32
            / 65_536.0
    };
    if roll(7) < chance {
        0.25 + 0.75 * roll(13)
    } else {
        0.0
    }
}

/// Cuán gastada está la casa o el galpón `structure`, de 0 a 1
/// ([`Shape::weather`]): el casco de una estancia se blanquea seguido; la casa
/// de una chacra, menos; las casas de los peones, los ranchos de adobe y los
/// galpones, casi nunca.
pub(crate) fn wear(structure: &Structure) -> f32 {
    let jitter = ((structure.variant >> 16) % 101) as f32 / 100.0;
    match structure.kind {
        StructureKind::MainHouse(HouseStyle::GalleryHouse) => 0.3 + 0.25 * jitter,
        StructureKind::MainHouse(HouseStyle::BrickParapet) => 0.4 + 0.3 * jitter,
        StructureKind::WorkerHouse(HouseStyle::BrickParapet | HouseStyle::GalleryHouse) => {
            0.55 + 0.35 * jitter
        }
        // Los ranchos de madera y de barro y las casillas: tablas grises, chapa
        // oxidada, barro gastado.
        StructureKind::MainHouse(
            HouseStyle::Planks | HouseStyle::Casilla | HouseStyle::MudStraw,
        )
        | StructureKind::WorkerHouse(
            HouseStyle::Planks | HouseStyle::Casilla | HouseStyle::MudStraw,
        ) => 0.75 + 0.25 * jitter,
        _ => 0.6 + 0.4 * jitter,
    }
}

fn house(
    shape: &mut Shape,
    style: HouseStyle,
    main: bool,
    (w, d, h): (f32, f32, f32),
    drop: f32,
    v: u32,
    walk_in: bool,
) {
    let walls = |thickness: f32, z1: f32| Walls {
        x0: -w / 2.0,
        x1: w / 2.0,
        z0: -d / 2.0,
        z1,
        thickness,
        height: h,
        drop,
    };
    match style {
        HouseStyle::AdobeThatch | HouseStyle::AdobeIron => {
            // Adobe: paredes gruesas, pocas aberturas y pequeñas, metidas hacia
            // adentro de la huella de edificio tanto como sobresale el alero.
            let inset = if style == HouseStyle::AdobeThatch {
                0.55
            } else {
                0.35
            };
            let walls = Walls {
                x0: -w / 2.0 + inset,
                x1: w / 2.0 - inset,
                z0: -d / 2.0 + inset,
                z1: d / 2.0 - inset,
                ..walls(0.5, 0.0)
            };
            let len = walls.width();
            let rooms = if len > 8.0 { 3 } else { 2 };
            let door = if rooms == 3 { vec![1] } else { vec![0] };
            let mut front = spread(len, rooms, &door, (0.95, 1.95), (0.7, 0.85, 1.65));
            if walk_in {
                for opening in &mut front {
                    opening.open = opening.door;
                }
            }
            walls.front().build(
                shape,
                Surface::Adobe,
                &front,
                if walk_in { u32::MAX } else { v },
            );
            walls.back().build(
                shape,
                Surface::Adobe,
                &spread(len, 1, &[], (0.0, 0.0), (0.6, 0.9, 1.5)),
                v,
            );
            for east in [true, false] {
                walls.side(east).build(shape, Surface::Adobe, &[], v);
            }
            if style == HouseStyle::AdobeThatch {
                // Paja empinada, gruesa y baja sobre las paredes, hundida en
                // el medio, con su rollo de barro en la cumbrera.
                let rise = walls.depth() / 2.0 * 0.95;
                super::ranchos::thatch_roof(
                    shape,
                    &walls,
                    (rise, inset, 0.3),
                    0.1,
                    (Surface::Adobe, Surface::Adobe),
                    (v % 9973) as f32,
                );
            } else {
                lean_to(
                    shape,
                    (Surface::OldIron, Surface::Adobe),
                    &walls,
                    0.7,
                    inset,
                );
                chimney(shape, Vec3::new(walls.x1 - 1.0, h, walls.z0 + 0.8), h + 1.2);
            }
        }
        HouseStyle::BrickParapet => {
            let surface = if v & 0x100 == 0 {
                Surface::Whitewash
            } else {
                Surface::Brick
            };
            let walls = walls(0.4, d / 2.0);
            let len = walls.width();
            let count = ((len / 2.8) as usize).clamp(2, 6);
            let door = vec![count / 2];
            let (door_h, win) = if main {
                ((2.4_f32).min(h - 0.5), (1.0, 0.9, (2.3_f32).min(h - 0.6)))
            } else {
                ((2.1_f32).min(h - 0.4), (0.8, 0.9, (1.9_f32).min(h - 0.5)))
            };
            walls.front().build(
                shape,
                surface,
                &spread(len, count, &door, (1.0, door_h), win),
                v,
            );
            walls.back().build(
                shape,
                surface,
                &spread(len, (count / 2).max(1), &[0], (0.9, door_h), win),
                v >> 3,
            );
            for east in [true, false] {
                let side = walls.side(east);
                let n = (side.length / 4.0) as usize;
                side.build(
                    shape,
                    surface,
                    &spread(side.length, n, &[], (0.0, 0.0), win),
                    v,
                );
            }
            parapet_roof(shape, surface, &walls, 0.7);
            chimney(shape, Vec3::new(walls.x0 + 1.2, h, walls.z0 + 1.0), h + 1.6);
        }
        HouseStyle::GalleryHouse => homestead(shape, (w, d, h), drop, v),
        HouseStyle::Planks => super::ranchos::wooden(shape, (w, d, h), drop, v),
        HouseStyle::Casilla => super::ranchos::casilla(shape, (w, d, h), drop, v),
        HouseStyle::MudStraw => super::ranchos::mud_straw(shape, (w, d, h), drop, v),
    }
}

/// El casco italianizante: encalado, con pilastras, un parapeto con balaustrada
/// sobre cada vano y una galería a lo largo de todo el frente.
fn homestead(shape: &mut Shape, (w, d, h): (f32, f32, f32), drop: f32, v: u32) {
    let gallery = 3.0;
    let walls = Walls {
        x0: -w / 2.0,
        x1: w / 2.0,
        z0: -d / 2.0,
        z1: d / 2.0 - gallery,
        thickness: 0.55,
        height: h,
        drop,
    };
    let len = walls.width();
    let bays = ((len / 3.2) as usize).clamp(5, 9) | 1;
    // Puertas en el centro y en un vano de por medio; ventanas altas entre
    // ellas.
    let doors: Vec<usize> = (0..bays).filter(|k| k % 2 == (bays / 2) % 2).collect();
    let front = spread(len, bays, &doors, (1.3, 3.0), (1.2, 0.7, 3.0));
    walls.front().build(shape, Surface::Whitewash, &front, v);
    walls.back().build(
        shape,
        Surface::Whitewash,
        &spread(len, bays, &[bays / 2], (1.1, 2.8), (1.1, 0.9, 2.9)),
        v >> 5,
    );
    for east in [true, false] {
        let side = walls.side(east);
        let n = ((side.length / 3.5) as usize).max(1);
        side.build(
            shape,
            Surface::Whitewash,
            &spread(side.length, n, &[], (0.0, 0.0), (1.1, 0.9, 2.9)),
            v,
        );
    }
    // Pilastras entre los vanos, desde el zócalo hasta la cornisa.
    for k in 0..=bays {
        let x = walls.x0 + len * k as f32 / bays as f32;
        let x = x.clamp(walls.x0 + 0.25, walls.x1 - 0.25);
        shape.block(
            Surface::Whitewash,
            Vec3::new(x - 0.25, -drop, walls.z1),
            Vec3::new(x + 0.25, h, walls.z1 + 0.1),
        );
    }
    parapet_roof(shape, Surface::Whitewash, &walls, 0.9);
    // Balaustres en el parapeto sobre el vano central: la cresta del casco.
    let mid = walls.x0 + len / 2.0;
    for k in 0..9 {
        let x = mid - 1.2 + k as f32 * 0.3;
        shape.beam(
            Surface::Whitewash,
            Vec3::new(x, h + 0.9, walls.z1 + 0.02),
            Vec3::new(x, h + 1.5, walls.z1 + 0.02),
            0.12,
        );
    }
    shape.block(
        Surface::Whitewash,
        Vec3::new(mid - 1.5, h + 1.5, walls.z1 - 0.2),
        Vec3::new(mid + 1.5, h + 1.65, walls.z1 + 0.15),
    );
    // La galería: un piso de ladrillo, una fila de postes y un techo de chapa
    // que baja suavemente hacia afuera desde debajo de la cornisa.
    let (g0, g1) = (walls.z1, walls.z1 + gallery);
    shape.block(
        Surface::Brick,
        Vec3::new(walls.x0, -drop, g0),
        Vec3::new(walls.x1, 0.15, g1),
    );
    let iron_posts = v & 0x40 != 0;
    let posts = (len / 2.6) as usize + 1;
    let top = h - 0.45;
    for k in 0..posts {
        let x = walls.x0 + 0.2 + (len - 0.4) * k as f32 / (posts - 1) as f32;
        let at = Vec3::new(x, 0.15, g1 - 0.2);
        if iron_posts {
            shape.lathe(
                Surface::Steel,
                Transform::from_translation(at),
                &[
                    (0.09, 0.0),
                    (0.07, 0.25),
                    (0.06, top - 0.5),
                    (0.1, top - 0.35),
                    (0.1, top - 0.15),
                ],
                8,
            );
        } else {
            shape.beam(Surface::Planks, at, at.with_y(top - 0.15), 0.18);
        }
    }
    let low = Vec3::new(0.0, top - 0.15, g1 + 0.3);
    let high = Vec3::new(0.0, h - 0.25, g0);
    slab(shape, Surface::OldIron, low, high, len + 0.4, 0.06);
    // La tabla de frente a lo largo del borde de la galería.
    shape.block(
        Surface::Planks,
        Vec3::new(walls.x0 - 0.2, top - 0.4, g1 + 0.2),
        Vec3::new(walls.x1 + 0.2, top - 0.1, g1 + 0.3),
    );
    for x in [walls.x0 + 2.0, walls.x1 - 2.0] {
        chimney(shape, Vec3::new(x, h, walls.z0 + 1.5), h + 2.0);
    }
}
