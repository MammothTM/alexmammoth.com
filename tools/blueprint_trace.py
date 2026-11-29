# Traces the golden-ratio spiral lines into tools/blueprint-geom.json (reference; needs opencv-python + numpy).
import cv2,numpy as np,json,math,sys
m=(cv2.imread('lines.png',0)>0).astype(np.float32)
m=cv2.GaussianBlur(m,(5,5),1.0)
H,W=m.shape
def follow(x,y,ang,maxsteps=4000,step=2.0,stop=None):
    pts=[(x,y)];d=ang
    for _ in range(maxsteps):
        best=None
        for dist in (3,5,8,12,16,22,30,40):
            for da in np.linspace(-0.5,0.5,21)*(1 if dist<16 else 0.35):
                a=d+da; px=x+dist*math.cos(a); py=y+dist*math.sin(a)
                ix,iy=int(round(px)),int(round(py))
                if not(0<=ix<W and 0<=iy<H): continue
                s=m[iy,ix]-0.15*abs(da)
                if m[iy,ix]>0.15 and (best is None or s>best[0]): best=(s,a,dist)
            if best: break
        if not best: break
        _,a,dist=best
        d=d+0.5*(a-d)
        x+=step*math.cos(d);y+=step*math.sin(d)
        # snap to local ridge perpendicular
        nx,ny=-math.sin(d),math.cos(d);bs=(m[int(y),int(x)],0)
        for o in (-1.5,-1,-0.5,0.5,1,1.5):
            ix,iy=int(round(x+o*nx)),int(round(y+o*ny))
            if 0<=ix<W and 0<=iy<H and m[iy,ix]>bs[0]: bs=(m[iy,ix],o)
        x+=0.5*bs[1]*nx;y+=0.5*bs[1]*ny
        pts.append((x,y))
        if stop and stop(x,y,len(pts)): break
    return pts
paths={}
# find a seed on the outer arc at top: column x=900, smallest y with mask
col=np.where(m[:60,900]>0.3)[0]; sy=float(col.mean()); print('seed y',sy)
left=follow(900,sy,math.pi,stop=lambda x,y,n: x<49 or y>878)
right=follow(900,sy,0.0,stop=lambda x,y,n: n>3000)
outer=left[::-1]+right[1:]
paths['outer']=outer
json.dump({k:[[round(a,1),round(b,1)] for a,b in v] for k,v in paths.items()},open('paths.json','w'))
im=cv2.imread('clean.png')
for k,v in paths.items():
    p=np.array(v,np.int32).reshape(-1,1,2); cv2.polylines(im,[p],False,(0,0,255),1)
print(len(left),len(right), right[-1])
cv2.imwrite('paths.jpg',cv2.resize(im,(1254,706)))
def seed_col_x(y,x0,x1):
    row=np.where(m[y,x0:x1]>0.3)[0]; return x0+float(row.mean())
m[:,1623:1630]=0; xa=1610.0
up=follow(xa,650,-math.pi/2,stop=lambda x,y,n: y<200 and x<1480)
dn=follow(xa,650,math.pi/2,stop=lambda x,y,n: y>878 or n>1500)
xb=seed_col_x(680,1180,1200); print('xb',xb)
iu=follow(xb,680,-math.pi/2,stop=lambda x,y,n: n>2000)
idn=follow(xb,680,math.pi/2,stop=lambda x,y,n: n>600)
paths['right']=up[::-1]+dn[1:]
paths['inner']=idn[::-1]+iu[1:]
for k,v in paths.items(): print(k,len(v),v[0],v[-1])
json.dump({k:[[round(a,1),round(b,1)] for a,b in v] for k,v in paths.items()},open('paths.json','w'))
im=cv2.imread('clean.png')
cols=[(0,0,255),(0,255,0),(255,0,255)]
for i,(k,v) in enumerate(paths.items()):
    p=np.array(v,np.int32).reshape(-1,1,2); cv2.polylines(im,[p],False,cols[i],1)
cv2.imwrite('paths.jpg',cv2.resize(im,(1254,706)))
cv2.imwrite('paths_br.png',im[450:941,1100:1672])
