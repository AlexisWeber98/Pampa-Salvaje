"""Build the editable Last Call tableau. Run in a fresh background Blender."""
from math import cos, sin, pi, tau
from pathlib import Path
from random import seed, uniform as rand

import bpy
from mathutils import Vector


out = Path(__file__).resolve().parents[1] / 'art/masters/pulperia_1919'
master = out / 'pilot.blend'
preview = out / 'preview.png'
if master.exists() or master.is_symlink() or preview.is_symlink():
    raise FileExistsError(f'Preserving {master}; rebuild in a fresh checkout')
seed(1919)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def stage(name):
    global group
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)


def place(name, data, xyz=(0, 0, 0), paint=None):
    obj = bpy.data.objects.new(name, data)
    group.objects.link(obj)
    obj.location = xyz
    if paint:
        data.materials.append(paint)
    return obj


def node(tree, kind, x, y=0):
    n = tree.nodes.new('ShaderNode' + kind)
    n.location = x, y
    return n


def pigment(name, color, grain=None, glow=0, wear=.55):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    tree = mat.node_tree
    inputs = tree.nodes.get('Principled BSDF').inputs
    inputs['Base Color'].default_value = mat.diffuse_color
    inputs['Roughness'].default_value = .71
    if glow:
        inputs['Emission Color'].default_value = mat.diffuse_color
        inputs['Emission Strength'].default_value = glow
    if grain:
        coord = node(tree, 'TexCoord', -1300)
        stretch = node(tree, 'VectorMath', -1090)
        stretch.operation = 'MULTIPLY'
        stretch.inputs[1].default_value = grain
        noise = node(tree, 'TexNoise', -870)
        noise.inputs['Detail'].default_value = 8
        noise.inputs['Roughness'].default_value = .68
        stains = node(tree, 'ValToRGB', -610)
        for stop, pos, value in zip(stains.color_ramp.elements, (.33, .62), (.76-wear, .76+wear)):
            stop.position = pos
            stop.color = (*(c * value for c in color), 1)
        bump = node(tree, 'Bump', -550, -300)
        bump.inputs['Strength'].default_value = wear
        bump.inputs['Distance'].default_value = .038
        tree.links.new(coord.outputs['Object'], stretch.inputs[0])
        tree.links.new(stretch.outputs[0], noise.inputs[0])
        tree.links.new(noise.outputs[0], stains.inputs[0])
        tree.links.new(noise.outputs[0], bump.inputs['Height'])
        tree.links.new(stains.outputs[0], inputs['Base Color'])
        tree.links.new(bump.outputs[0], inputs['Normal'])
    return mat


def mesh(name, paint, verts, faces, xyz=(0, 0, 0), smooth=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces, shade_flat=not smooth)
    return place(name, data, xyz, paint)


def box(name, paint, xyz, size, edge=.008):
    a, b, c = (v / 2 for v in size)
    verts = [(x, y, z) for z in (-c, c) for x, y in ((-a,-b),(a,-b),(a,b),(-a,b))]
    faces = [(3,2,1,0),(4,5,6,7)] + [(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    obj = mesh(name, paint, verts, faces, xyz)
    if edge:
        obj.modifiers.new('Worn edges', 'BEVEL').width = edge
    return obj


def beam(name, paint, a, b, width):
    v = Vector(b) - Vector(a)
    obj = box(name, paint, Vector(a) + v/2, (width, width, v.length), min(.006, width/6))
    obj.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()


def loft(name, paint, rings, n=16, along=False):
    """Join horizontal ellipses (z, x, y, rx, ry); along X use (x, y, z, ry, rz)."""
    verts, faces = [], [list(reversed(range(n)))]
    for i, (h, a, b, u, v) in enumerate(rings):
        for j in range(n):
            x, y = a + u*cos(tau*j/n), b + v*sin(tau*j/n)
            verts.append((h,x,y) if along else (x,y,h))
            if i:
                k, m = i*n+j, i*n+(j+1)%n
                faces.append((k-n,m-n,m,k))
    faces.append(list(range(len(verts)-n, len(verts))))
    return mesh(name, paint, verts, faces, smooth=True)


def turned(name, paint, x, y, profile):
    return loft(name, paint, [(z,x,y,r,r) for z,r in profile], 24)


def light(name, kind, xyz, color, power):
    data = bpy.data.lights.new(name, kind)
    data.color, data.energy = color, power
    return place(name, data, xyz)


def halo(name, xyz, width, height, power):
    """Camera-only additive gradient for light scattered by dust."""
    mat = bpy.data.materials.new(name)
    tree = mat.node_tree
    coord = node(tree, 'TexCoord', -1460)
    distance = node(tree, 'VectorMath', -1240)
    distance.operation = 'DISTANCE'
    distance.inputs[1].default_value = (.5,.5,.5)
    ramp = node(tree, 'ValToRGB', -1020)
    ramp.color_ramp.elements[0].color = (1,.47,.13,1)
    ramp.color_ramp.elements[1].color = (0,0,0,1)
    ramp.color_ramp.elements[1].position = .5
    ramp.color_ramp.interpolation = 'EASE'
    emit = node(tree, 'Emission', -684)
    emit.inputs['Strength'].default_value = power
    transparent = node(tree, 'BsdfTransparent', -684,220)
    add = node(tree, 'AddShader', -450,140)
    tree.links.new(coord.outputs[0],distance.inputs[0])
    tree.links.new(distance.outputs['Value'],ramp.inputs[0])
    tree.links.new(ramp.outputs[0],emit.inputs[0])
    tree.links.new(emit.outputs[0],add.inputs[0])
    tree.links.new(transparent.outputs[0],add.inputs[1])
    tree.links.new(add.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    quad = [(-width,0,-height),(width,0,-height),(width,0,height),(-width,0,height)]
    obj = mesh(name,mat,quad,[(0,1,2,3)],xyz)
    obj.display_type = 'WIRE'
    obj.visible_diffuse = obj.visible_shadow = obj.visible_glossy = False


stage('Pulperia')
lime = pigment('Limewash', (.82,.68,.48), (.55,.55,.55), wear=.34)
brick = pigment('Brick', (.45,.115,.047), (1,1,1))
wood = pigment('Timber', (.21,.092,.035), (4,4,.24))
oak = pigment('Planking', (.32,.145,.054), (.18,4,4))
blue = pigment('Bottle green', (.034,.15,.14), (1.6,1,.34))
iron = pigment('Galvanized iron', (.15,.18,.18), (.7,.16,.7))
black = pigment('Blackened steel', (.023,.018,.016))
gold = pigment('Ochre', (.86,.43,.105))
red = pigment('Oxide lettering', (.31,.024,.012), (2,2,2))
glass = pigment('Lamplight', (.78,.221,.04), glow=.82)
pane = pigment('Smoke stain', (.66,.16,.032), glow=.5)
box('Store', lime, (0,3,1.93), (8,6,3.86), .03)
box('Skirting', blue, (0,3,.31), (8.04,6.04,.62))
box('Cornice', lime, (0,3,3.88), (8.18,6.18,.14))
box('Chimney', brick, (3.44,.48,4.32), (.46,.46,1.05))
box('Flue cap', lime, (3.44,.48,4.88), (.58,.58,.12))
turned('Pot', brick, 3.44,.48, [(4.93,.152),(5.114,.122),(5.124,.14),(5.167,.14)])
for x in (-3.86, -2.45, 2.45, 3.86):
    box('Pier', lime, (x,-.05,3.58), (.29,.27,.98))
    box('Coping', lime, (x,-.05,4.07), (.4,.36,.12))
for width, z, height in [(5.05,3.85,.85),(4.56,4.3,.17),(3.92,4.41,.12)]:
    box('Stepped parapet', lime, (0,-.07,z), (width,.31,height))
for z in (3.36,4.19):
    box('Rule', red, (0,-.235,z), (4.47,.015,.033))
for side in (-1,1):
    box('Lozenge', red, (side*2.02,-.24,3.77), (.2,.02,.2)).rotation_euler.y = pi/4
for paint, x, y, z in [(gold,.026,-.236,3.72),(red,0,-.245,3.75)]:
    text = bpy.data.curves.new('Painted letters', 'FONT')
    text.body, text.align_x, text.align_y = 'PULPERÍA', 'CENTER', 'CENTER'
    text.size, text.space_character, text.offset = .705, 1.12, .009
    place('Fascia', text, (x,y,z), paint).rotation_euler.x = pi/2

# Lost patches of stucco, in staggered courses on the sunward return and front.
for side, x, z, rows in [(True,.73,.66,10),(True,4.3,1.9,6),(True,1.8,3.32,4),
                         (False,-3.57,1,6),(False,1.42,.64,4),(False,3.6,2.44,4)]:
    for row in range(rows):
        for j in range(-3,4):
            u = x + (j + .5*(row%2))*.277
            h = z + row*.097
            if abs(j) + row*3/rows < rand(1.5,4) and (u if side else 4-abs(u)) > .14:
                xyz = (-4,u,h) if side else (u,0,h)
                size = (.036,.268,.089) if side else (.268,.036,.089)
                box('Spall', brick, xyz, size, .009)

box('Step', lime, (0,-.96,.085), (8.28,2.1,.17), .03)
for x in (-2.48,0,2.48):
    door = not x
    box('Reveal', wood, (x,-.065,1.55), (1.51,.16,1.92))
    box('Lintel', lime, (x,-.11,2.56), (1.75,.26,.15))
    box('Glazing', glass, (x,-.152,1.65), (1.27,.025,1.46))
    box('Transom', pane, (x,-.169,2.257), (1.27,.005,.255))
    for dz in (1.12,1.65,2.13):
        box('Rail', wood, (x,-.18,dz), (1.36,.07,.065))
    for i in range(-2,3):
        box('Mullion', wood, (x+i*.214,-.18,1.65), (.072 if not i else .029,.06,1.52))
    if door:
        for s in (-1,1):
            box('Door', blue, (s*.35,-.18,.68), (.69,.13,1.04))
            box('Panel', wood, (s*.35,-.25,.68), (.53,.04,.79))
            box('Inset', blue, (s*.35,-.28,.68), (.46,.04,.71))
            turned('Brass pull', gold, s*.1,-.28, [(1,.022),(1.14,.022)])
    else:
        box('Sill', lime, (x,-.19,.82), (1.58,.39,.14))
        for i in ((-5,-4,-3,.5,1.5,4,5) if x < 0 else (-4,-3,-2,1,3,4,5)):
            z = rand(1.19,1.32)
            turned('Bottle', blue if i%3 else wood, x+i*.104,-.293,
                   [(.89,.039),(z-.13,.039),(z-.1,.016),(z,.016)])
        for s in (-1,1):
            for i in range(4):
                box('Shutter', blue, (x+s*(.83+i*.151),-.082,1.65), (.145,.116,1.55))
            for h in (1.07,2.21):
                box('Hinge', black, (x+s*1.02,-.16,h), (.54,.042,.051))

for x in (-3.94,-1.22,1.37,3.94):
    box('Post', wood, (x,-1.78,1.4), (.177,.18,2.62))
    for h in (.33,2.48):
        box('Collar', oak, (x,-1.78,h), (.23,.226,.128))
    for s in (-1,1):
        if abs(x+s*.51) < 4:
            beam('Brace', wood, (x,-1.78,2.07), (x+s*.55,-1.78,2.65), .103)
box('Header', oak, (0,-1.78,2.65), (8.35,.19,.2))
for i in range(17):
    beam('Rafter', wood, (i/2-4,0,3.07), (i/2-4,-2.19,2.67), .12)
box('Awning', iron, (0,-1.08,2.953), (8.39,2.26,.044)).rotation_euler.x = .18
for i in range(78):
    x = i*.108-4.16
    beam('Seam', iron, (x,.02,3.18), (x,-2.19,2.78), .044)

for x, y in [(-3.57,-2.1),(-2.94,-2.28),(3.61,-1.27)]:
    turned('Cask', oak, x,y, [(0,.263),(.19,.3),(.43,.322),(.7,.297),(.86,.263)])
    for z,r in [(.07,.285),(.29,.32),(.61,.317),(.81,.283)]:
        turned('Hoop', black, x,y, [(z,r),(z+.04,r)])
for x in (1.65,3.85):
    box('Hitch', wood, (x,-2.84,.52), (.15,.15,1.04))
box('Tie rail', oak, (2.75,-2.84,.94), (2.66,.16,.144))

stage('Lanterns')
flame = pigment('Kerosene', (1,.44,.074), glow=23)
for x in (-1.085,1.025):
    beam('Bracket', black, (x,0,2.31), (x,-.47,2.31), .044)
    turned('Chimney glass', flame, x,-.39, [(1.91,.078),(2,.109),(2.19,.085)])
    for z in (1.88,2.19):
        turned('Lamp cap', black, x,-.39, [(z,.147),(z+.05,.114),(z+.1,.05)])
    for s in (-1,1):
        beam('Cage', black, (x+s*.1,-.45,1.91),(x+s*.1,-.45,2.19),.014)
    light('Wick','POINT',(x,-.53,2.05),(1,.275,.036),98).data.shadow_soft_size = .2
    halo('Lantern glow',(x-.16,-.69,2.05),.56,.56,.39)

# Local origin between hooves; the pair share a placement but are independently reusable.
stage('Horse')
hide = pigment('Zaino', (.215,.061,.025), (2,2,2), wear=.18)
mane = pigment('Mane', (.025,.012,.009))
strap = pigment('Rawhide', (.49,.23,.068))
cream = pigment('Sheepskin', (.88,.63,.36), (5,5,5))
loft('Barrel', hide, [(-.96,0,1.27,.09,.12),(-.88,0,1.26,.24,.26),(-.66,0,1.24,.315,.34),
    (-.42,0,1.23,.309,.32),(-.16,0,1.19,.34,.325),(.14,0,1.19,.36,.345),(.43,0,1.24,.32,.36),
    (.65,0,1.24,.265,.32),(.76,0,1.24,.17,.21),(.79,0,1.24,.052,.09)], along=True)
loft('Crest', hide, [(1.23,.56,0,.2,.23),(1.44,.62,0,.29,.255),(1.61,.74,0,.297,.19),
    (1.82,.89,0,.256,.154),(1.987,1.02,0,.16,.107),(2.05,1.09,0,.087,.079)])
loft('Cheek', hide, [(1.51,1.467,0,.065,.068),(1.57,1.45,0,.118,.099),(1.64,1.401,0,.136,.093),
    (1.73,1.31,0,.14,.098),(1.815,1.182,0,.204,.134),(1.94,1.167,0,.151,.135),
    (2.02,1.137,0,.116,.105),(2.065,1.108,0,.078,.07)])
for s in (-1,1):
    y = s*.184
    for front in (False,True):
        x = .56 - s*.17 if front else -.745 + s*.129
        knee = .55 - s*.055 if front else -.819 + s*.128
        shoulder = .51 - s*.04 if front else -.61
        loft('Hoof', mane, [(0,x+.034,y,.091,.069),(.062,x+.01,y,.072,.062),(.087,x,y,.057,.05)])
        loft('Foreleg' if front else 'Hindleg', hide, [(.071,x,y,.055,.048),(.148,x-.035,y,.039,.039),
            (.19,x-.05,y,.053,.046),(.23,x-.053,y,.048,.043),(.293,x-.048,y,.036,.033),
            (.5,knee,y,.044,.04),(.58,knee,y,.065,.056),(.645,knee+.007,y,.064,.051),
            (.76,(knee+shoulder)/2,y,.072 if front else .115,.067),
            (.9,shoulder-.04,y,.104 if front else .184,.086),
            (1.06,shoulder,y,.139 if front else .25,.122),(1.28,shoulder,y*.8,.239,.161),
            (1.43,shoulder,y*.71,.169,.134),(1.52,shoulder,y*.62,.074,.06)], 28)
        if front == (s == 1):
            loft('Sock', cream, [(.081,x,y,.055,.05),(.148,x-.035,y,.044,.042),
                (.19,x-.05,y,.056,.049),(.224,x-.053,y,.052,.046),(.25,x-.05,y,.044,.039)])
    loft('Ear', hide, [(2,1.09,s*.068,.054,.038),(2.12,1.091,s*.09,.04,.029),(2.208,1.113,s*.115,.004,.003)])
    turned('Eye', black, 1.256,s*.119, [(1.88,.01),(1.9,.024),(1.917,.008)])
    turned('Nostril', mane, 1.51,s*.082, [(1.566,.015),(1.591,.033),(1.625,.008)])
    beam('Cheekpiece', strap, (1.063,s*.111,2.044),(1.403,s*.113,1.603),.022)
    beam('Bit', gold, (1.4,s*.119,1.59),(1.41,s*.119,1.65),.026)
    beam('Rein', mane, (1.403,s*.117,1.61),(.89,s*.219,1.497),.015)
    beam('Rein', mane, (.89,s*.219,1.497),(.43,s*.095,1.837),.012)
    beam('Browband', strap, (1.082,s*.108,2.029),(1.257,s*.081,1.984),.02)
beam('Noseband', strap, (1.458,-.103,1.679),(1.458,.103,1.679),.025)
mesh('Blaze', cream, [(1.288,0,1.982),(1.301,-.064,1.953),(1.475,0,1.718),
                      (1.301,.064,1.953)],[(0,1,2,3)])
for i in range(16):
    y = rand(-.07,.07)
    tip = rand(.1,.47)
    loft('Tail', mane, [(tip,rand(-1.34,-1.1),y,.012,.008),(.59,-1.14,y,.053,.035),
        (1.03,-1.048,y,.063,.041),(1.37,-.984,y,.055,.038),(1.46,-.849,y,.061,.033)],8)
    t = i/16
    loft('Mane', mane, [(1.35+.49*t+.066*sin(i*11),.27+.596*t,-.183,.008,.012),
        (1.528+.441*t,.388+.57*t,-.124,.081,.039),
        (1.62+.44*t,.439+.58*t,-.026,.072,.05),(1.639+.428*t,.469+.576*t,0,.058,.043)],12)
loft('Recado', cream, [(1.37,-.05,0,.43,.344),(1.477,-.05,0,.459,.318),(1.561,-.05,0,.41,.211)])
loft('Seat', mane, [(1.44,0,0,.382,.327),(1.586,0,0,.334,.229)])
turned('Bedroll', wood, -.39,0, [(1.49,.141),(1.657,.114)])

stage('Gaucho')
wool = pigment('Indigo wool', (.053,.078,.097), (3,3,3))
poncho = pigment('Madder', (.434,.021,.012), (2,2,2), wear=.27)
skin = pigment('Sunburn', (.45,.19,.093))
loft('Bombacha', wool, [(1.55,0,0,.154,.182),(1.68,.021,0,.18,.202),(1.81,0,0,.115,.154)])
for s in (-1,1):
    y = s*.425
    loft('Thigh', wool, [(1.176,.26,y,.103,.093),(1.31,.276,y,.133,.121),
        (1.46,.205,y*.89,.146,.112),(1.628,.064,y*.55,.17,.135),(1.72,0,y*.34,.112,.086)])
    loft('Boot', mane, [(.777,.281,y,.159,.066),(.829,.284,y,.168,.066),(.89,.206,y,.075,.056),
        (.983,.187,y,.062,.052),(1.187,.232,y,.092,.082),(1.239,.244,y,.099,.088)])
    beam('Stirrup leather', wood, (.124,y*1.26,1.43),(.31,y*1.2,.88),.028)
    beam('Stirrup', gold, (.304,y*1.2,.899),(.356,y*1.2,.776),.021)
    beam('Stirrup', gold, (.356,y*.81,.776),(.356,y*1.22,.776),.03)
    loft('Sleeve', cream, [(.018,s*.154,1.885,.079,.089),(.184,s*.187,1.852,.076,.082),
        (.371,s*.096,1.875,.052,.057)], along=True)
    turned('Hand', skin, .41,s*.093, [(1.815,.033),(1.874,.057),(1.919,.043)])
for low,high,cloth in [(1.541,1.584,poncho),(1.584,1.62,cream),(1.62,1.646,black),
                       (1.646,1.67,cream),(1.67,1.96,poncho),(1.96,2.014,black),
                       (2.014,2.041,cream),(2.041,2.15,poncho),(2.15,2.215,cream)]:
    rings = []
    for z in (low,high):
        t = (2.215-z)/.674
        rings.append((z,.084-.185*t,0,.094+.261*t**.62,.115+.285*t**.55))
    cloth_obj = loft('Poncho', cloth, rings, 48)
    for v in cloth_obj.data.vertices:
        angle = tau*(v.index%48)/48
        v.co.z += (2.215-v.co.z)*(.32*cos(angle)+.054*sin(7*angle))
        v.co.y *= 1+.052*sin(10*angle)
loft('Profile', skin, [(2.19,.087,0,.059,.062),(2.24,.118,0,.094,.081),
    (2.33,.104,0,.109,.092),(2.434,.086,0,.105,.09)])
loft('Nose', skin, [(2.285,.209,0,.025,.021),(2.337,.197,0,.009,.014)])
loft('Hair', mane, [(2.204,.026,0,.043,.059),(2.27,.037,0,.09,.092),
    (2.337,.055,0,.104,.104),(2.425,.068,0,.112,.091)])
turned('Sideburn', mane, .129,-.077, [(2.278,.012),(2.367,.024)])
turned('Ear', skin, .092,-.092, [(2.276,.012),(2.314,.023),(2.331,.009)])
turned('Panuelo', cream, .085,0, [(2.142,.143),(2.174,.145),(2.218,.093)])
mesh('Kerchief', cream, [(.02,-.108,2.162),(-.093,-.091,2.184),(-.312,-.085,2.114),
                          (-.157,-.105,2.104)],[(0,1,2,3)])
beam('Moustache', mane, (.206,-.062,2.255),(.206,.06,2.255),.027)
hat = turned('Chambergo', black, .084,0, [(2.365,.24),(2.387,.25),(2.394,.132),(2.479,.114),(2.502,.096)])
for v in hat.data.vertices:
    v.co.z += v.co.y**2*.49 - v.co.x*.061
turned('Braid', strap, .083,0, [(2.394,.135),(2.413,.132)])
for name in ('Horse','Gaucho'):
    for obj in bpy.data.collections[name].objects:
        obj.location += Vector((-6.29,-4.64,0))

stage('Road')
dust = pigment('Loess', (.37,.204,.113), (.36,.75,.3))
rut = pigment('Wheel worn', (.144,.071,.039), (.24,1.2,.37))
straw = pigment('Flechilla', (.54,.318,.091))
box('Earth', dust, (0,15,-.162), (110,80,.32), 0)
for offset in (-.89,.89):
    verts, faces = [], []
    for i in range(190):
        x = -18 + i*.16
        y = -7.51 - x*.486 + sin(.66*x)*.16 + offset
        for j in (-1,1):
            verts.append((x,y+j*rand(.087,.151),.009))
        if i:
            faces.append((2*i-2,2*i,2*i+1,2*i-1))
    mesh('Cart rut', rut, verts, faces)
verts, faces = [], []
for i in range(1640):
    x, y = rand(-12,6),rand(-13,5)
    if -9.52 < y+x*.486 < -5.04 or (abs(x) < 2 and y < 2):
        continue
    h = rand(.065,.41)
    for j in range(21):
        u,v = rand(-h,h),rand(-h,h)
        a,b = x+u*.3,y+v*.3
        k = len(verts)
        z = rand(.16,.98)*h
        verts.extend([(a-.008,b,0),(a+.008,b,0),(a+u*.34+.005,b+v*.34,z*.74),
                      (a+u*.34-.005,b+v*.34,z*.74),(a+u,b+v,z)])
        faces.extend([(k,k+1,k+2,k+3),(k+3,k+2,k+4)])
mesh('Tussocks', straw, verts, faces)
verts, faces = [], []
for i in range(1800):
    x,y,r = rand(-10,6),rand(-12,-2),rand(.002,.04)
    k = len(verts)
    verts.extend([(x-r,y,0),(x+r,y-r,0),(x,y+r,0),(x+.32*r,y,r*.73)])
    faces.extend([(k+j,k+(j+1)%3,k+3) for j in range(3)])
mesh('Gravel', rut, verts, faces)
halo('Drift',(-5.89,-3.4,.18),4.5,.48,.097)
halo('Road dust',(-1.3,-7.75,.041),6.7,.28,.047)

stage('Horizon')
for i in range(15):
    x,y = -7-i*.32,i*2
    beam('Fence post', wood, (x,y,0),(x+rand(-.12,.12),y,rand(1,1.27)),.104)
for h in (.37,.73,.97):
    beam('Wire', black, (-7,0,h),(-11.48,28,h),.018)
for y,color in [(48,(.57,.266,.168)),(28,(.245,.117,.091)),(12,(.058,.048,.053))]:
    haze = pigment('Distant caldenal',(0,0,0))
    shader = haze.node_tree.nodes['Principled BSDF'].inputs
    shader['Emission Color'].default_value = (*color,1)
    shader['Emission Strength'].default_value = 1
    box('Plain',haze,(10,y+.3,.27),(90,.4,.56),0)
    grove = [(-11.2,2.32),(18.28,3.78)] if y == 12 else [
        (rand(-19,45),rand(.48,2.28)) for _ in range(28)]
    for x,h in grove:
        beam('Trunk',haze,(x,y,0),(x,y,h),h*.064)
        for j in range(23 if y == 12 else 8):
            u,z = x+rand(-.82,.82)*h,h*rand(.84,1.23)
            beam('Branch',haze,(x,y,h*.51),(u,y,z),h*.032)
            crown = []
            for k in range(120):
                a, r = k*tau/120, rand(.35,.425)*h
                crown.append((u+r*cos(a),y-j*.01,z+.43*r*sin(a)))
            mesh('Calden',haze,crown,[list(range(120))])
halo('Evening haze',(-5,7,.81),28,2.13,.25)
halo('Evening haze',(13,7,.81),12,2.13,.23)
for x,z,w in [(-5.2,7.7,.46),(-4.5,7.34,.35),(-3.52,8,.53),(-2.24,8.66,.36),(-4.4,8.58,.26)]:
    mesh('Swallow',black,[(x+w*u,24,z+w*v) for u,v in [(-1,.35),(-.46,.3),(0,0),
        (.49,.3),(1,.29),(.52,.16),(0,-.17),(-.45,.15)]],[list(range(8))])

stage('Dusk')
scene.world = bpy.data.worlds.new('Blue hour')
scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.106,.19,.375,1)
sun = light('Last light','SUN',(-10,-3,2.33),(1,.515,.227),6.16)
sun.rotation_euler = (-sun.location).to_track_quat('-Z','Y').to_euler()
sun.data.angle = .077
rim = light('Rim','SUN',(-3,8,1.41),(1,.417,.134),4.67)
rim.rotation_euler = (-rim.location).to_track_quat('-Z','Y').to_euler()
rim.data.angle = .104

# A painted cyclorama: height plus stretched fractal wisps, separate from the cool fill.
sky = pigment('Afterglow',(0,0,0),glow=1)
sky.diffuse_color = (.14,.21,.33,1)
tree = sky.node_tree
coords = node(tree,'TexCoord',-1500)
split = node(tree,'SeparateXYZ',-1230,270)
stretch = node(tree,'VectorMath',-1250,-60)
stretch.operation = 'MULTIPLY'
stretch.inputs[1].default_value = (3,1,6.5)
noise = node(tree,'TexNoise',-1010,-60)
noise.inputs['Detail'].default_value = 7
warp = node(tree,'Math',-805,230)
warp.operation = 'MULTIPLY_ADD'
warp.inputs[1].default_value = .47
gradient = node(tree,'ValToRGB',-595,280)
ramp = gradient.color_ramp
ramp.elements[0].color = (6,2,.42,1)
ramp.elements[1].color = (.035,.098,.225,1)
for z, color in [(.34,(4.2,1.61,.32)),(.475,(1.72,.398,.132)),(.558,(.284,.185,.25)),(.68,(.028,.083,.171))]:
    ramp.elements.new(z).color = (*color,1)
tree.links.new(coords.outputs[0],split.inputs[0])
tree.links.new(coords.outputs[0],stretch.inputs[0])
tree.links.new(stretch.outputs[0],noise.inputs[0])
tree.links.new(noise.outputs[0],warp.inputs[0])
tree.links.new(split.outputs[2],warp.inputs[2])
tree.links.new(warp.outputs[0],gradient.inputs[0])
tree.links.new(gradient.outputs[0],tree.nodes['Principled BSDF'].inputs['Emission Color'])
backdrop = box('Cyclorama',sky,(20,65,20),(185,.1,44),0)
backdrop.visible_diffuse = False
backdrop.visible_shadow = False
disc = pigment('Sunset',(1,.64,.26),glow=16)
mesh('Sun disk',disc,[(-6.2+1.49*cos(tau*j/96),64,6.1+1.49*sin(tau*j/96)) for j in range(96)], [list(range(96))])
halo('Sun flare',(-6.24,61,5.93),8,8,3.1)
halo('Penumbra',(-6.24,61,5.93),17,12,1.2)

camera = place('Last Call',bpy.data.cameras.new('Hero'),(-7,-15,1.35))
camera.rotation_euler = (Vector((-1.96,-1,1.95))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.lens = 39.5
scene.camera = camera
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 18
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.render.resolution_x, scene.render.resolution_y = 1920,1080
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.filepath = str(preview)
if 'FINISHED' not in bpy.ops.render.render(write_still=True):
    raise RuntimeError('Preview render cancelled')

# Keep the composition and local material colors visible on opening the master.
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        view = area.spaces.active
        view.region_3d.view_perspective = 'CAMERA'
        view.shading.color_type = 'MATERIAL'
        view.overlay.show_overlays = False
scene.render.filepath = '//preview.png'
if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(master), compress=True, relative_remap=False):
    raise RuntimeError('Master save cancelled')
