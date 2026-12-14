r.animation_data_create()
lengths = dict(Idle=240, Walk=72, Run=48, LookAround=180, Talk=180, Examine=210, Terminal=180, Sit=90, Stand=90, Concern=90, Surprise=90)

def ease(u):
    u = max(0, min(1, u))
    return u * u * (3 - 2 * u)

def pose(n, a=0, h=0, c=0, loc=(0, 0, 0)):
    if n.startswith(('Arm', 'Forearm', 'Thigh', 'Shin', 'Foot', 'Hem', 'Wrist')):
        a = -a
    p = r.pose.bones[n]
    q = p.bone.matrix_local.to_quaternion()
    p.rotation_quaternion = q.inverted() @ Euler(tuple(map(radians, (a, h, c)))).to_quaternion() @ q
    p.location = q.inverted() @ Vector(loc)
    p.keyframe_insert('rotation_quaternion', frame=f, group=n)
    if n == 'Hips' or n.startswith('Brow'):
        p.keyframe_insert('location', frame=f, group=n)
for clip, N in lengths.items():
    act = d.actions.new(clip)
    act.use_fake_user = True
    r.animation_data.action = act
    for f in range(0, N + 1, 2):
        t = f / N
        ph = 2 * pi * t
        wave = sin(ph)
        w = (1 - cos(ph)) / 2

        def window(a, b, c, e):
            return ease((f - a) / (b - a)) * ease((e - f) / (e - c))
        walk = clip in ('Walk', 'Run')
        run = clip == 'Run'
        seat = ease((min(1, t if clip == 'Sit' else 1 - t) - 0.12) / 0.74) if clip in ('Sit', 'Stand') else 0
        look = window(4, 38, 65, 110) - 0.88 * window(70, 115, 134, 170) if clip == 'LookAround' else 0
        check = window(12, 62, 140, 197) if clip == 'Examine' else 0
        tap = window(18, 57, 116, 160) if clip == 'Terminal' else 0
        press = sum((window(a - 10, a, a + 1, a + 10) for a in (70, 103))) if tap else 0
        talk = w if clip == 'Talk' else 0
        jaw = sum((window(k - 8, k, k + 1, k + 10) for k in (17, 29, 48, 59, 75, 88, 97, 115, 131, 143, 152))) if talk else 0
        shock = window(2, 13, 42, 88) if clip == 'Surprise' else 0
        concern = window(2, 32, 53, 89) if clip == 'Concern' else 0
        lean = sin(pi * seat)
        z = -0.36 * seat
        back = 0.34 * seat
        if walk:
            z = -0.069 - 0.039 * cos(2 * ph - 2.15) if run else -0.041 + 0.017 * cos(2 * ph + pi)
        pose('Hips', loc=(0 if walk or seat else 0.003 * wave, back, z))
        pose('Hem', 80 * seat + (22 if run else 11) * abs(cos(ph)) * walk)
        pitch = 1.1 * wave + 23 * lean + 5 * seat + 5 * check + 3 * tap + 4 * concern - 4 * shock + (10 if run else 2 if walk else 0)
        pose('Chest', pitch, 1.1 * wave, (7 * cos(ph) if walk else 0) + 10 * look - 5 * tap)
        pose('Head', -pitch * 0.66 + 12 * check + 6 * tap + 6 * concern - 7 * shock + talk * 4 * sin(3 * ph), -6 * concern + 3 * look, 34 * look - 10 * check - 7 * tap + 2 * wave)
        pose('Jaw', 3.1 * jaw + 4.2 * shock)
        for l, i in sides:
            pose('Brow' + l, loc=(0, 0, 0.0038 * shock - 0.002 * concern + talk * (0.0016 + 0.0008 * i)))
            u = (t + (0.5 if i < 0 else 0)) % 1
            reach = check if i < 0 else tap
            a = 0
            shin = 0
            if walk or seat:
                span = 0.204 if run else 0.23
                stance = 0.35 if run else 0.54
                if walk:
                    v = max(0, (u - stance) / (1 - stance))
                    forward = span * (1 - 2 * u / stance) if u < stance else span * (2 * ease(v) - 1)
                    lift = (0.226 if run else 0.09) * sin(pi * v) ** 2 * (1 + 0.42 * cos(pi * v))
                else:
                    forward = back
                    lift = 0
                dy = forward - 0.014
                dz = 0.792 + z - lift
                A = hypot(0.404, 0.013)
                B = hypot(0.388, 0.027)
                D = min(A + B, hypot(dy, dz))
                a = degrees(atan2(dy, dz) + acos(max(-1, min(1, (D * D + A * A - B * B) / (2 * D * A)))) - atan2(0.013, 0.404))
                shin = degrees(atan2(dy, dz) - acos(max(-1, min(1, (D * D + B * B - A * A) / (2 * D * B)))) + atan2(0.027, 0.388))
            pose('Thigh' + l, a)
            pose('Shin' + l, shin - a)
            pose('Foot' + l, -shin)
            swing = -i * (32 if run else 21) * cos(ph) if walk else i * 1.8 * wave
            pose('Arm' + l, swing + seat * 13 + lean * 16 + reach * (23 if i < 0 else 52) + 7 * press * (i > 0) + shock * 7 + talk * (6 + 5 * i), -i * (2 + reach * 6 + lean * 6 + seat * 7 + shock * 7), 0)
            pose('Forearm' + l, (52 + 10 * i * wave if run else 6 + 4 * i * wave if walk else 0) + reach * (67 if i < 0 else 24) - 5 * press * (i > 0) + seat * 52 + talk * (17 + 12 * i + 7 * sin(3 * ph)) + 10 * shock, 0, -i * (20 * reach + 15 * seat))
            pose('Wrist' + l, -reach * 7, i * reach * 9, reach * 15 * sin(ph))
            for j in range(5):
                bend = 3 + j * 1.4 + reach * (26 if i < 0 or j > 0 else -5) + (14 if run else 0) if j < 4 else 3 + reach * 8
                pose('Digit' + str(j) + l, 0, i * bend, 0)
    for fc in act.fcurves:
        for key in fc.keyframe_points:
            key.interpolation = 'LINEAR'
r.animation_data.action = d.actions['Idle']
s.frame_start = 0
s.frame_end = 239
s.frame_set(0)
for name in ['About this model.txt', 'Checkpoint scope.txt']:
    d.texts.remove(d.texts[name])
d.texts.new('Read me').write('Elias Renn | Envarel 3D Lab 1.0.0. Select Elias Renn in the Action Editor. 60 fps, in place. Sit ends seated and Stand begins seated. Examine and Terminal are pantomimes. Native hair curves follow Head. Reference color includes baked shading. Finish Cycles output with external Open Image Denoise.')
s.cycles.use_denoising = True
s.cycles.adaptive_threshold = 0.02
s.cycles.adaptive_min_samples = 16
s.cycles.max_bounces = 6
s.render.filepath = '//renders/Elias-'
b.context.preferences.filepaths.save_version = 0
b.ops.wm.save_as_mainfile(filepath='./output/Elias-Renn.blend', compress=True)
