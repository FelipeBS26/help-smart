from lib import *; import sys
R='./'; F=R+'mona700.ttf'; which=sys.argv[1]; sc=float(sys.argv[2]); sm=int(sys.argv[3])
dims={'macro':(2200,1300)}.get(which,(1500,1500))
s=reset(int(dims[0]*sc),int(dims[1]*sc),sm); bg=bpy.context.scene.world.node_tree.nodes['bg']
def wall(c): prism('wall',[(-30,-30),(30,-30),(30,30),(-30,30)],.1,mat('wall',c,.6,noise=.2),None,(0,.05,0))
def scr(c='#FF7800'): return mat('lit',c,.25,emit=c,estr=1.0)
ink=mat('uiink','#160800',.5)
if which=='celular':
    wall('#FF8000'); bg.inputs[0].default_value=(.10,.10,.10,1)
    a,L=phone(R+'crack.png',F,'#e9eaec',1.0,False,col='#c3c6cd'); a.location=(-.36,-.42,-.12); a.rotation_euler=(math.radians(-6),math.radians(-13),math.radians(-16))
    text('pc','1%',.27,ink,L['tela'],(-.27,-.0098,-.52),F); cyl('hole',.024,.002,mat('blk'),L['tela'],(0,-.0095,.69),0,32); box('home',.24,.010,.001,.005,ink,L['tela'],(0,-.0098,-.70))
    b,L2=phone(R+'crack.png',F,None,0,False,col='#c3c6cd'); b.location=(.47,-.2,.16); b.rotation_euler=(0,math.radians(-15),math.pi)
    cam((0,-9,.1),(.03,0,.0),124); area('k',(-4,-3.4,4),(0,0,0),.9,560); area('f',(5,-4,1),(0,0,0),3,90)
if which=='tablet':
    wall('#d9dbdf'); bg.inputs[0].default_value=(.16,.16,.17,1); g=empty('tab',None,(-.03,-.4,0)); w,h=1.72,2.34; al=mat('alu','#3c3d43',.3,1)
    box('body',w,h,.09,.13,al,g,(0,0,0),.02); box('bez',w-.03,h-.03,.01,.12,mat('blk','#09090b',.15,coat=1),g,(0,-.046,0),.003); box('sc',w-.17,h-.17,.004,.07,scr(),g,(0,-.052,0))
    t=text('t','Help!',.56,ink,g,(-.69,-.0555,-.9),F); cyl('c',.014,.002,mat('lens','#0a1030',.02),g,(0,-.052,h/2-.045))
    st=[(.02+.0,)]; p=empty('pen',None,(1.17,-.12,-.1)); o=cyl('pen',.042,1.75,mat('pw','#f2f3f4',.35),p,(0,0,0),.02,40); o.rotation_euler=(math.pi/2,0,0); p.rotation_euler=(0,math.radians(9),0)
    g.rotation_euler=(math.radians(-4),math.radians(9),math.radians(14)); cam((0,-11,0),(.1,0,0),112); area('k',(-4,-3.2,4.5),(0,0,0),.9,560); area('f',(4,-5,0),(0,0,0),3,90)
if which=='notebook':
    al=mat('alu','#a9acb4',.3,1); g=empty('nb'); w,dp=2.9,1.95
    fl=prism('floor',[(-30,-30),(30,-30),(30,30),(-30,30)],.1,mat('wall','#34353a',.55,noise=.2),None); fl.rotation_euler=(math.pi/2,0,0); fl.location=(0,0,-.1)
    bs=empty('base',g); bs.rotation_euler=(-math.pi/2,0,0); box('b',w,dp,.075,.1,al,bs,(0,0,0),.02)
    box('well',w-.36,.92,.004,.03,mat('kw','#1a1b1f',.5),bs,(0,-.038,.35)); 
    kw=(w-.40)/14
    for r in range(5):
        x=-(w-.40)/2; ks=[1]*14 if r!=4 else [1,1,1,1.3,5.4,1.3,1,1,1]
        f=14/sum(ks)
        for k in ks: ww=k*f*kw; box('k',ww-.022,.152,.022,.018,mat('key','#0e0f12',.45),bs,(x+ww/2,-.046,.35+.36-r*.178),.005); x+=ww
    box('tp',1.0,.62,.003,.03,mat('tp','#9b9ea6',.35,1),bs,(0,-.0385,-.50),.001)
    ld=empty('lid',g,(0,dp/2-.0,.05)); ld.rotation_euler=(math.radians(-17),0,0); box('l',w,1.9,.045,.09,al,ld,(0,0,.97),.015); box('bz',w-.03,1.87,.004,.08,mat('blk','#09090b',.15,coat=1),ld,(0,-.0235,.97)); box('sc',w-.12,1.72,.003,.04,scr(),ld,(0,-.0265,.985))
    text('t','Help!',.62,ink,ld,(-1.22,-.029,.30),F)
    g.rotation_euler=(0,0,math.radians(-24)); bg.inputs[0].default_value=(.03,.03,.033,1)
    cam((0,-10.5,5.6),(0.02,.1,.62),92); area('k',(-4,-1,5),(0,0,0),1.2,520); area('r',(5,3,3),(0,0,.5),1.5,300); gl=area('g',(0.2,-.2,1.6),(-.1,-1.4,0),.9,12,'#FF8420')
if which=='macro':
    P,L=phone(R+'crack.png',F,None,0,True)
    for k,o in L.items():
        if k not in('placa',):
            for q in [o]+list(o.children_recursive): q.hide_render=True
    P.rotation_euler=(-math.pi/2,0,0); L['placa'].location=(0,0,0)
    fl=prism('floor',[(-9,-9),(9,-9),(9,9),(-9,9)],.1,mat('wall','#1c1d21',.4),None); fl.rotation_euler=(math.pi/2,0,0); fl.location=(0,0,-.09)
    cam((-.80,-.42,.62),(-.165,.36,0),72,1.12,2.2); area('k',(-1.5,2.4,1.5),(-.2,.3,0),.6,75); area('r',(1.6,.6,.35),(-.2,.3,0),.5,60,'#FF7a10'); area('f',(-2,-2,2),(0,0,0),2,60); bg.inputs[0].default_value=(.02,.02,.022,1)
render(R+f's_{which}.png')
