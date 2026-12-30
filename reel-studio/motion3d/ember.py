"""Ember Gate. Run with blender -b -t 6 --python-exit-code 1 -P ember.py"""
import bpy as b, random, os, math
from math import sin, cos, pi
from mathutils import Vector as V
from pathlib import Path
out=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=2
s.render.use_persistent_data=True
s.cycles.use_denoising=False
s.cycles.max_bounces=0
s.render.resolution_x,s.render.resolution_y=1080,1920
s.render.resolution_percentage=100
s.render.fps=24
s.frame_end=120
s.render.filepath='//frames/'
s.view_settings.view_transform='Standard'
s.render.image_settings.color_mode='RGB'
s.world=b.data.worlds.new('Dusk')
s.world.color=(.99,.34,.21)
rng=random.Random(18)
u=rng.uniform
def paint(name,hexcolor):
    m=b.data.materials.new(name)
    m.use_nodes=True
    rgba=[(int(hexcolor[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1]
    m.diffuse_color=rgba
    n=m.node_tree.nodes
    e=n.new('ShaderNodeEmission')
    e.inputs[0].default_value=rgba
    m.node_tree.links.new(e.outputs[0],n.get('Material Output').inputs[0])
    return m
ink,coal,slate,edge,red,fire,gold,white,fog,far,near,stone,rose=[paint(h,h) for h in
'09091a 17142b 30223c 59405a a80e2a fc3036 ffa558 fff4cd e56962 c14152 842740 291931 ffaba0'.split()]
def obj(name,data=None):
    o=b.data.objects.new(name,data)
    s.collection.objects.link(o)
    return o
def mesh(name,vs,fs,m):
    d=b.data.meshes.new(name)
    d.from_pydata(vs,[],fs)
    o=obj(name,d)
    for mat in (m if isinstance(m,list) else [m]):d.materials.append(mat)
    if isinstance(m,list):
        for i,p in enumerate(d.polygons):p.material_index=i%len(m)
    return o
def rod(name,a,c,r,m,r2=None,N=8):
    if r2 is None:r2=r
    vs=[(w*cos(i*2*pi/N),w*sin(i*2*pi/N),z) for w,z in [(r,0),(r2,1)] for i in range(N)]
    fs=[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]+[tuple(reversed(range(N))),tuple(range(N,2*N))]
    o=mesh(name,vs,fs,m)
    o.rotation_mode='QUATERNION'
    pose(o,a,c)
    return o
def pose(o,a,c,k=None):
    D=V(c)-V(a)
    o.location=a
    o.scale.z=D.length
    o.rotation_quaternion=D.to_track_quat('Z','Y')
    if k:key(o,k,'location','scale','rotation_quaternion')
def key(o,k,*attrs):
    for attr in attrs:o.keyframe_insert(data_path=attr,frame=k)
def box(a,c,r,m):return rod('Timber',a,c,r,m,N=4)
def mix(a,c,t):return V(a).lerp(V(c),t)
# Distant silhouettes surround the action, with a fixed sun in world space.
for j,(rad,col) in enumerate([(43,fog),(33,far),(23,near),(16,slate)]):
    vs=[]
    for i in range(721):
        a=i*pi/360
        z=rad*(.15-.05*j+.055*sin(7*a+j)+.023*sin(19*a)+u(-.019,.019))
        vs.extend([(rad*sin(a),rad*cos(a),h) for h in (-12,z)])
    mesh('Ridge',vs,[(i,i+1,i+3,i+2) for i in range(0,1440,2)],col)
rod('Solar disc',(-6,59,22),(-6,59.1,22),12,white,N=128)
for i in range(48):
    x,y,z=u(-35,35),u(35,46),u(4,21)
    rod('Sky streak',(x,y,z),(x+u(2,15),y,z),u(.02,.16),rose,0)
rod('Ash',(0,0,-1),(0,0,-.016),21,stone,N=60)
for i in range(360):
    x,y=u(-10,10),u(-10,10)
    rod('Reflection',(x,y,-.01),(x+u(.1,1.9),y,-.01),u(.005,.034),rng.choice([edge,ink,slate,near]),.001,4)
for a in [-1.45,-.12,1.03,2.1,3.15]:
    def loc(x,z):return (x*cos(a)+6*sin(a),6*cos(a)-x*sin(a),z)
    for sign in [-1,1]:
        x=sign*2.75
        rod('Gate',loc(x,0),loc(.92*x,4.7),.18,[near,red,near,coal,coal,ink,coal,near],.14)
        rod('Foot',loc(x,0),loc(x,.85),.23,ink)
        for z in [3.15,4.28,4.48]:
            box(loc(0,z),loc(sign*3.8,z+.035),.14,near if z!=4.48 else ink)
        box(loc(sign*3.8,4.515),loc(sign*4.4,4.7),.14,ink)
    box(loc(0,3.15),loc(0,4.35),.23,coal)
for i in range(105):
    a=u(-pi,pi);d=u(8,15);x,y=d*sin(a),d*cos(a)
    rod('Grove',(x,y,0),(x+u(-1,1),y,u(5,12)),u(.033,.16),rng.choice([coal,slate,near]),.022)
for i in range(850):
    x,y=u(-6,6),u(-6,6)
    if x*x+y*y<3 or (-6<y<0 and abs(x)<3):continue
    h=u(.09,.55)
    rod('Reeds',(x,y,0),(x+h*.5,y,h),.025,rng.choice([ink,coal,near,red]),0,3)
# Each articulated segment has two animated endpoints in world space.
parts={}
channels={}
def link(name,a,c,r,m,r2=None,N=8):
    if name not in parts:parts[name]=rod(name,a,c,r,m,r2,N)
    o=parts[name]
    pose(o,a,c)
    channels.setdefault(name,[]).append((f,o.location.copy(),o.rotation_quaternion.copy(),o.scale.copy()))
def smooth(x):
    t=min(1,max(0,x))
    return t*t*(3-2*t)
cam=obj('Orbit',b.data.cameras.new('Lens'))
s.camera=cam
cam.data.sensor_fit='VERTICAL'
cam.data.sensor_height=36
cam.data.lens=46
cloth=[ink,coal,slate,coal,ink,ink,coal,ink]
ribbon=[red,fire,red,red,fire,red]
cuts=[]
for f in range(1,121):
    wind=smooth((f-17)/27)
    strike=smooth((f-46)/12)
    recover=smooth((f-65)/51)
    x=-.42-.24*wind+1.22*strike
    z=.88-.24*wind+.24*sin(pi*strike)+.21*recover
    hip=V((x,0,z))
    neck=hip+V((.05+.12*wind+.16*strike-.24*recover,-.07,.63-.10*strike+.09*recover))
    head=neck+V((.04,0,.17))
    link('Coat',hip,neck,.19,cloth,.265)
    link('Obi',hip,hip+V((0,0,.115)),.225,[red,near,red,near],.21)
    link('Collar',neck-V((0,0,.08)),neck+V((0,0,.05)),.235,ribbon,.175)
    link('Mask',head-V((0,0,.145)),head+V((0,0,.18)),.115,ink,.19)
    for side in [-1,1]:
        k=str(side)
        foot=V((-.79+.88*recover if side<0 else -.04+1.31*strike,side*.21,.065+.27*sin(pi*(recover if side<0 else strike))))
        knee=mix(hip,foot,.49)+V((.22*side+.12,-.17,.09))
        link('Boot'+k,foot-V((.08,0,0)),foot+V((.2,0,0)),.082,ink,.054)
        link('Shin'+k,foot,knee,.059,coal,.11)
        for i in range(4):
            link('Wrap'+k+str(i),mix(foot,knee,.21+i*.095),mix(foot,knee,.25+i*.095),.08+i*.005,edge)
        link('Hakama'+k,hip,knee,.16,cloth,.205)
        link('Hem'+k,knee,mix(knee,foot,.29),.204,cloth,.118)
        eye=head+V((.084,-.124,.005))
        link('Gaze'+k,eye+V((side*.009,0,0)),eye+V((side*.044,side*.023,.012)),.009,white,0)
    axis=V((.18+.15*wind-.23*recover,-.13,1)).normalized()
    brim=head+axis*.09
    link('Kasa',brim,brim+axis*.245,.476,[coal,slate,ink,coal,coal,slate]*6,.034,36)
    link('Lacquer',brim-axis*.024,brim,.479,red,.48,36)
    link('Gold leaf',brim,brim+axis*.007,.483,gold,.48,36)
    for i in range(2):
        p=neck.copy()
        for j in range(1,14):
            t=j/13
            q=neck+V((-t*(1.52+i*.37+.55*sin(pi*strike)),.16*t+.085*sin(t*9+f*.12)*t,t*(.15-.37*i+.23*sin(t*7-f*.18+i)+.3*wind)))
            link('Silk%d.%d'%(i,j),p,q,.064*(1-t)+.007,ribbon,.06*(1-t)+.009,5)
            p=q
    theta=.22+2.16*wind-3.11*strike+.49*recover+.19*smooth((f-54)/4)*(1-smooth((f-71)/16))
    direction=V((cos(theta),-.16,sin(theta))).normalized()
    hand=neck+V((.32-.52*wind+.79*strike-.24*recover,-.41,-.32+.61*wind-.64*strike+.16*recover))
    for side in [-1,1]:
        shoulder=neck+V((.12*side,.13*side,-.07))
        wrist=hand+direction*(side*.085)
        elbow=mix(shoulder,wrist,.48)+V((-.12+.13*side,-.08,-.22))
        link('Sleeve'+str(side),shoulder,elbow,.125,cloth,.164)
        link('Gauntlet'+str(side),elbow,wrist,.091,coal,.053)
        link('Glove'+str(side),wrist-direction*.05,wrist+direction*.05,.068,ink)
    link('Hilt',hand-direction*.29,hand+direction*.2,.034,red)
    link('Guard',hand+direction*.17,hand+direction*.192,.104,gold)
    tip=hand+direction*1.43
    link('Steel',hand+direction*.2,tip,.034,white,.006)
    cuts.append((hand,tip))
    a=-1.85+1.94*smooth(f/66)+.16*smooth((f-60)/60)
    d=3.38+2.92*smooth((f-24)/22)-.67*recover
    target=V((x+.08+1.04*smooth((f-35)/13)-.56*strike-.51*recover,0,1.13+.12*recover))
    cam.location=target+V((sin(a)*d,-cos(a)*d,.44-1.22*smooth(f/54)))
    cam.rotation_euler=(target-V(cam.location)).to_track_quat('-Z','Y').to_euler()
    cam.rotation_euler.rotate_axis("Z",.10*sin(f*.067))
    key(cam,f,'location','rotation_euler')
# A swept trail uses actual blade positions. Sparks and fragments follow gravity.
for i in range(47,58):
    a,c=cuts[i-1];d,e=cuts[i]
    for j,(lo,hi,col) in enumerate([(.62,.96,fire),(.96,1.03,white),(1.08,1.09,gold)]):
        o=mesh('Blade wake',[mix(a,c,lo),mix(a,c,hi),mix(d,e,hi),mix(d,e,lo)],[(0,1,2,3)],col)
        for k,h in [(i,True),(i+1,False),(i+6,True)]:
            o.hide_render=o.hide_viewport=h;key(o,k,'hide_render','hide_viewport')
base=V((1.72,-.56,1.1))
bark=[ink,coal,slate,ink,coal,near,coal,ink]
rod('Stump',(1.72,-.56,0),base,.106,bark)
rod('Cut',base,base+V((0,0,.012)),.105,gold)
top=rod('Split bamboo',base,base+V((0,0,3)),.106,bark,.084)
for f in range(54,121):
    t=(f-54)/24
    top.location=base+V((1.6*t,.2*t,2*t-4.9*t*t))
    top.rotation_quaternion=V((sin(t*3),0,cos(t*3))).to_track_quat('Z','Y')
    key(top,f,'location','rotation_quaternion')
for i in range(95):
    v=V((u(-4,4),u(-2,2),u(-1,5)))
    o=rod('Burst',base,base+v,.024 if i%4 else .062,rng.choice([fire,gold,white,coal]),0,4)
    for f in range(54,92,2):
        t=(f-54)/24
        p=base+v*t-V((0,0,4.9*t*t))
        pose(o,p,p+(v-V((0,0,9.8*t)))*.057,f)
        o.scale*=min(1,15*t)*max(0,1-t*.8)
        key(o,f,'scale')
for i in range(195):
    p=V((u(-9,4),u(-2.6,6),u(.05,5)))
    o=rod('Petal',p,p+V((.08,0,0)),u(.008,.037),rng.choice([rose,fire,red,white]),0,4)
    speed=u(.5,2)
    for f in range(1,128,6):
        t=f/24
        q=p+V((speed*t,sin(t+i)*.4,.24*cos(4*t+i)-t*.29))
        pose(o,q,q+V((.08*cos(i+6*t),.04,.06*sin(t*5+i))),f)
for f,name in [(1,'Orbit'),(44,'Hold'),(54,'Contact'),(80,'Settle')]:
    s.timeline_markers.new(name,frame=f)
s.frame_set(1)
# Bake an editable skeletal performance from the generated joint transforms.
# Each independent bone drives one rigid segment. The mesh keeps its local taper.
s.frame_set(1)
arm=obj('Ember | performance',b.data.armatures.new('Segment rig'))
b.context.view_layer.objects.active=arm
arm.select_set(True)
b.ops.object.mode_set(mode='EDIT')
for name,o in parts.items():
    bone=arm.data.edit_bones.new(name)
    bone.head=(0,0,0)
    bone.tail=(0,1,0)
b.ops.object.mode_set(mode='POSE')
for name,o in parts.items():
    bone=arm.pose.bones[name]
    for frame,position,rotation,scale in channels[name]:
        bone.location=position
        bone.rotation_quaternion=rotation
        bone.scale=scale
        key(bone,frame,'location','rotation_quaternion','scale')
    o.animation_data_clear()
    con=o.constraints.new('COPY_TRANSFORMS')
    con.target=arm
    con.subtarget=name
b.ops.object.mode_set(mode='OBJECT')
arm.select_set(False)

s.frame_set(1)
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.shading.color_type='MATERIAL'
        area.spaces.active.shading.light='FLAT'
        area.spaces.active.overlay.show_overlays=False
s.render.filepath="//frames/"
b.ops.wm.save_as_mainfile(filepath=str(out/'Ember-Gate.blend'),compress=True)

