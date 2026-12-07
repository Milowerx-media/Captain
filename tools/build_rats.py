import bpy, bmesh, math, random, os
from mathutils import Matrix
random.seed(7)
OUT = os.path.expanduser('~/Documents/Captain Cockatoo Kit')
old_scene = bpy.context.window.scene
for sc in [x for x in bpy.data.scenes if x.name == 'RatKit']:
    for o in list(sc.objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.scenes.remove(sc)
for me in [m for m in bpy.data.meshes if m.name.startswith('rat_') and m.users==0]: bpy.data.meshes.remove(me)
SC = bpy.data.scenes.new('RatKit')
def C(h): return ((h>>16&255)/255,(h>>8&255)/255,(h&255)/255,1.0)
PI=math.pi
class B:
    """One part as a single mesh. Coordinates are GAME space (y up, z forward), relative to the part's pivot."""
    def __init__(s,name): s.name=name; s.bm=bmesh.new(); s.cl=s.bm.loops.layers.float_color.new('Col')
    def _fin(s,verts,col,M):
        bmesh.ops.transform(s.bm,matrix=M,verts=verts); c=C(col)
        for f in {f for v in verts for f in v.link_faces}:
            for l in f.loops: l[s.cl]=c
    @staticmethod
    def _M(x,y,z,rx=0,ry=0,rz=0,sc=(1,1,1)):
        # game (x,y,z) -> blender (x,-z,y); rotations given about game axes
        G2B=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
        L=Matrix.Translation((x,y,z))@Matrix.Rotation(ry,4,'Y')@Matrix.Rotation(rx,4,'X')@Matrix.Rotation(rz,4,'Z')@Matrix.Diagonal((sc[0],sc[1],sc[2],1))
        return G2B@L
    def sph(s,x,y,z,r,col,sx=1,sy=1,sz=1,seg=16,rx=0,ry=0,rz=0):
        res=bmesh.ops.create_uvsphere(s.bm,u_segments=seg,v_segments=max(6,seg//2),radius=r)
        # sphere is built in blender space; convert its verts to game space first
        G2B=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
        bmesh.ops.transform(s.bm,matrix=G2B.inverted(),verts=res['verts'])
        s._fin(res['verts'],col,s._M(x,y,z,rx,ry,rz,(sx,sy,sz)))
    def cyl(s,x,y,z,r1,r2,h,col,seg=12,rx=0,ry=0,rz=0):
        """along game +y from base x,y,z (rotate with rx/ry/rz)"""
        res=bmesh.ops.create_cone(s.bm,cap_ends=True,cap_tris=False,segments=seg,radius1=r1,radius2=r2,depth=h)
        bmesh.ops.translate(s.bm,vec=(0,0,h/2),verts=res['verts'])
        G2B=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
        bmesh.ops.transform(s.bm,matrix=G2B.inverted(),verts=res['verts'])
        s._fin(res['verts'],col,s._M(x,y,z,rx,ry,rz))
    def box(s,x,y,z,sx,sy,sz,col,rx=0,ry=0,rz=0):
        res=bmesh.ops.create_cube(s.bm,size=1)
        G2B=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
        bmesh.ops.transform(s.bm,matrix=G2B.inverted(),verts=res['verts'])
        s._fin(res['verts'],col,s._M(x,y,z,rx,ry,rz,(sx,sy,sz)))
    def done(s):
        me=bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free()
        me.color_attributes.active_color=me.color_attributes['Col']
        for p in me.polygons: p.use_smooth=True
        ob=bpy.data.objects.new(s.name,me); SC.collection.objects.link(ob); return ob

PINK=0xe8a6ae; WHITE=0xf4f0e2; BLACK=0x141414; TEETH=0xf2ecd0
TYPES={
 'thug':    dict(fur=0x7d7f86,dark=0x55575e,top=0x9a2e26,top2=0x6e1e1a,pants=0x34324a,hat=0x5a4632,belt=0x2a2018),
 'gunner':  dict(fur=0x6e6256,dark=0x4a4038,top=0xa08a5a,top2=0x7a6840,pants=0x3a3a34,hat=0x26262a,belt=0x3a2a1a,band=0x2a8a3a),
 'enforcer':dict(fur=0x4c4e55,dark=0x323338,top=0x22222c,top2=0x3a3a48,pants=0x22222c,hat=0x18181c,belt=0x111111,tie=0xa02020),
}
made=[]
for k,c in TYPES.items():
    F,D,TOP,TOP2,PANTS=c['fur'],c['dark'],c['top'],c['top2'],c['pants']
    # ---------- head (pivot = neck/head centre) ----------
    h=B('rat_%s_head'%k)
    h.sph(0,.05,0,.5,F,1,.95,1.05)
    for a in(-1,1): h.sph(a*.22,-.1,.26,.26,F,1,.9,1.05)
    h.cyl(0,-.1,.32,.27,.1,.72,F,rx=PI/2)                         # snout
    h.sph(0,-.08,1.04,.11,PINK,1.1,.85,1)                          # nose
    h.sph(0,-.25,.72,.13,PINK,1,.5,1)                              # mouth
    for a in(-1,1): h.box(a*.045,-.33,.78,.07,.13,.04,TEETH)        # buck teeth
    for a in(-1,1):
        h.sph(a*.19,.15,.38,.11,WHITE,1,1.15,.8)
        h.sph(a*.19,.14,.47,.055,BLACK)
        h.box(a*.19,.27,.44,.24,.06,.07,D,rz=a*.4)                 # angry brow
        h.sph(a*.43,.44,-.08,.33,F,1,1,.22)                          # ear
        h.sph(a*.43,.44,-.02,.24,PINK,1,1,.15)
        for i in range(3):                                           # whiskers
            h.cyl(a*.18,-.12+i*.06,.78,.01,.006,.55,0xdedede,seg=4,rz=-a*(1.25+i*.12))
    for i in range(4): h.cyl((i-1.5)*.12,.42,-.1,.07,.0,.28,D,seg=5,rx=-.4)  # head fur tuft
    if k=='thug':
        h.sph(0,.42,.02,.46,c['hat'],1.05,.45,1.1); h.box(0,.38,.42,.6,.06,.34,c['hat'],rx=.2)      # newsboy cap
    elif k=='gunner':
        h.cyl(0,.38,0,.62,.62,.05,c['hat'],seg=20); h.cyl(0,.4,0,.36,.33,.4,c['hat'],seg=16); h.cyl(0,.42,0,.37,.37,.1,c['band'],seg=16)
    else:
        for a in(-1,1): h.box(a*.19,.15,.47,.26,.15,.04,BLACK)
        h.box(0,.17,.47,.14,.04,.03,BLACK); h.box(-.3,.02,.3,.04,.3,.04,0xb07070,rz=.4)            # shades + scar
    made.append(h.done())
    # ---------- torso (pivot = body origin, ground level) ----------
    t=B('rat_%s_torso'%k)
    t.sph(0,1.75,0,.76,TOP,1,1.15,.86,seg=20)
    t.sph(0,1.55,.12,.6,F if k=='thug' else TOP,.95,.9,.8)          # belly (fur shows on the thug)
    for a in(-1,1): t.sph(a*.7,2.2,0,.32,TOP if k!='thug' else F,1,1,1)
    t.cyl(0,2.35,0,.32,.28,.35,F)                                      # neck
    t.cyl(0,1.12,0,.66,.66,.14,c['belt'],seg=20); t.box(0,1.19,.6,.2,.16,.05,0xc8a040)
    if k=='thug':
        for a in(-1,1): t.box(a*.3,1.75,.62,.08,1.1,.05,TOP2,rz=a*.1)                   # suspenders
    elif k=='gunner':
        for a in(-1,1): t.box(a*.24,2.0,.66,.18,.6,.05,TOP2,rz=a*.35)                   # lapels
        t.box(0,1.6,.7,.06,.9,.04,TOP2)
        for i in range(3): t.sph(.12,1.75-i*.25,.72,.04,0x2a2018)
        t.cyl(0,.55,0,.72,.66,.6,TOP,seg=20)                                           # coat tail
    else:
        t.box(0,2.0,.66,.3,.5,.05,WHITE); t.box(0,1.85,.71,.1,.55,.04,c['tie'])
        for a in(-1,1): t.box(a*.22,2.0,.68,.16,.62,.05,TOP2,rz=a*.32)
        t.box(.42,2.15,.5,.14,.08,.05,WHITE,ry=.5)                                         # pocket square
    made.append(t.done())
    # ---------- arms (pivot = shoulder) ----------
    for side,a in(('L',-1),('R',1)):
        r=B('rat_%s_arm%s'%(k,side))
        sl=TOP if k!='thug' else F
        r.sph(0,0,0,.24,sl); r.cyl(0,-.55,0,.2,.22,.55,sl)
        r.sph(0,-.58,0,.19,sl if k!='thug' else F); r.cyl(0,-.98,0,.16,.19,.42,F)
        if k!='thug': r.cyl(0,-.62,0,.215,.215,.09,TOP2)                  # cuff
        r.sph(0,-1.06,.04,.2,F,1,1.1,1)
        for i in range(3): r.cyl((i-1)*.08,-1.16,.14,.045,.035,.2,PINK,seg=6,rx=-.5)    # fingers
        r.cyl(-a*.14,-1.04,.08,.05,.04,.18,PINK,seg=6,rz=a*.9)
        if k=='gunner' and side=='R':
            r.box(0,-1.18,.45,.14,.22,1.0,0x2a2a2a); r.cyl(0,-1.13,.9,.05,.05,.45,0x555555,seg=8,rx=PI/2)
            r.cyl(0,-1.3,.35,.14,.14,.12,0x3a3a3a,seg=12,rx=PI/2); r.box(0,-1.34,.05,.12,.28,.3,0x6a4a2a)   # tommy gun
        made.append(r.done())
    # ---------- legs (pivot = hip) ----------
    for side,a in(('L',-1),('R',1)):
        l=B('rat_%s_leg%s'%(k,side))
        l.cyl(0,-.55,0,.22,.24,.55,PANTS); l.sph(0,-.56,0,.2,PANTS); l.cyl(0,-.92,0,.17,.2,.38,PANTS)
        l.cyl(0,-.95,0,.19,.19,.1,c['belt'] if k!='thug' else 0x6a5a4a)
        l.sph(0,-1.0,.18,.2,PINK,1,.45,1.9)
        for i in range(3): l.sph((i-1)*.09,-1.02,.52,.07,PINK,1,.7,1.3)
        l.sph(0,-1.0,-.14,.1,PINK)
        made.append(l.done())
# shared tail (pivot = tail root), curls up at the end
tl=B('rat_tail')
x=y=z=0.0
for i in range(14):
    a=-.35+i*.1
    r=.085-i*.0045
    ny=y-math.sin(a)*.32; nz=z-math.cos(a)*.32
    tl.cyl(0,y,z,r,r*.94,.34,PINK,seg=8,rx=-(PI/2-a))
    y,z=ny,nz
made.append(tl.done())
faces=sum(len(o.data.polygons) for o in made)
p=os.path.join(OUT,'rat_kit.glb')
bpy.context.window.scene=SC
res='ok'
try:
    bpy.ops.export_scene.gltf(filepath=p,export_format='GLB',use_active_scene=True,export_vertex_color='ACTIVE',export_materials='NONE',export_normals=False,export_texcoords=False,export_yup=True)
except Exception as e: res=repr(e)[:600]
bpy.context.window.scene=old_scene
for o in list(SC.objects): bpy.data.objects.remove(o,do_unlink=True)
bpy.data.scenes.remove(SC)
for me in [m for m in bpy.data.meshes if m.name.startswith('rat_') and m.users==0]: bpy.data.meshes.remove(me)
result={'parts':len(made),'faces':faces,'export':res,'bytes':os.path.getsize(p) if os.path.exists(p) else 0}
