"""Chamfer wear, fine grooves and panel variation on the rigid Vesper shells."""
import bpy
from random import Random


def finish(scene, surface):
    rng = Random(612)
    edge = surface('09 | polished chamfers', (.32,.31,.29), .32, .88)
    plate = surface('10 | titanium inlays', (.145,.16,.19), .39, .78)
    for obj in scene.objects:
        if obj.type != 'MESH' or not obj.find_armature():
            continue
        mesh = obj.data
        index = len(mesh.materials)
        mesh.materials.append(edge)
        mesh.materials.append(plate)
        for poly in mesh.polygons:
            if not mesh.materials[poly.material_index].name.startswith(('01','02')):
                continue
            ratio = poly.area / max(sum((mesh.vertices[i].co - poly.center).length_squared
                                        for i in poly.vertices), 1e-10)
            if ratio < .064 and rng.random() < .32:
                poly.material_index = index
            elif ratio > .135 and poly.area > .00035 and rng.random() < .13:
                poly.material_index = index+1
    for mat in bpy.data.materials:
        if not mat.name.startswith(('01','02','03')):
            continue
        tree = mat.node_tree
        bump = next(n for n in tree.nodes if n.type=='BUMP')
        coords = next(n for n in tree.nodes if n.type=='TEX_COORD')
        grain = tree.nodes.new('ShaderNodeTexWave')
        grain.inputs['Scale'].default_value = 480
        grain.inputs['Distortion'].default_value = 2.5
        tree.links.new(coords.outputs['Object'],grain.inputs[0])
        micro = tree.nodes.new('ShaderNodeBump')
        micro.inputs['Distance'].default_value = .000048
        micro.inputs['Strength'].default_value = .115
        tree.links.new(grain.outputs[0], micro.inputs['Height'])
        tree.links.new(micro.outputs[0], bump.inputs['Normal'])
