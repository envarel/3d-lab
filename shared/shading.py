"""Blender materials and lights. All RGB inputs are scene-linear."""
import bpy


def principled(name, rgb, metallic=0, roughness=.45):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    material.diffuse_color = (*rgb, 1)
    shader = material.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = (*rgb, 1)
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Roughness'].default_value = roughness
    return material, shader


def illuminate(data, energy, rgb):
    data.energy = energy
    data.color = rgb
    return data


def light(name, kind, energy, rgb, size, height=None):
    data = illuminate(bpy.data.lights.new(name, kind), energy, rgb)
    if kind == 'POINT':
        data.shadow_soft_size = size
    elif kind == 'AREA':
        data.shape = 'DISK' if height is None else 'RECTANGLE'
        data.size = size
        if height is not None:
            data.size_y = height
    return data
