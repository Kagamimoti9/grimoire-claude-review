from pathlib import Path
import math as M, json, struct, random, hashlib
import numpy as np
from PIL import Image, ImageDraw
import trimesh as tr
from trimesh.visual.material import PBRMaterial
from trimesh.visual.texture import TextureVisuals
D=Path(__file__).resolve().parent.parent
rng=np.random.default_rng(93); R=random.Random(93)
for f in ('models','textures','previews'): (D/f).mkdir(exist_ok=True)
MAT={}; IMG={}
def material(n,img,metal=0,emissive=None,alpha=False):
 img=img.convert('RGBA' if alpha else 'RGB'); img.save(D/'textures'/f'{n}.png'); IMG[n]=img
 MAT[n]=PBRMaterial(name=n,baseColorTexture=img,metallicFactor=metal,roughnessFactor=.86 if not metal else .55,emissiveFactor=emissive,doubleSided=alpha,alphaMode='MASK' if alpha else 'OPAQUE',alphaCutoff=.4 if alpha else None)
 return n
def rgb(c):return tuple(int(x) for x in c)
def shade(c,d):return rgb(np.clip(np.array(c)+d,0,255))
def base(n,c,sz=(96,96),noise=5,kind='generic',metal=0,emissive=None):
 w,h=sz; x=np.arange(w)[None,:]; y=np.arange(h)[:,None]; z=rng.integers(-noise,noise+1,(h,w))
 if kind=='wood': z=z+9*np.sin(x*.30+1.7*np.sin(y*.047))+5*np.sin(x*.95+y*.035)+4*np.sin(y*.19+x*.09)
 elif kind=='stone': z=z+4*np.sin(x*.22+y*.37)+5*np.sin(x*.075-y*.17)
 elif kind=='metal': z=z+8*np.sin(x*.10)-5*np.sin(y*.12)
 elif kind=='cloth': z=z+3*np.sin(x*1.6)+3*np.sin(y*1.7)+10*np.sin(x*.07)
 arr=np.clip(np.array(c)[None,None,:]+z[:,:,None],0,255).astype('uint8');im=Image.fromarray(arr);d=ImageDraw.Draw(im)
 if kind=='wood':
  for i in range(95):
   xx=R.randrange(w);yy=R.randrange(h);ll=R.randrange(3,28);d.line([(xx,yy),(xx+R.choice([-1,0,1]),min(h-1,yy+ll))],fill=shade(c,R.choice([-31,-19,14,23])),width=1)
  for i in range(3):
   xx,yy=R.randrange(10,w-10),R.randrange(10,h-10);d.arc((xx-3,yy-9,xx+3,yy+9),0,360,fill=shade(c,-25));d.arc((xx-5,yy-13,xx+5,yy+13),30,310,fill=shade(c,17))
 if kind=='stone':
  for i in range(30):
   xx,yy=R.randrange(w),R.randrange(h);d.line([(xx,yy),(xx+R.randrange(1,5),yy+R.randrange(0,3))],fill=shade(c,R.choice([-14,15])),width=1)
 return material(n,im,metal,emissive)
for n,c,k in [('wood',(167,102,42),'wood'),('woodlight',(205,142,64),'wood'),('wooddark',(103,58,34),'wood'),('woodedge',(224,160,77),'wood'),('sandstone',(203,172,124),'stone'),('sandstone_light',(230,201,155),'stone'),('sandstone_dark',(157,124,91),'stone'),('stone',(151,128,105),'stone'),('stone_light',(183,157,129),'stone'),('stone_dark',(108,88,73),'stone'),('stone_gold',(189,153,92),'stone'),('metal',(53,47,48),'metal'),('gold',(183,135,62),'metal'),('goldlight',(228,184,96),'metal'),('iron',(76,77,83),'metal'),('soil',(79,57,36),'stone'),('paper',(230,207,153),'cloth'),('rope',(190,153,97),'cloth'),('sack',(174,139,89),'cloth'),('bread',(199,124,42),'generic'),('breadlight',(242,180,85),'generic'),('green',(77,126,38),'generic'),('redfruit',(190,42,25),'generic'),('orangefruit',(232,125,26),'generic'),('blueglass',(27,117,177),'metal'),('redglass',(172,44,55),'metal'),('greenglass',(46,154,100),'metal'),('purple',(133,61,171),'metal'),('water',(36,91,109),'generic'),('redcloth',(200,45,40),'cloth'),('orangecloth',(233,112,25),'cloth'),('creamcloth',(237,218,184),'cloth'),('moss',(95,109,49),'generic')]:base(n,c,kind=k,metal=.15 if k=='metal' else 0)
base('lamp_glow',(255,181,66),noise=3,emissive=[1.,.57,.15]); base('lamp_core',(255,221,123),noise=2,emissive=[1.,.85,.38]);
li=Image.new('RGB',(24,48)); ld=ImageDraw.Draw(li)
for yy in range(48):
 for xx in range(24):
  v=max(0,1-((xx-11.5)/12)**2-((yy-24)/27)**2);ld.point((xx,yy),fill=(255,int(130+102*v),int(32+115*v)))
material('lamp_glow',li,emissive=[1.,.57,.15])

# Artfit: direct sampled pixel art patches, not a high-frequency procedural noise overlay.
from artfit_patches import PATCHES
def patch(n):
 w,h,p,d=PATCHES[n];pal=np.array([tuple(bytes.fromhex(x)) for x in p.split()],dtype=np.uint8);return Image.fromarray(pal[np.array([int(c,16) for c in d]).reshape(h,w)])
def recolor(img, mul, delta=0):return Image.fromarray(np.clip(np.asarray(img,dtype=float)*mul+delta,0,255).astype('uint8'))
wp=patch('wood').crop((2,0,14,46));sp=patch('stone');sand=patch('sandstone').crop((0,0,10,5)).resize((32,16),Image.Resampling.NEAREST)
for n,m,delta in [('wood',.84,0),('woodlight',.98,0),('wooddark',.52,0),('woodedge',1.10,5)]:material(n,Image.blend(recolor(wp,m,delta).resize((48,96),Image.Resampling.NEAREST),IMG[n].resize((48,96),Image.Resampling.NEAREST),.28))
for n,m,delta in [('stone',.90,0),('stone_light',1.03,4),('stone_dark',.66,0)]:material(n,Image.blend(recolor(sp,m,delta).resize((48,56),Image.Resampling.NEAREST),IMG[n].resize((48,56),Image.Resampling.NEAREST),.30))
for n,m,delta in [('sandstone',.90,0),('sandstone_light',1.03,0),('sandstone_dark',.69,0)]:material(n,Image.blend(recolor(sand,m,delta).resize((48,48),Image.Resampling.NEAREST),IMG[n].resize((48,48),Image.Resampling.NEAREST),.64))

# Tile, basket, paper textures with pixel-painted detailing.
for i,c in enumerate([(53,68,120),(63,80,139),(73,89,147),(47,57,109),(83,86,126)]):
 im=Image.new('RGB',(40,48),shade(c,-16)); dr=ImageDraw.Draw(im);dr.polygon([(2,1),(37,1),(37,39),(32,45),(6,45),(2,39)],fill=c);dr.line([(3,40),(6,44),(32,44),(36,40)],fill=shade(c,35),width=2);dr.line([(3,3),(3,38)],fill=shade(c,16),width=2);dr.line([(36,3),(36,38)],fill=shade(c,-18),width=2)
 for _ in range(80):
  x,y=R.randrange(5,35),R.randrange(4,39);dr.rectangle((x,y,x+R.randrange(1,4),y+R.randrange(1,3)),fill=shade(c,R.choice([-7,5,10])))
 material('tile'+str(i),im)
im=Image.new('RGB',(96,96),(123,79,35));dr=ImageDraw.Draw(im)
for j in range(16):
 for i in range(12):
  x=i*8+(j%2)*4-4;y=j*6;c=shade((174,120,57),R.randint(-18,17));dr.rectangle((x,y,x+7,y+4),fill=c);dr.line((x,y,x+6,y),fill=shade(c,40));dr.line((x+7,y+1,x+7,y+4),fill=shade(c,-32))
material('basket',im)
for i in range(4):
 im=IMG['paper'].copy();dr=ImageDraw.Draw(im);dr.rectangle((4,3,91,92),outline=(168,129,79),width=2)
 for row in range(4,10):
  yy=row*8;dr.line((13,yy,13+R.randrange(27,66),yy),fill=(131,99,63),width=2)
 if i%2==0:dr.ellipse((70,72,83,85),fill=(139,46,36),outline=(91,36,27),width=2)
 material('notice'+str(i),im)
for n in ('pink','yellow','red','blue','white','mixed_bed'):
 material('flower_'+n,Image.open(D/'reference'/f'{n}.png'),alpha=True)
class B:
 def __init__(self):self.parts={}
 def add(self,mat,v,f,uv):
  v=np.asarray(v,float);f=np.asarray(f,int);uv=np.asarray(uv,float); self.parts.setdefault(mat,[]).append((v,f,uv))
 def quad(self,mat,p,uv=None):self.add(mat,p,[[0,1,2],[0,2,3]],uv if uv is not None else [[0,0],[1,0],[1,1],[0,1]])
 def tri(self,mat,p,uv=None):self.add(mat,p,[[0,1,2]],uv if uv is not None else [[0,0],[1,0],[.5,1]])
 def box(self,mat,c,s,rot=None):
  c=np.array(c); a,b,d=np.array(s)/2; P=np.array([[-a,-b,-d],[a,-b,-d],[a,b,-d],[-a,b,-d],[-a,-b,d],[a,-b,d],[a,b,d],[-a,b,d]])
  if rot is not None:P=P@np.array(rot).T
  P=P+c
  for ix in [[1,0,3,2],[4,5,6,7],[0,4,7,3],[5,1,2,6],[3,7,6,2],[0,1,5,4]]:
   q=P[ix];uv=None
   if mat.startswith('wood') and np.linalg.norm(q[1]-q[0])>np.linalg.norm(q[2]-q[1])*1.35:uv=[[0,0],[0,1],[1,1],[1,0]]
   self.quad(mat,q,uv)
 def beam(self,mat,a,b,w,d=None):
  a=np.array(a,float);b=np.array(b,float);v=b-a;l=np.linalg.norm(v);y=v/l;u=np.array([0,0,1.]);
  if abs(y@u)>.95:u=np.array([1.,0,0]);
  x=np.cross(y,u);x/=np.linalg.norm(x);z=np.cross(x,y);self.box(mat,(a+b)/2,(w,l,d or w),np.stack([x,y,z],axis=1))
 def loft(self,mat,rings,N=24,cap=True,axis=None,phase=0,fold=0):
  # rings = (x,y,z,rx,rz), smooth connected surface; optional irregular longitudinal folds
  V=[];U=[]
  for j,(x,y,z,rx,rz) in enumerate(rings):
   for i in range(N+1):
    t=2*M.pi*i/N+phase;rr=1+fold*(.62*M.sin(t*7+.5*j)+.38*M.cos(t*11-.25*j));V.append([x+rx*M.cos(t)*rr,y,z+rz*M.sin(t)*rr]);U.append([i/N,j/max(1,len(rings)-1)])
  F=[]
  for j in range(len(rings)-1):
   for i in range(N):a=j*(N+1)+i;b=a+N+1;F.extend([[a,b,a+1],[a+1,b,b+1]])
  if cap:
   for j,reverse in [(0,True),(len(rings)-1,False)]:
    x,y,z,*_=rings[j];idx=len(V);V.append([x,y,z]);U.append([.5,.5]);
    for i in range(N):a=j*(N+1)+i;F.append([idx,a,a+1] if reverse else [idx,a+1,a])
  V=np.array(V)
  if axis is not None:
   a,b=map(np.asarray,axis);y=(b-a)/np.linalg.norm(b-a);u=np.array([0,0,1.]);
   if abs(y@u)>.95:u=np.array([1.,0,0]);
   x=np.cross(y,u);x/=np.linalg.norm(x);z=np.cross(x,y);V=V@np.stack([x,y,z])+a
  self.add(mat,V,F,U)
 def rod(self,mat,a,b,r1,r2=None,N=12):
  l=np.linalg.norm(np.array(b)-a); self.loft(mat,[(0,0,0,r1,r1),(0,l,0,r2 or r1,r2 or r1)],N,axis=(a,b))
 def sphere(self,mat,c,sc,N=18,L=12):
  x,y,z=c;rx,ry,rz=sc;rs=[]
  for j in range(L+1):t=-M.pi/2+M.pi*j/L;rs.append((x,y+ry*M.sin(t),z,max(.0005,rx*M.cos(t)),max(.0005,rz*M.cos(t))))
  self.loft(mat,rs,N,True)
 def ring(self,mat,c,ro,ri,depth,axis='y',N=32,start=0,end=2*M.pi):
  c=np.array(c,float);pts=[];f=[];uv=[]
  # polygonal ring with real inner wall
  for i in range(N+1):
   t=start+(end-start)*i/N
   for r,y in [(ro,-depth/2),(ro,depth/2),(ri,depth/2),(ri,-depth/2)]:
    p=np.array([r*M.cos(t),y,r*M.sin(t)])
    if axis=='x':p=p[[1,0,2]]
    elif axis=='z':p=p[[0,2,1]]
    pts.append(p+c);uv.append([i/N,(0 if y<0 else 1)])
  for i in range(N):
   for j in range(4):a=4*i+j;b=4*i+(j+1)%4;f.extend([[a,b,a+4],[b,b+4,a+4]])
  if end-start<2*M.pi-1e-4:f += [[0,3,2],[0,2,1],[4*N,4*N+1,4*N+2],[4*N,4*N+2,4*N+3]]
  self.add(mat,pts,[list(reversed(q)) for q in f] if axis in ('x','z') else f,uv)
 def star(self,mat,c,r,depth=.035,axis='z',points=8):
  x,y,z=c;v=[];f=[];uv=[]
  for side in (-1,1):
   for i in range(points*2):t=M.pi/2+i*M.pi/points; rr=r if i%2==0 else r*.30;v.append([x+rr*M.cos(t),y+rr*M.sin(t),z+side*depth/2]);uv.append([.5+.5*rr/r*M.cos(t),.5+.5*rr/r*M.sin(t)])
   v.append([x,y,z+side*depth/2]);uv.append([.5,.5]);
  N=points*2
  for i in range(N):j=(i+1)%N;f.extend([[N,i,j],[2*N+1,N+1+j,N+1+i],[i,N+1+i,N+1+j],[i,N+1+j,j]])
  self.add(mat,v,[list(reversed(q)) for q in f],uv)
 def export(self,name,expected=None):
  s=tr.Scene()
  for mat,parts in self.parts.items():
   v=[];f=[];uv=[];offset=0
   for a,b,c in parts:v.append(a);f.append(b+offset);uv.append(c);offset+=len(a)
   mesh=tr.Trimesh(np.vstack(v),np.vstack(f),process=False);mesh.visual=TextureVisuals(uv=np.vstack(uv),material=MAT[mat]);s.add_geometry(mesh,node_name=mat,geom_name=mat)
  # All dimensions use real metres, bottom-center anchor, -Z front.
  if name=='sage_statue':
   for mesh in s.geometry.values():mesh.apply_transform(np.diag([-1.,1.,1.,1.]))
  ext=s.extents; b=s.bounds; transform=np.eye(4)
  if expected:
   for i,dim in enumerate(expected):
    if dim:transform[i,i]=dim/ext[i]
  transform[:3,3]=[-(b[0,0]+b[1,0])/2*transform[0,0],-b[0,1]*transform[1,1],-(b[0,2]+b[1,2])/2*transform[2,2]]
  # Bake transformation into each mesh, not just scene root.
  for m in s.geometry.values():m.apply_transform(transform)
  p=D/'models'/f'{name}.glb'; data=tr.exchange.gltf.export_glb(s,include_normals=True)
  h=struct.unpack_from('<III',data,0);jlen,jtyp=struct.unpack_from('<II',data,12);j=json.loads(data[20:20+jlen]);rest=data[20+jlen:];j['samplers']=[{'magFilter':9728,'minFilter':9728,'wrapS':10497,'wrapT':10497}];
  for t in j.get('textures',[]):t['sampler']=0
  for ma in j.get('materials',[]):
   if ma.get('name') in ('lamp_glow','lamp_core'):ma['emissiveFactor']=[1.,.55,.12] if ma['name']=='lamp_glow' else [1.,.86,.38]
  j['asset']['extras']={'unit':'meter','up':'+Y','front':'-Z','purpose':'GRIMOIRE solid prop revision'}
  jj=json.dumps(j,separators=(',',':')).encode();jj+=b' '*((-len(jj))%4);p.write_bytes(struct.pack('<III',h[0],h[1],12+8+len(jj)+len(rest))+struct.pack('<II',len(jj),jtyp)+jj+rest)
  q=tr.load(p,force='scene',process=False);info={'file':p.name,'width_m':round(float(q.extents[0]),4),'height_m':round(float(q.extents[1]),4),'depth_m':round(float(q.extents[2]),4),'min_y':round(float(q.bounds[0,1]),6),'triangles':sum(len(m.faces) for m in q.geometry.values()),'meshes':len(q.geometry),'normals_all':all('NORMAL' in a['attributes'] for m in j['meshes'] for a in m['primitives']),'nearest_all':all(j['samplers'][t['sampler']]['magFilter']==9728 for t in j['textures']),'bytes':p.stat().st_size}; print(name,info,flush=True);return info
# Helpers for props.
def stone_blocks(b,rout,rin,y0,course,rows,N=16,kind='sandstone'):
 for j in range(rows):
  for i in range(N):
   t=2*M.pi*(i+.5*(j%2))/N;start=t+.016;end=t+2*M.pi/N-.016; mat=R.choice([kind,kind,kind+'_light',kind+'_dark']);b.ring(mat,(0,y0+(j+.5)*course,0),rout+(R.random()-.5)*.015,rin,course-.012,N=3,start=start,end=end)
def roof(b,w,dep,y,rise,tiles=True):
 # gable ridge runs X. real sloped decking and overlaid individual tiles, gold/wood trim.
 for s in (-1,1):
  a=np.array([0,y,s*dep/2]);c=np.array([0,y+rise,0]);vec=c-a;ln=np.linalg.norm(vec);axis=vec/ln; normal=np.array([0,abs(axis[2]),s*abs(axis[1])]);
  for xx in np.linspace(-w/2+.05,w/2-.05,max(2,int(w/.12))): b.beam('wooddark',(xx,y,s*dep/2),(xx,y+rise,0),.065,.045)
  # body roof as closed prism + staggered tile rows
  for j in range(max(4,int(ln/.145))):
   nr=max(4,int(ln/.145)); step=ln/nr; rows=max(5,int(w/.15)); tw=w/rows; t=(j+.5)*step
   for i in range(rows+(j%2)):
    l=max(-w/2,-w/2+i*tw-(tw/2 if j%2 else 0));r=min(w/2,l+tw if not(j%2 and i==0) else l+tw/2)
    if j%2 and i>0:r=min(w/2,-w/2+(i+.5)*tw)
    if r-l<.02:continue
    pos=a+axis*t+normal*.032; pos[0]=(l+r)/2
    b.beam('tile'+str(R.randrange(5)),pos-axis*step*.57,pos+axis*step*.57,r-l-.006,.045)
  for xx in [-w/2,w/2]:b.beam('woodedge',(xx,y-.015,s*dep/2+.025*s),(xx,y+rise+.04,0),.105,.085)
  b.beam('woodedge',(-w/2,y-.03,s*dep/2),(w/2,y-.03,s*dep/2),.10,.07)
 b.beam('woodedge',(-w/2-.03,y+rise+.035,0),(w/2+.03,y+rise+.035,0),.12,.12)
 # gable triangular wood panels and braces
 for x in (-w/2+.08,w/2-.08):
  b.tri('wooddark',[(x,y,-dep/2+.05),(x,y+rise-.035,0),(x,y,dep/2-.05)]);b.tri('wooddark',[(x,y,dep/2-.05),(x,y+rise-.035,0),(x,y,-dep/2+.05)])
  b.beam('wood',(x,y,-dep/2+.03),(x,y,dep/2-.03),.07);b.beam('woodedge',(x,y,0),(x,y+rise,0),.075)
def crate(b,c,w,d,h):
 x,y,z=c;b.box('wooddark',(x,y+h/2,z),(w,d*0+h,d))
 for s in (-1,1):
  for i in range(3):b.box('wood',(x,y+(i+.5)*h/3,z+s*d/2),(w-.025,h/3-.012,.032))
  for xx in (-w/2+.035,w/2-.035):b.box('woodlight',(x+xx,y+h/2,z+s*(d/2+.025)),(.07,h,.045))
  for yy in [y+.035,y+h-.035]:b.box('woodedge',(x,yy,z+s*(d/2+.027)),(w,.065,.05))
  for i in range(3):b.box('wood',(x+s*w/2,y+(i+.5)*h/3,z),(.035,h/3-.012,d-.01))
 for i in range(4):b.box('woodlight',(x-w/2+(i+.5)*w/4,y+h,z),(w/4-.008,.035,d))
def basket(b,c,r=.20,h=.22):
 x,y,z=c;b.loft('basket',[(x,y,z,r*.72,r*.72),(x,y+.06,z,r*.86,r*.86),(x,y+h,z,r,r),(x,y+h-.02,z,r*.85,r*.85),(x,y+.03,z,r*.65,r*.65)],24,True);b.ring('woodedge',(x,y+h,z),r*1.04,r*.85,.045,N=24)
def fruit(b,c,r,mat):b.sphere(mat,c,(r,r*.92,r),12,8);b.rod('wooddark',(c[0],c[1]+r*.72,c[2]),(c[0]+.008,c[1]+r*1.12,c[2]),r*.09)
def bread(b,c,angle=0):
 x,y,z=c; # long loaf as 3D shape with scoring
 v=np.array([M.sin(angle)*.13,.25,M.cos(angle)*.13]);a=np.array([x,y,z]);t=a+v;b.rod('bread',a,t,.070,.057,12);b.sphere('bread',tuple(a),(.07,.06,.07),12,8);b.sphere('breadlight',tuple(t),(.057,.055,.057),12,8)
 for f in (.3,.6,.83):p=a+v*f; b.beam('breadlight',p+[-.04,.006,-.045],p+[.035,.035,-.045],.024,.011)
def bottle(b,c,col='blueglass',r=.08):
 x,y,z=c;h=r*2.8;b.loft(col,[(x,y,z,r*.64,r*.64),(x,y+.02,z,r*.88,r*.88),(x,y+h*.33,z,r,r),(x,y+h*.60,z,r*.85,r*.85),(x,y+h*.73,z,r*.34,r*.34),(x,y+h*.94,z,r*.32,r*.32)],18,True);b.ring('goldlight',(x,y+h*.94,z),r*.43,r*.25,r*.12,N=16);b.rod('woodlight',(x,y+h*.91,z),(x,y+h*1.10,z),r*.28)
def crystal(b,c,r,h,col='purple'):
 x,y,z=c;b.loft(col,[(x,y,z,r*.8,r*.8),(x,y+h*.12,z,r,r),(x+.03,y+h*.72,z,r*.75,r*.75),(x+.05,y+h,z,.002,.002)],6)
def barrel(b,c,r=.20,h=.5):
 x,y,z=c;b.loft('wood',[(x,y,z,r*.86,r*.86),(x,y+h*.12,z,r*.92,r*.92),(x,y+h*.5,z,r,r),(x,y+h*.85,z,r*.92,r*.92),(x,y+h,z,r*.86,r*.86)],18)
 for a in [.11,.83]:b.ring('iron',(x,y+h*a,z),r*.96,r*.87,.045,N=24)
 b.ring('woodedge',(x,y+h,z),r*.9,r*.79,.035,N=24)
def sack(b,c,r=.15,h=.31):
 x,y,z=c;b.loft('sack',[(x,y,z,r*.65,r*.6),(x,y+.045,z,r,r*.9),(x,y+h*.45,z,r*.98,r*.9),(x,y+h*.76,z,r*.63,r*.55),(x,y+h*.87,z,r*.22,r*.19),(x,y+h,z,r*.50,r*.32)],18,True,fold=.10);b.ring('rope',(x,y+h*.86,z),r*.29,r*.17,.018,N=16)
def flower_plane(b,c,w,h,mat,ang=0):
 x,y,z=c;dx=M.cos(ang)*w/2;dz=M.sin(ang)*w/2;b.quad(mat,[(x-dx,y,z-dz),(x+dx,y,z+dz),(x+dx,y+h,z+dz),(x-dx,y+h,z-dz)])
infos={}
# two market stalls; canopy is a curved, double-sided 3D shell with visible thickness and individually modeled supports.
def stall(name,orange=False):
 b=B();w=2.62;dep=1.58
 for x in [-1.22,1.22]:
  for z in [-.62,.70]:
   high=2.27 if z<0 else 2.67;b.box('wood',(x,high/2,z),(.14,high,.14));b.box('woodedge',(x,.12,z),(.18,.13,.18));b.box('woodedge',(x,high-.10,z),(.19,.13,.19));
  b.beam('wooddark',(x,1.9,-.62),(x,2.52,.67),.095);b.beam('wood',(x,1.91,.69),(x,2.37,.12),.095)
 for z,y in [(-.66,2.26),(.73,2.67)]:b.beam('woodedge',(-1.4,y,z),(1.4,y,z),.105)
 # bowed striped roof + scalloped valance, front and rear canopy built in strips with thickness
 strips=10
 for i in range(strips):
  x0=-1.43+2.86*i/strips;x1=-1.43+2.86*(i+1)/strips;mat=('orangecloth' if orange else 'redcloth') if i%2==0 else 'creamcloth'
  for j in range(12):
   def pt(x,t,dy=0):return (x,2.28+.43*t+.12*t*t-.055*M.sin(M.pi*t)+dy,-.92+1.7*t)
   t=j/12;u=(j+1)/12;p=[pt(x0,t),pt(x1,t),pt(x1,u),pt(x0,u)];b.quad(mat,p[::-1],[[0,u],[1,u],[1,t],[0,t]]);b.quad(mat,[pt(x1,t,-.024),pt(x0,t,-.024),pt(x0,u,-.024),pt(x1,u,-.024)][::-1],[[0,u],[1,u],[1,t],[0,t]])
   if i==0 or i==strips-1:
    xx=x0 if i==0 else x1;b.quad(mat,[pt(xx,t),pt(xx,u),pt(xx,u,-.024),pt(xx,t,-.024)])
  # Small return slope behind the high rear beam, modelled on both sides.
  y0=2.83;y1=2.60;z0=.78;z1=1.08
  b.quad(mat,[(x0,y0,z0),(x0,y1,z1),(x1,y1,z1),(x1,y0,z0)])
  b.quad(mat,[(x1,y0-.024,z0),(x1,y1-.024,z1),(x0,y1-.024,z1),(x0,y0-.024,z0)])
  b.quad(mat,[(x0,y1,z1),(x0,y1-.024,z1),(x1,y1-.024,z1),(x1,y1,z1)])
  for j in range(6):
   a=x0+(x1-x0)*j/6;c=x0+(x1-x0)*(j+1)/6;ya=2.10-.085*M.sin(M.pi*j/6);yc=2.10-.085*M.sin(M.pi*(j+1)/6);b.quad(mat,[(c,2.28,-.92),(c,yc,-.94),(a,ya,-.94),(a,2.28,-.92)]);b.quad(mat,[(a,2.28,-.895),(a,ya,-.915),(c,yc,-.915),(c,2.28,-.895)]);b.quad(mat,[(a,ya,-.94),(a,ya,-.915),(c,yc,-.915),(c,yc,-.94)])
 # counters with usable interior volume, plank panels and rear display
 for i in range(10):b.box('woodlight' if i%3==0 else 'wood',(-1.16+(i+.5)*.232,.44,-.64),(.224,.68,.09))
 for x in [-1.17,0,1.17]:b.box('woodedge',(x,.43,-.705),(.11,.78,.10))
 for yy in [.09,.79]:b.box('woodedge',(0,yy,-.70),(2.47,.105,.13))
 b.box('woodlight',(0,.88,-.53),(2.55,.13,.55)); b.box('wood',(0,.36,.45),(2.40,.64,.44));b.box('woodlight',(0,.74,.45),(2.43,.10,.55));
 for x in [-1.12,1.12]:b.box('wooddark',(x,.43,.05),(.11,.72,1.20));b.box('woodlight',(x,.84,.05),(.25,.10,1.25))
 for i,x in enumerate([-.8,-.20,.45,.88]):
  if orange:
   bottle(b,(x,.955,-.53),['blueglass','redglass','greenglass','blueglass'][i],.105);crystal(b,(x,.81,.46),.09,.29)
  else:
   if i in (0,3):
    basket(b,(x,.95,-.53),.19,.20)
    for j in range(4):bread(b,(x+(j-1.5)*.065,1.10,-.55),-.9+j*.55)
   else:bottle(b,(x,.955,-.53),['blueglass','redglass','greenglass','blueglass'][i],.079)
 for x,z in [(-1.31,-.52),(1.34,.14)]:
  crate(b,(x,0,z),.43,.40,.38)
  if orange:
   for j in range(3):bottle(b,(x+(j-1)*.11,.41,z),['redglass','greenglass','blueglass'][j],.055)
  else:
   for j in range(3):fruit(b,(x+(j-1)*.11,.47,z),.065,'orangefruit')
 barrel(b,(1.25,0,.72),.24,.68)
 if orange:
  for z in [.19,.48]:sack(b,(1.22,1.35,z),.10,.23);b.rod('rope',(1.22,1.55,z),(1.22,2.45,z),.012)
 else:
  for i in range(6):fruit(b,(-.86+i*.13,.88,.45),.074,'redfruit' if i%2 else 'orangefruit')
 infos[name]=b.export(name,(3.359 if orange else 3.373,3.1,1.90))
stall('rievel_market_stall');stall('rievel_stall_orange',True)
# merchant cart; longitudinal axle along X, open box, both wheels and actual spokes.
b=B();
for x in [-.56,.56]:
 b.box('wooddark',(x,.66,0),(.12,.12,1.5));b.beam('woodedge',(x,.62,-.68),(x*.85,.42,-1.36),.085);b.beam('wood',(x,.61,-.56),(x,.08,-.56),.10);b.beam('wooddark',(x,.16,-.54),(x,.54,-.14),.06)
b.beam('woodedge',(-.48,.42,-1.36),(.48,.42,-1.36),.085);b.rod('iron',(-.82,.48,.20),(.82,.48,.20),.055)
for x in [-.67,.67]:
 b.ring('iron',(x,.48,.20),.48,.425,.09,axis='x',N=40);b.ring('woodedge',(x,.48,.20),.432,.365,.105,axis='x',N=32)
 for j in range(10):t=j*2*M.pi/10;b.beam('woodlight',(x,.48+.065*M.cos(t),.20+.065*M.sin(t)),(x,.48+.38*M.cos(t),.20+.38*M.sin(t)),.055,.065)
 b.rod('wooddark',(x-.08,.48,.20),(x+.08,.48,.20),.12);b.rod('iron',(x-.095,.48,.20),(x+.095,.48,.20),.055)
for i in range(8):b.box('woodlight',(-.56+(i+.5)*1.12/8,.76,.04),(1.12/8-.008,.065,1.40))
for x in [-.58,.58]:
 for j in range(3):b.box('wood',(x,.83+(j+.5)*.13,.04),(.055,.123,1.40))
 for z in [-.63,0,.70]:b.box('woodedge',(x,.99,z),(.085,.44,.08))
 b.box('woodedge',(x,1.24,.04),(.11,.08,1.49))
for z in [-.66,.74]:
 for j in range(3):b.box('wood',(0,.83+(j+.5)*.13,z),(1.15,.123,.055))
 b.box('woodedge',(0,1.24,z),(1.25,.08,.11))
basket(b,(-.27,.8,-.28),.24,.29);basket(b,(.28,.8,.25),.25,.26)
for i in range(5):bread(b,(-.27+(i-2)*.065,1.04,-.28),-.85+.38*i)
for i in range(7):t=i*2*M.pi/7;fruit(b,(.28+.15*M.cos(t),1.10,.25+.15*M.sin(t)),.085,'redfruit')
sack(b,(-.28,.80,.41),.21,.42)
for i in range(6):fruit(b,(.25+(i%2)*.16,.88,-.49+(i//2)*.14),.075,'green' if i%2 else 'orangefruit')
infos['rievel_merchant_cart']=b.export('rievel_merchant_cart',(None,1.65,2.059))
# Well with recessed interior, real stone masonry, separate winding axle and bucket.
b=B();b.ring('sandstone_light',(0,.075,0),.78,.54,.15,N=40);stone_blocks(b,.72,.48,.15,.18,3,14);stone_blocks(b,.79,.47,.69,.17,1,14,'sandstone');b.loft('water',[(0,.22,0,.475,.475),(0,.23,0,.475,.475)],36)
for x in [-.61,.61]:
 b.box('wood',(x,1.42,0),(.15,1.78,.15));b.box('woodedge',(x,.84,0),(.19,.12,.19));b.beam('wood',(x,1.78,0),(x,2.12,-.38),.085);b.beam('wood',(x,1.78,0),(x,2.12,.38),.085)
roof(b,1.79,1.17,2.07,.42)
b.rod('woodlight',(-.72,1.65,0),(.76,1.65,0),.082,N=20)
for j in range(9):b.ring('rope',(-.12+j*.027,1.65,0),.091,.075,.026,axis='x',N=16)
b.rod('rope',(0,1.65,-.085),(0,1.11,-.085),.014);b.rod('iron',(.76,1.65,0),(.86,1.65,0),.035);b.rod('woodedge',(.86,1.65,0),(.86,1.41,0),.04);b.rod('woodlight',(.86,1.41,0),(1.00,1.41,0),.042)
b.loft('wood',[(0,.87,-.085,.115,.115),(0,.94,-.085,.138,.138),(0,1.10,-.085,.145,.145),(0,1.10,-.085,.125,.125),(0,.90,-.085,.095,.095)],20);b.ring('iron',(0,.94,-.085),.14,.12,.035,N=24);b.ring('iron',(0,1.07,-.085),.15,.13,.035,N=24);b.ring('iron',(0,1.10,-.085),.15,.133,.027,N=24)
for j in range(10):t0=M.pi*j/10;t1=M.pi*(j+1)/10;b.rod('iron',(.139*M.cos(t0),1.10+.17*M.sin(t0),-.085),(.139*M.cos(t1),1.10+.17*M.sin(t1),-.085),.013)
b.sphere('goldlight',(0,2.55,0),(.055,.095,.055),12,8);b.rod('gold',(0,2.43,0),(0,2.56,0),.035)
infos['rievel_well_bright']=b.export('rievel_well_bright',(1.836,2.55,None))
# park bench: deep slat seat/back, cast-metal curved supports.
b=B();w=1.55
for i in range(4):b.box('woodlight',(0,.46,-.255+i*.14),(w,.058,.128));b.box('woodedge',(0,.493,-.31+i*.14),(w,.012,.02))
for i in range(3):
 y=.65+i*.125;z=.245+i*.037;b.beam('woodlight',(-w/2,y,z),(w/2,y,z),.112,.065);b.beam('woodedge',(-w/2,y+.046,z-.035),(w/2,y+.046,z-.035),.017,.016)
for x in [-.73,.73]:
 for z in [-.25,.25]:
  b.box('metal',(x,.035,z),(.13,.055,.16));b.beam('metal',(x,.05,z),(x,.43,z*.75),.065);b.beam('gold',(x-.025,.06,z-.02),(x-.025,.43,z*.75-.02),.021)
 b.beam('metal',(x,.44,-.33),(x,.44,.33),.07);b.beam('metal',(x,.44,.22),(x,.97,.36),.065)
 # cast iron scroll side profiles, ring sections fully solid
 pts=[(x,.54,.22),(x,.67,.20),(x,.70,-.03),(x,.69,-.22),(x,.63,-.29),(x,.55,-.29)]
 for a,c in zip(pts,pts[1:]):b.rod('metal',a,c,.037);b.rod('gold',(a[0]-.018,a[1]+.025,a[2]),(c[0]-.018,c[1]+.025,c[2]),.013)
 b.ring('metal',(x,.60,-.25),.084,.045,.06,axis='x',N=24);b.ring('gold',(x-.035,.60,-.25),.070,.053,.022,axis='x',N=24)
 b.ring('gold',(x,.93,.35),.064,.035,.04,axis='x',N=18)
 for z in [-.13,.13]:b.ring('gold',(x,.28,z),.086,.060,.035,axis='x',N=18)
infos['rievel_bench_bright']=b.export('rievel_bench_bright',(1.60,.95,.69))
# Lantern: square ashlar plinth, metalwork, real hexagonal glazing and independent emissive part.
def lamp_body(b,glow=True):
 for y,w,h in [(.06,.75,.12),(.16,.64,.09),(.70,.66,.12),(.80,.76,.12)]:b.box('sandstone_light',(0,y,0),(w,h,w))
 for row in range(3):
  for i in range(2):
   for s in [-1,1]:b.box('sandstone' if i%2 else 'sandstone_light',((i-.5)*.29,.25+row*.15,s*.29),(.278,.139,.08));b.box('sandstone',(s*.29,.25+row*.15,(i-.5)*.29),(.08,.139,.278))
 b.box('sandstone_dark',(0,.40,0),(.51,.56,.51));b.loft('metal',[(0,.86,0,.24,.24),(0,.92,0,.24,.24),(0,.97,0,.18,.18),(0,1.14,0,.095,.095),(0,1.48,0,.062,.062),(0,2.44,0,.054,.054),(0,2.50,0,.12,.12)],24)
 for y,r in [(.89,.245),(.98,.17),(1.28,.105),(1.39,.10),(2.30,.085),(2.45,.105),(2.53,.13)]:b.ring('gold',(0,y,0),r,r*.77,.045,N=24)
 for s in [-1,1]:
  b.rod('metal',(0,2.35,0),(s*.31,2.35,0),.025);b.sphere('goldlight',(s*.32,2.35,0),(.045,.035,.035),12,8);b.ring('gold',(s*.16,2.24,0),.10,.07,.035,axis='z',N=20,start=0,end=M.pi*1.75)
 # hex lantern frame, bulb-like inner light and crown
 for j in range(6):
  t=2*M.pi*j/6;u=2*M.pi*(j+1)/6;P=lambda r,y,t:(r*M.cos(t),y,r*M.sin(t));
  b.beam('gold',P(.155,2.57,t),P(.235,3.06,t),.040);b.beam('metal',P(.155,2.57,t),P(.155,2.57,u),.045);b.beam('goldlight',P(.235,3.06,t),P(.235,3.06,u),.05);b.beam('metal',P(.235,3.06,t),P(.08,3.28,t),.055)
  b.quad('metal',[P(.245,3.07,t),P(.245,3.07,u),P(.085,3.27,u),P(.085,3.27,t)][::-1])
  if glow:b.quad('lamp_glow',[P(.139,2.60,t),P(.139,2.60,u),P(.214,3.035,u),P(.214,3.035,t)][::-1])
 b.loft('metal',[(0,2.53,0,.19,.19),(0,2.57,0,.21,.21),(0,2.62,0,.14,.14)],24);b.ring('gold',(0,2.57,0),.20,.16,.028,N=24);b.sphere('goldlight',(0,3.31,0),(.053,.07,.053),16,10);b.rod('gold',(0,3.23,0),(0,3.36,0),.032)
 if glow:b.loft('lamp_core',[(0,2.63,0,.07,.07),(0,2.80,0,.11,.11),(0,3.00,0,.06,.06)],18)
b=B();lamp_body(b);infos['rievel_street_lamp']=b.export('rievel_street_lamp',(.947,3.4,None))
# Flower bed B+D; container is closed stone geometry, vegetation uses the actual existing flower PNGs.
b=B();w=1.35;d=.70
for y,ww,dd,hh in [(.06,w+.10,d+.10,.12),(.15,w,d,.07)]:b.box('sandstone_light',(0,y,0),(ww,hh,dd))
for s in [-1,1]:
 for i in range(4):b.box('sandstone' if i%2 else 'sandstone_light',(-w/2+(i+.5)*w/4,.31,s*(d/2-.055)),(w/4-.012,.27,.11))
 for i in range(2):b.box('sandstone',(s*(w/2-.055),.31,-d/2+(i+.5)*d/2),(.11,.27,d/2-.01))
 b.box('sandstone_light',(0,.49,s*(d/2-.035)),(w+.10,.12,.14));b.box('sandstone_light',(s*(w/2-.035),.49,0),(.14,.12,d+.10))
b.box('soil',(0,.42,0),(w-.24,.06,d-.20))
for j in range(2):
 for i in range(5):
  x=-.50+i*.25+(j%2)*.035;z=-.12+j*.23;mat='flower_'+['red','yellow','pink','blue','white'][(i+2*j)%5];flower_plane(b,(x,.43,z),.37,.35,mat,0.15*(-1)**i);flower_plane(b,(x,.43,z),.34,.31,mat,M.pi/2+.12*i)
infos['rievel_flower_planter']=b.export('rievel_flower_planter',(1.50,.85,.82))
# Notice board B+C: real wood frame, gable roof, physical back wall, independent papers.
b=B();w=1.82;dep=.52
for x in [-.78,.78]:
 b.box('wood',(x,.88,0),(.135,1.76,.14));b.box('gold',(x,.56,0),(.175,.10,.18));b.sphere('goldlight',(x,.56,-.10),(.033,.033,.016),12,8)
 b.beam('woodedge',(x,.46,0),(x-M.copysign(.23,x),.69,0),.06)
for j in range(6):b.box('wooddark',(0,.72+j*.15,0),(1.48,.145,.09));b.box('wood',(0,.72+j*.15,-.052),(1.46,.141,.018));
for y in [.63,1.61]:b.box('woodedge',(0,y,0),(1.73,.10,.18))
for x in [-.74,.74]:b.box('woodlight',(x,1.12,-.07),(.075,1.01,.06))
for i,(x,y,w0,h0) in enumerate([(-.46,1.33,.28,.35),(-.25,.95,.26,.25),(.04,1.26,.31,.40),(.43,1.38,.26,.26),(.35,.91,.35,.30),(-.52,.91,.16,.18)]):
 b.quad('notice'+str(i%4),[(x-w0/2,y-h0/2,-.085),(x-w0/2,y+h0/2,-.085),(x+w0/2,y+h0/2,-.085),(x+w0/2,y-h0/2,-.085)],[[0,0],[0,1],[1,1],[1,0]]);b.sphere('goldlight',(x,y+h0/2-.025,-.097),(.012,.012,.009),8,6)
roof(b,1.94,.76,1.71,.28);b.star('goldlight',(0,2.03,-.015),.135,.045);b.star('goldlight',(0,2.03,.015),.135,.045)
infos['rievel_notice_board']=b.export('rievel_notice_board',(2.002,2.15,None))
# Monument trim, star and vine relief are solid on both faces.  Rounded arch made of stone voussoirs.
def plinth(b,w,d,height):
 for y,sx,sz,h in [(0,w,d,.14),(.14,w*.95,d*.95,.11),(.25,w*.83,d*.83,height-.41),(height-.16,w*.96,d*.96,.08),(height-.08,w,d,.08)]:
  if h>0:b.box('stone_light' if y in (0,.14,height-.08) else 'stone',(0,y+h/2,0),(sx,h,sz))
 # front/side slab seams and corner posts
 for z in [-d/2-.003,d/2+.003]:
  for x in np.linspace(-w*.35,w*.35,4):b.box('stone_dark',(x,.071,z),(.012,.11,.008))
 for x in [-w/2-.003,w/2+.003]:
  for z in [-d*.21,d*.21]:b.box('stone_dark',(x,.072,z),(.008,.11,.012))
 for x in [-w*.36,w*.36]:
  for z in [-d*.36,d*.36]:
   b.box('stone_light',(x,.25+(height-.42)/2,z),(.12,height-.42,.12));b.box('stone_light',(x,height-.19,z),(.16,.065,.16))
 for z in [-d*.425,d*.425]:b.star('stone_gold',(0,.25+(height-.42)/2,z),.105,.035)
def arch(b,rout,rin,cy,z,depth,mat='stone',N=11):
 for i in range(N):t=M.pi*i/N+.013;u=M.pi*(i+1)/N-.013;b.ring(mat if i%3 else 'stone_light',(0,cy,z),rout,rin,depth,axis='z',N=4,start=t,end=u)
def vine(b,x,y,z,sign=1,length=.30):
 pts=[(x+sign*.13*M.sin(t*M.pi/2),y+length*t,z) for t in np.linspace(0,1,8)]
 for a,c in zip(pts,pts[1:]):b.rod('stone_gold',a,c,.010)
 for i,p in enumerate(pts[1::2]):
  a=np.array(p);v=np.array([sign*.07,.055,0]);b.rod('stone_gold',a,a+v,.018,.003,8);b.rod('stone_gold',a,a+[-sign*.065,.045,0],.016,.002,8)
b=B();plinth(b,2,1,.67);b.box('stone',(0,1.44,0),(1.24,1.55,.46));
# true arched central slab, not silhouette extrusion of sprite
for j in range(22):t=M.pi*j/22;u=M.pi*(j+1)/22;A=(.62*M.cos(t),2.20+.62*M.sin(t));C=(.62*M.cos(u),2.20+.62*M.sin(u));
# create central semicircular solid panel with depth
b.ring('stone',(0,2.20,0),.62,.001,.46,axis='z',N=32,start=0,end=M.pi)
for x in [-.70,.70]:
 b.box('stone_dark',(x,1.43,0),(.27,1.56,.62));b.box('stone_light',(x,.80,0),(.33,.13,.69));b.box('stone_light',(x,2.19,0),(.32,.13,.68));b.box('stone_light',(x,2.07,0),(.29,.10,.63));
 for z in [-.33,.33]:
  b.box('stone',(x,1.44,z),(.15,1.09,.045));vine(b,x,1.00,z+(-.024 if z<0 else .024),1,.90)
arch(b,.84,.60,2.20,0,.64,N=11);arch(b,.62,.57,2.20,-.34,.045,mat='stone_gold',N=16);arch(b,.62,.57,2.20,.34,.045,mat='stone_gold',N=16)
for z in [-.25,.25]:
 b.box('stone_dark',(0,1.42,z),(1.13,1.30,.032));b.box('stone',(0,1.42,z*1.08),(1.05,1.24,.026));
 for x in [-.52,.52]:b.beam('stone_gold',(x,.83,z*1.13),(x,2.05,z*1.13),.025)
 for y in [.82,2.06]:b.beam('stone_gold',(-.52,y,z*1.13),(.52,y,z*1.13),.025)
 # stone heraldic shield with raised metal-toned rim and crown
 zz=z*1.17; sg=-1 if z<0 else 1
 outline=[(-.19,2.02),(.19,2.02),(.17,1.82),(.10,1.73),(0,1.67),(-.10,1.73),(-.17,1.82)]
 for j in range(len(outline)):
  a=outline[j];c=outline[(j+1)%len(outline)];b.rod('stone_gold',(a[0],a[1],zz),(c[0],c[1],zz),.018)
 for j in range(3):
  x=(j-1)*.105;b.rod('stone_gold',(x,2.05,zz),(x,2.13+(.045 if j==1 else 0),zz),.016);b.sphere('stone_gold',(x,2.13+(.045 if j==1 else 0),zz),(.027,.025,.019),10,8)
 b.beam('stone_gold',(-.14,2.05,zz),(.14,2.05,zz),.035,.025)
 b.star('stone_gold',(0,1.84,zz+sg*.015),.115,.028);vine(b,-.24,1.63,z*1.17,-1,.34);vine(b,.24,1.63,z*1.17,1,.34);vine(b,-.08,.87,z*1.17,-1,.19);vine(b,.08,.87,z*1.17,1,.19)
 b.star('stone_gold',(0,2.54,z*1.32),.09,.03)
b.box('stone_light',(0,2.97,0),(.28,.10,.70));b.box('stone_gold',(0,2.85,-.34),(.17,.13,.04));b.star('stone_light',(0,2.85,-.37),.06,.022)
infos['memorial_stele']=b.export('memorial_stele',(2,2.93,1))
# Sage sculpted in the round: solid folded cloak, head, face, hair, beard, arms, open book, staff.
b=B();plinth(b,1.56,.95,.68)
# robe floor-length, asymmetric elliptical folds with substantial back.
b.loft('stone',[(0,.66,.01,.47,.33),(0,.76,.015,.49,.34),(-.025,1.02,.03,.43,.30),(-.035,1.30,.045,.36,.27),(-.015,1.57,.035,.30,.22),(.015,1.81,.035,.27,.22),(.02,2.03,.04,.32,.22),(.025,2.19,.035,.35,.23),(.02,2.31,.03,.27,.20)],64,fold=.15)
# cape mantle drapes over shoulders and upper back; separate curved folded surface in full circumference
b.loft('stone_dark',[(0,1.36,.09,.46,.33),(-.015,1.64,.09,.42,.31),(.00,1.94,.09,.39,.29),(.025,2.20,.065,.42,.30),(.025,2.36,.045,.34,.23),(.025,2.43,.02,.22,.18)],64,fold=.24)
# front robe sculpt, long 3D ridge folds alternating lighter and shadow
for i in range(9):
 t=M.pi+(.18+i*(M.pi-.36)/8);rs=[]
 for j,(y,rx,rz) in enumerate([(.73,.46,.32),(1.00,.40,.29),(1.32,.36,.27),(1.57,.31,.24),(1.84,.27,.23)]):
  x=rx*M.cos(t+.10*M.sin(j*.9));z=rz*M.sin(t+.10*M.sin(j*.9));rs.append((x,y,z,.035+.01*(4-j),.035+.006*(4-j)))
 b.loft('stone_light' if i%3==0 else 'stone',rs,12)
# back pleats follow cape volume, no flat rear.
for i in range(9):
 t=.18+i*(M.pi-.36)/8;rs=[]
 for j,(y,rx,rz) in enumerate([(1.39,.43,.34),(1.67,.41,.32),(1.95,.37,.31),(2.19,.39,.29),(2.38,.30,.24)]):
  x=rx*M.cos(t+.05*M.sin(j));z=.09+rz*M.sin(t+.05*M.sin(j));rs.append((x,y,z,.028,.033))
 # rear pleats are sculpted into the connected cape loft above; no external ribs.
 pass
# mantle collar and cloak clasp, decorated stole.
b.loft('stone_light',[(.02,2.14,.005,.38,.25),(.02,2.27,.025,.40,.27),(.025,2.40,.025,.28,.20),(.025,2.48,.02,.18,.16)],48,fold=.10)
b.sphere('stone_gold',(.025,2.27,-.273),(.082,.082,.028),20,12);b.star('stone_light',(.025,2.27,-.305),.052,.018)
for s in [-1,1]:
 b.beam('stone_gold',(s*.09,2.20,-.259),(s*.18,1.85,-.245),.035,.018);b.beam('stone_gold',(s*.18,1.85,-.245),(s*.12,1.56,-.266),.034,.018)
# neck, head, visible facial anatomy. Back skull and hair fully volumetric.
b.rod('stone',(.028,2.39,0),(.028,2.56,0),.115,.10,20)
b.sphere('stone_light',(.035,2.64,-.013),(.174,.225,.157),28,20)
b.sphere('stone',(.035,2.72,.039),(.182,.165,.154),28,16)
for s in [-1,1]:
 x=.035+s*.159;b.sphere('stone',(x,2.64,-.005),(.044,.070,.036),14,10);b.sphere('stone_dark',(x+s*.018,2.65,-.03),(.017,.041,.017),12,8)
 b.sphere('stone_dark',(.035+s*.058,2.67,-.158),(.036,.016,.016),14,8);b.beam('stone_light',(.035+s*.026,2.70,-.158),(.035+s*.094,2.71,-.151),.023,.022)
 b.sphere('stone_light',(.035+s*.084,2.60,-.135),(.054,.043,.037),16,10)
b.loft('stone_light',[(.035,2.565,-.166,.026,.025),(.035,2.60,-.19,.040,.045),(.035,2.65,-.154,.021,.029),(.035,2.69,-.144,.016,.020)],16)
# swept sculpted hair, beard strands and moustache.
for j in range(12):
 t=M.pi*.05+j*M.pi*.9/11; x=.035+.145*M.cos(t); z=.035+.13*M.sin(t);b.loft('stone',[(x,2.66,z,.033,.036),(x*.9+.01,2.76,z*.88,.040,.041),(.035+.09*M.cos(t),2.83,.02+.08*M.sin(t),.036,.036),(.035+.04*M.cos(t),2.865,.03,.008,.008)],12)
for i in range(9):
 x=.035+(i-4)*.026; l=.17-.013*abs(i-4);b.loft('stone_light' if i%3==0 else 'stone',[(x,2.42-l*.32,-.17,.012,.013),(x*.97+.003,2.46,-.196,.028,.034),(x,2.54,-.18,.037,.038),(x,2.60,-.143,.026,.026)],14,fold=.08)
for s in [-1,1]:b.rod('stone_light',(.035,2.58,-.193),(.035+s*.09,2.55,-.163),.025,.012,14)
# sleeves articulated in depth; left staff hand, right book hand.
for a,c,rad in [((-.29,2.20,.01),(-.43,1.98,-.025),.15),((-.43,1.98,-.025),(-.46,2.13,-.22),.13),((.31,2.18,.015),(.42,1.97,-.04),.15),((.42,1.97,-.04),(.45,2.10,-.27),.12)]:
 l=np.linalg.norm(np.array(c)-a);b.loft('stone',[(0,0,0,rad,rad),(0,l*.5,0,rad*1.05,rad*.93),(0,l,0,rad*.72,rad*.72)],24,axis=(a,c),fold=.12)
for x,y,z in [(-.46,2.15,-.25),(.45,2.12,-.30)]:
 b.sphere('stone_light',(x,y,z),(.082,.094,.075),18,12)
 for i in range(4):b.rod('stone',(x-.058+i*.033,y-.04,z-.055),(x-.058+i*.033,y+.032,z-.06),.014,.013,10)
# staff, gold-stone armillary top, thick ring with separate cross and star
b.rod('stone_gold',(-.49,.71,-.23),(-.49,3.02,-.23),.034,.032,18)
for y in [.80,1.27,2.23,2.68,2.97]:b.ring('stone_light',(-.49,y,-.23),.052,.030,.050,N=20)
b.ring('stone_gold',(-.49,3.06,-.23),.20,.155,.052,axis='z',N=32);b.ring('stone_light',(-.49,3.06,-.23),.166,.143,.034,axis='x',N=32);b.star('stone_gold',(-.49,3.06,-.27),.15,.035);b.star('stone_light',(-.49,3.30,-.23),.072,.035)
# open book with two physical page blocks and covers, facing forward at slight tilt
for s in [-1,1]:
 x=.45+s*.108; z=-.36+abs(s)*.022;y=2.14; ang=s*.24;rot=np.array([[M.cos(ang),0,M.sin(ang)],[0,1,0],[-M.sin(ang),0,M.cos(ang)]])
 b.box('stone_dark',(x,y,z),(.21,.28,.062),rot);b.box('stone_light',(x,y+.018,z-.022),(.192,.253,.030),rot);b.star('stone_gold',(x,y,z-.048),.058,.016)
 for j in range(5):b.box('stone',(x,y-.080+j*.033,z-.044),(.105,.008,.008),rot)
b.rod('stone_gold',(.45,1.99,-.37),(.45,2.31,-.37),.025)
infos['sage_statue']=b.export('sage_statue',(1.56,3.40,.95))
(D/'validation.json').write_text(json.dumps(infos,indent=2,ensure_ascii=False))
