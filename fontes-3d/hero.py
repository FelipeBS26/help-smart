from lib import *; import sys,time
kind,scale,samples=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); only=sys.argv[4].split(',') if len(sys.argv)>4 else None
R='./'; F=R+'mona700.ttf'
dim=(2400,1500) if kind=='d' else (1200,2130)
s=reset(int(dim[0]*scale),int(dim[1]*scale),samples)
wall=mat('wall','#3a3b41',.62,noise=.25); let=mat('let','#e9eaec',.5,0,noise=.06)
prism('wall',[(-20,-20),(20,-20),(20,20),(-20,20)],.1,wall,None,(0,.05,0))
def word(t,x,z,size):
    o=text('w',t,size,let,None,(x,-.24,z),F,.2); o.data.bevel_depth=.022; o.data.bevel_resolution=4; o.data.offset=-.018; o.data.space_character=.965; o.data.resolution_u=24
    bpy.context.view_layer.update(); return o
SZ=2.75; probe=word('H',0,0,SZ); cap=probe.dimensions.y; bpy.data.objects.remove(probe)
def ui(P):
    ink=mat('uiink','#160800',.5); g=empty('ui',P,(0,-.046,0))
    cyl('hole',.024,.002,mat('blk'),g,(0,0,.69),0,32); box('home',.24,.010,.001,.005,ink,g,(0,0,-.70))
    text('pc','1%',.27,ink,g,(-.27,0,-.52),F); text('hr','09:41',.052,ink,g,(-.285,0,.665),F)
    box('bt',.075,.034,.001,.010,ink,g,(.255,0,.684)); box('bt2',.062,.022,.0014,.006,mat('uio','#FF7800',.4,emit='#FF7800',estr=1),g,(.258,0,.684)); box('bt3',.010,.018,.002,.003,ink,g,(.234,0,.684))
def bang(x,z,capz):
    k=capz*.722/H; P,L=phone(R+'crack.png',F,'#FF7800',1.0,insides=False,col='#b9bcc4'); ui(P); P.scale=(k,)*3; hp=H*k; P.location=(x+W*k/2,-.32,z+capz-hp/2); P.rotation_euler=(math.radians(-2),0,math.radians(13)); P.location.y=-.42; global PX; PX=(x+W*k/2,z+capz-hp/2)
    r=capz*.118; g=empty('dot',None,(x+W*k/2,-.2,z+r)); cop=mat('copper','#ff8420',.24,1)
    cyl('base',r*1.06,.2,mat('ferrite','#17181b',.5),g,(0,.06,0),.02,96); coil('c',r*.34,r*.97,8,cop,g,(0,-.05,0)); cyl('hub',r*.28,.04,mat('hub','#FF7A00',.4,emit='#FF7800',estr=1),g,(0,-.04,0),.01)
    return W*k
if kind=='d':
    o=word('Help',0,0,SZ); w=o.dimensions.x; gap=.25; bw=bang(w+gap+.03,0,cap); tot=w+gap+bw; cx=tot/2+.02
    camz=cap/2-.62; c=cam((cx,-12,camz),(cx,0,camz),36*12/(tot/.885))
else:
    o1=word('He',0,cap*1.17,SZ); w1=o1.dimensions.x; o2=word('lp',0.0,0,SZ); w2=o2.dimensions.x; bw=bang(w2+.27,0,cap); tot=max(w1,w2+.27+bw); cx=tot/2+.02
    camz=cap*.845; c=cam((cx,-14,camz),(cx,0,camz),36*14/(tot/.86)*dim[0]/dim[1])
print('CAP',cap,'TOT',tot)
b=bpy.context.scene.world.node_tree.nodes['bg']
mid=(cx,0,cap*.6 if kind=='d' else cap*1.1)
K={'l0':(-5.4,-2.6,2.2),'l1':(-2.2,-3.4,4.2),'l2':(2.2,-3.4,4.2),'l3':(5.4,-2.6,1.6)}
lights={k:area(k,(mid[0]+v[0],v[1],mid[2]+v[2]),(mid[0]+v[0]*.12,0,mid[2]-.1),.9,520) for k,v in K.items()}
gl=area('gl',(PX[0]-.15,-1.5,PX[1]),(PX[0]-.7,0,PX[1]-.2),.7,24,'#FF8420',1.4); gl.visible_camera=False; gl.visible_glossy=False
em=[m for m in bpy.data.materials if m.name.startswith(('screen','hub','uio'))]
def emi(on):
    for m in em:
        n=m.node_tree.nodes
        if 'em' in n: n['em'].inputs[3].default_value=1.0*on; n['em'].inputs[4].default_value=.1*on
        else: next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=1.0*on
for k in list(K)+['glow','depth']:
    if only and k not in only: continue
    for q,o in lights.items(): o.hide_render=(q!=k)
    emi(1 if k=='glow' else 0); gl.hide_render=(k!='glow'); a=.012 if k!='glow' else 0; b.inputs[0].default_value=(a,a,a*1.08,1)
    if k=='depth':
        m=bpy.data.materials.new('dep'); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); ou=n.new('ShaderNodeOutputMaterial'); e=n.new('ShaderNodeEmission'); g=n.new('ShaderNodeNewGeometry'); x=n.new('ShaderNodeSeparateXYZ'); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=-.5
        lk=m.node_tree.links.new; lk(g.outputs['Position'],x.inputs[0]); lk(x.outputs[1],mr.inputs[0]); lk(mr.outputs[0],e.inputs[0]); lk(e.outputs[0],ou.inputs[0])
        bpy.context.view_layer.material_override=m; s.cycles.samples=16; s.cycles.use_denoising=False; s.view_settings.view_transform='Raw'; s.render.resolution_percentage=50
    t=time.time(); render(R+f'h_{kind}_{k}.exr' if k!='depth' else R+f'h_{kind}_{k}.png',k!='depth'); print(k,time.time()-t)
