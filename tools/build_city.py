import bpy, bmesh, math, random, os
from mathutils import Matrix
random.seed(7)
OUT = os.path.expanduser('~/Documents/Captain Cockatoo Kit')
old_scene = bpy.context.window.scene
for sc in [x for x in bpy.data.scenes if x.name == 'CityKit']:
    for o in list(sc.objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.scenes.remove(sc)
for me in [m for m in bpy.data.meshes if m.name.startswith('city_') and m.users==0]: bpy.data.meshes.remove(me)
SC = bpy.data.scenes.new('CityKit')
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


PI=math.pi
WHITE=0xf4f0e2; BLACK=0x111111; made=[]
def whisk(b,x,y,z,col=0xdedede,n=3,L=.45):
    for a in(-1,1):
        for i in range(n): b.cyl(a*x,y+i*.05,z,.008,.005,L,col,seg=4,rz=-a*(1.3+i*.12))
# ================= SGT. BLACKPAW (police dog) =================
FUR=0xd8583a; TAN=0xf5c890; COAT=0x1060b0; COAT2=0x0c4c8c; GOLD=0xe8b030; SHOE=0x6a2a3a; EAR=0xa83a26
t=B('city_cop_body')
t.sph(0,1.3,0,.74,COAT,1,1.25,.98,seg=24)                 # big coat belly
t.cyl(0,.45,0,.66,.74,.7,COAT,seg=24)                     # coat skirt
t.cyl(0,2.02,0,.42,.36,.26,COAT2,seg=18)                  # collar
t.sph(0,2.12,.22,.34,TAN,1.1,.7,.8)                       # chin fur peeking out
for a in(-1,1):
    for i in range(5): t.sph(a*.2,1.82-i*.24,.7-abs(i-1.5)*.02,.055,GOLD,1,1,.6)
t.box(-.36,1.78,.62,.16,.18,.05,GOLD,ry=-.4); t.box(-.36,1.79,.645,.08,.08,.02,0xc06020,ry=-.4)   # badge
t.box(0,1.06,.73,.9,.04,.04,COAT2)                         # belt seam
# tail: curls up behind, tan tip
y,z=1.0,-.62
for i in range(7):
    a=.05+i*.13; r=.13-i*.007; col=TAN if i>4 else FUR
    t.cyl(0,y,z,r,r*.92,.24,col,seg=8,rx=-(PI/2-a)); y+=math.sin(a)*.22; z-=math.cos(a)*.22*.9
t.cyl(0,y,z,.09,.0,.26,TAN,seg=8,rx=-(PI/2-1.0))
made.append(t.done())
h=B('city_cop_head')            # pivot at head centre (0,2.2,.12)
h.sph(0,.12,-.05,.42,FUR,1,1,1.05,seg=20)
h.sph(0,-.08,.32,.32,TAN,1.15,.8,1.25)                      # muzzle
for a in(-1,1): h.sph(a*.17,-.18,.28,.2,TAN,1,.85,1)       # cheeks
h.sph(0,.0,.72,.13,BLACK,1.25,.95,1)                       # nose
h.sph(.05,.05,.8,.03,0x8a8a8a)
h.box(.08,-.22,.52,.32,.03,.04,0x3a1a10,rz=.25)            # smug smile
for a in(-1,1):
    h.sph(a*.15,.22,.3,.1,WHITE,1,1.1,.7)
    h.sph(a*.15,.21,.37,.045,BLACK)
    h.sph(a*.15,.28,.32,.105,FUR,1.05,.6,.8)               # sleepy lids
    h.sph(a*.44,-.02,-.08,.2,EAR,.45,1.3,.8,rz=a*.35)       # droopy ears
whisk(h,.22,-.08,.55,0x2a2a2a,2,.3)
h.cyl(0,.38,-.06,.4,.43,.22,COAT,seg=20,rx=-.15)            # cap
h.sph(0,.6,-.09,.43,COAT,1,.28,1,rx=-.15)
h.box(0,.38,.32,.56,.05,.28,BLACK,rx=.15)                   # brim
h.sph(0,.5,.33,.06,GOLD,1,1,.5)
made.append(h.done())
for side,a in(('L',-1),('R',1)):
    r=B('city_cop_arm'+side)
    r.sph(0,0,0,.25,COAT); r.cyl(0,-.78,0,.24,.22,.78,COAT,seg=14)
    r.cyl(0,-.8,0,.255,.255,.12,COAT2,seg=14)
    for i in range(2): r.sph(-a*.2,-.65-i*.1,.12,.04,GOLD)
    r.sph(0,-.98,.05,.23,TAN,1,1.1,1)
    for i in range(3): r.cyl((i-1)*.09,-1.06,.16,.06,.05,.2,TAN,seg=6,rx=-.6)
    r.cyl(-a*.17,-.95,.1,.06,.05,.18,TAN,seg=6,rz=a*.9)
    made.append(r.done())
for side,a in(('L',-1),('R',1)):
    l=B('city_cop_leg'+side)
    l.cyl(0,-.5,0,.23,.25,.5,COAT,seg=12); l.sph(0,-.56,.14,.22,SHOE,1.05,.55,1.7)
    made.append(l.done())

# ================= city people: shared rig =================
# legs pivot (±.22,.65,0) reaching y=0; arms pivot (±.68,1.7,0) hanging to about y=.75
def arms(pre,sleeve,hand,extraR=None,extraL=None,fist=False,thick=1.0):
    for side,a in(('L',-1),('R',1)):
        r=B(pre+'_arm'+side)
        r.sph(0,0,0,.2*thick,sleeve); r.cyl(0,-.45,0,.17*thick,.18*thick,.45,sleeve,seg=10)
        r.sph(0,-.46,0,.16*thick,sleeve); r.cyl(0,-.82,0,.14*thick,.16*thick,.38,sleeve,seg=10)
        r.sph(0,-.9,.03,.17*thick*(1.2 if fist else 1),hand,1,1.1,1)
        if not fist:
            for i in range(3): r.cyl((i-1)*.065,-.98,.1,.04,.03,.15,hand,seg=5,rx=-.5)
        f=extraR if side=='R' else extraL
        if f: f(r)
        made.append(r.done())
def legs(pre,pant,shoe,drillL=False,thick=1.0,paw=None):
    for side,a in(('L',-1),('R',1)):
        l=B(pre+'_leg'+side)
        if drillL and side=='L':
            l.cyl(0,-.3,0,.12,.14,.3,0x9aa0a8,seg=10); l.cyl(0,-.35,0,.17,.17,.08,0x6a6a70,seg=10)
            l.cyl(0,-.65,0,.0,.15,.3,0xc0c4cc,seg=10)
            for i in range(3): l.cyl(0,-.62+i*.08,0,.15-i*.04,.13-i*.04,.03,0x7a7e86,seg=10)
        else:
            l.cyl(0,-.55,0,.14*thick,.16*thick,.55,pant,seg=10)
            if paw: l.sph(0,-.6,.08,.18*thick,paw,1.1,.5,1.4); [l.sph((i-1)*.08,-.62,.28,.06,paw,1,.7,1) for i in range(3)]
            else: l.sph(0,-.58,.1,.16,shoe,1,.55,1.6)
        made.append(l.done())

# ---- black cat (slim, olive zip vest, belt + holster, gold bracer) ----
CF=0x2a2a2e; OL=0x7a8050; OL2=0x5e6440
t=B('city_cat_body')
t.sph(0,1.3,0,.46,OL,1,1.45,.78,seg=20); t.sph(0,.82,0,.42,OL2,1.05,.6,.85)
t.cyl(0,.76,0,.44,.44,.1,0x7a4a2a,seg=18); t.box(0,.8,.42,.14,.12,.04,0xb8b8b8)
t.box(.4,.6,.1,.12,.32,.2,0x7a4a2a,rz=.1)                  # holster
t.box(0,1.4,.36,.025,.8,.03,0xb0b0b0)                      # zipper
for a in(-1,1): t.box(a*.16,1.86,.28,.18,.22,.05,OL2,rz=a*.5); t.sph(a*.12,1.55,.37,.05,0xd09030)   # collar + CCC dots
t.sph(.0,1.35,.36,.0001,OL)
t.cyl(0,1.88,0,.17,.15,.3,CF)                              # neck
for a in(-1,1): t.sph(a*.5,1.72,0,.22,OL,1.2,.9,1)
t.sph(0,2.34,.03,.36,CF,1,1.05,.95,seg=20)                 # head
t.sph(0,2.22,.26,.17,0x343438,1.1,.75,.9)                  # muzzle
t.sph(0,2.27,.42,.04,0x5a3a38)
for a in(-1,1):
    t.cyl(a*.22,2.55,-.02,.15,.0,.42,CF,seg=6,rz=-a*.25); t.cyl(a*.22,2.58,.02,.1,.0,.32,0xa84a40,seg=6,rz=-a*.25)
    t.sph(a*.14,2.39,.27,.085,0x70d040,1,1.15,.6); t.box(a*.14,2.39,.32,.018,.12,.02,BLACK)
    t.box(a*.14,2.5,.27,.16,.03,.04,0x18181a,rz=a*.3)
t.box(-.13,2.46,.3,.015,.14,.02,0xb05050,rz=.3)            # scar
whisk(t,.08,2.2,.36,0xe0e0e0,3,.35)
y,z=.85,-.32
for i in range(9):
    a=-.2+i*.22; t.cyl(.0,y,z,.06,.055,.18,CF,seg=6,rx=-(PI/2-a)); y+=math.sin(a)*.17; z-=math.cos(a)*.17
made.append(t.done())
def bracer(r):
    r.cyl(0,-.88,0,.19,.19,.28,0xd0a030,seg=12); r.cyl(0,-.72,0,.2,.2,.05,0xa07a20,seg=12)
    for i in range(4): r.sph(math.cos(i*1.57)*.19,-.75,math.sin(i*1.57)*.19,.04,0xb08a28)
def sleeve(r): r.cyl(0,-.88,0,.165,.165,.3,OL2,seg=10)
arms('city_cat',CF,CF,bracer,sleeve,thick=.8)
legs('city_cat',OL,BLACK,thick=.9)

# ---- bulldog bruiser (spiked collar, green shoulder pads, leather vest, wraps) ----
BF=0x5a3a2e; BT=0xd89a80; VEST=0x3a2a22; PAD=0x2a5a30
t=B('city_bull_body')
t.sph(0,1.55,0,.82,VEST,1.25,1,.92,seg=22); t.sph(0,.98,0,.66,VEST,1.15,.75,.9)
t.sph(0,1.7,.55,.36,BT,1,1.3,.4)
for i in range(3): t.box(0,1.3-i*.16,.72,.16,.035,.03,0x8a8070)
t.cyl(0,.78,0,.7,.7,.13,0x2a2420,seg=20); t.box(0,.84,.68,.22,.16,.05,0xa09050)
for a in(-1,1): t.sph(a*.86,2.0,0,.42,PAD,1.25,.78,1.1); t.box(a*.86,2.05,0,.06,.25,.85,0x1e4424)
t.cyl(0,2.05,.05,.5,.48,.22,0x1a1a1a,seg=20)
for i in range(10):
    ang=i/10*2*PI; t.cyl(math.sin(ang)*.5,2.15,.05+math.cos(ang)*.5,.06,.0,.22,0xb8b8c0,seg=6,rx=PI/2,ry=ang)
t.sph(0,2.42,.18,.44,BF,1.05,.95,1,seg=20)
t.sph(0,2.2,.5,.36,BT,1.35,.95,.85)                       # jowls
t.sph(0,2.42,.72,.1,0x2a1a1a,1.4,.8,1)
for i in range(5): t.cyl((i-2)*.12,2.16,.76,.035,.0,.14+(.08 if i in(0,4) else 0),0xf0e8c8,seg=5)
for a in(-1,1):
    t.sph(a*.17,2.58,.48,.07,WHITE); t.sph(a*.17,2.58,.53,.035,BLACK)
    t.box(a*.17,2.66,.5,.22,.06,.07,0x3a2620,rz=a*.4); t.sph(a*.36,2.72,.05,.14,BF,.6,1,1)
made.append(t.done())
def wrap(r):
    r.cyl(0,-.9,0,.24,.22,.4,0xd8c8a8,seg=12)
    for i in range(3): r.cyl(0,-.85+i*.1,0,.245,.245,.02,0xb8a888,seg=12)
arms('city_bull',BF,BF,wrap,wrap,fist=True,thick=1.55)
legs('city_bull',BF,BF,thick=1.4,paw=BF)

# ---- red owl tinkerer (goggles, green scaly suit, cape, drill leg) ----
RF=0xb03a2a; SU=0x2a7a3a; CAPE=0x2a6a34; CIN=0x7a1a2a
t=B('city_owl_body')
t.sph(0,1.3,0,.66,SU,1,1.1,.9,seg=20)
for i in range(4):
    for j in range(5): t.sph((j-2)*.16,1.0+i*.2,.58-abs(j-2)*.07,.06,0x236a32,1,.6,.4)
t.cyl(0,.92,0,.63,.63,.1,0xb0a070,seg=18); t.box(0,.96,.6,.16,.12,.04,0xc0c0c0)
t.sph(0,1.35,-.5,.55,CAPE,1.15,1.35,.25); t.sph(0,1.3,-.44,.5,CIN,1.1,1.3,.2)
t.cyl(0,1.95,0,.5,.45,.12,CAPE,seg=18)
t.sph(0,2.32,.0,.46,RF,1,.95,.95,seg=20); t.sph(0,2.25,.3,.3,0xd06a50,1.2,1,.4)
for a in(-1,1):
    t.cyl(a*.28,2.62,-.04,.12,.0,.3,RF,seg=5,rz=-a*.35)
    t.cyl(a*.15,2.4,.33,.13,.13,.1,0x9aa0a8,seg=14,rx=PI/2); t.sph(a*.15,2.4,.42,.1,0xe8e020,1,1,.5); t.sph(a*.15,2.4,.47,.04,BLACK)
t.box(0,2.48,.0,.9,.06,.8,0x5a4a3a)                         # goggle strap
t.cyl(0,2.28,.42,.08,.0,.22,0xf0c020,seg=6,rx=PI/2+.5)       # beak
made.append(t.done())
arms('city_owl',SU,RF)
legs('city_owl',SU,0x9ad08a,drillL=True)

faces=sum(len(o.data.polygons) for o in made)
p=os.path.join(OUT,'city_kit.glb')
bpy.context.window.scene=SC
res='ok'
try:
    bpy.ops.export_scene.gltf(filepath=p,export_format='GLB',use_active_scene=True,export_vertex_color='ACTIVE',export_materials='NONE',export_normals=False,export_texcoords=False,export_yup=True)
except Exception as e: res=repr(e)[:600]
bpy.context.window.scene=old_scene
for o in list(SC.objects): bpy.data.objects.remove(o,do_unlink=True)
bpy.data.scenes.remove(SC)
for me in [m for m in bpy.data.meshes if m.name.startswith('city_') and m.users==0]: bpy.data.meshes.remove(me)
result={'parts':len(made),'faces':faces,'export':res,'bytes':os.path.getsize(p) if os.path.exists(p) else 0}
