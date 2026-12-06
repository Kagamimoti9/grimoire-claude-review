from pathlib import Path
import numpy as np, trimesh, math, struct,json,io
from PIL import Image
from trimesh.visual.texture import TextureVisuals
from trimesh.visual.material import PBRMaterial
D=Path(__file__).resolve().parent.parent
im=Image.open(D/'references/fountain_parts.png').convert('RGBA'); sx=im.width/1000; sy=im.height/750
# Crops of approved art: positions in a 1000x750 coordinate system. No procedural replacement of the painted stone.
boxes={'stone':(495,207,548,246),'moss':(451,203,487,242),'cap':(500,192,561,201),'cap_top':(501,187,560,194),'emblem':(884,220,923,269),'pillar':(746,373,790,419),'bowl_side':(871,458,895,470),'bowl_cap':(861,444,895,456),'floor':(548,328,636,365),'gold':(895,178,912,186),'gold_dark':(886,184,906,188),'crystal':(895,109,909,132),'water':(67,565,249,658),'water_ring':(347,600,430,630)}
T={}
def crop(b):return im.crop(tuple(round(v*(sx if i%2==0 else sy)) for i,v in enumerate(b)))
for k,b in boxes.items():
 a=crop(b).convert('RGB');a.save(D/'textures'/f'{k}.png');T[k]=a
sprites={'waterfall_wide':(474,525,588,688),'waterfall_medium':(597,529,687,688),'waterfall_narrow':(692,531,729,688),'waterfall_stream':(738,537,770,674),'waterfall_thin':(773,538,796,675),'splash':(812,566,985,680),'water_octagon':(14,537,306,695),'water_ripple':(309,573,464,653),'ornament_reference':(828,7,985,197)}
for k,b in sprites.items():
 a=crop(b); arr=np.array(a); arr[:,:,3][arr[:,:,3]<20]=0; a=Image.fromarray(arr);a.save(D/'sprites'/f'{k}.png');
 if k.startswith('waterfall') or k=='splash': T[k]=a;a.save(D/'textures'/f'{k}.png')
M={k:PBRMaterial(name=k,baseColorTexture=a,metallicFactor=0,roughnessFactor=.91,alphaMode='BLEND' if a.mode=='RGBA' else 'OPAQUE',doubleSided=a.mode=='RGBA',emissiveFactor=[.03,.10,.15] if k.startswith('water') or k=='splash' else [0,0,0]) for k,a in T.items()}
class B:
 def __init__(self): self.g={}
 def poly(self,k,p,uv,normal=None):
  p=np.array(p,float); n=np.cross(p[1]-p[0],p[2]-p[0]);
  if np.linalg.norm(n)<1e-9:return
  V,F,U=self.g.setdefault(k,([],[],[])); i=len(V);V.extend(p);U.extend(uv);f=[[i,i+j,i+j+1] for j in range(1,len(p)-1)];
  if normal is not None and np.dot(n,normal)<0:f=[q[::-1] for q in f]
  F.extend(f)
 def q(self,k,p,n=None,uv=None): self.poly(k,p,uv or [(0,0),(1,0),(1,1),(0,1)],n)
 def box(self,x,z,y,w,d,h,k,top=None,front=None):
  a,b=x-w/2,x+w/2;c,e=z-d/2,z+d/2;j=y+h
  self.q(front or k,[(a,y,c),(b,y,c),(b,j,c),(a,j,c)],(0,0,-1));self.q(k,[(b,y,e),(a,y,e),(a,j,e),(b,j,e)],(0,0,1));self.q(k,[(a,y,e),(a,y,c),(a,j,c),(a,j,e)],(-1,0,0));self.q(k,[(b,y,c),(b,y,e),(b,j,e),(b,j,c)],(1,0,0));self.q(top or k,[(a,j,c),(b,j,c),(b,j,e),(a,j,e)],(0,1,0));self.q(k,[(a,y,e),(b,y,e),(b,y,c),(a,y,c)],(0,-1,0))
 def add(self,other,offset=(0,0,0),angle=0):
  c,s=math.cos(angle),math.sin(angle);R=np.array([[c,0,s],[0,1,0],[-s,0,c]])
  for k,(v,f,u) in other.g.items():
   V,F,U=self.g.setdefault(k,([],[],[]));i=len(V);V.extend(np.asarray(v)@R.T+offset);F.extend((np.asarray(f)+i).tolist());U.extend(u)
 def scene(self,plain=False):
  s=trimesh.Scene()
  for k,(v,f,u) in self.g.items():
   visual=None if plain else TextureVisuals(uv=np.asarray(u),material=M[k]);m=trimesh.Trimesh(vertices=np.asarray(v),faces=np.asarray(f),visual=visual,process=False);s.add_geometry(m,node_name=k,geom_name=k)
  return s
# Polygon ring with both inner and outer surfaces; point pattern starts at a front-side corner.
def pt(r,y,t):return (r*math.sin(t),y,-r*math.cos(t))
def ring(b,profile,n=16,phase=0):
 # profile [(radius,height, material for outgoing face)]; closed section. Each edge projects the matching crop.
 for i in range(n):
  t=phase+2*math.pi*i/n;u=phase+2*math.pi*(i+1)/n
  for j,(r,y,k) in enumerate(profile):
   R,Y,_=profile[(j+1)%len(profile)]; p=[pt(r,y,t),pt(r,y,u),pt(R,Y,u),pt(R,Y,t)]; radial=np.array([math.sin((t+u)/2),0,-math.cos((t+u)/2)]); normal=radial*(Y-y)-np.array([0,R-r,0]);
   # stone side texture is 2 stones across. Use one repeat per segment, one repeat per ring height.
   b.q(k,p,normal)
def disk(b,r,y,k,n=32,phase=0,repeat=1):
 for i in range(n):
  p=[(0,y,0),pt(r,y,phase+2*math.pi*i/n),pt(r,y,phase+2*math.pi*(i+1)/n)];uv=[(.5+x/(2*r)*repeat,.5-z/(2*r)*repeat) for x,_,z in p];b.poly(k,p,uv,(0,1,0))
def octwall():
 b=B();n=24;phase=math.pi/8
 # subdivision of actual octagon edges, not a circular 24-gon
 def o(r,y,i):
  f=i/3; j=math.floor(f);a=f-j;return tuple((1-a)*np.array(pt(r,y,phase+j*math.pi/4))+a*np.array(pt(r,y,phase+(j+1)*math.pi/4)))
 prof=[(2.87,0,'stone'),(2.87,.10,'cap'),(2.78,.10,'stone'),(2.78,.65,'cap'),(2.91,.65,'cap'),(2.91,.80,'cap_top'),(2.47,.80,'stone'),(2.47,.12,'floor'),(2.65,.12,'stone'),(2.65,0,'stone')]
 for i in range(n):
  for j,(r,y,k) in enumerate(prof):
   R,Y,_=prof[(j+1)%len(prof)]; p=[o(r,y,i),o(r,y,i+1),o(R,Y,i+1),o(R,Y,i)]; radial=np.array(o(1,0,i+.5));normal=radial*(Y-y)-np.array([0,R-r,0]);b.q('moss' if k=='stone' and j==2 and i in [1,5,10,14,20] else k,p,normal)
 disk(b,2.65,.12,'floor',8,phase,4)
 # Eight relief piers on octagonal vertices, with independent capstones.
 for j in range(8):
  t=phase+j*math.pi/4; x,_,z=pt(2.80,0,t);p=B();p.box(0,0,0,.53,.48,.13,'cap','cap_top');p.box(0,0,.13,.43,.39,.66,'stone','cap_top','emblem');p.box(0,0,.79,.56,.53,.14,'cap','cap_top');p.box(0,0,.93,.30,.28,.12,'cap','cap_top');b.add(p,(x,0,z),-t)
 return b
base=octwall()
def column(height,r=.34):
 b=B();ring(b,[(r*1.4,0,'stone'),(r*1.4,.12,'cap_top'),(r*1.1,.12,'stone'),(r*1.1,.25,'cap'),(r,.31,'pillar'),(r,height-.16,'cap'),(r*1.15,height-.10,'cap'),(r*1.15,height,'cap_top'),(0,height,'stone'),(0,0,'stone')],8,math.pi/8);return b
def bowl(r,h=.42):
 b=B();ring(b,[(r*.28,0,'stone'),(r*.58,h*.20,'bowl_side'),(r*.87,h*.55,'bowl_side'),(r,h*.66,'bowl_cap'),(r,h,'cap_top'),(r*.79,h,'stone'),(r*.73,h*.50,'stone'),(r*.25,h*.36,'floor'),(0,h*.36,'stone'),(0,0,'stone')],16,math.pi/16)
 for j in range(4):
  t=j*math.pi/2;p=B();p.box(0,0,h*.54,.29,.11,h*.42,'cap','cap_top','emblem');b.add(p,pt(r*.98,0,t),-t)
 return b
midcol=column(1.04,.38); midbowl=bowl(1.44,.42); uppercol=column(.62,.29); upperbowl=bowl(.91,.33)
structure=B();structure.add(base);structure.add(midcol,(0,.12,0));structure.add(midbowl,(0,1.16,0));structure.add(uppercol,(0,1.35,0));structure.add(upperbowl,(0,1.97,0))
# Volumetric armillary ornament: two tilted rings, faceted diamond and raised star.
orn=B()
ring(orn,[(.34,0,'gold_dark'),(.34,.12,'gold'),(.25,.21,'gold'),(.13,.27,'gold'),(.10,.38,'gold'),(0,.38,'gold'),(0,0,'gold')],12)
def torus(b,center,major,minor,tilt):
 c=np.asarray(center); ca,sa=math.cos(tilt),math.sin(tilt);R=np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]])
 def p(t,u):return c+R@np.array([(major+minor*math.cos(u))*math.cos(t),(major+minor*math.cos(u))*math.sin(t),minor*math.sin(u)])
 for i in range(40):
  t,u=2*math.pi*i/40,2*math.pi*(i+1)/40
  for j in range(6):
   a,e=2*math.pi*j/6,2*math.pi*(j+1)/6;v=[p(t,a),p(u,a),p(u,e),p(t,e)];rad=np.mean(v,axis=0)-c-R@np.array([major*math.cos((t+u)/2),major*math.sin((t+u)/2),0]);b.q('gold',v,rad)
torus(orn,(0,1.01,0),.69,.064,.37);torus(orn,(0,1.01,0),.69,.048,-.92)
# diagonal orbital band, rotated around Z then tilted to give depth
band=B();torus(band,(0,0,0),.69,.027,0);a=.83;R=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
for k,(v,f,u) in band.g.items():orn.g.setdefault(k,([],[],[]));V,F,U=orn.g[k];i=len(V);V.extend(np.array(v)@R.T+[0,1.01,0]);F.extend((np.array(f)+i).tolist());U.extend(u)
for j in range(4):
 a=j*math.pi/2;d=(j+1)*math.pi/2;u=np.array([.30*math.cos(a),1.01,.30*math.sin(a)]);v=np.array([.30*math.cos(d),1.01,.30*math.sin(d)]);n=(u+v)/2-[0,1.01,0];orn.poly('crystal',[(0,1.53,0),u,v],[(.5,1),(0,0),(1,0)],n);orn.poly('crystal',[(0,.49,0),v,u],[(.5,0),(0,1),(1,1)],n)
# Star with eight ridged points; use source gold material, not a flat illustration.
for j in range(16):
 a=j*math.pi/8;d=(j+1)*math.pi/8
 def sp(t,i):
  rad=(.45 if i%4==0 else .27) if i%2==0 else .105
  return np.array([rad*math.sin(t),1.94+rad*math.cos(t),0])
 l,r=sp(a,j),sp(d,j+1)
 for z in [-.078,.078]:
  orn.poly('gold' if j%2==0 else 'gold_dark',[(0,1.94,z),l,r],[(.5,0),(0,1),(1,1)],(0,0,z))
# top ornament is separate, pivot at mounting base.
structure_orn=B();structure_orn.add(structure);structure_orn.add(orn,(0,2.16,0))
water=B();disk(water,2.47,.59,'water',8,math.pi/8,1);disk(water,1.14,1.52,'water_ring',32);disk(water,.71,2.25,'water_ring',32)
fx=B()
# each waterfall faces outward, tangential to the bowl; transparent independent effect planes.
for radius,ytop,ybottom,num,w,k in [(1.43,1.57,.59,8,.38,'waterfall_narrow'),(.90,2.30,1.52,6,.29,'waterfall_stream')]:
 for j in range(num):
  t=2*math.pi*j/num+math.pi/8;x,_,z=pt(radius,0,t);tan=np.array([math.cos(t),0,math.sin(t)])*w/2;c=np.array([x,0,z]);p0=c-tan+[0,ybottom,0];p1=c+tan+[0,ybottom,0];p2=c+tan+[0,ytop,0];p3=c-tan+[0,ytop,0];fx.q(k,[p0,p1,p2,p3],uv=[(0,0),(1,0),(1,1),(0,1)])
 # tiny horizontal splash on surface from original, laid flat. No duplicate vertical sprite at impact.
 for j in range(num):
  t=2*math.pi*j/num+math.pi/8;x,_,z=pt(radius,0,t);s=w*.8; y=ybottom+.012;fx.q('splash',[(x-s,y,z-s),(x+s,y,z-s),(x+s,y,z+s),(x-s,y,z+s)],(0,1,0))
allmodel=B();allmodel.add(structure_orn);allmodel.add(water);allmodel.add(fx)
models={'fountain_assembled_v1':allmodel,'fountain_body_v1':structure_orn,'fountain_stone_v1':structure,'fountain_basin_octagon':base,'fountain_middle_bowl':midbowl,'fountain_upper_bowl':upperbowl,'fountain_middle_column':midcol,'fountain_upper_column':uppercol,'fountain_armillary':orn,'fountain_water_surfaces':water,'fountain_waterfalls_fx':fx}
def export(s,path):
 data=s.export(file_type='glb');magic,ver,_=struct.unpack_from('<4sII',data);l,typ=struct.unpack_from('<II',data,12);j=json.loads(data[20:20+l]);rest=data[20+l:];j['samplers']=[{'magFilter':9728,'minFilter':9728,'wrapS':10497,'wrapT':10497},{'magFilter':9728,'minFilter':9728,'wrapS':33071,'wrapT':33071}]
 for t in j.get('textures',[]):t['sampler']=0
 for m in j.get('materials',[]):
  if m.get('alphaMode')=='BLEND':j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['sampler']=1
  if m.get('name')=='crystal':m['emissiveFactor']=[.04,.22,.32]
 buf=json.dumps(j,separators=(',',':')).encode();buf+=b' '*((-len(buf))%4);path.write_bytes(struct.pack('<4sII',magic,ver,20+len(buf)+len(rest))+struct.pack('<II',len(buf),typ)+buf+rest)
for name,b in models.items():export(b.scene(),D/'models'/f'{name}.glb')
export(structure_orn.scene(True),D/'models/fountain_geometry_v1.glb')
# Reimport validation from binary files. Compare decoded embedded baseColor images to source PNG.
results={}
for f in sorted((D/'models').glob('*.glb')):
 s=trimesh.load(f,force='scene',process=False);dat=f.read_bytes();l=struct.unpack_from('<I',dat,12)[0];j=json.loads(dat[20:20+l]);bin0=20+l+8; checks=[]
 for m in j.get('materials',[]):
  ti=m.get('pbrMetallicRoughness',{}).get('baseColorTexture',{}).get('index');
  if ti is None:continue
  tex=j['textures'][ti];v=j['bufferViews'][j['images'][tex['source']]['bufferView']];o=bin0+v.get('byteOffset',0);a=Image.open(io.BytesIO(dat[o:o+v['byteLength']]));src=T[m['name']];checks.append(bool(np.array_equal(np.asarray(a.convert('RGBA')),np.asarray(src.convert('RGBA')))))
 results[f.name]={'bounds':s.bounds.tolist(),'size_m':(s.bounds[1]-s.bounds[0]).tolist(),'triangles':sum(len(s.geometry[s.graph[n][1]].faces) for n in s.graph.nodes_geometry),'bytes':f.stat().st_size,'embedded_images':len(j.get('images',[])),'texture_pixels_match':all(checks) if checks else None,'nearest':all(j['samplers'][t['sampler']]['magFilter']==9728 for t in j.get('textures',[])),'reloaded':True}
(D/'validation.json').write_text(json.dumps(results,indent=2));print(json.dumps(results['fountain_assembled_v1.glb'],indent=2))
