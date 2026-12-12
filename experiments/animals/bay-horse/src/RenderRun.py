"""Render the Bay IV preview frames beside the supplied scene."""
import bpy
s=bpy.context.scene
s.render.resolution_x=800
s.render.resolution_y=500
s.render.resolution_percentage=100
s.cycles.samples=3
s.cycles.max_bounces=1
s.render.image_settings.color_mode='RGB'
for o in s.objects:
    if o.type=='MESH' and o.name.startswith('01   |'):
        for modifier in o.modifiers:
            modifier.show_render=False
for i in range(1,61):
    s.frame_set(i+120)
    s.render.filepath='//run-preview/%03d.png'%i
    bpy.ops.render.render(write_still=True)
