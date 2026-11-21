"""Rebuild the editable blaster library and transparent in-game sprites in Blender."""
import bpy, math
from pathlib import Path
from mathutils import Vector, Matrix
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.samples=12
scene.render.resolution_x=640; scene.render.resolution_y=640; scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'
scene.world.color=(.22,.22,.22)
scene.view_settings.view_transform='AgX'
def mat(name,color):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=.32
 return m
orange=mat('Safety orange',(.95,.22,.025)); dark=mat('Graphite rubber',(.025,.045,.065)); white=mat('Ivory shell',(.82,.88,.9)); teal=mat('Electric teal',(.015,.54,.68)); blue=mat('Cobalt',(.025,.2,.72)); red=mat('Coral',(.78,.045,.065)); lime=mat('Lime markings',(.65,.92,.08))
models=[]; parts=[]
def finish(obj,name,material):
 obj.name=name; obj.data.materials.append(material); parts.append(obj)
 return obj
def box(name,loc,size,material,bevel=.07):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.dimensions=size
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 mod=o.modifiers.new('Molded edges','BEVEL'); mod.width=bevel; mod.segments=3
 o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return finish(o,name,material)
def cyl(name,loc,radius,depth,material,axis='X'):
 bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=radius,depth=depth,location=loc)
 o=bpy.context.object
 if axis=='X': o.rotation_euler[1]=math.pi/2
 elif axis=='Y': o.rotation_euler[0]=math.pi/2
 mod=o.modifiers.new('Soft rims','BEVEL'); mod.width=.025; mod.segments=2
 o.modifiers.new('Weighted normals','WEIGHTED_NORMAL'); return finish(o,name,material)
exec(compile((ROOT/'art'/'real_models.py').read_text(),str(ROOT/'art'/'real_models.py'),'exec'))
for brand,count in [('nerf',9),('xshot',8),('combo',1)]:
 for i in range(count):
  parts=[]; heavy=i in (3,8) or brand=='combo'; drum=(brand=='xshot' and i==2) or i==6 or brand=='combo'; compact=i in (0,2) and not drum
  shell=(blue if brand=='nerf' else teal) if i!=2 else red
  if i in (3,8): shell=white
  length=([1.4,2.8,1.9,3.2,2.25,3.05,2.1,2.65,3.6] if brand=='nerf' else [1.65,2.35,2.7,3.1,3.4,2.8,2.0,2.5,3.4])[i]
  if brand=='combo': length=3.4
  if brand in ('nerf','xshot') and i in (1,2,3,4):
   build_real(brand,i)
  else:
   box('Upper shell',(0,0,.42),(length,.66,.7),shell,.16)
   box('Lower chassis',(-.12,0,.04),(length*.82,.57,.27),dark)
   for side in (-1,1):
    box('Floating side armor',(-.1,side*.344,.43),(length*.65,.045,.35),white if i%2==0 else shell,.045)
    for n in range(4): box('Cooling slot',(.1+n*.18,side*.375,.48),(.065,.035,.19),dark,.015)
    box('Orange accent',(-.25,side*.38,.26),(.8,.035,.055),orange,.014)
    for x in (-length*.35,length*.35): cyl('Shell fastener',(x,side*.37,.65),.04,.025,dark,'Y')
   grip=box('Angled grip',(-length*.3,0,-.48),(.4,.48,.95),dark,.08); grip.rotation_euler[1]=-.22
   box('Grip end',(-length*.3+.08,0,-.9),(.46,.52,.12),orange)
   for n in range(5): box('Grip rib',(-length*.3, -.25,-.27-n*.105),(.3,.035,.035),white,.01)
   box('Trigger guard bottom',(-.12,0,-.48),(.5,.15,.09),orange)
   box('Trigger guard front',(.12,0,-.28),(.09,.15,.45),orange)
   box('Trigger',(-.14,0,-.2),(.075,.12,.25),orange,.02)
   if not compact:
    box('Stock spine',(-length*.65,0,.3),(.7,.24,.23),dark)
    box('Stock butt',(-length*.82,0,.11),(.18,.54,.8),shell)
    box('Stock pad',(-length*.87,0,.11),(.13,.57,.75),dark)
   box('Top rail',(-.2,0,.84),(length*.65,.25,.1),dark,.02)
   for n in range(9): box('Rail tooth',(-length*.3+n*length*.065,0,.9),(.07,.31,.06),dark,.008)
   box('Rear sight',(-length*.32,0,.99),(.15,.29,.18),orange,.025)
   if heavy or i==7:
    cyl('Barrel carrier',(length*.5,0,.4),.52,.48,dark)
    nbar=6 if heavy else 4
    for n in range(nbar):
     a=n*2*math.pi/nbar; y=math.cos(a)*.31; z=.4+math.sin(a)*.31
     cyl('Barrel sleeve',(length*.65,y,z),.145,.55,shell)
     cyl('Orange muzzle',(length*.76,y,z),.12,.15,orange)
     cyl('Dark muzzle recess',(length*.79,y,z),.075,.015,dark)
   else:
    cyl('Barrel shroud',(length*.51,0,.43),.25,.45,dark)
    cyl('Orange muzzle',(length*.64,0,.43),.22,.26,orange)
    cyl('Recessed bore',(length*.64+.138,0,.43),.145,.012,dark)
    cyl('Foam dart',(length*.64+.15,0,.43),.065,.016,teal)
   if drum:
    cyl('Dart drum',(.4,0,-.37),.65,.76,orange,'Y')
    for side in (-1,1):
     cyl('Drum face',(.4,side*.4,-.37),.52,.07,dark,'Y')
     cyl('Drum hub',(.4,side*.46,-.37),.2,.08,shell,'Y')
     for n in range(12):
      a=n*math.pi/6; cyl('Dart chamber',(.4+math.cos(a)*.4,side*.445,-.37+math.sin(a)*.4),.065,.025,orange,'Y')
   elif not compact:
    box('Magazine',(.35,0,-.48),(.55,.43,.85),orange)
    for n in range(4): box('Magazine rib',(.35,-.23,-.25-n*.15),(.44,.04,.035),dark,.008)
   if heavy:
    box('Carry handle top',(-.25,0,1.3),(1.1,.23,.17),dark)
    for x in (-.7,.2): box('Handle support',(x,0,1.08),(.14,.23,.4),dark)
    for n in range(7): cyl('Visible foam feed',(-.4+n*.14,.48,.25),.06,.32,lime,'Z')
   if i==5:
    cyl('Scope body',(-.2,0,1.15),.18,.85,dark); cyl('Scope lens',(.235,0,1.15),.14,.02,teal)
   # Signature geometry makes every roster entry recognizable at a glance.
   if i==0:
    cyl('Second pocket dart',(.75,.16,.17),.105,.4,orange)
    box('Pocket priming loop',(-.9,0,.42),(.3,.18,.13),orange)
   if i==1:
    box('Pump slide',(.7,0,-.2),(.8,.76,.3),orange if brand=='nerf' else white)
    if brand=='xshot':
     for n in range(4): cyl('Manic side dart rack',(.2+n*.23,-.5,.55),.08,.32,orange,'Z')
   if i==2 and brand=='nerf':
    box('Kronos wide priming slide',(-.35,0,.85),(1.25,.8,.24),dark)
   if i==3 and brand=='nerf':
    box('Prometheus hopper',(-.2,0,.95),(1.5,1.05,.4),white)
    for side in (-1,1): box('Twin carry grip',(-1,side*.63,.12),(.25,.24,.85),dark)
   if i==4:
    if brand=='nerf':
     for side in (-1,1): cyl('Turbine housing',(.1,side*.38,.4),.34,.16,orange,'Y')
    else:
     cyl('Hawkeye long tube',(1.7,0,.43),.16,.7,orange)
     cyl('Hawkeye optic',(-.2,0,1.12),.2,1.1,dark)
     box('Cheek rest',(-2.2,0,.5),(.5,.42,.22),white)
   if i==5:
    box('Scout angular forearm',(.5,0,-.2),(.9,.8,.27),white)
    if brand=='xshot':
     for side in (-1,1): box('Storm wing',(.75,side*.5,.5),(.75,.2,.17),orange)
   if i==6:
    cyl('Energy hub',(-.25,-.4,.5),.28,.15,lime if brand=='nerf' else teal,'Y')
    if brand=='nerf':
     for side in (-1,1): box('Volt fin',(.5,side*.46,.7),(1.0,.13,.16),lime)
   if i==7:
    box('Front shield',(.9,0,.4),(.16,1.3,1.25),white if brand=='nerf' else orange)
    if brand=='xshot': box('Thunderbolt battery',(-.5,0,1.1),(.8,.55,.3),teal)
   if i==8:
    for side in (-1,1): cyl('MOAB reservoir',(-.4,side*.65,.3),.43,1.5,blue)
   if brand=='combo':
    for side in (-1,1):
     box('Insanity side pod',(.1,side*.85,.5),(2.1,.45,.6),teal)
     cyl('Insanity side muzzle',(1.3,side*.85,.5),.22,.4,orange)
  if brand=='xshot' and i==6:
   # Cyclone's drum axis follows the barrel (+X), not the side of the receiver.
   turn=Matrix.Rotation(-math.pi/2,3,'Z');pivot=Vector((.4,0,-.37))
   for o in parts:
    if o.name.startswith(('Dart drum','Drum face','Drum hub','Dart chamber')):
     o.location=pivot+turn@(o.location-pivot)
     o.rotation_euler=(turn@o.rotation_euler.to_matrix()).to_euler()
  collection=bpy.data.collections.new(f'{brand}-{i}'); scene.collection.children.link(collection)
  for o in parts:
   for c in list(o.users_collection): c.objects.unlink(o)
   collection.objects.link(o); o.hide_render=True
  models.append((f'{brand}-{i}',parts))
bpy.ops.object.camera_add(); camera=bpy.context.object; scene.camera=camera; camera.data.type='ORTHO'; camera.data.ortho_scale=5.5
for loc,power,size in [((2,-4,6),650,5),((-3,1,4),850,4),((1,4,2),500,3)]:
 bpy.ops.object.light_add(type='AREA',location=loc); light=bpy.context.object; light.data.energy=power; light.data.shape='DISK'; light.data.size=size; light.rotation_euler=(Vector((0,0,0))-light.location).to_track_quat('-Z','Y').to_euler()
for key,objects in models:
 for o in objects: o.hide_render=False
 for view,loc in [('workshop',(4,-7,3.2)),('play',(-9,1.0,2.5))]:
  camera.data.ortho_scale=7.2 if view=='workshop' else 4.1
  camera.location=loc; camera.rotation_euler=(Vector((0,0,.05 if view=='workshop' else .2))-camera.location).to_track_quat('-Z','Y').to_euler()
  scene.render.filepath=str(ROOT/'assets'/'blasters'/f'{key}-{view}.png'); bpy.ops.render.render(write_still=True)
 for o in objects: o.hide_render=True
for o in models[0][1]: o.hide_render=False
scene.render.filepath=''
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'art'/'foam-forge-blasters.blend'))
