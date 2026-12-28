"""Run in a new background Blender session only."""
import bpy, sys, json
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from transfer import bake
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
mapping = json.loads(Path(__file__).with_name('bones.json').read_text())
bones = rig.data.edit_bones
bones.remove(bones[0])
for i, name in enumerate(mapping.values()):
    b = bones.new(name)
    b.head = (i//2,0,i%2)
    b.tail = b.head + Vector((0,0,1))
    if i%2:
        b.parent = bones[i-1]
        b.use_connect = True
bpy.ops.object.mode_set(mode='OBJECT')
frames = {}
for f in (1, 2, 4):
    p = [Vector((0,0,0)) for i in range(33)]
    for i, pair in enumerate(mapping):
        a,b = map(int,pair.split('-'))
        p[b] = p[a]+Vector((0.1*f, (-1)**i, 1/f))
    frames[str(f)] = p
bake(rig,mapping,dict(fps=23.976,frames=frames))
for f, p in frames.items():
    bpy.context.scene.frame_set(int(f))
    for pair,name in mapping.items():
        a,b=map(int,pair.split('-'))
        bone=rig.pose.bones[name]
        assert (bone.tail-bone.head).normalized().dot((p[b]-p[a]).normalized()) > .9999
        assert abs(bone.length-1) < .0001
print('PASS: 8 bones x 3 keyed poses')
