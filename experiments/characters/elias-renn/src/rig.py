exec(open('polish.py').read())
from mathutils import Matrix, Vector, Euler
b.ops.object.select_all(action='DESELECT')
for o in s.objects:
    if o.type == 'CURVE':
        o.select_set(True)
        b.context.view_layer.objects.active = o
b.ops.object.convert(target='MESH')
b.ops.object.select_all(action='DESELECT')
arm = d.armatures.new('Elias | Human')
r = d.objects.new('Elias Renn', arm)
s.collection.objects.link(r)
b.context.view_layer.objects.active = r
r.select_set(True)
b.ops.object.mode_set(mode='EDIT')

def bone(n, h, t, p=None):
    a = arm.edit_bones.new(n)
    a.head = h
    a.tail = t
    if p:
        a.parent = arm.edit_bones[p]
bone('Hips', (0, 0, 0.89), (0, 0, 1.06))
bone('Chest', (0, 0, 1.06), (0, 0, 1.51), 'Hips')
bone('Head', (0, 0, 1.56), (0, 0, 1.79), 'Chest')
bone('Hem', (0, 0, 0.92), (0, 0, 0.82), 'Hips')
bone('Jaw', (0, -0.025, 1.645), (0, -0.1, 1.59), 'Head')
sides = [('L', 1), ('R', -1)]
for l, i in sides:

    def limb(n, p, t, parent):
        bone(n + l, (p[0] * i, *p[1:]), (t[0] * i, *t[1:]), parent)
    limb('Brow', (0.032, -0.09, 1.705), (0.032, -0.09, 1.72), 'Head')
    limb('Thigh', (0.092, 0, 0.894), (0.111, -0.013, 0.49), 'Hips')
    limb('Shin', (0.111, -0.013, 0.49), (0.14, 0.014, 0.102), 'Thigh' + l)
    limb('Foot', (0.14, 0.014, 0.102), (0.155, -0.16, 0.04), 'Shin' + l)
    limb('Arm', (0.18, 0.005, 1.401), (0.253, 0.017, 1.157), 'Chest')
    limb('Forearm', (0.253, 0.017, 1.157), (0.285, -0.039, 0.916), 'Arm' + l)
    limb('Wrist', (0.285, -0.039, 0.916), (0.288, -0.055, 0.828), 'Forearm' + l)
    for j, y in enumerate([-0.096, -0.072, -0.049, -0.026, -0.109]):
        limb('Digit' + str(j), (0.28, y, 0.832 if j != 4 else 0.87), (0.27, y, 0.75 if j != 4 else 0.802), 'Wrist' + l)
b.ops.object.mode_set(mode='OBJECT')
arm.display_type = 'STICK'
b.context.view_layer.update()

def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)
for o in list(s.objects):
    n = o.name
    if o.type == 'CURVES':
        w = o.matrix_world.copy()
        o.parent = r
        o.parent_type = 'BONE'
        o.parent_bone = 'Head'
        o.matrix_world = w
        continue
    if o.type != 'MESH' or n.startswith('Paper'):
        continue
    p = coords(o.data.vertices)
    x, y, z = p.T
    l = 'L' if ' | L |' in n else 'R'
    if n.startswith(('Eye', 'Pinna')):
        W = {'Head': 1}
    elif n.startswith('Elias'):
        h = sm(1.5, 1.577, z)
        jaw = sm(1.624, 1.598, z) * sm(-0.018, -0.084, y) * sm(1.54, 1.571, z)
        brow = np.exp(-((z - 1.709) / 0.014) ** 2 - ((abs(x) - 0.032) / 0.029) ** 2) * sm(-0.05, -0.081, y)
        W = {'Jaw': jaw, 'Head': h - jaw - brow, 'Chest': 1 - h, 'BrowL': brow * (x > 0), 'BrowR': brow * (x <= 0)}
    elif n.startswith('Hand'):
        a = sm(0.851, 0.801, z)
        j = np.argmin(abs(y[:, None] - np.array([-0.096, -0.072, -0.049, -0.026])), axis=1)
        thumb = (abs(x) < 0.267) & (y < -0.084) & (z > 0.784)
        j[thumb] = 4
        a[thumb] = sm(0.88, 0.84, z[thumb])
        if 'nail' in n:
            j[:] = int(n[-1]) - 1
            a[:] = 1
        W = {'Wrist' + l: 1 - a, **{'Digit' + str(k) + l: a * (j == k) for k in range(5)}}
    elif n.startswith('Sleeve'):
        a = sm(1.095, 1.215, z)
        c = sm(1.37, 1.47, z) * sm(0.236, 0.162, abs(x))
        W = {'Arm' + l: a - c, 'Forearm' + l: 1 - a, 'Chest': c}
    elif n.startswith('Shoe'):
        W = {'Foot' + l: 1}
    elif n.startswith('Trouser'):
        a = sm(0.41, 0.57, z)
        f = sm(0.155, 0.09, z)
        h = sm(0.8, 0.916, z) * sm(0.14, 0.018, abs(x))
        W = {'Thigh' + l: a - h, 'Shin' + l: 1 - a - f, 'Foot' + l: f, 'Hips': h}
    else:
        a = sm(0.966, 1.26, z)
        u = sm(1.02, 0.82, z) * sm(0.06, -0.082, y)
        W = {'Chest': a, 'Hips': (1 - a) * (1 - u), 'Hem': (1 - a) * u}
    for k, v in W.items():
        if np.isscalar(v):
            v = np.ones(len(z))
        v = np.rint(100 * v).astype(int)
        if v.max() < 1:
            continue
        g = o.vertex_groups.new(name=k)
        for val in np.unique(v):
            if val > 0:
                g.add(np.flatnonzero(v == val).tolist(), val / 100, 'REPLACE')
    o.parent = r
    m = o.modifiers.new('Elias skin', 'ARMATURE')
    m.object = r
    m.use_deform_preserve_volume = True
    o.modifiers.move(len(o.modifiers) - 1, 0)
print('SKIN READY', flush=True)
exec(open('motion.py').read())
