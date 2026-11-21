"""Product-specific visual meshes. References are recorded in product-references.json.
These are stylized game meshes, not manufacturing or functional models.
"""
elite=mat('Elite 2.0 petrol blue',(.055,.26,.38))
xblue=mat('Insanity royal blue',(.035,.19,.8))
gray=mat('Molded gray grip',(.15,.19,.21))
yellow=mat('Rival foam yellow',(.85,.95,.025))
smoke=mat('Hopper smoked frame',(.19,.23,.22))
def profile(name,points,width,material,y=0):
 n=len(points); verts=[(x,y+side*width/2,z) for side in (-1,1) for x,z in points]
 faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
 o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o)
 mod=o.modifiers.new('Molded edge radius','BEVEL');mod.width=.035;mod.segments=3
 o.modifiers.new('Face normals','WEIGHTED_NORMAL');return finish(o,name,material)
def rod(name,a,b,r,material):
 mid=(Vector(a)+Vector(b))/2;o=cyl(name,mid,r,(Vector(b)-Vector(a)).length,material,'Z');o.rotation_euler=(Vector(b)-Vector(a)).to_track_quat('Z','Y').to_euler();return o
def label(text,x,z,y,material=white,size=.17):
 curve=bpy.data.curves.new(text,'FONT');curve.body=text;curve.size=size;curve.extrude=.002
 o=bpy.data.objects.new(text,curve);bpy.context.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(math.pi/2,0,0);finish(o,text,material)
def real_grip(x,z=-.25,material=gray):
 profile('Raked molded grip',[(x-.18,z+.2),(x+.24,z+.16),(x+.07,z-.7),(x-.37,z-.68)],.38,material)
 for n in range(5):box('Grip texture',(x-.07-n*.022,-.203,z-.1-n*.1),(.28,.025,.025),dark,.008)
 rod('Trigger guard',(x+.2,0,z-.45),(x+.65,0,z-.25),.045,material)
 rod('Trigger guard front',(x+.65,0,z-.25),(x+.6,0,z+.1),.045,material)
 box('Orange trigger',(x+.35,0,z-.05),(.07,.13,.2),orange,.02)
def muzzle(x,z,r=.18):
 cyl('Orange safety tip',(x,0,z),r,.22,orange)
 cyl('Muzzle bore',(x+.113,0,z),r*.62,.012,dark)
def rail(x,z,length,material=dark):
 box('Tactical rail',(x,0,z),(length,.19,.08),material,.015)
 for n in range(int(length/.13)):box('Rail ridges',(x-length/2+.06+n*.13,0,z+.045),(.06,.24,.035),material,.008)
def mag(x,z,length):
 box('Orange dart clip',(x,0,z-length/2),(.45,.43,length),orange,.035)
 for side in (-1,1):
  for n in range(4):box('Clip molding',(x-.16+n*.1,side*.225,z-length/2),(.025,.02,length*.85),orange,.006)
 box('Clip base',(x,0,z-length),(.5,.49,.16),elite,.03)
def dart(x,y,z,axis='X'):
 cyl('Blue foam dart',(x,y,z),.045,.38,xblue,axis)
 if axis=='X':cyl('Dart tip',(x+.21,y,z),.048,.07,orange,axis)
 else:cyl('Dart tip',(x,y,z+.21),.048,.07,orange,axis)
def storage(x,y,z,rows=2,cols=8):
 box('Modular dart rack',(x-.04,y,z),(.25,cols*.11+.12,rows*.11+.12),xblue,.02)
 for r in range(rows):
  for c in range(cols):dart(x,y+(c-(cols-1)/2)*.11,z+(r-(rows-1)/2)*.11)
def build_real(brand,i):
 if brand=='nerf' and i==1:
  # Echo: detachable open stock, top priming slide, long ventilated extension, short clip.
  profile('Echo receiver',[(-1.25,.65),(-1,.85),(.6,.85),(.95,.55),(.8,.05),(-.25,-.05),(-.6,.2),(-1.25,.2)],.61,elite)
  real_grip(-.95,.08);mag(.25,.08,.8)
  for side in (-1,1):
   profile('Echo receiver inset',[(-.55,.66),(.45,.66),(.68,.4),(.25,.23),(-.55,.3)],.025,elite,side*.32)
   rod('Open stock upper',(-1.2,side*.2,.65),(-2.2,side*.2,.67),.07,elite)
   rod('Open stock diagonal',(-1.25,side*.2,.25),(-2.2,side*.2,-.1),.08,elite)
  box('Stock butt',(-2.25,0,.26),(.13,.55,.91),elite)
  box('Priming slide',(-.3,0,.91),(.68,.37,.16),orange)
  cyl('Exposed orange extension tube',(1.3,0,.52),.15,1.15,orange)
  for side in (-1,1):
   box('Extension rail',(1.3,side*.25,.75),(1.25,.12,.12),elite)
   box('Extension lower',(1.3,side*.25,.26),(1.25,.12,.12),elite)
  for x in (.82,1.65,1.95):cyl('Barrel collars',(x,0,.52),.28,.13,elite)
  muzzle(2.12,.52,.21);rail(-.3,1.03,.8,elite)
  label('NERF',-.95,.48,-.325,orange,.17);label('ELITE 2.0',-.45,.34,-.34,orange,.12)
 elif brand=='nerf' and i==2:
  # Kronos red version: compact, deep frame and black top slide, internal magazine.
  profile('Kronos red shell',[(-1,.8),(.65,.8),(1,.57),(1,.05),(.55,-.1),(-.2,-.15),(-.55,.08),(-1,.13)],.66,red)
  profile('Kronos black slide',[(-1.05,.65),(-1.05,.98),(.4,.98),(.65,.84),(.65,.65)],.61,dark)
  real_grip(-.65,-.12,dark);muzzle(1.08,.43,.2)
  for side in (-1,1):
   profile('Kronos side inset',[(-.75,.56),(.4,.56),(.68,.29),(-.65,.29)],.03,red,side*.345)
   for n in range(5):box('Slide serrations',(-.87+n*.14,side*.32,.83),(.035,.04,.22),gray,.008)
  label('RIVAL',-.55,.36,-.367,white,.23);rail(-.2,1.02,.6)
 elif brand=='nerf' and i==3:
  # Prometheus: hopper-fed broad white chassis, a single orange muzzle, top dual grips.
  profile('Prometheus chassis',[(-2,.18),(-1.8,.7),(1.5,.7),(1.9,.35),(1.8,-.35),(-1.7,-.35)],1.05,white)
  box('Black lower battery enclosure',(-.65,0,-.43),(2.25,.89,.35),dark)
  cyl('Large single orange muzzle',(2,0,.25),.39,.6,orange);cyl('Single muzzle opening',(2.31,0,.25),.25,.015,dark)
  box('Hopper bottom',(-.15,0,.79),(2.8,1.0,.13),orange)
  # Open lattice and visible foam rounds suggest the clear hopper without an opaque box.
  for y in (-.52,.52):
   for z in (.85,1.45):rod('Hopper clear-frame edge',(-1.55,y,z),(1.25,y,z),.035,smoke)
   for x in (-1.55,1.25):rod('Hopper upright',(x,y,.85),(x,y,1.45),.04,smoke)
   for x in (-.8,0,.8):rod('Hopper transparent ribs',(x,y,.85),(x,y,1.45),.015,white)
  for x in range(12):
   for y in range(4):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.105,location=(-1.35+x*.22,-.35+y*.23,1.02+((x+y)%3)*.1));finish(bpy.context.object,'Visible Rival round',yellow)
  for x in (-1.65,1.35):
   for side in (-1,1):rod('Grip strut',(x,side*.36,.55),(x,side*.36,1.66),.09,orange)
   rod('Top transverse handgrip',(x,-.45,1.66),(x,.45,1.66),.13,dark)
  for side in (-1,1):
   rod('Lower orange cage',(-1.85,side*.7,-.55),(1.6,side*.7,-.55),.045,orange)
   for x in (-1.75,-.5,.5,1.5):rod('Cage upright',(x,side*.7,-.55),(x+.15,side*.53,-.15),.04,orange)
  label('RIVAL',-1.6,.06,-.55,dark,.29)
 elif brand=='nerf' and i==4:
  # Turbine: short integrated stock, deep receiver, long straight clip, no round turbines.
  profile('Turbine receiver',[(-1.85,.95),(-.8,.98),(-.6,.82),(.9,.82),(1.6,.58),(1.6,.05),(.8,-.15),(-.5,-.12),(-.8,.15),(-1.85,.2)],.7,elite)
  real_grip(-1.08,.07);mag(.15,-.1,1.3)
  rod('Integrated stock brace',(-1.85,0,.2),(-1.15,0,-.6),.1,gray)
  box('Integrated butt plate',(-1.9,0,.57),(.18,.68,.85),elite)
  box('Orange access door',(-.3,0,.98),(.85,.5,.2),orange)
  cyl('Short orange exposed barrel',(1.27,0,.45),.15,.8,orange);muzzle(1.8,.45,.21)
  for side in (-1,1):
   box('Forward upper beam',(1.08,side*.3,.8),(1.25,.12,.14),elite)
   for n in range(7):box('Receiver vent',(-.45+n*.14,side*.365,.36),(.06,.02,.09),dark,.005)
  rail(.45,.94,.7,elite);label('NERF',-1.38,.58,-.37,orange,.19);label('ELITE 2.0',-.6,.02,-.37,orange,.13)
 elif brand=='xshot' and i==1:
  profile('Manic long pistol shell',[(-1.45,.55),(-1.2,.8),(1.05,.8),(1.3,.5),(1.25,.13),(-.7,.13),(-1.1,.03),(-1.45,.25)],.54,xblue)
  real_grip(-.95,.03,dark);muzzle(1.42,.48,.23);rail(-.2,.88,1.9,xblue)
  # Rear pull-prime loop, no rifle stock or box magazine.
  for z in (.35,.7):rod('Prime loop horizontal',(-1.5,0,z),(-2,0,z),.045,orange)
  rod('Prime loop end',(-2,0,.35),(-2,0,.7),.045,orange)
  box('Orange lower storage carrier',(.3,0,-.05),(1.3,.6,.2),orange)
  for side in (-1,1):storage(.3,side*.48,-.12,2,8)
  label('XSHOT',-.85,.42,-.29,white,.26)
 elif brand=='xshot' and i==2:
  profile('Mega upper chassis',[(-1.65,.65),(-1.4,.95),(1.45,.95),(1.7,.65),(1.5,.32),(-1.3,.3)],.6,xblue)
  real_grip(-1.2,.25);muzzle(1.8,.7,.23);rail(-.1,1.02,1.8,xblue)
  # The huge open rotating ring is the defining feature, not a solid side drum.
  for x in (.3,.72):
   bpy.ops.mesh.primitive_torus_add(major_segments=72,minor_segments=12,location=(x,0,-.35),major_radius=1.2,minor_radius=.07,rotation=(0,math.pi/2,0));finish(bpy.context.object,'72-dart open ring',orange)
  for n in range(72):
   a=n*2*math.pi/72;dart(.53,math.cos(a)*1.2,-.35+math.sin(a)*1.2)
  box('Pump foregrip',(.1,0,.12),(1.6,.45,.16),dark)
  storage(-.35,0,1.22,2,8);label('XSHOT',-.9,.63,-.33,white,.23)
 elif brand=='xshot' and i==3:
  profile('Rage Fire rear receiver',[(-2,.2),(-2,.85),(-1.55,1.05),(-.7,.9),(-.45,.5),(-.6,.05)],.95,xblue)
  # Long black gatling casing, orange longitudinal slots and circular front face.
  cyl('Long black barrel casing',(.75,0,.55),.46,2.8,dark)
  for x in (-.55,.2,1.15,2.05):cyl('Barrel reinforcement ring',(x,0,.55),.51,.12,dark)
  for n in range(6):
   a=n*math.pi/3;y=math.cos(a)*.4;z=.55+math.sin(a)*.4
   rod('Orange barrel channel',(-.55,y,z),(2.1,y,z),.065,orange)
  cyl('Orange barrel face',(2.2,0,.55),.46,.18,orange)
  for n in range(6):
   a=n*math.pi/3;y=math.cos(a)*.29;z=.55+math.sin(a)*.29
   cyl('Muzzle socket',(2.33,y,z),.085,.15,orange);cyl('Muzzle recess',(2.41,y,z),.055,.012,dark)
  for x in (-1.8,-.85):box('Carry handle upright',(x,0,1.27),(.14,.28,.6),xblue)
  rod('Orange top carry grip',(-1.8,0,1.55),(-.85,0,1.55),.12,orange)
  real_grip(-1.9,.15);storage(-1.15,-.7,.5,4,5)
  for n in range(22):
   a=n*math.pi/21;x=-1.15+.35*math.sin(a);y=-.7;z=.3-n*.075
   dart(x,y,z);box('Ammo belt link',(x-.13,y,z),(.08,.15,.085),orange,.01)
  label('XSHOT',-1.85,.5,-.5,white,.19)
 elif brand=='xshot' and i==4:
  profile('Hawkeye white receiver',[(-1.8,.75),(-1.5,.9),(1.65,.9),(1.9,.65),(1.85,.25),(.2,.18),(-.1,.4),(-1.7,.32)],.55,white)
  real_grip(-1.25,.15,dark)
  profile('Hawkeye black foregrip',[(.2,.28),(1.7,.28),(1.7,-.05),(.35,-.12)],.65,dark)
  box('Blue rear stock',(-2.1,0,.35),(.45,.35,.75),teal)
  muzzle(2,.58,.29)
  box('Scope mount',(-.1,0,1.02),(.55,.25,.2),dark)
  cyl('Scope center',(-.1,0,1.25),.16,.85,dark)
  cyl('Blue scope front',(.43,0,1.25),.24,.4,teal);cyl('Blue scope rear',(-.62,0,1.25),.2,.25,teal)
  for side in (-1,1):
   for n in range(4):box('Foregrip grooves',(.45+n*.25,side*.34,.05),(.05,.02,.17),gray,.008)
  label('XSHOT',-.95,.56,-.3,dark,.24)
