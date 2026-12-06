from pathlib import Path
import numpy as np, trimesh, json, struct, math, cv2, io
from PIL import Image
from trimesh.visual.texture import TextureVisuals
from trimesh.visual.material import PBRMaterial
D=Path(__file__).resolve().parent.parent
board=Image.open(D/'references/approved_board.png').convert('RGB')
# Coordinates in the actual approved 1536x1024 art; no procedural replacement of base colors.
crops={
 'stone_A':(1190,405,1283,467), 'stone_B':(1306,405,1399,467), 'stone_C':(1424,405,1517,467),
 'cap_face':(1190,367,1283,380),'cap_top':(1192,362,1281,367),
 'rail_face':(72,601,166,617),'rail_base':(69,650,167,663),'baluster':(80,620,96,646),
 'pillar':(33,616,59,649),'pillar_cap':(32,598,66,610),
 'canal_stone':(62,850,197,932), 'canal_waterline':(62,920,197,936),
 'step_front':(812,644,894,657),'wood_face':(1271,881,1355,900),'wood_post':(1392,892,1409,934),
 'water_base':(244,798,357,916),'water_flow':(375,798,487,916),'water_shallow':(505,798,618,916),'water_night':(635,798,748,916),
 'flower':(577,555,635,602),'lantern':(675,524,719,599)
}
# Perspective-rectified top surfaces from approved board, not the illustrative shadows/background.
warps={
 'stone_top':([(820,616),(900,616),(890,626),(804,626)],(160,32)),
 'stone_deck':([(1439,566),(1492,566),(1437,644),(1363,644)],(96,144)),
 'wood_deck':([(1310,872),(1358,885),(1356,888),(1308,875)],(144,16)),
}
textures={}
for k,b in crops.items():
 im=board.crop(b);im.save(D/'references'/f'crop_{k}.png');textures[k]=im
for k,(p,wh) in warps.items():
 w,h=wh; t=cv2.getPerspectiveTransform(np.float32(p),np.float32([(0,0),(w-1,0),(w-1,h-1),(0,h-1)])); im=Image.fromarray(cv2.warpPerspective(np.asarray(board),t,wh,flags=cv2.INTER_NEAREST));im.save(D/'references'/f'crop_{k}.png');textures[k]=im
# Remove backdrop from small independent decorative sprites using hand-traced silhouettes.
from PIL import ImageDraw
for k,poly in {'flower':[(0,23),(4,12),(10,10),(13,3),(22,4),(29,0),(35,4),(43,5),(52,13),(57,22),(52,29),(48,33),(45,38),(38,43),(20,43),(11,38),(7,30)],'lantern':[(20,0),(25,0),(27,9),(33,15),(37,23),(42,25),(42,30),(37,34),(34,51),(28,59),(26,63),(26,70),(34,73),(34,74),(9,74),(9,71),(17,68),(17,62),(10,53),(7,34),(1,30),(1,25),(8,20),(14,12)]}.items():
 im=textures[k].convert('RGBA');mask=Image.new('L',im.size);ImageDraw.Draw(mask).polygon(poly,fill=255);im.putalpha(mask);textures[k]=im
# nearest-upsample low resolution crops for convenient editing, retaining original pixel clusters.
for k,im in list(textures.items()):
 if k.startswith('water_'): im=im.resize((128,128),Image.Resampling.NEAREST)
 else: im=im.resize((im.width*2,im.height*2),Image.Resampling.NEAREST)
 if k=='wood_deck': im=im.transpose(Image.Transpose.ROTATE_90)
 textures[k]=im;im.save(D/'textures'/f'{k}.png')
# Water uses local painted patterns; 4 variants are static, no baked animation.
# Use repeat for masonry UVs; clamp for transparent ornaments.
M={k:PBRMaterial(name=k,baseColorTexture=im,metallicFactor=0,roughnessFactor=.96,alphaMode='MASK' if im.mode=='RGBA' else 'OPAQUE',alphaCutoff=.5,doubleSided=im.mode=='RGBA') for k,im in textures.items()}
# Nominal physical span for each texture; used to keep stone courses consistent.
span={'stone_A':(1.25,.83),'stone_B':(1.25,.83),'stone_C':(1.25,.83),'cap_face':(1.25,.17),'cap_top':(1.25,.2),'rail_face':(1.25,.17),'rail_base':(1.25,.16),'baluster':(.18,.34),'pillar':(.35,.47),'pillar_cap':(.43,.14),'canal_stone':(1.4,.85),'canal_waterline':(1.4,.17),'step_front':(1.15,.15),'wood_face':(1.3,.26),'wood_post':(.24,.66),'stone_top':(1.25,.22),'stone_deck':(1.25,.8),'wood_deck':(.25,2.0)}
class Builder:
 def __init__(self): self.groups={}
 def quad(self,k,p,normal=None,uv=None):
  p=np.array(p,float); n=np.cross(p[1]-p[0],p[2]-p[0]);
  if np.linalg.norm(n)<1e-9:return
  if uv is None:
   a,b=span.get(k,(2,2)); u=np.linalg.norm(p[1]-p[0])/a;v=np.linalg.norm(p[3]-p[0])/b;uv=[(0,0),(u,0),(u,v),(0,v)]
  V,F,U=self.groups.setdefault(k,([],[],[]));i=len(V);V.extend(p);U.extend(uv);f=[[i,i+1,i+2],[i,i+2,i+3]]
  if normal is not None and np.dot(n,normal)<0:f=[x[::-1] for x in f]
  F.extend(f)
 def box(self,x0,x1,y0,y1,z0,z1,k,top=None,front=None):
  t=top or k;f=front or k
  self.quad(f,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],(0,0,-1));self.quad(k,[(x1,y0,z1),(x0,y0,z1),(x0,y1,z1),(x1,y1,z1)],(0,0,1));self.quad(k,[(x0,y0,z1),(x0,y0,z0),(x0,y1,z0),(x0,y1,z1)],(-1,0,0));self.quad(k,[(x1,y0,z0),(x1,y0,z1),(x1,y1,z1),(x1,y1,z0)],(1,0,0));self.quad(t,[(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],(0,1,0));self.quad(k,[(x0,y0,z1),(x1,y0,z1),(x1,y0,z0),(x0,y0,z0)],(0,-1,0))
 def beam(self,a,b,width,height,k,top=None):
  # sloped or angled rectangular beam, vertical thickness, horizontal cross width.
  a=np.array(a);b=np.array(b);d=b-a; v=np.array([-d[2],0,d[0]]);v=v/np.linalg.norm(v)*width/2; h=np.array([0,height,0]); A=a-v;B=a+v;C=b+v;E=b-v
  self.quad(top or k,[A+h,E+h,C+h,B+h],(0,1,0));self.quad(k,[A,B,C,E],(0,-1,0));self.quad(k,[A,E,E+h,A+h],-v);self.quad(k,[C,B,B+h,C+h],v);self.quad(k,[B,A,A+h,B+h],-d);self.quad(k,[E,C,C+h,E+h],d)
 def append(self,other,offset=(0,0,0),angle=0):
  c,s=np.cos(angle),np.sin(angle); R=np.array([[c,0,s],[0,1,0],[-s,0,c]])
  for k,(v,f,u) in other.groups.items():
   V,F,U=self.groups.setdefault(k,([],[],[])); i=len(V);V.extend(np.array(v)@R.T+offset);F.extend((np.array(f)+i).tolist());U.extend(u)
 def scene(self,plain=False):
  s=trimesh.Scene()
  for k,(v,f,u) in self.groups.items():
   visual=TextureVisuals(uv=np.array(u),material=M[k]) if not plain else None
   m=trimesh.Trimesh(vertices=np.array(v),faces=np.array(f),visual=visual,process=False); s.add_geometry(m,node_name=k,geom_name=k)
  return s

def post(b,x,z,y=0,h=.8,w=.32,wood=False):
 k='wood_post' if wood else 'pillar'; cap='pillar_cap'; top='stone_top';
 b.box(x-w/2,x+w/2,y,y+h,z-w/2,z+w/2,k)
 if not wood: b.box(x-w*.6,x+w*.6,y,y+.12,z-w*.6,z+w*.6,'rail_base',top)
 b.box(x-w*.59,x+w*.59,y+h-.12,y+h,z-w*.59,z+w*.59,cap,top)
def railing(b,a,c,y=.0,h=.8,wood=False,ends=True):
 a=np.array(a,float);c=np.array(c,float);d=c-a; L=np.linalg.norm(d); k='wood_face' if wood else 'rail_face'; top='wood_deck' if wood else 'stone_top';
 # y coordinates of a,c are deck heights; rail base and top rise from deck.
 for level,th in [(0,.12),(h-.14,.14)]:
  if wood and level==0:level=.24
  b.beam(a+[0,level,0],c+[0,level,0],.20 if not wood else .13,th,k,top)
 if wood:
  for t in np.linspace(0,1,max(1,round(L/.47)-1)+2)[1:-1]:
   x,y,z=a+d*t; b.box(x-.035,x+.035,y+.23,y+h-.14,z-.035,z+.035,'wood_post')
 if not wood:
  count=max(1,round(L/.43)-1)
  for t in np.linspace(0,1,count+2)[1:-1]:
   x,y,z=a+d*t; b.box(x-.085,x+.085,y+.12,y+h-.14,z-.085,z+.085,'baluster')
 if ends:
  for x,y,z in [a,c]:post(b,x,z,y,h+.08,.32 if not wood else .22,wood)
def wall(h,k='stone_A',depth=.42,rail=False):
 b=Builder();solid=h-.42 if rail else h-.12
 b.box(-1,1,0,solid,-depth/2,depth/2,k,'stone_top')
 if rail:
  railing(b,(-.79,solid,0),(.79,solid,0),h=.42,ends=False)
 else:b.box(-1,1,solid,h,-depth/2-.035,depth/2+.035,'cap_face','stone_top')
 # End piers stay within 2 m grid; joins can be repeated without double overlap.
 for x in [-.84,.84]:
  b.box(x-.16,x+.16,0,h,-depth/2-.055,depth/2+.055,'pillar');b.box(x-.16,x+.16,h-.12,h,-depth/2-.08,depth/2+.08,'pillar_cap','stone_top')
 return b
models={}
def put(name,b):models[name]=b
for h,label in [(.5,'050'),(1,'100'),(2,'200')]:put('retaining_wall_h'+label+'_2m',wall(h,rail=h>=1))
for k in ['stone_A','stone_B','stone_C']:put('retaining_wall_variant_'+k[-1]+'_2m',wall(1,k,rail=True))
# L corner has no overlapping legs. inner/outer names distinguish intended placement/orientation.
for name,sign in [('wall_corner_inner',1),('wall_corner_outer',-1)]:
 b=Builder();b.box(-1,1,0,.88,-1,-.58,'stone_A','stone_top');b.box(.58,1,0,.88,-.58,1,'stone_B','stone_top');b.box(-1,1,.88,1,-1,-.55,'cap_face','stone_top');b.box(.55,1,.88,1,-.55,1,'cap_face','stone_top');
 if sign<0:
  q=Builder();q.append(b,angle=math.pi);b=q
 put(name+'_2m',b)
b=Builder();r=2.0; angles=np.linspace(-math.pi/8,math.pi/8,9); p=np.c_[r*np.sin(angles),np.zeros(9),r*(1-np.cos(angles))]
for a,c in zip(p[:-1],p[1:]):b.beam(a,c,.42,.88,'stone_A');b.beam(a+[0,.88,0],c+[0,.88,0],.50,.12,'cap_face','stone_top')
put('wall_curve_45deg',b)
b=Builder();railing(b,(-.81,0,0),(.81,0,0));put('balustrade_straight_2m',b)
b=Builder();post(b,0,0,h=.88);put('balustrade_end_post',b)
for name,sign in [('balustrade_corner_inner',1),('balustrade_corner_outer',-1)]:
 b=Builder();a=(-.81,0,-.81);c=(.81,0,-.81);e=(.81,0,.81);railing(b,a,c,ends=False);railing(b,c,e,ends=False)
 for x,y,z in [a,c,e]:post(b,x,z,y,.88)
 if sign<0:q=Builder();q.append(b,angle=math.pi);b=q
 put(name+'_2m',b)
# Ornament post and independent crossed-plane transparent head (decorative, not fully volumetric).
for k in ['flower','lantern']:
 b=Builder();post(b,0,0,h=1.2,w=.38)
 h=.42 if k=='flower' else .72;w=.57 if k=='flower' else .42; y=1.2; uv=[(0,0),(1,0),(1,1),(0,1)]
 b.quad(k,[(-w/2,y,0),(w/2,y,0),(w/2,y+h,0),(-w/2,y+h,0)],uv=uv)
 b.quad(k,[(0,y,-w/2),(0,y,w/2),(0,y+h,w/2),(0,y+h,-w/2)],uv=uv)
 put('decorative_'+k+'_post',b)
# Stairs have real separate tread/riser surfaces; adjoining closed volumes.
for n in [1,4,8]:
 b=Builder();L=.35*n
 for i in range(n):
  z=-L/2+i*.35; b.box(-1,1,0,.15*(i+1),z,z+.35,'stone_A','stone_top','step_front')
 for x in [-.92,.92]:b.beam((x,.15,-L/2),(x,.15*n,L/2),.16,.10,'cap_face','stone_top')
 put(f'stairs_{n}_steps_2m',b)
b=Builder();b.quad('stone_deck',[(-1,0,-1.2),(1,0,-1.2),(1,.6,1.2),(-1,.6,1.2)],(0,1,0));b.beam((-.92,0,-1.2),(-.92,.6,1.2),.16,.10,'cap_face','stone_top');b.beam((.92,0,-1.2),(.92,.6,1.2),.16,.10,'cap_face','stone_top')
for x,n in [(-1,(-1,0,0)),(1,(1,0,0))]:b.quad('stone_A',[(x,0,-1.2),(x,0,1.2),(x,.6,1.2),(x,.0001,-1.2)],n)
b.quad('stone_A',[(-1,0,1.2),(1,0,1.2),(1,.6,1.2),(-1,.6,1.2)],(0,0,1));b.quad('stone_A',[(-1,0,1.2),(1,0,1.2),(1,0,-1.2),(-1,0,-1.2)],(0,-1,0));put('ramp_rise060_2m',b)
b=Builder();b.box(-1,1,0,.22,-.25,.25,'canal_waterline');b.box(-1,1,.22,1.42,-.25,.25,'canal_stone','stone_top');railing(b,(-.8,1.42,0),(.8,1.42,0),h=.58,ends=False)
for x in [-.796,.796]:post(b,x,0,0,2,.34)
put('canal_quay_h200_2m',b)
for k in ['water_base','water_flow','water_shallow','water_night']:
 b=Builder();b.quad(k,[(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],(0,1,0),[(0,1),(1,1),(1,0),(0,0)]);put(k+'_2m',b)
# Bridge is six metres along Z. Walking deck follows shallow arch; actual arch opening under it.
b=Builder(); zs=np.linspace(-3,3,25)
# Deck height 0 at ends relative to banks (bank y=1.40). Opening semicircle radius 2 m with soffit above water.
def deck(z):return 1.42+.63*(1-(z/3)**2)
def soffit(z):return .18+1.39*math.sqrt(max(0,1-(z/2.05)**2)) if abs(z)<2.05 else 0
for z0,z1 in zip(zs[:-1],zs[1:]):
 y0,y1=deck(z0),deck(z1); q0,q1=soffit(z0),soffit(z1)
 b.quad('stone_deck',[(-2,y0,z0),(2,y0,z0),(2,y1,z1),(-2,y1,z1)],(0,1,0),[(0,(z0+3)/1.4),(4/1.0,(z0+3)/1.4),(4/1.0,(z1+3)/1.4),(0,(z1+3)/1.4)])
 b.quad('stone_A',[(-2,q0,z0),(-2,q1,z1),(2,q1,z1),(2,q0,z0)],(0,-1,0),[((z0+3)/1.25,0),((z1+3)/1.25,0),((z1+3)/1.25,4/.83),((z0+3)/1.25,4/.83)])
 for x,sg in [(-2,-1),(2,1)]:
  b.quad('stone_A',[(x,q0,z0),(x,q1,z1),(x,y1,z1),(x,y0,z0)],(sg,0,0),[((z0+3)/1.25,q0/.83),((z1+3)/1.25,q1/.83),((z1+3)/1.25,y1/.83),((z0+3)/1.25,y0/.83)])
  # narrow voussoir rim follows actual opening, not a painted black arch.
  if abs(z0)<2.06 or abs(z1)<2.06:b.quad('cap_face',[(x+sg*.018,q0,z0),(x+sg*.018,q1,z1),(x+sg*.018,q1+.20,z1),(x+sg*.018,q0+.20,z0)],(sg,0,0))
for z,sg in [(-3,-1),(3,1)]:b.quad('stone_A',[(-2,0,z),(2,0,z),(2,deck(z),z),(-2,deck(z),z)],(0,0,sg))
for x in [-1.81,1.81]:
 for z0,z1 in zip(np.linspace(-2.85,2.85,7)[:-1],np.linspace(-2.85,2.85,7)[1:]):railing(b,(x,deck(z0),z0),(x,deck(z1),z1),h=.67,ends=False)
 for z in [-2.85,-1.425,0,1.425,2.85]:post(b,x,z,deck(z),.81,.33)
put('stone_arch_bridge_4x6m',b)
# Wooden bridge with separate plank geometry, raised beams and rail posts.
b=Builder();zs=np.linspace(-2,2,17)
def wy(z):return .21+.16*(1-(z/2)**2)
for z0,z1 in zip(zs[:-1],zs[1:]):b.beam((0,wy(z0)-.12,z0),(0,wy(z1)-.12,z1-.012),2,.12,'wood_face','wood_deck')
for x in [-.83,.83]:
 b.beam((x,.02,-2),(x,.02,2),.18,.15,'wood_post')
 for z0,z1 in zip([-1.87,-.65,.65],[-.65,.65,1.87]):railing(b,(x,wy(z0),z0),(x,wy(z1),z1),h=.67,wood=True,ends=False)
 for z in [-1.87,-.65,.65,1.87]:post(b,x,z,wy(z),.78,.20,wood=True)
put('wood_bridge_2x4m',b)
# Export glTF NEAREST; wrap repeat for geometry UVs, clamp for ornaments.
def export(s,path):
 data=s.export(file_type='glb'); magic,ver,_=struct.unpack_from('<4sII',data);l,typ=struct.unpack_from('<II',data,12);j=json.loads(data[20:20+l]);rest=data[20+l:];j['samplers']=[{'magFilter':9728,'minFilter':9728,'wrapS':10497,'wrapT':10497},{'magFilter':9728,'minFilter':9728,'wrapS':33071,'wrapT':33071}]
 for t in j.get('textures',[]):t['sampler']=0
 for m in j.get('materials',[]):
  if m.get('name') in ['flower','lantern']:j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['sampler']=1
 buf=json.dumps(j,separators=(',',':')).encode();buf+=b' '*((-len(buf))%4);path.write_bytes(struct.pack('<4sII',magic,ver,20+len(buf)+len(rest))+struct.pack('<II',len(buf),typ)+buf+rest)
for name,b in models.items():export(b.scene(),D/'models'/f'{name}.glb')
# Example canal: water y=.10, bank deck y=1.42, bridge span across Z.
b=Builder();b.append(models['stone_arch_bridge_4x6m'])
for x in range(-5,6,2):
 for z in [-2,0,2]:
  if abs(z)<=2:b.append(models['water_base_2m'],(x,.10,z))
for z in [-3,3]:
 for x in [-5,-3,3,5]:b.append(models['canal_quay_h200_2m'],(x,0,z))
for z0,z1 in [(-5,-3),(3,5)]:b.box(-6,6,0,1.42,z0,z1,'stone_A','stone_deck')
export(b.scene(),D/'models'/'canal_demo.glb')
# Plain geometry of individual bridge for inspection.
export(models['stone_arch_bridge_4x6m'].scene(True),D/'models'/'stone_bridge_geometry.glb')
report={}
for p in sorted((D/'models').glob('*.glb')):
 s=trimesh.load(p,force='scene',process=False);raw=p.read_bytes();l=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+l]);binary=raw[28+l:];matches=[]
 for im in j.get('images',[]):
  v=j['bufferViews'][im['bufferView']];start=v.get('byteOffset',0);a=Image.open(io.BytesIO(binary[start:start+v['byteLength']])).convert('RGBA');matches.append(any(a.size==x.size and np.array_equal(np.asarray(a),np.asarray(x.convert('RGBA'))) for x in textures.values()))
 report[p.name]={'dimensions_m':np.round(s.extents,3).tolist(),'bounds_m':np.round(s.bounds,3).tolist(),'triangles':sum(len(s.geometry[s.graph[n][1]].faces) for n in s.graph.nodes_geometry),'textures':len(j.get('images',[])),'embedded_match':all(matches),'bytes':p.stat().st_size,'reloaded':True,'nearest':all(j['samplers'][t.get('sampler',0)]['magFilter']==9728 for t in j.get('textures',[]))}
(D/'validation.json').write_text(json.dumps({'models':report,'godot_test':False,'water_animation':False,'water_seamless_verified':False,'collision_test':False,'normal_maps':False},indent=2))
print('models',len(report),'triangles',sum(x['triangles'] for x in report.values()),'all matched',all(x['embedded_match'] for x in report.values()))
