# Removes the baked-in HUD labels from blueprint-original.webp -> blueprint.webp (run from a scratch dir, needs opencv-python + numpy).
import numpy as np, cv2, json
im=cv2.imread('../images/4.webp'); H,W=im.shape[:2]
f=im.astype(np.float32)
U=[[1101,108,1140,1263,86],[274,197,283,384,193],[1523,274,1533,1646,270],[895,376,895,1008,371],[1200,387,1204,1324,381],[217,394,227,331,388],[641,396,678,781,417],[1481,480,1491,1603,476],[850,515,858,974,511],[227,583,236,343,579],[842,693,872,983,675],[197,795,207,330,788]]
rects=[];thin=np.zeros((H,W),np.uint8);allm=np.zeros((H,W),np.uint8)
for nx,ny,x0,x1,uy in U:
    r=(x0-5,uy-23,x1+6,uy+5); rects.append(r)
    cv2.rectangle(allm,r[:2],r[2:],255,-1)
    cv2.line(thin,(nx,ny),(x0,uy),255,6)
    cv2.circle(thin,(nx,ny),12,255,-1)
allm|=thin
out=f.copy()
for (x0,y0,x1,y1) in rects:
    w,h=x1-x0,y1-y0; best=None
    for dy in list(range(-70,-25,3))+list(range(28,72,3)):
        for dx in (-20,0,20):
            sx,sy=x0+dx,y0+dy
            if sy<0 or sy+h>H or sx<0 or sx+w>W: continue
            if allm[sy:sy+h,sx:sx+w].any(): continue
            # border match: ring 3px around target vs around source
            def ring(a,X,Y):
                return np.concatenate([a[Y-3:Y,X:X+w].reshape(-1,3),a[Y+h:Y+h+3,X:X+w].reshape(-1,3),a[Y:Y+h,X-3:X].reshape(-1,3),a[Y:Y+h,X+w:X+w+3].reshape(-1,3)])
            try: d=np.abs(ring(f,x0,y0).mean(0)-ring(f,sx,sy).mean(0)).sum()+0.3*abs(f[y0:y1,x0:x1].mean()-0)
            except: continue
            # prefer dim sources (label sits on mostly dark bg)
            d+=0.5*f[sy:sy+h,sx:sx+w].mean()
            if best is None or d<best[0]: best=(d,sx,sy)
    _,sx,sy=best
    patch=f[sy:sy+h,sx:sx+w]
    a=np.ones((h,w),np.float32); fe=4
    for i in range(fe):
        v=(i+1)/(fe+1); a[i,:]=np.minimum(a[i,:],v);a[-1-i,:]=np.minimum(a[-1-i,:],v);a[:,i]=np.minimum(a[:,i],v);a[:,-1-i]=np.minimum(a[:,-1-i],v)
    out[y0:y1,x0:x1]=out[y0:y1,x0:x1]*(1-a[...,None])+patch*a[...,None]
out=np.clip(out,0,255).astype(np.uint8)
thin2=cv2.bitwise_and(thin,cv2.bitwise_not(np.zeros_like(thin)))
out=cv2.inpaint(out,thin,4,cv2.INPAINT_TELEA)
cv2.imwrite('clean.png',out)
crops=[]
for nx,ny,x0,x1,uy in U:
    a=im[max(0,ny-60):ny+40, max(0,nx-30):nx+230]; b=out[max(0,ny-60):ny+40, max(0,nx-30):nx+230]
    t=np.zeros((100,260*2+4,3),np.uint8); t[:a.shape[0],:a.shape[1]]=a; t[:b.shape[0],264:264+b.shape[1]]=b; crops.append(t)
cv2.imwrite('crops2.png',cv2.resize(np.vstack(crops),None,fx=1.4,fy=1.4))
# kill leftover blue tint near nodes
o=out.astype(int)
yy,xx=np.mgrid[0:H,0:W]
for nx,ny,*_ in U:
    m=(xx-nx)**2+(yy-ny)**2<20**2
    b,g,r=o[...,0],o[...,1],o[...,2]
    lim=np.minimum(b, r+40)
    o[...,0]=np.where(m,lim,b)
out=np.clip(o,0,255).astype(np.uint8)
cv2.imwrite('clean.png',out)
cv2.imwrite('clean.webp',out,[cv2.IMWRITE_WEBP_QUALITY,95])
