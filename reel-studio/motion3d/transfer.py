"""Bake MediaPipe world landmark directions onto an upright Blender FK rig."""
import json
import sys
from pathlib import Path
import bpy
from mathutils import Vector

def bake(rig, mapping, data):
    scene = bpy.context.scene
    if rig.type != 'ARMATURE' or rig.animation_data or any(b.constraints for b in rig.pose.bones):
        raise ValueError('Use a clean FK armature with no animation or constraints')
    if len(set(mapping.values())) != len(mapping):
        raise ValueError('Each joint needs a different bone')
    channels = []
    for pair, name in mapping.items():
        a, b = map(int, pair.split('-'))
        bone = rig.pose.bones[name]
        channels.append((len(bone.parent_recursive), a, b, bone))
    channels.sort(key=lambda x: x[0])
    if not channels or not data['frames']:
        raise ValueError('Empty bone map or capture')
    fps = float(data['fps'])
    if not 1 <= fps <= 240:
        raise ValueError('Invalid fps')
    scene.render.fps = round(fps)
    scene.render.fps_base = round(fps) / fps
    scene.frame_start = min(map(int, data['frames']))
    scene.frame_end = max(map(int, data['frames']))
    prev = {}
    for index, points in sorted(data['frames'].items(), key=lambda item: int(item[0])):
        scene.frame_set(int(index))
        for _, a, b, bone in channels:
            delta = Vector(points[b]) - Vector(points[a])
            if delta.length < 1e-5:
                continue
            target = rig.matrix_world.to_3x3().inverted() @ delta
            current = bone.matrix.copy()
            turn = (bone.tail - bone.head).rotation_difference(target)
            rotated = turn.to_matrix().to_4x4() @ current
            rotated.translation = current.translation
            bone.rotation_mode = 'QUATERNION'
            bone.matrix = rotated
            q = bone.rotation_quaternion.copy()
            if bone.name in prev and q.dot(prev[bone.name]) < 0:
                q.negate()
                bone.rotation_quaternion = q
            prev[bone.name] = q
            bone.keyframe_insert(data_path='rotation_quaternion',frame=int(index),group=bone.name)
            bpy.context.view_layer.update()
    if not prev:
        raise ValueError('No usable pose directions')
    scene.frame_set(scene.frame_start)

if __name__ == '__main__':
    name, capture, mapping, dest = sys.argv[sys.argv.index('--')+1:]
    out = Path(dest).resolve()
    if out.exists() or out.suffix.lower() != '.blend':
        raise ValueError('Choose a new .blend file')
    bake(bpy.data.objects[name], json.loads(Path(mapping).read_text(encoding='utf-8-sig')),
         json.loads(Path(capture).read_text()))
    bpy.ops.wm.save_as_mainfile(filepath=str(out))
