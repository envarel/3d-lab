"""Original, in-place flight crew cycles. All lengths in metres, angles in radians."""
import bpy
from math import sin, cos, acos, atan2, hypot, pi
from mathutils import Matrix, Vector

PERIODS = {'Idle': 120, 'Walk': 36, 'Run': 24, 'Signal': 90}


def pose(rig, clip, t, nova):
    phase = t * 2 * pi
    running = clip == 'Run'
    moving = running or clip == 'Walk'
    sway = sin(phase)
    scale = rig.data.bones['Hips'].head_local.z / 1.016
    turn = (.085 if running else .06) * sway if moving else .025 * sway
    lift = (.052 if running else .018) * cos(2 * phase + (.75 if running else -.65)) if moving else .004 * sway
    drop = (.143 if running else .079) if moving else .004
    dz = (lift - drop) * scale
    gesture = (1 - cos(pi * min(1, t * 5, (1 - t) * 5))) / 2 if clip == 'Signal' else 0
    bones = rig.pose.bones

    def rotate(name, x=0, y=0, z=0):
        bone = bones[name]
        basis = bone.bone.matrix_local.to_3x3()
        rotation = Matrix.Rotation(z, 3, 'Z') @ Matrix.Rotation(y, 3, 'Y') @ Matrix.Rotation(x, 3, 'X')
        bone.rotation_quaternion = (basis.transposed() @ rotation @ basis).to_quaternion()

    bones['Hips'].location = bones['Hips'].bone.matrix_local.to_3x3().transposed() @ Vector((
        (.004 if moving else .008) * cos(phase), 0, dz))
    rotate('Spine', .095 if running else .024 + .012 * sway, .017 * cos(phase), turn)
    rotate('Spine1', .045 if running else .01 * sway, 0, turn * .6)
    rotate('Head', -.067 if running else .024 * cos(phase), -.04 * gesture,
           -turn + (.17 * sin(phase + (.6 if nova else 0)) if not moving else 0))
    for side, sign in [('Left', 1), ('Right', -1)]:
        # Stance moves the ankle backwards at constant speed. Swing returns it on an arc.
        u = (t + (0 if sign == 1 else .5)) % 1
        contact = .38 if running else .6
        stride = .36 if running else .292
        swing = max(0, (u - contact) / (1 - contact))
        arc = sin(pi * swing)
        reach = stride * (1 - 2 * u / contact if u < contact else -cos(pi * swing))
        height = (.30 if running else .113) * arc ** 2 * (1 + .42 * cos(pi * swing))
        if running:
            height += .044 * max(0, -cos(phase*2 - pi))**4 * arc
        if not moving:
            reach, height = 0, 0
        thigh, shin = (bones[side + k].bone for k in ('UpLeg', 'Leg'))
        a, b = [hypot(*(v.tail_local - v.head_local)[1:]) for v in (thigh, shin)]
        y, z = reach * scale, thigh.head_local.z - shin.tail_local.z + dz - height * scale
        distance = min(hypot(y, z), a + b - .00001)
        knee = acos((distance ** 2 - a*a - b*b) / (2*a*b))
        hip = atan2(y, z) + atan2(b * sin(knee), a + b * cos(knee))
        # Bone.vector is in parent space. The solver uses armature space.
        femur = thigh.tail_local - thigh.head_local
        tibia = shin.tail_local - shin.head_local
        upper = -hip + atan2(-femur.y, -femur.z)
        lower = knee - hip + atan2(-tibia.y, -tibia.z)
        rotate(side+'UpLeg', upper)
        rotate(side+'Leg', lower-upper)
        rotate(side+'Foot', -lower + (.52 if running else .22) * arc ** 2 if moving else -lower)
        rotate(side+'ToeBase', -.12 * arc ** 2 if moving else 0)
        wave = gesture if sign == (-1 if nova else 1) else 0
        arm = (.76 if running else .46) * reach / stride if moving else .026 * sway * sign
        rotate(side+'Arm', arm + (.54 if running else .09) - .62 * wave,
               -sign * (.07 + .56 * wave), sign * .08)
        rotate(side+'ForeArm', -(.98 if running else .21) - 1.62 * wave,
               sign * wave * (.38 + .28 * sin(phase * 4)))
        rotate(side+'Hand', -.055, sign * .17 * wave * sin(phase * 4), sign * wave * .65)
        for finger in ('Index', 'Middle', 'Ring', 'Pinky'):
            for joint in '123':
                name = side+'Hand'+finger+joint
                if name in bones:
                    rotate(name, 0, sign * (.52 if running else .18) * (1-wave))


def rebuild(rig, nova):
    scene = bpy.context.scene
    for obj in scene.objects:
        obj.animation_data_clear()
    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action)
    scene.timeline_markers.clear()
    animation = rig.animation_data_create()
    for bone in rig.pose.bones:
        bone.matrix_basis = Matrix.Identity(4)
        bone.rotation_mode = 'QUATERNION'
    for name, frames in PERIODS.items():
        action = bpy.data.actions.new(name)
        action.use_fake_user = True
        animation.action = action
        for frame in range(frames+1):
            pose(rig, name, (frame % frames) / frames, nova)
            for bone in rig.pose.bones:
                bone.keyframe_insert('rotation_quaternion', frame=frame, group=bone.name)
            rig.pose.bones['Hips'].keyframe_insert('location', frame=frame, group='Hips')
        for curve in action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = 'LINEAR'
    animation.action = bpy.data.actions['Idle']
    scene.frame_start, scene.frame_end = 0, PERIODS['Idle']-1
    scene.frame_set(0)


if __name__=='__main__':
    # Rebuild only on an already prepared crew scene, writing to a separate path.
    import sys
    from pathlib import Path
    source = Path(bpy.data.filepath)
    dest = Path(sys.argv[-1]).resolve()
    if (source.stem not in ('Nova','Orbit') or '--' not in sys.argv or
            dest.suffix!='.blend' or dest.exists()):
        raise ValueError('Supply a crew scene and -- followed by a new .blend path')
    rig = next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    rebuild(rig, source.stem=='Nova')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
