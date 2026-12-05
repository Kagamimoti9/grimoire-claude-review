from pathlib import Path
import numpy as np, trimesh, json, struct
from PIL import Image
from trimesh.visual.texture import TextureVisuals
from trimesh.visual.material import PBRMaterial
D=Path(__file__).resolve().parent.parent; T=D/'textures'; R=D/'references'
F=Image.open(R/'front.png').convert('RGB'); S=Image.open(R/'right.png').convert('RGB'); Q=Image.open(R/'left.png').convert('RGB'); B=Image.open(R/'rear.png').convert('RGB')
def crop(im,rect,name):
 a=im.crop(rect);a.save(T/(name+'.png'));return a
parts={}
def poly(name,pts,n=None,uv=None):
 p=np.array(pts,float); faces=np.array([[0,i,i+1] for i in range(1,len(p)-1)])
 if n is not None and np.dot(np.cross(p[1]-p[0],p[2]-p[0]),n)<0: faces=faces[:,::-1]
 if uv is None:
  e=p[1]-p[0];e/=np.linalg.norm(e);N=np.cross(p[1]-p[0],p[2]-p[0]);N/=np.linalg.norm(N);v=np.cross(N,e);uv=np.c_[p@e,p@v];uv=(uv-uv.min(0))/np.maximum(np.ptp(uv,axis=0),1e-8)
 parts.setdefault(name,[]).append((p,faces,np.array(uv,float)))
def quad(name,p,n=None):poly(name,p,n,[[0,0],[1,0],[1,1],[0,1]])
def box(name,lo,hi,top=None):
 x,y,z=lo;X,Y,Z=hi
 quad(name,[(X,y,z),(x,y,z),(x,Y,z),(X,Y,z)],(0,0,-1));quad(name,[(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],(0,0,1));quad(name,[(x,y,z),(x,y,Z),(x,Y,Z),(x,Y,z)],(-1,0,0));quad(name,[(X,y,Z),(X,y,z),(X,Y,z),(X,Y,Z)],(1,0,0));quad(top or name,[(x,Y,z),(X,Y,z),(X,Y,Z),(x,Y,Z)],(0,1,0));quad(name,[(x,y,Z),(X,y,Z),(X,y,z),(x,y,z)],(0,-1,0))
def slab(name,p,th=.05,edge=None):
 p=np.array(p,float);q=p-[0,th,0];quad(name,p,(0,1,0));quad(edge or name,q,(0,-1,0))
 for i in range(4):
  k=(i+1)%4;d=p[k]-p[i];n=np.cross(d,[0,1,0]);n*=1 if np.dot(n,(p[i]+p[k])/2-p.mean(0))>=0 else -1;quad(edge or name,[q[i],q[k],p[k],p[i]],n)
def longroof(lo,hi,top,eave,zmax,rows):
 fn=lambda zz:top-(top-eave)*abs(zz)/zmax
 for sg in [-1,1]:
  end=sg*zmax;slab('roof_under',[(lo,fn(end),end),(hi,fn(end),end),(hi,top,0),(lo,top,0)],.09,'wood')
  for row in range(rows):
   a=row*zmax/rows;b=min(zmax,(row+1)*zmax/rows+.035);za=sg*a;zb=sg*b
   edges=sorted(set([lo,hi]+[float(v) for v in np.arange(lo-(.20 if row%2 else 0),hi,.42) if lo+.02<v<hi-.02]))
   for u,v in zip(edges,edges[1:]):
    if v-u<.025:continue
    slab('tile',[(u+.004,fn(zb)+.048,zb),(v-.004,fn(zb)+.048,zb),(v-.004,fn(za)+.018,za),(u+.004,fn(za)+.018,za)],.04,'roof_under')
  box('wood',(lo,eave-.085,min(end,end-sg*.10)),(hi,eave-.008,max(end,end-sg*.10)))
  for q in [lo,hi-.05]:slab('wood',[(q,fn(end),end),(q+.05,fn(end),end),(q+.05,top,0),(q,top,0)],.13)
  for k in range(max(2,int((hi-lo)/.42))):
   N=max(2,int((hi-lo)/.42));a=lo+(hi-lo)*k/N;b=lo+(hi-lo)*(k+1)/N
   slab('ridge_tile',[(a+.004,fn(.13)+.07,sg*.13),(b-.004,fn(.13)+.07,sg*.13),(b-.004,top+.075,0),(a+.004,top+.075,0)],.05,'roof_under')
def crossroof(c,half,top,eave,front,back,rows,cols):
 fn=lambda q:top-(top-eave)*q/half
 for sg in [-1,1]:
  slab('roof_under',[(c+sg*half,eave,front),(c+sg*half,eave,back),(c,top,back),(c,top,front)],.09,'wood')
  for row in range(rows):
   a=row*half/rows;b=min(half,(row+1)*half/rows+.024);xa=c+sg*a;xb=c+sg*b
   for k in range(cols):
    za=front+(back-front)*k/cols;zb=front+(back-front)*(k+1)/cols
    slab('tile',[(xb,fn(b)+.047,za+.004),(xb,fn(b)+.047,zb-.004),(xa,fn(a)+.018,zb-.004),(xa,fn(a)+.018,za+.004)],.04,'roof_under')
  slab('wood',[(c+sg*half,eave,front),(c+sg*half,eave,front+.065),(c,top,front+.065),(c,top,front)],.13)
  # red verge tiles (authored tile texture, geometric trim)
  for i in range(rows):
   a=i*half/rows;b=(i+1)*half/rows
   slab('ridge_tile',[(c+sg*b,fn(b)+.085,front-.025),(c+sg*b,fn(b)+.085,front+.10),(c+sg*a,fn(a)+.085,front+.10),(c+sg*a,fn(a)+.085,front-.025)],.06,'roof_under')
  for k in range(cols):
   a=front+(back-front)*k/cols;b=front+(back-front)*(k+1)/cols
   slab('ridge_tile',[(c+sg*.10,fn(.10)+.075,a+.004),(c+sg*.10,fn(.10)+.075,b-.004),(c,top+.095,b-.004),(c,top+.095,a+.004)],.04,'roof_under')
