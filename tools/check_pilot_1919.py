"""Check the reopened VR01 master, independent of the generator."""
import bpy


scene = bpy.context.scene
groups = scene.collection.children
for name in ('Pulperia', 'Lanterns', 'Road', 'Horizon', 'Horse', 'Gaucho', 'Dusk'):
    assert name in groups and groups[name].objects, f'Missing scene collection: {name}'
    assert not groups[name].hide_render, name

assert not bpy.data.libraries and not bpy.utils.blend_paths(), 'External dependencies'
assert scene.camera in groups['Dusk'].objects.values()
assert scene.render.resolution_x * 9 == scene.render.resolution_y * 16
assert scene.render.image_settings.file_format == 'PNG'
shop = groups['Pulperia'].objects
assert any(o.type == 'FONT' and o.data.body == 'PULPERÍA' and not o.hide_render for o in shop)
finishes = {slot.name for o in shop for slot in o.material_slots}
assert {'Limewash', 'Brick', 'Timber', 'Galvanized iron'} <= finishes
lamps = [o.data for o in groups['Lanterns'].objects if o.type == 'LIGHT' and not o.hide_render]
assert len(lamps) >= 2 and all(l.energy > 0 and l.color.r > l.color.b for l in lamps)


def height_range(group, part):
    obj = groups[group].objects[part]
    assert obj.type == 'MESH' and not obj.hide_render and obj.data.polygons, part
    heights = [(obj.matrix_world @ v.co).z for v in obj.data.vertices]
    return min(heights), max(heights)


assert abs(height_range('Horse', 'Hoof')[0]) < .03
saddle = groups['Horse'].objects['Recado']
barrel = groups['Horse'].objects['Barrel']
seat = height_range('Horse', 'Recado')[1]
span = [(saddle.matrix_world @ v.co).x for v in saddle.data.vertices]
back = max((barrel.matrix_world @ v.co).z for v in barrel.data.vertices
           if min(span) <= (barrel.matrix_world @ v.co).x <= max(span))
assert 1.3 < seat < 1.75 and abs(seat - back) < .05
assert abs(height_range('Gaucho', 'Bombacha')[0] - seat) < .15
assert .5 < height_range('Gaucho', 'Boot')[0] < 1
assert .8 < height_range('Gaucho', 'Chambergo')[1] - seat < 1.2
print('VR01: standalone pulperia, sign, lanterns, mounted scale and framing OK')
