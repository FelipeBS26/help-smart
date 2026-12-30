from lib import *; import sys,json
from bpy_extras.object_utils import world_to_camera_view as wc
N=90; frames=eval(sys.argv[1]); scale=float(sys.argv[2]); R='./'; F=R+'mona700.ttf'
s=reset(int(1440*scale),int(1080*scale),int(sys.argv[3]),True)
P,L=phone(R+'crack.png',F,'#FF7800',1.0,True,col='#c3c6cd')
ink=mat('uiink','#160800',.5); ui=empty('ui',L['tela'],(0,-.0098,0))
cyl('hole',.024,.002,mat('blk'),L['tela'],(0,-.0095,.69),0,32); U=[box('home',.24,.010,.001,.005,ink,ui,(0,0,-.70)),text('pc','100%',.235,ink,ui,(-.27,0,-.52),F),text('hr','11:08',.052,ink,ui,(-.285,0,.665),F),box('bt',.075,.034,.001,.010,ink,ui,(.255,0,.684))]
dest={'tela':-1.55,'quadro':-1.0,'bateria':-.5,'conector':-.12,'audio':-.12,'placa':.3,'camera':.3,'tampa':1.0}
order=['tela','bateria','conector','audio','placa','camera']; base={k:o.location.copy() for k,o in L.items()}
lift={'tela':(-.12,-.35,.0),'bateria':(.0,0,.40),'conector':(.0,-.0,-.30),'audio':(.25,-.0,-.30),'placa':(.0,.0,.34),'camera':(.05,.0,.36)}
c=cam((0,-8.4,1.55),(0,0,.02),60)
area('k',(-4,-5,4.5),(0,0,0),3,620); area('r',(4.5,0,3),(0,0,0),2.5,420); area('f',(3.5,-6,-.5),(0,0,0),4,260); area('top',(0,-1,5),(0,0,0),4,320); area('b',(-4,3,2),(0,0,0),3,300)
bpy.context.scene.world.node_tree.nodes['bg'].inputs[0].default_value=(.32,.33,.35,1)
sm=lambda x:(lambda t:t*t*t*(t*(6*t-15)+10))(max(0,min(1,x)))
scr=bpy.data.materials['screen#FF7800'].node_tree.nodes; out=[]
for f in range(N):
    ex=sm((f-2)/13)*(1-sm((f-75)/11)); rot=sm(f/14)*(1-sm((f-74)/14)); orb=(f-14)/60
    P.rotation_euler=(0,0,math.radians(rot*(-56+10*max(0,min(1,orb)))))
    P.location=(.27*ex,0,0)
    for k,o in L.items():
        v=base[k]+Vector((0,dest[k]*ex,0))
        if k in order:
            i=order.index(k); a=f-(14+i*10); u=sm(a/4)*(1-sm((a-8)/4)); v+=Vector(lift[k])*u
        o.location=v
    heal=1.05*(1-sm((f-17)/6)); lit=sm((f-82)/5)
    scr['heal'].outputs[0].default_value=heal; scr['em'].inputs[3].default_value=lit; scr['em'].inputs[4].default_value=lit*.1
    for u in U: u.hide_render=lit<.3
    c.data.lens=124-37*ex
    bpy.context.view_layer.update()
    ctr={'tela':(0,0,.1),'camera':(0,0,0),'placa':(-.2,0,.25)}
    out.append({k:[round(q,4) for q in (lambda p:(p.x,1-p.y))(wc(s,c,L[k].matrix_world@Vector(ctr.get(k,(0,0,0)))))] for k in order})
    if f in frames: render(R+f'seq/{f:03d}.png')
json.dump(out,open(R+'seq.json','w'))
