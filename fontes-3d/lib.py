import bpy, bmesh, math, random, sys
from mathutils import Vector, Matrix
D=bpy.data; C=bpy.context
def reset(w,h,samples=48,transparent=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'
    s.cycles.samples=samples; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=0.03
    s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.max_bounces=6; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False
    s.cycles.sample_clamp_indirect=4
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=transparent
    s.render.use_persistent_data=True
    s.view_settings.view_transform='Standard'
    wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True
    wd.node_tree.nodes.clear(); o=wd.node_tree.nodes.new('ShaderNodeOutputWorld'); b=wd.node_tree.nodes.new('ShaderNodeBackground'); b.name='bg'
    b.inputs[0].default_value=(0,0,0,1); wd.node_tree.links.new(b.outputs[0],o.inputs[0])
    return s
def srgb(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def mat(name,col='#888888',rough=.5,metal=0,emit=None,estr=0,coat=0,trans=0,ior=1.45,alpha=1,noise=0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes
    b=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    I=b.inputs; I['Base Color'].default_value=srgb(col); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal
    I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.05; I['Transmission Weight'].default_value=trans; I['IOR'].default_value=ior; I['Alpha'].default_value=alpha
    if emit: I['Emission Color'].default_value=srgb(emit); I['Emission Strength'].default_value=estr
    if noise:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=140; t.inputs['Detail'].default_value=3
        bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=noise; bp.inputs['Distance'].default_value=.004
        m.node_tree.links.new(t.outputs[0],bp.inputs['Height']); m.node_tree.links.new(bp.outputs[0],I['Normal'])
    return m
def rr(w,h,r,seg=14,cx=0,cz=0):
    r=min(r,w/2,h/2); p=[]
    for (sx,sz,a0) in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(seg+1):
            a=math.radians(a0+90*i/seg); p.append((cx+sx*(w/2-r)+r*math.cos(a),cz+sz*(h/2-r)+r*math.sin(a)))
    return p
def link(me,name,m,parent=None,bev=0,seg=3,loc=(0,0,0)):
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    o.location=loc
    if parent: o.parent=parent
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(50); b.harden_normals=False
    e=o.modifiers.new('wn','WEIGHTED_NORMAL'); e.keep_sharp=True; e.weight=100
    return o
def prism(name,pts,d,m,parent=None,loc=(0,0,0),bev=0,seg=3):
    """polygon in XZ, thickness d on Y, centred"""
    bm=bmesh.new(); f=[bm.verts.new((x,-d/2,z)) for x,z in pts]; b=[bm.verts.new((x,d/2,z)) for x,z in pts]
    bm.faces.new(f); bm.faces.new(b[::-1]); n=len(pts)
    for i in range(n): bm.faces.new((f[i],b[i],b[(i+1)%n],f[(i+1)%n]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return link(me,name,m,parent,bev,seg,loc)
def box(name,w,h,d,r,m,parent=None,loc=(0,0,0),bev=0,seg=3): return prism(name,rr(w,h,r,8 if max(w,h)<.3 else 16),d,m,parent,loc,bev,seg)
def ring(name,o,i,d,m,parent=None,loc=(0,0,0),bev=0):
    bm=bmesh.new(); n=len(o); V=[[bm.verts.new((x,y,z)) for x,z in P] for P,y in ((o,-d/2),(o,d/2),(i,d/2),(i,-d/2))]
    for k in range(4):
        A,B=V[k],V[(k+1)%4]
        for j in range(n): bm.faces.new((A[j],B[j],B[(j+1)%n],A[(j+1)%n]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return link(me,name,m,parent,bev,3,loc)
def cyl(name,r,d,m,parent=None,loc=(0,0,0),bev=0,seg=64):
    return prism(name,[(r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg)) for i in range(seg)],d,m,parent,loc,bev)
def tube(name,r0,r1,d,m,parent=None,loc=(0,0,0),bev=0,seg=64):
    c=lambda r:[(r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg)) for i in range(seg)]
    return ring(name,c(r1),c(r0),d,m,parent,loc,bev)
def path(name,pts,rad,m,parent=None,loc=(0,0,0),flat=1,cyc=False):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=3
    s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    s.use_cyclic_u=cyc
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m); o.location=loc; o.parent=parent; o.scale=(1,flat,1); return o
def coil(name,r0,r1,turns,m,parent=None,loc=(0,0,0),rad=None):
    N=turns*72; rad=rad or (r1-r0)/turns*.46
    return path(name,[((r0+(r1-r0)*i/N)*math.cos(2*math.pi*i/72),0,(r0+(r1-r0)*i/N)*math.sin(2*math.pi*i/72)) for i in range(N+1)],rad,m,parent,loc,.55)
def empty(name,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(o); o.parent=parent; o.location=loc; return o
def text(name,s,size,m,parent=None,loc=(0,0,0),font=None,ext=0.0006,align='LEFT'):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=s; cu.size=size; cu.extrude=ext; cu.align_x=align
    if font: cu.font=bpy.data.fonts.load(font,check_existing=True)
    cu.materials.append(m); o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); o.parent=parent; o.location=loc; o.rotation_euler=(math.pi/2,0,0); return o
def area(name,loc,tgt,size,power,col='#ffffff',sy=None):
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.color=srgb(col)[:3]; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new(name,l); bpy.context.scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,tgt,lens=50,dof=None,fstop=4):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('cam',c); bpy.context.scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof; c.dof.aperture_fstop=fstop
    return o
def render(p,exr=False):
    s=bpy.context.scene; f=s.render.image_settings
    if exr: f.file_format='OPEN_EXR'; f.color_depth='16'
    else: f.file_format='PNG'; f.color_mode='RGBA' if s.render.film_transparent else 'RGB'
    s.render.filepath=p; bpy.ops.render.render(write_still=True)

# ---------------- phone
W,H=.74,1.56
def crackmat(crack,lit=None,estr=0):
    """display: R of texture = crack lines, G = distance from impact; node 'heal' (0 intact..1 all cracks)"""
    name='screen%s'%(lit or 'off'); m=mat(name,'#050506',.06,0,emit=lit or '#000000',estr=estr,coat=1)
    nt=m.node_tree; n=nt.nodes; L=nt.links; b=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(crack); t.image.colorspace_settings.name='Non-Color'; t.extension='EXTEND'
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(.5,.5,0); mp.inputs['Scale'].default_value=(1/W,1/H,1)
    cx=n.new('ShaderNodeSeparateXYZ'); cc=n.new('ShaderNodeCombineXYZ'); L.new(tc.outputs['Object'],cx.inputs[0]); L.new(cx.outputs[0],cc.inputs[0]); L.new(cx.outputs[2],cc.inputs[1])
    L.new(cc.outputs[0],mp.inputs[0]); L.new(mp.outputs[0],t.inputs[0])
    sp=n.new('ShaderNodeSeparateColor'); L.new(t.outputs[0],sp.inputs[0])
    heal=n.new('ShaderNodeValue'); heal.name='heal'; heal.outputs[0].default_value=1.05
    lt=n.new('ShaderNodeMath'); lt.operation='LESS_THAN'; L.new(sp.outputs[1],lt.inputs[0]); L.new(heal.outputs[0],lt.inputs[1])
    mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(sp.outputs[0],mu.inputs[0]); L.new(lt.outputs[0],mu.inputs[1])
    # cracks: rough white-ish scatter
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=srgb('#050506'); mx.inputs[7].default_value=srgb('#d9dce0')
    L.new(mu.outputs[0],mx.inputs[0]); L.new(mx.outputs[2],b.inputs['Base Color'])
    r=n.new('ShaderNodeMapRange'); r.inputs[3].default_value=.06; r.inputs[4].default_value=.6; L.new(mu.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Roughness'])
    e=n.new('ShaderNodeMapRange'); e.name='em'; e.inputs[3].default_value=estr; e.inputs[4].default_value=estr*.12; L.new(mu.outputs[0],e.inputs[0]); L.new(e.outputs[0],b.inputs['Emission Strength'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.004; L.new(mu.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); L.new(bp.outputs[0],b.inputs['Coat Normal'])
    return m
def smd(parent,x,y,z,w,h,rnd,n,face=-1):
    ms=[mat('capA','#b79b74',.5),mat('capB','#2a2b2f',.45),mat('capC','#6d6f75',.4),mat('gold','#e2b25a',.25,1),mat('tin','#c9ccd1',.3,1)]
    for i in range(n):
        a=rnd.choice(((.012,.022),(.022,.012),(.009,.016),(.016,.009),(.03,.022)))
        X=x+rnd.uniform(-w/2,w/2); Z=z+rnd.uniform(-h/2,h/2); m=rnd.choice(ms[:3])
        box('s',a[0],a[1],.010,.001,m,parent,(X,y+face*.005,Z))
        if a[0]>a[1]: 
            for q in(-1,1): box('t',.004,a[1]*1.02,.0104,.0005,ms[4],parent,(X+q*a[0]/2,y+face*.005,Z))
        else:
            for q in(-1,1): box('t',a[0]*1.02,.004,.0104,.0005,ms[4],parent,(X,y+face*.005,Z+q*a[1]/2))
def phone(crack,font,lit=None,estr=0,insides=True,root=None,col='#3a3b41'):
    P=root or empty('phone'); L={}
    alu=mat('alu',col,.28,1); dark=mat('dark','#141519',.45); gl=mat('glassback','#26272d',.18,0,coat=1); blk=mat('blk','#09090b',.3)
    steel=mat('steel','#c4c7cd',.22,1); gold=mat('gold','#e2b25a',.25,1); cop=mat('copper','#e8792b',.28,1); org=mat('orange','#FF8A00',.45); ink=mat('print','#d5d8dc',.6)
    # display
    g=L['tela']=empty('tela',P,(0,-.036,0))
    box('bezel',W-.012,H-.012,.012,.112,blk,g,(0,.002,0),.004)
    box('screen',W-.045,H-.045,.004,.096,crackmat(crack,lit,estr),g,(0,-.0065,0),.0015)
    if insides:
        box('dback',W-.08,H-.09,.006,.08,mat('dback','#8d9097',.35,1),g,(0,.011,0),.002); box('flex',.16,.24,.003,.01,mat('flex','#b65a14',.4),g,(.15,.016,.35)); box('fcon',.13,.035,.012,.006,dark,g,(.15,.02,.46),.002)
        text('t','HS-6.7 OLED',.035,ink,g,(.3,.0146,-.4),font).rotation_euler=(math.pi/2,0,math.pi)
    # frame
    g=L['quadro']=empty('quadro',P)
    ring('frame',rr(W,H,.118,20),rr(W-.03,H-.03,.104,20),.066,alu,g,bev=.012)
    if insides: 
        ring('mid',rr(W-.03,H-.03,.104,20),rr(W-.12,H-.12,.06,20),.012,mat('mid','#5b5d65',.4,1),g,(0,.004,0),.003)
        box('plate',W-.1,.5,.006,.02,mat('mid'),g,(0,.0,-.42))
        for x,z in((-.3,.7),(.3,.7),(-.3,-.7),(.3,-.7),(-.315,.1),(.315,.1),(-.315,-.3),(.315,-.3)):
            cyl('sc',.013,.008,steel,g,(x,-.004,z),.002,24); box('sl',.015,.003,.002,.0005,blk,g,(x,-.0085,z)).rotation_euler=(0,random.random()*3,0)
    for z,h in((.3,.17),(.02,.0)): 
        if h: box('btn',.012,h,.022,.004,alu,g,(W/2+.003,0,z),.003)
    for z in(.38,.2): box('btn',.012,.12,.022,.004,alu,g,(-W/2-.003,0,z),.003)
    if insides:
        # battery
        g=L['bateria']=empty('bateria',P,(.10,.004,-.13))
        box('cell',.40,.80,.042,.028,mat('cell','#17181c',.42,0,noise=.12),g,bev=.012)
        for f,ry in((-1,0),(1,math.pi)):
            box('lab',.34,.70,.001,.01,mat('lab','#202126',.55),g,(0,f*.0215,0))
            t=text('b1','4500',.105,ink,g,(-.14 if f<0 else .14,f*.0222,.2),font); t.rotation_euler=(math.pi/2,0,ry)
            t=text('b2','mAh  3,85 V  Li-ion',.026,ink,g,(-.137 if f<0 else .137,f*.0222,.155),font); t.rotation_euler=(math.pi/2,0,ry)
            box('strip',.34,.05,.0014,.004,org,g,(0,f*.0216,-.29))
        box('tab',.09,.09,.003,.012,org,g,(0,-.0,-.43)); box('bf',.05,.12,.003,.006,mat('flex','#b65a14',.4),g,(-.12,.0,.44)); box('bc',.08,.03,.012,.004,dark,g,(-.12,0,.49),.002)
        # board
        rnd=random.Random(4); g=L['placa']=empty('placa',P,(0,.006,0))
        pcb=mat('pcb','#12312f',.35,0,coat=.6); X0=-.33
        prism('pcb',[(X0,.70),(.05,.70),(.05,.36),(-.13,.33),(-.13,-.52),(X0,-.52)],.012,pcb,g,bev=.002)
        for (x,z,w,h) in((-.235,.56,.15,.2),(-.07,.60,.13,.12),(-.23,.27,.15,.17),(-.23,-.03,.14,.2),(-.23,-.29,.12,.12)):
            box('sh',w+.012,h+.012,.006,.006,mat('tin','#c9ccd1',.3,1),g,(x,-.008,z)); box('chip',w,h,.018,.006,mat('chip','#0d0e11',.38),g,(x,-.014,z),.002)
        for (x,z,s,w) in((-.295,.6,'HELP',.034),(-.295,.565,'H!26 SoC',.019),(-.29,.285,'NAND',.026),(-.29,.255,'256 GB',.018),(-.285,-.02,'PMIC',.026),(-.28,-.30,'RF 5G',.02),(-.12,.6,'LPDDR',.02)): text('ct',s,w,ink,g,(x,-.0235,z),font)
        smd(g,X0+.1,-.006,.42,.18,.06,rnd,26); smd(g,X0+.1,-.006,.13,.17,.05,rnd,22); smd(g,X0+.1,-.006,-.17,.17,.05,rnd,20); smd(g,-.06,-.006,.45,.17,.12,rnd,40); smd(g,X0+.1,-.006,-.43,.16,.12,rnd,40)
        smd(g,-.14,.006,.5,.3,.3,rnd,60,1); smd(g,-.23,.006,-.1,.16,.7,rnd,90,1)
        for z in(.2,.0,-.2): box('sb',.15,.12,.014,.006,mat('tin'),g,(-.23,.012,z+.02),.003)
        for i in range(9): box('gp',.008,.02,.002,.002,gold,g,(-.31+i*.018,-.007,-.505))
        for x,z in((-.3,.67),(.02,.67),(-.3,-.49)): tube('h',.008,.017,.002,gold,g,(x,-.007,z),0,24)
        # camera
        g=L['camera']=empty('camera',P,(.19,.012,.53))
        box('cm',.26,.30,.034,.03,mat('cam','#2b2c31',.4,1),g,(0,0,0),.006)
        for x,z,r in((-.05,.07,.062),(-.05,-.075,.062),(.078,.0,.042)):
            for f in(-1,1):
                tube('ba',r*.72,r,.03,mat('barrel','#0c0c0f',.25,1),g,(x,f*.022,z),.004); cyl('le',r*.72,.006,mat('lens','#0a1030',.02,0,coat=1),g,(x,f*.026,z),.002); tube('lr',r*.3,r*.42,.004,mat('lr','#31333b',.2,1),g,(x,f*.031,z),0); cyl('lc',r*.3,.004,mat('lcore','#3a1150',.02,0,coat=1),g,(x,f*.0305,z))
        box('cf',.05,.12,.003,.006,mat('flex','#b65a14',.4),g,(-.05,0,-.2)); box('cc',.07,.03,.01,.004,dark,g,(-.05,0,-.26),.002)
        # port + speaker
        g=L['conector']=empty('conector',P,(-.10,.004,-.69))
        ring('usb',rr(.125,.05,.024,10),rr(.108,.034,.017,10),.02,steel,empty('u',g,(0,-.0,.0)),(0,0,0)).parent.rotation_euler=(math.pi/2,0,0)
        g.children[0].scale=(1,1,1)
        box('ub',.13,.06,.045,.006,steel,g,(0,.0,.045),.006); box('uf',.09,.16,.003,.01,mat('flex','#b65a14',.4),g,(.0,.0,.13)); box('uc',.13,.03,.012,.004,dark,g,(0,-.0,.2),.002)
        smd(g,0,-.002,.12,.07,.07,rnd,9)
        g=L['audio']=empty('audio',P,(.16,.004,-.64))
        box('sp',.25,.15,.04,.02,mat('spk','#1b1c20',.5),g,bev=.006); box('mesh',.17,.08,.004,.02,mat('smesh','#9a9da5',.3,1),g,(0,-.021,.005))
        for i in range(11):
            for j in range(5): cyl('d',.0045,.002,blk,g,(-.07+i*.014,-.0236,-.022+j*.0135),0,10)
        for x in(-.105,.105): cyl('ss',.011,.006,steel,g,(x,-.021,-.055),.001,20)
        # back + coil
        g=L['tampa']=empty('tampa',P,(0,.036,0))
        cyl('fer',.235,.004,mat('ferrite','#1d1e22',.6),g,(0,-.008,-.1)); coil('coil',.12,.215,9,cop,g,(0,-.013,-.1))
    else: g=L['tampa']=empty('tampa',P,(0,.036,0))
    box('bk',W-.012,H-.012,.012,.112,gl,g,bev=.004)
    box('bump',.30,.36,.014,.07,mat('bump','#2e2f35',.2,0,coat=1),g,(.18,.012,.52),.005)
    for x,z,r in((.14,.59,.062),(.14,.445,.062),(.265,.52,.042)):
        tube('bo',r*.8,r,.02,alu,g,(x,.024,z),.004); cyl('bl',r*.8,.004,mat('lens','#0a1030',.02,0,coat=1),g,(x,.026,z))
    return P,L
