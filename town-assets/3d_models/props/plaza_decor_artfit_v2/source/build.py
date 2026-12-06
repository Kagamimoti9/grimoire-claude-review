from pathlib import Path
import math, json, io, struct, shutil
import numpy as np, cv2, trimesh
from PIL import Image
from trimesh.visual.material import PBRMaterial
from trimesh.visual.texture import TextureVisuals
D=Path(__file__).resolve().parent.parent
S={'small':'華麗な石造りの円形噴水.png','round':'imagegen.png','wall':'中世風石造りの花咲く噴水.png','memorial':'荘厳な紋章入り石碑.png','sage':'石造りの賢者像と星杖グリモワール.png','banner':'中世幻想風の紋章旗柱ランタン付き.png','star':'星辰の黄金天球儀_monument.png','large':'魔法天球の荘厳な噴水_monument.png'}
A={k:Image.open(D/'references'/f'{k}.png').convert('RGBA') for k in S}
T={};M={}
def tex(k,im,alpha=False):
 im=im.convert('RGBA' if alpha else 'RGB');T[k]=im;im.save(D/'textures'/f'{k}.png');M[k]=PBRMaterial(name=k,baseColorTexture=im,metallicFactor=0,roughnessFactor=.92,doubleSided=alpha,alphaMode='MASK' if alpha else 'OPAQUE',alphaCutoff=.35 if alpha else None);return k
def crop(k,src,b):return tex(k,A[src].crop(b))
# Source-specific crops, in original pixel coordinates. Rectangular wall panels retain full artwork.
crop('stone','memorial',(420,730,650,810));crop('stone_cap','memorial',(400,1230,630,1265));crop('stone_side','memorial',(435,1250,620,1298));crop('gold','star',(551,715,565,765));crop('gold_dark','star',(565,715,572,765));
# Unwrap a clean arc of the original blue-gold outer ring into a straight strip.
a=np.asarray(A['star']);tt=np.linspace(math.radians(66),math.radians(83),128);rr=np.linspace(239,264,32);xx=(560+rr[:,None]*np.cos(tt)[None,:]).astype('float32');yy=(450-rr[:,None]*np.sin(tt)[None,:]).astype('float32');arc=cv2.remap(a,xx,yy,cv2.INTER_NEAREST);tex('blue_ring',Image.fromarray(arc[:,:,:3]));crop('star_panel','star',(468,984,623,1165));crop('star_base','star',(425,1245,680,1312));crop('banner_stone','banner',(450,700,520,850))
for k in ['water','water_ring','waterfall_stream','waterfall_narrow','splash']:
 p=D/'references'/f'{k}.png';tex(k,Image.open(p),k.startswith('waterfall') or k=='splash')
for k,a in A.items():
 b=a.getchannel('A').point(lambda x:255 if x>=32 else 0).getbbox();a.crop(b).save(D/'sprites'/f'{k}.png')
# Primitive builder from the original production pipeline, included locally for reproducibility.
exec((D/'source'/'mesh_helpers.py').read_text())
def merge(*bs):
 b=B()
 for v in bs:b.add(v)
 return b
# Build front-projected, closed relief geometry on a raster grid. UVs refer to one complete original, not one crop per triangle.
def relief(b,key,im,height,width=None,depth=.35,z=0,y=0,curve=.0,side='stone',back=None):
 im=im.convert('RGBA'); a=np.array(im);H,W=a.shape[:2]; width=width or height*W/H
 tex(key,im,True); nx=max(12,round(40*width));ny=max(6,round(40*height)); m=cv2.resize((a[:,:,3]>=128).astype('uint8'),(nx,ny),interpolation=cv2.INTER_AREA)>0;dist=cv2.distanceTransform(m.astype('uint8'),cv2.DIST_L2,5);dist=cv2.copyMakeBorder(dist,1,1,1,1,cv2.BORDER_REPLICATE)
 def v(i,j,front):
  d=float(dist[j:j+2,i:i+2].mean());f=min(1,d/9);return ((i/nx-.5)*width,y+(1-j/ny)*height,z+(-depth/2-curve*f if front else depth/2+curve*.75*f))
 for j in range(ny):
  for i in range(nx):
   if not m[j,i]:continue
   c=[(i,j+1),(i+1,j+1),(i+1,j),(i,j)];p=[v(*q,True) for q in c];q=[v(*t,False) for t in c];uv=[(x/nx,1-k/ny) for x,k in c]
   b.q(key,p,(0,0,-1),uv);b.q(back or side,q,(0,0,1),uv=[((x[0]+width/2)/.38,x[1]/.38) for x in q])
   for di,dj,aa,bb,n in [(0,1,0,1,(0,-1,0)),(1,0,1,2,(1,0,0)),(0,-1,2,3,(0,1,0)),(-1,0,3,0,(-1,0,0))]:
    if 0<=i+di<nx and 0<=j+dj<ny and m[j+dj,i+di]:continue
    w=np.linalg.norm(np.array(p[aa])-p[bb]);b.q(side,[p[aa],p[bb],q[bb],q[aa]],n,[((v[0]+v[2])/.38,v[1]/.38) for v in [p[aa],p[bb],q[bb],q[aa]]])
 return width
# Layered memorial: separate original bands maintain step silhouettes and front projection.
def trim(im):return im.crop(im.getchannel('A').point(lambda x:255 if x>=128 else 0).getbbox())
models={}
a=trim(A['memorial']);w=2.0;h=2.93; # original aspect preserved
# use original y coordinates; front faces of base tiers step forward
b=B();
for i,(lo,hi,d,z) in enumerate([(0,0.715,.42,.10),(.715,.79,.62,.00),(.79,.92,.75,-.04),(.92,1,1.00,-.08)]):
 # top-to-bottom intervals; keep common full width even where transparent
 p=a.crop((0,round(lo*a.height),a.width,round(hi*a.height)));relief(b,'memorial_band_'+str(i),p,h*(hi-lo),w,d,z,h*(1-hi),0)
models['memorial_stele']=b
# Sage: use unwarped frontal art, solid approximate back with rounded depth; base independent.
a=trim(A['sage']);h=3.4;w=h*a.width/a.height;b=B(); split=.716
relief(b,'sage_figure_front',a.crop((0,0,a.width,round(a.height*split))),h*split,w,.13,0,h*(1-split),.23)
relief(b,'sage_base_front',a.crop((0,round(a.height*split),a.width,a.height)),h*(1-split),w,.95,0,0,.0);models['sage_statue']=b
# Banner column and flag/lamp isolated with source alpha. Column geometry is relief, hanging cloth is a thin mesh.
a=trim(A['banner']);h=3.0;w=h*a.width/a.height;b=B();c=B();l=B(); ar=np.array(a); H,W=ar.shape[:2]
# mask parts using original x/y positions relative to crop
X,Y=np.meshgrid(np.arange(W),np.arange(H)); splitx=.54*W
maskflag=(X>splitx)&(Y>.19*H)&(Y<.70*H);masklamp=(X<.24*W)&(Y>.22*H)&(Y<.50*H)
for obj,key,mask,dep,cur in [(b,'banner_pillar_front',~(maskflag|masklamp),.28,.05),(c,'banner_cloth_front',maskflag,.025,0),(l,'banner_lamp_front',masklamp,.12,.015)]:
 ar2=ar.copy();ar2[:,:,3][~mask]=0;relief(obj,key,Image.fromarray(ar2),h,w,dep,0,0,cur,'banner_stone' if obj is b else 'gold_dark')
models['heraldic_banner_pillar']=merge(b,c,l);models['heraldic_banner_base']=b;models['heraldic_banner_cloth']=c;models['heraldic_banner_lamp']=l
# True annular basin. Side panel is continuous per segment, and top caps are independently mapped.
def basin(key,r,h,side,cap,n=16):
 b=B();ring(b,[(r*.97,0,'stone_side'),(r,0.09,cap),(r*.96,.09,side),(r*.96,h-.13,cap),(r,h-.13,cap),(r,h,'stone_cap'),(r-.20,h,'stone_side'),(r-.20,.10,'stone'),(0,.10,'stone'),(0,0,'stone')],n,math.pi/n);return b
def panel_bowl(r,h,side,cap,n=16):
 b=B();ring(b,[(r*.26,0,'stone_side'),(r*.57,h*.22,side),(r*.87,h*.64,'stone_side'),(r,h*.72,cap),(r,h,'stone_cap'),(r*.79,h,'stone_side'),(r*.70,h*.55,'stone'),(0,h*.46,'stone'),(0,0,'stone')],n,math.pi/n);return b
def pillar(r,h,panel):
 b=B();ring(b,[(r*1.35,0,'stone_side'),(r*1.35,.12,'stone_cap'),(r,.12,panel),(r,h-.10,'stone_cap'),(r*1.20,h-.10,'stone_side'),(r*1.20,h,'stone_cap'),(0,h,'stone'),(0,0,'stone')],6,math.pi/6);return b
def fall(b,r,yt,yb,count,w):
 for i in range(count):
  t=2*math.pi*i/count;x,_,z=pt(r,0,t);tan=np.array([math.cos(t),0,math.sin(t)])*w/2;c=np.array([x,0,z]);b.q('waterfall_stream',[c-tan+[0,yb,0],c+tan+[0,yb,0],c+tan+[0,yt,0],c-tan+[0,yt,0]])
def jet(b,y,h):
 # crossed source water planes, actual nozzles are separate effect geometry
 for a in [0,math.pi/2]:
  u=np.array([math.cos(a),0,math.sin(a)])*.13;b.q('waterfall_narrow',[-u+[0,y,0],u+[0,y,0],u+[0,y+h,0],-u+[0,y+h,0]])
def register(n,b,w,f):models.update({n:merge(b,w,f),n+'_body':b,n+'_water':w,n+'_fx':f})
for key,name,r,scale,boxes in [('small','fountain_small_3m',1.5,1,[(450,914,760,1007),(475,465,685,536),(550,622,662,699),(480,858,765,887)]),('round','fountain_round_4m',2.0,1.16,[(458,979,800,1064),(531,444,740,522),(553,617,697,704),(490,918,770,940)])]:
 side,bowlkey,pil,cap=[crop(key+'_'+suffix,key,box) for suffix,box in zip(['side','bowl','pillar','cap'],boxes)]
 b=basin(key,r,.54,side,cap,16);b.add(pillar(.40*scale,.81*scale,pil),(0,.12,0));b.add(panel_bowl(.78*scale,.38*scale,bowlkey,cap),(0,.84*scale,0));w=B();disk(w,r-.21,.43,'water',48);disk(w,.60*scale,1.17*scale,'water_ring',32);f=B();fall(f,.77*scale,1.20*scale,.43,4,.18*scale);jet(f,1.17*scale,.75*scale);register(name,b,w,f)
# wall fountain: front relief upper facade with no water painted into the geometry; water removed only below outlets.
a=trim(A['wall']); ar=np.array(a); H,W=ar.shape[:2]; # keep crest and wall through y~.75; inpaint blue streams and water
rgb=ar[:,:,:3]; mask=((rgb[:,:,2].astype(int)>rgb[:,:,0].astype(int)+18)&(rgb[:,:,1].astype(int)>rgb[:,:,0].astype(int)+8)&(np.indices((H,W))[0]>.48*H)).astype('uint8');mask=cv2.dilate(mask,np.ones((7,7),np.uint8));ar[:,:,:3]=cv2.inpaint(rgb,mask,5,cv2.INPAINT_TELEA)
upper=Image.fromarray(ar).crop((0,0,W,round(H*.73)));b=B();relief(b,'wall_front',upper,2.60,3.65,.42,.38,.63,.06);side=crop('wall_basin_side','wall',(557,856,800,949));cap=crop('wall_basin_cap','wall',(565,815,760,838));b.add(basin('wall',1.16,.66,side,cap,16),(0,0,-.47));w=B();d=B();disk(d,.95,.53,'water',32);w.add(d,(0,0,-.47));f=B();
for x in [-.48,0,.48]:f.q('waterfall_narrow',[(x-.07,.53,-.12),(x+.07,.53,-.12),(x+.07,1.47 if x==0 else 1.30,-.12),(x-.07,1.47 if x==0 else 1.30,-.12)],(0,0,-1))
register('fountain_wall_4m',b,w,f)
# Star monument: solid nested rotating bands, not a flat picture. Pedestal front keeps original artwork.
a=trim(A['star']); b=B(); pedestal_art=a.crop((0,round(a.height*.585),a.width,a.height));relief(b,'star_pedestal_front',pedestal_art,1.38,1.65,.97,0,0,0)
o=B();
# ring with rectangular cross-section and gilded side edges
def band(b,center,r,w,th,rot,k='gold',n=64):
 center=np.array(center);rot=np.array(rot)
 def p(rad,z,t):return center+rot@np.array([rad*math.cos(t),rad*math.sin(t),z])
 for i in range(n):
  t,u=2*math.pi*i/n,2*math.pi*(i+1)/n; a=r-w/2;c=r+w/2;d=th/2
  for j,(rad,z,R,Z,key) in enumerate([(a,-d,c,-d,k),(c,-d,c,d,'gold'),(c,d,a,d,k),(a,d,a,-d,'gold_dark')]):
   b.q(key,[p(rad,z,t),p(rad,z,u),p(R,Z,u),p(R,Z,t)],uv=[(i/6,0),((i+1)/6,0),((i+1)/6,1),(i/6,1)])
def rot(a,b):
 c,s=math.cos(a),math.sin(a);C,S=math.cos(b),math.sin(b);return np.array([[C,0,S],[0,1,0],[-S,0,C]])@np.array([[1,0,0],[0,c,-s],[0,s,c]])
def starshape(b,x,y,z,r):
 for i in range(16):
  a=i*math.pi/8;d=(i+1)*math.pi/8
  def p(a,i):
   rr=(r if i%4==0 else r*.65) if i%2==0 else r*.20;return (x+rr*math.sin(a),y+rr*math.cos(a),z)
  p1,p2=p(a,i),p(d,i+1)
  for dz in [-.075,.075]:b.poly('gold' if i%2==0 else 'gold_dark',[(x,y,z+dz),p1,p2],[(.5,0),(0,1),(1,1)],(0,0,dz))
def armillary(r=.81):
 o=B();o.add(pillar(.18,.33,'gold'),(0,0,0));cy=r+.30
 band(o,(0,cy,0),r,.12,.10,rot(0,0),'blue_ring');band(o,(0,cy,0),r*.85,.09,.07,rot(1.06,.20),'blue_ring');band(o,(0,cy,0),r*.77,.07,.07,rot(.18,1.06));band(o,(0,cy,0),r*.52,.055,.055,rot(.2,-.5));starshape(o,0,cy,0,r*.43);starshape(o,0,cy+r+.18,0,.20);o.box(0,0,cy+r-.01,.09,.09,.24,'gold');return o
# Reset rotational pivot to its mounting base; orbit pieces are volumetric.
o=armillary(.80);models['star_armillary_monument']=merge(b, B());models['star_armillary_monument'].add(o,(0,1.38,0));models['star_armillary_pedestal']=b;models['star_armillary_rotor']=o
# Include the newly drawn large-fountain variant as an additional asset, not a replacement for the accepted v1.
for suffix,box in [('side',(360,1055,540,1132)),('bowl',(489,747,585,791)),('pillar',(540,525,707,660)),('cap',(470,1008,550,1036))]:crop('large_'+suffix,'large',box)
b=basin('large',3,.72,'large_side','large_cap',20);b.add(pillar(.70,1.12,'large_pillar'),(0,.12,0));b.add(panel_bowl(1.48,.44,'large_bowl','large_cap'),(0,1.18,0));b.add(pillar(.48,.76,'large_pillar'),(0,1.48,0));o=armillary(.80);b.add(o,(0,2.24,0));w=B();disk(w,2.78,.60,'water',64);disk(w,1.15,1.56,'water_ring',40);f=B();fall(f,1.44,1.62,.60,6,.28);register('fountain_large_variant_6m',b,w,f)
# Binary GLB exports, explicit nearest filters. Verify embedded image bytes after decoding.
exec((D/'source'/'export_helper.py').read_text())
res={}
for n,b in models.items():
 p=D/'models'/f'{n}.glb';scene=b.scene();
 for mesh in scene.geometry.values():
  mesh.vertices[:,0]*=-1;mesh.invert()
 export(scene,p);s=trimesh.load(p,force='scene',process=False);raw=p.read_bytes();ln=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+ln]);bin0=20+ln+8;checks=[]
 for m in j.get('materials',[]):
  i=m.get('pbrMetallicRoughness',{}).get('baseColorTexture',{}).get('index')
  if i is None:continue
  v=j['bufferViews'][j['images'][j['textures'][i]['source']]['bufferView']];q=bin0+v.get('byteOffset',0);im=Image.open(io.BytesIO(raw[q:q+v['byteLength']]));checks.append(np.array_equal(np.array(im.convert('RGBA')),np.array(T[m['name']].convert('RGBA'))))
 res[n]={'size_m':s.extents.tolist(),'triangles':sum(len(s.geometry[s.graph[node][1]].faces) for node in s.graph.nodes_geometry),'bytes':p.stat().st_size,'texture_match':bool(all(checks)),'nearest':all(j['samplers'][t['sampler']]['magFilter']==9728 for t in j.get('textures',[])),'reloaded':True}
(D/'validation.json').write_text(json.dumps(res,indent=2));print('models',len(res),'texture checks',all(v['texture_match'] for v in res.values()))
