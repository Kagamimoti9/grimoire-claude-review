from pathlib import Path
import numpy as np, trimesh, math, struct,json,io,cv2
from PIL import Image
from trimesh.visual.texture import TextureVisuals
from trimesh.visual.material import PBRMaterial
D=Path(__file__).resolve().parent.parent
A=Image.open(D/'references/fountain_parts.png').convert('RGBA')
H=Image.open(D/'references/highres_stone_reference.png').convert('RGBA')
P=Image.open(D/'references/highres_plain_stone_reference.png').convert('RGBA')
T={};M={}
def tex(k,im,alpha=False):
 a=im.convert('RGBA' if alpha else 'RGB');T[k]=a;a.save(D/'textures'/f'{k}.png');M[k]=PBRMaterial(name=k,baseColorTexture=a,metallicFactor=0,roughnessFactor=.88,alphaMode='BLEND' if alpha else 'OPAQUE',doubleSided=alpha,emissiveFactor=[.04,.12,.18] if k.startswith('water') or k=='crystal' else [0,0,0]);return k
def crop(k,src,box):return tex(k,src.crop(box))
# All visible decorative art is cropped from the approved fountain or high resolution plaza revision.
crop('stone',P,(420,730,650,810));crop('cap',H,(400,1001,540,1035));crop('cap_top',P,(440,740,625,798));crop('inner_wall',A,(823,114,902,158));crop('wall',A,(729,307,790,371));crop('wall_moss',A,(918,308,984,371));crop('emblem',A,(1278,322,1328,390));crop('pillar',A,(1100,553,1134,607));crop('bowl_side',H,(490,810,552,861));crop('bowl_trim',H,(502,744,590,774));crop('floor',A,(780,470,919,532));crop('water',A,(125,817,313,931));crop('water_ring',A,(485,868,640,917));# extract a cross-section of the clean brass stem, repeat longitudinally without alternating bands
gold_line=np.asarray(H.crop((609,425,643,429)).convert('RGB')).mean(axis=0).astype('uint8');tex('gold',Image.fromarray(np.repeat(gold_line[None,:,:],64,axis=0)));dark_line=np.asarray(H.crop((608,426,620,430)).convert('RGB')).mean(axis=0).astype('uint8');tex('gold_dark',Image.fromarray(np.repeat(dark_line[None,:,:],64,axis=0)));
crop('crystal',A,(1276,133,1341,221));
# Rectify the original capstone from its perspective painting for the horizontal rim.
source=np.asarray(H.convert('RGB'));pts=np.float32([[439,996],[488,999],[472,1021],[419,1018]]);dst=np.float32([[0,0],[127,0],[127,63],[0,63]]);tex('rim_top',Image.fromarray(cv2.warpPerspective(source,cv2.getPerspectiveTransform(pts,dst),(128,64),flags=cv2.INTER_NEAREST)));
# V3: project corresponding top and vertical faces of ONE source capstone, with the same U endpoints.
N=Image.open(D/'references/approved_v3.png').convert('RGB')
def rect(k,pts,w,h):
 src=np.asarray(N); dst=np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]])
 return tex(k,Image.fromarray(cv2.warpPerspective(src,cv2.getPerspectiveTransform(np.float32(pts),dst),(w,h),flags=cv2.INTER_NEAREST)))
rect('rim_top',[(562,977),(615,977),(619,997),(557,997)],64,32)
rect('cap',[(557,999),(619,999),(619,1019),(557,1019)],64,24)
# Single joint at the shared U boundary, avoiding duplicated dark outlines and bright slivers.
for k in ('rim_top','cap'):
 a=np.array(T[k]);a[:,0]=(a[:,2].astype(float)*.57).astype('uint8');a[:,1]=(a[:,2].astype(float)*.82).astype('uint8');tex(k,Image.fromarray(a))
crop('wall',N,(414,1025,835,1119));crop('wall_moss',N,(414,1025,835,1119))
rect('bottom_trim',[(565,1122),(624,1122),(624,1151),(565,1151)],64,32)
crop('stone',P,(420,730,650,810));crop('cap_top',N,(576,979,603,994))
crop('emblem',N,(327,1018,378,1106));crop('pillar',N,(594,839,650,892))
# Lower bowl curvature is represented by two strips of the same clean front-facing stone.
rect('bowl_continuous',[(570,781),(629,781),(625,808),(577,808)],64,32)
crop('bowl_trim',N,(580,813,618,829));rect('inner_wall',[(190,783),(308,746),(308,771),(190,812)],128,32)
# Preserve the source's saturated blue water, with no baked-in waterfall.
crop('water',A,(125,817,313,931));crop('water_ring',A,(485,868,640,917))
# Gold strips are deliberately sampled from a straight gold axis rather than a curved ring crop.
for k in ['waterfall_narrow','waterfall_stream','waterfall_medium','splash']:
 tex(k,Image.open(D/'sprites'/f'{k}.png'),True)
exec((D/'source'/'mesh.py').read_text())
def merge(*args):
 b=B()
 for a in args:b.add(a)
 return b
# Polygon profiles preserve original octagonal silhouette. Segment UV uses a fixed material-space width.
def profile(b,prof,n=8,phase=math.pi/8,sub=1):
 def p(r,y,i):
  f=i/sub;j=math.floor(f);a=f-j;return tuple(np.array(pt(r,y,phase+j*2*math.pi/n))*(1-a)+np.array(pt(r,y,phase+(j+1)*2*math.pi/n))*a)
 for i in range(n*sub):
  for j,(r,y,k) in enumerate(prof):
   R,Y,_=prof[(j+1)%len(prof)];pts=[p(r,y,i),p(r,y,i+1),p(R,Y,i+1),p(R,Y,i)];rad=np.array(p(1,0,i+.5));normal=rad*(Y-y)-np.array([0,R-r,0]);key=k
   if key in ('wall','wall_moss'):
    # Whole source masonry panel spans one octagonal face, not each subdivision.
    u0=(i%sub)/sub;u1=u0+1/sub;uv=[(u0,0),(u1,0),(u1,1),(u0,1)]
   elif key=='inner_wall':
    u0=(i%sub)/sub;u1=u0+1/sub;uv=[(u0,.984),(u1,.984),(u1,.016),(u0,.016)]
   elif key in ('rim_top','cap'):
    # Outer edge of upper face corresponds to upper edge of vertical cap.
    v=.5/T[key].height;uv=[(0,v),(1,v),(1,1-v),(0,1-v)]
   elif key=='bowl_continuous':
    # Preserve a continuous image across the two curved bands (bottom to top).
    vv=(0,.48) if j==2 else (.48,1);uv=[(0,vv[0]),(1,vv[0]),(1,vv[1]),(0,vv[1])]
   elif abs(Y-y)<1e-6:
    uv=[(v[0]/.45,v[2]/.45) for v in pts]
   else:uv=[(0,0),(1,0),(1,1),(0,1)]
   b.q(key,pts,normal,uv)
def basin():
 b=B();profile(b,[(2.87,0,'bottom_trim'),(2.90,.10,'stone'),(2.78,.10,'wall'),(2.78,.65,'cap_top'),(2.92,.65,'cap'),(2.92,.80,'rim_top'),(2.49,.80,'inner_wall'),(2.49,.12,'floor'),(0,.12,'stone'),(0,0,'stone')],8,sub=6)
 # Each pier has distinct stepped base and cornice, full emblem as one front surface.
 for j in range(8):
  t=math.pi/8+j*math.pi/4;p=B()
  p.box(0,0,0,.57,.53,.13,'stone','cap_top');p.box(0,0,.13,.51,.46,.09,'stone','cap_top');p.box(0,0,.22,.41,.42,.48,'stone','cap_top','emblem');p.box(0,0,.70,.51,.47,.08,'stone','cap_top');p.box(0,0,.78,.58,.54,.12,'stone','cap_top');p.box(0,0,.90,.30,.29,.10,'stone','cap_top');b.add(p,pt(2.79,0,t),-t)
 return b
# Bowls are solid deep carved profiles with independent inner well, not floating flat rings.
def bowl(r,h,n):
 b=B();profile(b,[(r*.31,0,'stone'),(r*.48,.12*h,'cap'),(r*.67,.24*h,'bowl_continuous'),(r*.90,.60*h,'bowl_continuous'),(r*.96,.73*h,'bowl_trim'),(r,h*.73,'cap'),(r,h,'rim_top'),(r*.79,h,'inner_wall'),(r*.74,h*.54,'stone'),(r*.32,h*.40,'floor'),(0,h*.40,'stone'),(0,0,'stone')],n,math.pi/n)
 for j in range(4):
  t=j*math.pi/2;p=B();p.box(0,0,h*.62,.27 if r>1 else .23,.10,h*.29,'stone','cap_top','emblem');b.add(p,pt(r*.96,0,t),-t)
 return b
def col(r,h):
 b=B();profile(b,[(r*1.38,0,'stone'),(r*1.38,.10,'cap_top'),(r*1.16,.10,'cap'),(r*1.16,.18,'cap_top'),(r,.21,'pillar'),(r,h-.14,'cap_top'),(r*1.15,h-.14,'cap'),(r*1.15,h,'cap_top'),(0,h,'stone'),(0,0,'stone')],8);return b
base=basin();midcol=col(.42,1.00);midbowl=bowl(1.47,.48,24);uppercol=col(.32,.64);upperbowl=bowl(.91,.38,20)
stone=B();stone.add(base);stone.add(midcol,(0,.12,0));stone.add(midbowl,(0,1.12,0));stone.add(uppercol,(0,1.36,0));stone.add(upperbowl,(0,2.0,0))
# Metal band with actual broad faces and beveled edges. UV continuously follows ring circumference.
def rot(x,y,z=0):
 c,s=math.cos(x),math.sin(x);a,b=math.cos(y),math.sin(y);u,v=math.cos(z),math.sin(z)
 return np.array([[u,-v,0],[v,u,0],[0,0,1]])@np.array([[a,0,b],[0,1,0],[-b,0,a]])@np.array([[1,0,0],[0,c,-s],[0,s,c]])
def band(b,cy,r,w,d,R):
 center=np.array([0,cy,0]);n=64
 # clockwise profile in radial-depth plane, normal via explicit surface direction
 sec=[(-w/2+d*.20,-d/2), (w/2-d*.20,-d/2), (w/2,-d*.25),(w/2,d*.25),(w/2-d*.20,d/2),(-w/2+d*.20,d/2),(-w/2,d*.25),(-w/2,-d*.25)]
 def p(t,a,z):return center+R@np.array([(r+a)*math.cos(t),(r+a)*math.sin(t),z])
 for i in range(n):
  t,u=2*math.pi*i/n,2*math.pi*(i+1)/n
  for j,(a,z) in enumerate(sec):
   aa,zz=sec[(j+1)%len(sec)];normal=R@np.array([(zz-z)*math.cos((t+u)/2),(zz-z)*math.sin((t+u)/2),-(aa-a)]);key='gold_dark' if j in [2,6] else 'gold';b.q(key,[p(t,a,z),p(u,a,z),p(u,aa,zz),p(t,aa,zz)],normal,[(0,i/8),(0,(i+1)/8),(1,(i+1)/8),(1,i/8)])
orn=B();profile(orn,[(.35,0,'gold_dark'),(.35,.10,'gold'),(.29,.17,'gold'),(.22,.20,'gold_dark'),(.12,.32,'gold'),(.10,.40,'gold'),(0,.40,'gold'),(0,0,'gold')],16,0)
cy=1.04;band(orn,cy,.72,.14,.095,rot(.05,.32));band(orn,cy,.68,.125,.08,rot(.96,.45,.72));band(orn,cy,.64,.055,.055,rot(.24,-.95,-.30))
# Crystal: correct triangular UV sampled from the diamond, with separate solid faces and no adjacent gold.
# Original pixel points in cropped crystal: top(31,6), left(3,44), center(31,44), right(61,44), bottom(31,84).
def uv(x,y):return (x/65,1-y/88)
q=[(-.28,cy,0),(0,cy,-.23),(.28,cy,0),(0,cy,.23)]
for i in range(4):
 a,b=q[i],q[(i+1)%4];left=i in (0,3);edge=uv(4 if left else 60,44);center=uv(31,44);ua,ub=(edge,center) if i%2==0 else (center,edge);normal=(np.asarray(a)+b)/2-[0,cy,0]
 orn.poly('crystal',[(0,cy+.49,0),a,b],[uv(31,6),ua,ub],normal);orn.poly('crystal',[(0,cy-.49,0),b,a],[uv(31,84),ub,ua],normal)
# Solid eight-point crown, two shaded faces with actual thickness.
def star(b,y,r):
 points=[]
 for j in range(16):
  a=j*math.pi/8;rr=(r if j%4==0 else r*.66) if j%2==0 else r*.23;points.append(np.array([rr*math.sin(a),y+rr*math.cos(a),0]))
 for j,p in enumerate(points):
  q=points[(j+1)%16]
  for z in [-.075,.075]:b.poly('gold' if j%2==0 else 'gold_dark',[(0,y,z),p,q],[(.5,.5),(0,0),(1,0)],(0,0,z))
  # two ridged triangles meet at outer edge; no flat back image
orn.box(0,0,1.76,.095,.095,.21,'gold');star(orn,2.03,.30)
orn_y=2.28
body=B();body.add(stone);body.add(orn,(0,orn_y,0))
water=B();disk(water,2.48,.63,'water',8,math.pi/8);disk(water,1.47*.78,1.54,'water',40);disk(water,.91*.78,2.34,'water_ring',32)
fx=B()
for radius,ytop,ybottom,count,width,k in [(1.46,1.60,.63,8,.40,'waterfall_medium'),(.90,2.38,1.54,6,.31,'waterfall_narrow')]:
 for j in range(count):
  t=2*math.pi*j/count+math.pi/8;rad=np.array([math.sin(t),0,-math.cos(t)]);tan=np.array([math.cos(t),0,math.sin(t)])*width/2
  # bend the water ribbon outward at impact; V progresses continuously over 4 segments.
  for i in range(4):
   a=i/4;b=(i+1)/4
   def p(f,sgn):return rad*(radius+.10*(1-f)**2)+tan*sgn+[0,ybottom+(ytop-ybottom)*f,0]
   fx.q(k,[p(a,-1),p(a,1),p(b,1),p(b,-1)],rad,[(0,a),(1,a),(1,b),(0,b)])
  x,_,z=rad*(radius+.10);s=width*.75;y=ybottom+.012;fx.q('splash',[(x-s,y,z-s),(x+s,y,z-s),(x+s,y,z+s),(x-s,y,z+s)],(0,1,0))
complete=merge(body,water,fx)
models={'fountain_assembled_v3':complete,'fountain_body_v3':body,'fountain_stone_v3':stone,'fountain_basin_octagon':base,'fountain_middle_bowl':midbowl,'fountain_upper_bowl':upperbowl,'fountain_middle_column':midcol,'fountain_upper_column':uppercol,'fountain_armillary':orn,'fountain_water_surfaces':water,'fountain_waterfalls_fx':fx}
exec((D/'source'/'export.py').read_text())
for name,b in models.items():export(b.scene(),D/'models'/f'{name}.glb')
export(body.scene(True),D/'models/fountain_geometry_v3.glb')
results={}
for f in sorted((D/'models').glob('*.glb')):
 s=trimesh.load(f,force='scene',process=False);dat=f.read_bytes();l=struct.unpack_from('<I',dat,12)[0];j=json.loads(dat[20:20+l]);bin0=20+l+8; checks=[]
 for m in j.get('materials',[]):
  ti=m.get('pbrMetallicRoughness',{}).get('baseColorTexture',{}).get('index')
  if ti is None:continue
  t=j['textures'][ti];v=j['bufferViews'][j['images'][t['source']]['bufferView']];o=bin0+v.get('byteOffset',0);a=Image.open(io.BytesIO(dat[o:o+v['byteLength']]));checks.append(bool(np.array_equal(np.asarray(a.convert('RGBA')),np.asarray(T[m['name']].convert('RGBA')))))
 results[f.name]={'bounds':s.bounds.tolist(),'size_m':s.extents.tolist(),'triangles':sum(len(s.geometry[s.graph[n][1]].faces) for n in s.graph.nodes_geometry),'bytes':f.stat().st_size,'embedded_images':len(j.get('images',[])),'texture_pixels_match':all(checks) if checks else None,'nearest':all(j['samplers'][t['sampler']]['magFilter']==9728 for t in j.get('textures',[])),'reloaded':True,'finite_normals':all(np.isfinite(g.vertex_normals).all() for g in s.geometry.values())}
(D/'validation.json').write_text(json.dumps(results,indent=2));print(json.dumps(results['fountain_assembled_v3.glb'],indent=2))
