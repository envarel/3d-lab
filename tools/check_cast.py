"""Check clip loops and ankle heights. Sample Vesper's limb clearances in rigid poses."""
from collections import Counter
import bpy
from mathutils.bvhtree import BVHTree

s = bpy.context.scene
rig = next(o for o in s.objects if o.type=='ARMATURE')
robot = 'Vesper' in bpy.data.filepath
clips = {'Idle','Walk','Run','Signal'}
if not robot:
    assert {a.name for a in bpy.data.actions}==clips
    assert len(rig.data.bones)==52
    for obj in s.objects:
        if obj.type=="MESH":
            obj.hide_viewport = True
    assert len(bpy.data.images)==2 and all(i.packed_file for i in bpy.data.images)
else:
    assert len(rig.data.bones)==82
    parts = {o.name:o for o in s.objects if o.type=='MESH' and o.find_armature()}
    print('Assemblies',list(parts)[:15])
    groups = {}
    for name, obj in parts.items():
        joint = obj.vertex_groups[obj.data.vertices[0].groups[0].group].name
        if joint.startswith(('Primary','Secondary')):
            group = joint.split()[0]+joint[-2:]
        elif joint.startswith(('Thigh','Shin','Foot','Hock','Toe')):
            group = 'Leg'+joint[-2:]
        elif joint in ('Pelvis','Lumbar','Thorax'):
            group = 'Body'
        else:
            continue
        groups[name] = group


def contacts():
    deps = bpy.context.evaluated_depsgraph_get()
    meshes = {key:BVHTree.FromObject(parts[key],deps) for key in groups}
    pairs = Counter()
    for a, left in meshes.items():
        for b, right in meshes.items():
            if a>=b or groups[a]==groups[b]:
                continue
            if not any(k in (groups[a]+groups[b]) for k in ('Primary','Secondary')):
                continue
            if 'Body' in (groups[a],groups[b]) and (' arm.' in a or ' arm.' in b):
                continue
            if left.overlap(right):
                pairs[(a,b)] += 1
    return pairs


for name in sorted(clips):
    action = bpy.data.actions[name]
    rig.animation_data.action = action
    start,end = map(int, action.frame_range)
    assert start==0
    for curve in action.fcurves:
        assert abs(curve.evaluate(start)-curve.evaluate(end))<1e-4, (name,curve.data_path)
    collisions = Counter()
    heights = []
    for i in range(start,end,4 if robot else 1):
        s.frame_set(i)
        if robot:
            collisions.update(contacts())
        else:
            heights.append(min(rig.pose.bones[k+'Foot'].head.z for k in ('Left','Right')))
    if not robot:
        ref = rig.data.bones['LeftFoot'].head_local.z
        assert min(heights)>ref-.004 and max(heights)<ref+.105,(name,min(heights),max(heights))
    print(name,'frames',end,'contacts',collisions.most_common(10),flush=True)
