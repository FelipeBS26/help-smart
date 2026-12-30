import numpy as np, cv2, math, random
random.seed(11); W,H=1024,2160; im=np.zeros((H,W),np.uint8); cx,cy=690,620
rays=[]; n=17
for k in range(n):
    a=2*math.pi*k/n+random.uniform(-.13,.13); x,y=cx,cy; pts=[(x,y)]; L=random.uniform(350,1750) if k%2 else random.uniform(260,800); d=0
    while d<L:
        s=random.uniform(25,75); a+=random.uniform(-.13,.13); x+=s*math.cos(a); y+=s*math.sin(a); d+=s; pts.append((x,y))
        if random.random()<.10 and d>150:
            b=a+random.choice((-1,1))*random.uniform(.4,.8); X,Y=x,y; q=[(X,Y)]
            for _ in range(random.randint(2,6)): b+=random.uniform(-.15,.15); X+=45*math.cos(b); Y+=45*math.sin(b); q.append((X,Y))
            cv2.polylines(im,[np.int32(np.array(q)*8)],False,190,2,cv2.LINE_AA,3)
    rays.append(pts)
    for i in range(len(pts)-1): cv2.polylines(im,[np.int32(np.array(pts[i:i+2])*8)],False,255,5 if i<4 else 3,cv2.LINE_AA,3)
def at(p,r):
    for q in p:
        if math.hypot(q[0]-cx,q[1]-cy)>=r: return q
for r in(45,85,140,215,320):
    for k in range(n):
        if random.random()<.72:
            a,b=at(rays[k],r*random.uniform(.9,1.1)),at(rays[(k+1)%n],r*random.uniform(.9,1.1))
            if a and b: cv2.line(im,tuple(np.int32(a)),tuple(np.int32(b)),230,2,cv2.LINE_AA)
cv2.circle(im,(cx,cy),16,255,-1,cv2.LINE_AA)
yy,xx=np.mgrid[0:H,0:W]; g=np.hypot(xx-cx,yy-cy)/1800
cv2.imwrite('crack.png',np.dstack([im*0,(np.clip(g,0,1)*255).astype(np.uint8),im]))
