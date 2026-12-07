import bpy, bmesh, math, random, os
from mathutils import Matrix

random.seed(11)
OUT = os.path.expanduser('~/Documents/Captain Cockatoo Kit')
# build in a separate scene so the open file is left alone
old_scene = bpy.context.window.scene
for sc in [x for x in bpy.data.scenes if x.name == 'EllayKit']:
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.scenes.remove(sc)
SC = bpy.data.scenes.new('EllayKit')


def C(h):
    return ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255, 1.0)


def shade(h, k):
    c = C(h)
    return (min(1, c[0] * k), min(1, c[1] * k), min(1, c[2] * k), 1.0)


class B:
    """Builds one asset as a single mesh with per-face colours."""
    def __init__(s, name):
        s.name = name
        s.bm = bmesh.new()
        s.cl = s.bm.loops.layers.float_color.new('Col')

    def _fin(s, verts, col, M):
        bmesh.ops.transform(s.bm, matrix=M, verts=verts)
        c = C(col) if isinstance(col, int) else col
        for f in {f for v in verts for f in v.link_faces}:
            for l in f.loops:
                l[s.cl] = c

    @staticmethod
    def _M(x, y, z, rx=0, ry=0, rz=0, sc=(1, 1, 1)):
        return (Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y')
                @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Diagonal((sc[0], sc[1], sc[2], 1)))

    def box(s, x, y, z, sx, sy, sz, col, rx=0, ry=0, rz=0):
        """Box with its BOTTOM centre at x,y,z."""
        r = bmesh.ops.create_cube(s.bm, size=1)
        bmesh.ops.translate(s.bm, vec=(0, 0, .5), verts=r['verts'])
        s._fin(r['verts'], col, s._M(x, y, z, rx, ry, rz, (sx, sy, sz)))

    def cyl(s, x, y, z, r1, r2, h, col, seg=8, rx=0, ry=0, rz=0):
        """Cylinder/cone with its base centre at x,y,z."""
        r = bmesh.ops.create_cone(s.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
        bmesh.ops.translate(s.bm, vec=(0, 0, h / 2), verts=r['verts'])
        s._fin(r['verts'], col, s._M(x, y, z, rx, ry, rz))

    def sph(s, x, y, z, r, col, sx=1, sy=1, sz=1, seg=10, rx=0, ry=0, rz=0):
        res = bmesh.ops.create_uvsphere(s.bm, u_segments=seg, v_segments=max(4, seg // 2), radius=r)
        s._fin(res['verts'], col, s._M(x, y, z, rx, ry, rz, (sx, sy, sz)))

    def done(s, tag=''):
        me = bpy.data.meshes.new(s.name)
        s.bm.to_mesh(me)
        s.bm.free()
        me.color_attributes.active_color = me.color_attributes['Col']
        ob = bpy.data.objects.new(s.name, me)
        SC.collection.objects.link(ob)
        return ob


GLASS, LIT, FRAME, DARK = 0x2c3646, 0xffe28a, 0x3a3530, 0x1e1c1a


def windows(b, x0, x1, y, z0, floors, fh, face, frame=FRAME, lit=.25, ww=1.1, wh=1.5, step=2.4, glass=GLASS):
    """Rows of windows on a facade. face: -1 front(-y), +1 back, 'L' left(-x), 'R' right(+x)."""
    span = x1 - x0
    n = max(1, int(span / step))
    for k in range(floors):
        z = z0 + k * fh + fh * .3
        for i in range(n):
            u = x0 + (i + .5) * span / n
            c = LIT if random.random() < lit else glass
            if face in (-1, 1):
                b.box(u, y + face * .05, z - .12, ww + .3, .18, wh + .3, frame)
                b.box(u, y + face * .12, z, ww, .12, wh, c)
            else:
                sgn = -1 if face == 'L' else 1
                b.box(y + sgn * .05, u, z - .12, .18, ww + .3, wh + .3, frame)
                b.box(y + sgn * .12, u, z, .12, ww, wh, c)


def roof_junk(b, w, d, h):
    if random.random() < .55:
        r = min(w, d) * .18
        tx, ty = random.uniform(-w / 4, w / 4), random.uniform(-d / 6, d / 4)
        for a in (-1, 1):
            for c in (-1, 1):
                b.box(tx + a * r * .7, ty + c * r * .7, h, .2, .2, 1.4, 0x3a3a3a)
        b.cyl(tx, ty, h + 1.4, r, r, r * 1.6, 0x7a5a3a, 10)
        b.cyl(tx, ty, h + 1.4 + r * 1.6, r * 1.05, .1, r * .8, 0x5a3f28, 10)
    for i in range(random.randint(0, 3)):
        b.box(random.uniform(-w / 3, w / 3), random.uniform(-d / 3, d / 3), h, 1.5, 1.1, .9, 0x9a9a9a)
    if random.random() < .4:
        b.box(random.uniform(-w / 3, w / 3), random.uniform(0, d / 3), h, .15, .15, 4, 0x555555)


# ---------------- building families ----------------
BRICKS = [0x8a4f3c, 0x9a5a40, 0x7a4636, 0xa8684a, 0x6e5a4e, 0x8c6a52]
PAINTS = [0xc8b48a, 0x8aa0a8, 0xb07a5a, 0x7a8a6a, 0xc09878, 0x9a7aa0, 0x6a8aa8]
AWN = [0xc8302a, 0x2a7ac8, 0x2a9a4a, 0xe0a020, 0x9a3ab0, 0xd06a2a]


def brick(name, w, d, floors):
    b = B(name)
    col = random.choice(BRICKS)
    fh = 3.2
    h = floors * fh + 1
    b.box(0, 0, 0, w, d, h, col)
    for k in range(1, floors):
        b.box(0, 0, k * fh + .9, w + .2, d + .2, .2, shade(col, .8))
    b.box(0, 0, h, w + .5, d + .5, .5, shade(col, .7))
    b.box(0, 0, h + .5, w + .2, d + .2, .6, shade(col, .85))
    b.box(0, -d / 2 - .02, 0, w * .9, .2, 1.1, shade(col, .55))
    b.box(-w / 4, -d / 2 - .1, 0, 1.6, .2, 2.6, 0x3a2418)
    windows(b, -w / 2 + .6, w / 2 - .6, -d / 2, 3.2, floors - 1, fh, -1, lit=.3)
    windows(b, -d / 2 + .6, d / 2 - .6, -w / 2, 3.2, floors - 1, fh, 'L', lit=.2)
    windows(b, -d / 2 + .6, d / 2 - .6, w / 2, 3.2, floors - 1, fh, 'R', lit=.2)
    windows(b, -w / 2 + 2.6, w / 2 - .6, -d / 2, 0, 1, fh, -1, lit=.5)
    if w > 7:   # fire escape on the front
        fx = w / 2 - 2.2
        for k in range(1, floors):
            z = k * fh + .6
            b.box(fx, -d / 2 - .7, z, 3, 1.2, .12, 0x2a2a2a)
            b.box(fx, -d / 2 - 1.3, z, 3, .08, .9, 0x2a2a2a)
            b.box(fx + (.8 if k % 2 else -.8), -d / 2 - .8, z - fh + .2, .25, .9, fh, 0x2a2a2a, rx=.0, ry=.35 if k % 2 else -.35)
    roof_junk(b, w, d, h + 1.1)
    return b.done()


def store(name, w, d, floors):
    b = B(name)
    col = random.choice(PAINTS)
    fh = 3.2
    h = floors * fh + .8
    b.box(0, 0, 0, w, d, h, col)
    b.box(0, 0, h, w + .3, d + .3, .5, shade(col, .75))
    n = max(1, int(w / 6))
    for i in range(n):
        u = -w / 2 + (i + .5) * w / n
        sw = w / n - 1
        b.box(u, -d / 2 - .05, 0, sw, .2, 2.7, 0x3a3a3a)
        b.box(u, -d / 2 - .1, .4, sw - .6, .15, 2.1, 0x5a8aa8 if random.random() < .6 else 0x2a2a2a)
        ac = random.choice(AWN)
        b.box(u, -d / 2 - .9, 2.8, sw, 1.8, .14, ac, rx=-.35)
        b.box(u, -d / 2 - .3, 3.3, sw * .8, .25, .9, random.choice(AWN + [0xf0e0c0]))
    windows(b, -w / 2 + .6, w / 2 - .6, -d / 2, 3.2 + .2, floors - 1, fh, -1, lit=.35, ww=1.3)
    windows(b, -d / 2 + .6, d / 2 - .6, -w / 2, 3.4, floors - 1, fh, 'L', lit=.2)
    windows(b, -d / 2 + .6, d / 2 - .6, w / 2, 3.4, floors - 1, fh, 'R', lit=.2)
    roof_junk(b, w, d, h + .5)
    return b.done()


def glass(name, w, d, h):
    b = B(name)
    gc = random.choice([0x4a7aa0, 0x5a8a9a, 0x3a5a7a, 0x6a8ab0, 0x4a6a6a])
    b.box(0, 0, 0, w, d, h, gc)
    fc = random.choice([0xd8d8d0, 0x9aa0a8, 0x2a2a30])
    for x in [i * 2.2 for i in range(-int(w / 4.4), int(w / 4.4) + 1)]:
        b.box(x, -d / 2 - .05, 0, .2, .2, h, fc)
    for y in [i * 2.2 for i in range(-int(d / 4.4), int(d / 4.4) + 1)]:
        b.box(-w / 2 - .05, y, 0, .2, .2, h, fc)
        b.box(w / 2 + .05, y, 0, .2, .2, h, fc)
    for z in range(3, int(h), 3):
        b.box(0, 0, z, w + .25, d + .25, .22, fc)
    for z in range(4, int(h), 6):   # a few lit office floors
        if random.random() < .5:
            b.box(0, -d / 2 - .02, z, w * .8, .08, 1.2, LIT)
    b.box(0, 0, 0, w + .4, d + .4, 3, 0x3a3a3a)
    b.box(0, -d / 2 - .25, .2, 3, .2, 2.4, 0x7ab0d0)
    b.box(0, 0, h, w - 1, d - 1, 1.6, 0x6a6a6a)
    if random.random() < .5:
        b.cyl(0, 0, h + 1.6, min(w, d) * .3, min(w, d) * .3, .2, 0x3a3a3a, 12)
        b.box(0, 0, h + 1.8, 1.2, .3, .02, 0xf0f0f0)
    else:
        b.box(w / 4, 0, h + 1.6, .25, .25, 6, 0x9a9a9a)
        b.sph(w / 4, 0, h + 7.6, .3, 0xff3030, seg=6)
    return b.done()


def deco(name, w, d):
    b = B(name)
    col = random.choice([0xe8dcc0, 0xd8c8a8, 0xc8d0c8, 0xe0c8b0])
    trim = random.choice([0xc8a040, 0x5a9a8a, 0x8a3a2a])
    levels = [(1, 16), (.78, 12), (.55, 10), (.34, 8)]
    z = 0
    for k, (f, lh) in enumerate(levels):
        ww, dd = w * f, d * f
        b.box(0, 0, z, ww, dd, lh, col)
        b.box(0, 0, z + lh - .4, ww + .3, dd + .3, .4, trim)
        for x in [i * 1.8 for i in range(-int(ww / 3.6), int(ww / 3.6) + 1)]:
            b.box(x, -dd / 2 - .1, z, .35, .35, lh - .4, shade(col, .85))
            if k < 3:
                for zz in range(int(z) + 2, int(z + lh) - 1, 3):
                    b.box(x + .9, -dd / 2 - .05, zz, .9, .1, 1.8, LIT if random.random() < .3 else GLASS)
        for y in [i * 1.8 for i in range(-int(dd / 3.6), int(dd / 3.6) + 1)]:
            b.box(-ww / 2 - .1, y, z, .3, .3, lh - .4, shade(col, .85))
            b.box(ww / 2 + .1, y, z, .3, .3, lh - .4, shade(col, .85))
        z += lh
    b.cyl(0, 0, z, 1.4, .05, 9, trim, 8)
    b.box(0, -d / 2 - .1, 0, 4, .3, 4.5, trim)
    b.box(0, -d / 2 - .2, 0, 2.6, .2, 3.6, 0x2a2a2a)
    return b.done()


def apt(name, w, d, floors):
    b = B(name)
    col = random.choice([0xb8b0a0, 0xa0a8a8, 0xc8b8a0, 0x9a9088])
    fh = 3
    h = floors * fh + 1
    b.box(0, 0, 0, w, d, h, col)
    windows(b, -w / 2 + .6, w / 2 - .6, -d / 2, 3, floors - 1, fh, -1, lit=.3, step=3.2)
    windows(b, -d / 2 + .6, d / 2 - .6, -w / 2, 3, floors - 1, fh, 'L', lit=.25, step=3.2)
    windows(b, -d / 2 + .6, d / 2 - .6, w / 2, 3, floors - 1, fh, 'R', lit=.25, step=3.2)
    for k in range(1, floors):
        for x in (-w / 4, w / 4):
            if random.random() < .85:
                z = k * fh + .2
                b.box(x, -d / 2 - .8, z, 3.4, 1.6, .2, shade(col, .8))
                b.box(x, -d / 2 - 1.55, z + .2, 3.4, .1, .9, 0x4a4a4a)
                if random.random() < .3:
                    b.box(x + random.uniform(-1, 1), -d / 2 - 1.2, z + .2, .5, .4, .5, random.choice(AWN))
    b.box(0, 0, h, w + .3, d + .3, .4, shade(col, .7))
    b.box(0, 0, h, 3, 3, 3, shade(col, .8))
    roof_junk(b, w, d, h + .4)
    return b.done()


def warehouse(name, w, d):
    b = B(name)
    col = random.choice([0x7a7a6a, 0x8a6a4a, 0x5a6a6a, 0x9a8a6a])
    h = random.uniform(6, 8)
    b.box(0, 0, 0, w, d, h, col)
    for x in [i * .9 for i in range(-int(w / 1.8), int(w / 1.8) + 1)]:
        b.box(x, -d / 2 - .05, 0, .2, .15, h, shade(col, .8))
    n = max(1, int(w / 7))
    for i in range(n):
        u = -w / 2 + (i + .5) * w / n
        b.box(u, -d / 2 - .15, 0, 4, .2, 4.4, 0x5a5a52)
        for z in range(0, 4):
            b.box(u, -d / 2 - .22, z * 1.1 + .2, 4, .05, .08, 0x3a3a34)
    teeth = max(2, int(d / 3.5))
    for i in range(teeth):
        y = -d / 2 + (i + .5) * d / teeth
        b.box(0, y, h, w, d / teeth, 1.8, shade(col, .9), rx=-.5)
        b.box(0, y + d / teeth * .3, h, w * .96, .1, 1.5, 0x5a7a8a)
    b.box(-w / 4, -d / 2 - .2, h - 2.2, w * .4, .15, 1.4, random.choice([0xd8c8a0, 0xc8302a, 0x2a5a8a]))
    return b.done()


def ruin(name, w, d, maxh):
    b = B(name)
    col = random.choice([0x6a5a4e, 0x5a4e46, 0x7a6a5a, 0x4e4a46, 0x6a4a3a])
    burnt = 0x2a2624
    seg = 1.6
    for side in range(4):
        L = w if side % 2 == 0 else d
        n = max(2, int(L / seg))
        for i in range(n):
            u = -L / 2 + (i + .5) * L / n
            hh = max(.5, maxh * random.random() ** 1.5 * (1 if random.random() > .2 else .2))
            c = burnt if random.random() < .25 else col
            if side == 0:
                b.box(u, -d / 2, 0, L / n, .6, hh, c)
                if hh > 4 and random.random() < .6:
                    b.box(u, -d / 2 - .1, hh * .5, L / n * .6, .1, 1.2, DARK)
            elif side == 1:
                b.box(w / 2, u, 0, .6, L / n, hh * .6, c)
            elif side == 2:
                b.box(u, d / 2, 0, L / n, .6, hh * .8, c)
            else:
                b.box(-w / 2, u, 0, .6, L / n, hh * .7, c)
    for i in range(random.randint(2, 4)):
        z = random.uniform(2.5, maxh * .6)
        b.box(random.uniform(-w / 5, w / 5), random.uniform(-d / 5, d / 5), z, w * random.uniform(.4, .8), d * random.uniform(.3, .6), .35, 0x7a7268,
              rx=random.uniform(-.35, .35), ry=random.uniform(-.25, .25))
    for i in range(random.randint(3, 7)):
        b.box(random.uniform(-w / 2.5, w / 2.5), random.uniform(-d / 2.5, d / 2.5), 0, .3, .3, random.uniform(2, maxh * .8), 0x6a3a2a,
              rx=random.uniform(-.3, .3), ry=random.uniform(-.3, .3))
    for i in range(random.randint(6, 12)):
        s = random.uniform(.6, 2)
        b.box(random.uniform(-w / 2, w / 2), random.uniform(-d / 2 - 1.5, d / 2), 0, s * 1.5, s, s * .6, random.choice([col, 0x8a8278, 0x5a5550]),
              rz=random.uniform(0, 3), rx=random.uniform(-.3, .3))
    return b.done()


# ---------------- vehicles ----------------
def wheel(b, x, y, z=0, r=.42):
    b.cyl(x, y, z + r, r, r, .32, 0x1a1a1a, 10, rx=math.pi / 2)
    b.cyl(x, y - .01, z + r, r * .5, r * .5, .34, 0x9a9a9a, 6, rx=math.pi / 2)


def car(name, col, kind='sedan', wreck=False):
    b = B(name)
    rust = lambda c: shade(c, .55) if wreck else c
    body = rust(col)
    glassc = 0x1e2a36 if not wreck else 0x1a1a1a
    L, Wd = {'sedan': (4.2, 1.9), 'taxi': (4.2, 1.9), 'van': (4.6, 2.0), 'pickup': (4.8, 2.0), 'police': (4.3, 1.95), 'bus': (10, 2.5)}[kind]
    tilt = random.uniform(-.25, .25) if wreck else 0
    if kind == 'bus':
        b.box(0, 0, .45, L, Wd, 2.6, body)
        for i in range(8):
            b.box(-L / 2 + .9 + i * 1.15, -Wd / 2 - .02, 1.6, .95, .08, .9, glassc)
            b.box(-L / 2 + .9 + i * 1.15, Wd / 2 + .02, 1.6, .95, .08, .9, glassc)
        b.box(L / 2 + .02, 0, 1.3, .08, Wd * .85, 1.4, glassc)
        b.box(0, 0, 3.05, L * .95, Wd * .9, .12, shade(col, .8))
        b.box(L / 2 - .5, -Wd / 2 - .05, .7, .2, .05, .15, 0xfff0a0)
        for x in (-L / 2 + 1.4, L / 2 - 1.6):
            if not (wreck and random.random() < .5):
                wheel(b, x, -Wd / 2 + .1)
                wheel(b, x, Wd / 2 - .1)
        b.box(0, -Wd / 2 - .02, 1.05, L * .9, .06, .25, 0xf0f0f0 if not wreck else 0x5a5a5a)
    else:
        bh = 1.15 if kind == 'van' else .75
        b.box(0, 0, .45, L, Wd, bh, body)
        if kind == 'van':
            b.box(.3, 0, .45 + bh, L - .9, Wd * .96, .9, body)
            b.box(L / 2 - .5, 0, 1.6, .7, Wd * .9, .75, glassc, ry=.3)
        elif kind == 'pickup':
            b.box(.6, 0, 1.2, 1.7, Wd * .92, .85, body)
            b.box(.6, 0, 1.3, 1.75, Wd * .94, .55, glassc)
            b.box(-1.3, 0, 1.2, 2, Wd, .35, shade(col, .7))
        else:
            crush = .45 if wreck and random.random() < .6 else 1
            b.box(-.2, 0, 1.2, 2.3, Wd * .88, .7 * crush, body)
            b.box(-.2, 0, 1.25, 2.4, Wd * .9, .5 * crush, glassc)
        if kind == 'taxi':
            b.box(-.2, 0, 1.9, .9, .5, .35, 0xfff6c0)
            b.box(0, -Wd / 2 - .02, .8, L * .8, .05, .18, 0x1a1a1a)
        if kind == 'police':
            b.box(-.2, 0, 1.9, .5, 1.2, .2, 0xe02020)
            b.box(-.2, .3, 1.9, .5, .6, .2, 0x2050e0)
            b.box(0, -Wd / 2 - .02, .5, L * .6, .05, .5, 0xf4f4f4)
        b.box(L / 2 + .05, 0, .45, .15, Wd, .3, 0x8a8a8a)
        b.box(-L / 2 - .05, 0, .45, .15, Wd, .3, 0x8a8a8a)
        for s in (-1, 1):
            b.box(L / 2 + .06, s * Wd * .33, .75, .06, .4, .2, 0xfff0a0 if not wreck else 0x3a3a3a)
            b.box(-L / 2 - .06, s * Wd * .33, .75, .06, .35, .2, 0xc02020 if not wreck else 0x3a1a1a)
        for x in (-L / 2 + .9, L / 2 - .9):
            for s in (-1, 1):
                if not (wreck and random.random() < .35):
                    wheel(b, x, s * (Wd / 2 - .05))
    if wreck:
        for i in range(random.randint(2, 4)):
            b.box(random.uniform(-L / 2.5, L / 2.5), random.uniform(-Wd / 2, Wd / 2), random.uniform(.6, 1.6), random.uniform(.4, 1), .1, random.uniform(.3, .6),
                  0x2a2420, rz=random.uniform(0, 3))
    ob = b.done()
    if wreck:
        ob.rotation_euler = (tilt, random.uniform(-.1, .1), 0)
    return ob


# ---------------- street props ----------------
def props():
    b = B('prop_barrier'); b.box(0, 0, 0, 3, .6, .9, 0xc8c4b8); b.box(0, 0, .9, 3, .3, .2, 0xc8c4b8); b.box(0, -.31, .4, 3, .02, .2, 0xe03020); b.done()
    b = B('prop_hydrant'); b.cyl(0, 0, 0, .3, .3, .9, 0xd02a20, 8); b.sph(0, 0, .9, .3, 0xd02a20, seg=8); b.box(0, 0, .5, .8, .2, .2, 0xd02a20); b.done()
    b = B('prop_dumpster'); b.box(0, 0, .2, 2.6, 1.6, 1.4, 0x2a6a3a); b.box(0, .1, 1.6, 2.7, 1.5, .1, 0x1e4a2a, rx=-.15)
    for x in (-1, 1):
        for y in (-.6, .6):
            b.cyl(x, y, 0, .15, .15, .2, 0x1a1a1a, 6)
    b.done()
    b = B('prop_trafficlight'); b.cyl(0, 0, 0, .12, .12, 5, 0x3a3a3a, 6); b.box(1.2, 0, 4.8, 2.6, .15, .15, 0x3a3a3a)
    b.box(2.3, 0, 3.6, .5, .5, 1.3, 0x2a2a2a)
    for i, c in enumerate((0xe02020, 0xe0c020, 0x20c040)):
        b.box(2.3, -.27, 3.75 + i * .4, .3, .05, .3, c if i == 0 else shade(c, .4))
    b.done()
    b = B('prop_busstop'); b.box(0, 0, 0, 3.4, 1.2, .1, 0x8a8a8a); b.box(0, .55, 0, 3.4, .1, 2.4, 0x7ab0c8)
    b.box(0, 0, 2.4, 3.6, 1.4, .12, 0xd06a2a); b.box(0, .3, .5, 2.6, .5, .1, 0x6a4a2a); b.box(1.6, -.5, 0, .1, .1, 2.4, 0x3a3a3a); b.done()
    b = B('prop_billboard'); b.box(-2, 0, 0, .3, .3, 6, 0x3a3a3a); b.box(2, 0, 0, .3, .3, 6, 0x3a3a3a)
    b.box(0, 0, 6, 7, .3, 3.2, 0xf0e0c0); b.box(0, -.16, 6.3, 6.4, .05, 2.6, 0x2a8ad0); b.box(-1.5, -.2, 6.8, 2.2, .05, 1.6, 0xffd040)
    b.box(1.6, -.2, 7, 2.2, .05, .4, 0xf4f4f4); b.box(1.6, -.2, 6.5, 2.2, .05, .4, 0xf4f4f4); b.done()
    b = B('prop_tires')
    for i in range(4):
        b.cyl(random.uniform(-.3, .3), random.uniform(-.3, .3), i * .3, .55, .55, .3, 0x1a1a1a, 10)
    b.done()
    b = B('prop_trash')
    for i in range(9):
        s = random.uniform(.3, .8)
        b.box(random.uniform(-1, 1), random.uniform(-1, 1), 0, s, s, s * .8, random.choice([0x3a3a3a, 0x5a4a3a, 0x2a4a2a, 0x8a8a7a]), rz=random.uniform(0, 3))
    b.done()
    b = B('prop_newsstand'); b.box(0, 0, 0, 2.4, 1.4, 2.4, 0x2a5a3a); b.box(0, -.75, 1.2, 2.2, .1, .8, 0xf0e8d0); b.box(0, -.3, 2.4, 2.8, 1.9, .15, 0xc8302a, rx=.15); b.done()


# ---------------- landmarks ----------------
def lm_clock():
    b = B('lm_clocktower')
    st = 0xc8b898
    b.box(0, 0, 0, 16, 14, 10, st)
    b.box(0, 0, 10, 16.6, 14.6, .8, shade(st, .8))
    for x in range(-6, 7, 3):
        b.cyl(x, -7.6, 0, .55, .55, 8.5, 0xe8e0d0, 10)
    b.box(0, -7.8, 8.5, 15, 1.6, 1.4, 0xe8e0d0)
    b.box(0, -8.6, 0, 16, 2.4, .6, 0xa8a090)
    b.box(0, 0, 10.8, 6, 6, 26, st)
    for side, (dx, dy, rz) in enumerate(((0, -3.1, 0), (3.1, 0, math.pi / 2), (0, 3.1, math.pi), (-3.1, 0, -math.pi / 2))):
        b.cyl(dx, dy, 27, 2.2, 2.2, .3, 0xf8f4e0, 16, rx=math.pi / 2, rz=rz)
        b.box(dx * 1.06, dy * 1.06, 28.8, .25, .2, 1.6, 0x1a1a1a, rz=rz)
        b.box(dx * 1.06, dy * 1.06, 29.2, .2, .2, 1.1, 0x1a1a1a, rz=rz, ry=1.2)
    b.box(0, 0, 36.8, 7, 7, .8, 0x5aa08a)
    b.cyl(0, 0, 37.6, 4.6, .1, 9, 0x5aa08a, 4, rz=math.pi / 4)
    b.cyl(0, 0, 46.4, .15, .15, 3, 0xd8b040, 6)
    return b.done()


def lm_caliban():
    b = B('lm_calibantower')
    g = 0x2a2440
    b.box(0, 0, 0, 16, 16, 6, 0x1a1a20)
    b.box(0, -8.2, 4, 12, .4, 1.6, 0xff40c0)
    b.box(0, 0, 6, 12, 12, 52, g)
    for x in (-6, 6):
        for y in (-6, 6):
            b.box(x, y, 6, .4, .4, 52, 0xff40c0)
    for z in range(10, 58, 4):
        b.box(0, 0, z, 12.3, 12.3, .2, 0x4a3a6a)
    b.box(0, 0, 58, 9, 9, 3, 0x1a1a20)
    b.sph(0, 0, 66, 5, 0x3a3050, sx=1, sy=.9, sz=.85, seg=12)
    for s in (-1, 1):
        b.cyl(s * 3, 0, 69, 1.8, .1, 4.5, 0x3a3050, 4, ry=s * .3)
        b.sph(s * 1.8, -4.2, 66.5, .9, 0xffe040, sx=1, sy=.4, sz=.6, seg=8)
    b.box(0, -4.6, 64.6, 1, .4, .6, 0xff80c0)
    for s in (-1, 1):
        for k in (-1, 1):
            b.box(s * 2.4, -4.4, 64.5 + k * .3, 2.5, .08, .08, 0xf0f0f0, ry=k * s * .15)
    return b.done()


def lm_ratini():
    b = B('lm_ratinicasino')
    b.box(0, 3, 0, 16, 10, 9, 0x8a1a2a)
    b.box(0, 3, 9, 16.5, 10.5, 1, 0xd8a030)
    for x in [i * 1.4 for i in range(-5, 6)]:
        b.sph(x, -2.2, 8.4, .2, 0xffe080, seg=6)
    b.box(0, -2.3, 6, 14, .4, 2.2, 0xffd040)
    b.box(0, -2.5, 6.4, 12, .1, 1.4, 0xc81a2a)
    b.box(0, -2.2, 0, 5, .3, 4, 0x1a1a1a)
    gold = 0xe0b030
    b.box(0, -6, 0, 5, 5, 3, 0x6a6a6a)
    b.sph(0, -6, 6.2, 2.6, gold, sx=1, sy=1.1, sz=1.3)
    b.sph(0, -7.4, 9.8, 1.6, gold, sx=1, sy=1.2, sz=1)
    b.cyl(0, -8.4, 9.6, .9, .1, 2.2, gold, 8, rx=math.pi / 2 + .2)
    for s in (-1, 1):
        b.sph(s * 1.4, -7, 11.4, 1, gold, sx=1, sy=.3, sz=1)
        b.cyl(s * 2.4, -6.4, 6.2, .5, .4, 3, gold, 6, ry=s * 1.1)
    b.cyl(0, -5.6, 10.8, 1.3, 1.3, .2, 0x1a1a1a, 10)
    b.cyl(0, -5.6, 11, .9, .9, 1.4, 0x1a1a1a, 10)
    for i in range(8):
        b.box(1.5 + i * .4, -4 + i * .35, 3 + math.sin(i) * .5, .4, .5, .35, gold)
    return b.done()


def lm_watertower():
    b = B('lm_watertower')
    for x in (-4, 4):
        for y in (-4, 4):
            b.box(x, y, 0, .5, .5, 16, 0x6a5a4a)
    for z in (5, 11):
        b.box(0, -4, z, 8.5, .3, .3, 0x6a5a4a); b.box(0, 4, z, 8.5, .3, .3, 0x6a5a4a)
        b.box(-4, 0, z, .3, 8.5, .3, 0x6a5a4a); b.box(4, 0, z, .3, 8.5, .3, 0x6a5a4a)
    b.cyl(0, 0, 16, 6, 6, 8, 0x8ac0d8, 16)
    b.cyl(0, 0, 19, 6.05, 6.05, 1.4, 0xc8302a, 16)
    b.cyl(0, 0, 24, 6.4, .3, 3.5, 0x5a6a7a, 16)
    b.cyl(0, 0, 16, 6.3, 6.3, .3, 0x5a5a5a, 16)
    return b.done()


def lm_ferris():
    b = B('lm_ferriswheel')
    R = 12
    cx, cz = 0, 14.5
    for s in (-1.4, 1.4):
        b.box(-5, s, 0, .6, .6, 16, 0x8a8aa0, ry=-.35)
        b.box(5, s, 0, .6, .6, 16, 0x8a8aa0, ry=.35)
    b.cyl(cx, -2, cz, .8, .8, 4, 0x6a6a7a, 8, rx=math.pi / 2)
    n = 16
    for i in range(n):
        a = i / n * math.pi * 2
        x, z = cx + math.cos(a) * R, cz + math.sin(a) * R
        b.box(cx + math.cos(a) * R / 2, 0, cz + math.sin(a) * R / 2 - .15, R, .25, .25, 0xd8d8e0, ry=-a)
        a2 = (i + .5) / n * math.pi * 2
        b.box(cx + math.cos(a2) * R * .99, 0, cz + math.sin(a2) * R * .99 - .2, 2 * R * math.sin(math.pi / n) + .2, .4, .4, 0xe04040 if i % 2 else 0xf0f0f0, ry=-(a2 + math.pi / 2))
        if random.random() < .75:
            b.box(x, 0, z - 2.2, 1.6, 1.4, 1.6, random.choice(AWN), ry=random.uniform(-.3, .3))
    b.box(0, 0, 0, 10, 6, .4, 0x7a6a5a)
    return b.done()


def lm_blimp():
    b = B('lm_crashedblimp')
    b.sph(0, 0, 4, 4, 0xb8b8b0, sx=4.2, sy=1, sz=1, seg=14, ry=.32)
    for i in range(5):
        b.box(-8 + i * 4, 0, 3 + i * 1.3, 2.5, 8.2, .1, 0x8a8a80, ry=.32)
    b.box(9, -.1, 2, 5, .2, 3, 0xd8c020, ry=.32)
    for s in (-1, 1):
        b.box(-13, s * 2.4, 7.5, 3.5, .2, 2.6, 0x8a2a2a, ry=.32, rx=s * .5)
    b.box(-13.5, 0, 8.8, 3.5, .2, 3, 0x8a2a2a, ry=.32)
    b.box(2, -4.2, 0, 4, 1.8, 1.6, 0x4a4a4a, rz=.3)
    for i in range(6):
        b.box(random.uniform(-10, 12), random.uniform(-4, 4), 0, random.uniform(1, 3), random.uniform(.5, 2), random.uniform(.3, 1), 0x5a5550, rz=random.uniform(0, 3))
    b.box(-2, -4.05, 4.5, 9, .1, 2.2, 0xc8302a, ry=.32)
    return b.done()


def lm_dome():
    b = B('lm_habitrailhub')
    b.cyl(0, 0, 0, 8.5, 8.5, 2.5, 0x8a8a8a, 16)
    b.sph(0, 0, 2.5, 7.5, 0x9ae0f0, sz=.9, seg=16)
    for a in range(0, 360, 45):
        r = math.radians(a)
        b.box(math.cos(r) * 3.8, math.sin(r) * 3.8, 2.5, 7.6, .35, .35, 0x5a6a7a, rz=r, ry=-.55)
    for a in (0, 90, 180, 270):
        r = math.radians(a)
        b.cyl(math.cos(r) * 8.5, math.sin(r) * 8.5, 5, 1.3, 1.3, 7, 0xa0e8f8, 10, rx=math.pi / 2, rz=r + math.pi / 2)
    b.cyl(0, 0, 9.2, .6, .6, 4, 0xd0d0d0, 8)
    b.sph(0, 0, 13.4, .9, 0x40ff80, seg=8)
    return b.done()


# ---------------- build everything ----------------
S, W, L = (7.8, 7.8), (16.8, 7.8), (16.8, 16.8)
D = (7.8, 16.8)
made = []
for i in range(3):
    made.append(brick('bld_S_brick%d' % i, *S, random.randint(3, 6)))
    made.append(store('bld_S_store%d' % i, *S, random.randint(2, 3)))
for i in range(2):
    made.append(brick('bld_W_brick%d' % i, *W, random.randint(3, 5)))
    made.append(store('bld_W_store%d' % i, *W, random.randint(2, 4)))
    made.append(warehouse('bld_W_ware%d' % i, *W))
    made.append(glass('bld_W_glass%d' % i, *W, random.uniform(14, 24)))
    made.append(brick('bld_D_brick%d' % i, *D, random.randint(3, 6)))
    made.append(store('bld_D_store%d' % i, *D, random.randint(2, 4)))
    made.append(apt('bld_D_apt%d' % i, *D, random.randint(5, 8)))
    made.append(deco('bld_L_deco%d' % i, *L))
    made.append(glass('bld_L_glass%d' % i, *L, random.uniform(26, 42)))
    made.append(apt('bld_L_apt%d' % i, *L, random.randint(7, 11)))
    made.append(warehouse('bld_L_ware%d' % i, *L))
    made.append(brick('bld_L_brick%d' % i, *L, random.randint(4, 7)))
for i in range(3):
    made.append(ruin('ruin_S%d' % i, *S, random.uniform(5, 11)))
    made.append(ruin('ruin_W%d' % i, *W, random.uniform(5, 12)))
    made.append(ruin('ruin_D%d' % i, *D, random.uniform(5, 12)))
    made.append(ruin('ruin_L%d' % i, *L, random.uniform(8, 16)))
CARC = [0xc8302a, 0x2a5ab0, 0x3a8a4a, 0xd8d8d0, 0x2a2a2a, 0x8a5aa0, 0xd88a2a]
for i, c in enumerate(CARC[:4]):
    made.append(car('car_sedan%d' % i, c))
made.append(car('car_taxi', 0xf0c020, 'taxi'))
made.append(car('car_van', 0xe8e4d8, 'van'))
made.append(car('car_pickup', 0x6a8aa0, 'pickup'))
made.append(car('car_police', 0x1a2a6a, 'police'))
made.append(car('car_bus', 0xe8a020, 'bus'))
for i, c in enumerate(CARC):
    made.append(car('wreck_sedan%d' % i, c, random.choice(['sedan', 'sedan', 'van', 'pickup', 'taxi']), wreck=True))
made.append(car('wreck_bus', 0xe8a020, 'bus', wreck=True))
props()
for f in (lm_clock, lm_caliban, lm_ratini, lm_watertower, lm_ferris, lm_blimp, lm_dome):
    made.append(f())

faces = sum(len(o.data.polygons) for o in SC.collection.objects)
objs = list(SC.collection.objects)
p = os.path.join(OUT, 'ellay_kit.glb')
res_export = 'ok'
bpy.context.window.scene = SC
try:
    bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_active_scene=True, export_vertex_color='ACTIVE',
                              export_materials='NONE', export_normals=False, export_texcoords=False, export_yup=True,
                              export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
                              export_draco_position_quantization=12, export_draco_color_quantization=8)
except Exception as e:
    res_export = repr(e)[:800]
bpy.data.libraries.write(os.path.join(OUT, 'ellay_kit.blend'), set(objs) | {SC}, fake_user=True)
bpy.context.window.scene = old_scene
result = {'objects': len(objs), 'faces': faces, 'export': res_export, 'glb_bytes': os.path.getsize(p) if os.path.exists(p) else 0}
