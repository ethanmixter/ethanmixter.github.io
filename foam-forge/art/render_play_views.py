"""Refresh forward-facing gameplay renders from the editable Blender library."""
import bpy
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'art'/'foam-forge-blasters.blend'))
s=bpy.context.scene
s.camera.location=(-9,1.0,2.5)
s.camera.rotation_euler=(Vector((0,0,.2))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.ortho_scale=4.1
collections=[c for c in bpy.data.collections if c.name.startswith(('nerf-','xshot-','combo-'))]
for c in collections:
 for o in c.objects:o.hide_render=True
for c in collections:
 for o in c.objects:o.hide_render=False
 s.render.filepath=str(root/'assets'/'blasters'/(c.name+'-play.png'));bpy.ops.render.render(write_still=True)
 for o in c.objects:o.hide_render=True
