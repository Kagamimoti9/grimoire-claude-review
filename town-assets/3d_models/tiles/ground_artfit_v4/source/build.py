from pathlib import Path
from PIL import Image
import numpy as np, trimesh, json, struct, io
from trimesh.visual.texture import TextureVisuals
from trimesh.visual.material import PBRMaterial
D=Path(__file__).resolve().parent.parent
board=Image.open(D/'references/texture_board.png').convert('RGB')
N=256; R=Image.Resampling.NEAREST
crops={'cobble_A':(895,96,1185,379),'cobble_B':(389,490,578,686),'cobble_C':(604,490,793,686),'cobble_D':(820,490,1009,686),'curb_top':(39,875,174,901),'curb_side':(39,901,174,928),'step_riser':(428,846,540,865),'dirt_transition':(799,816,1017,952),'grass_transition':(1042,816,1259,952),'plaza_emblem':(1326,810,1470,954)}
# exact image crops retained in references; only repeat boundaries are blended.
for name,b in crops.items(): board.crop(b).save(D/'references'/f'crop_{name}.png')
def save(name,im): im.save(D/'textures'/f'{name}.png'); return im
def crop(name,size=(N,N)):return board.crop(crops[name]).resize(size,R)
def periodic(a,k=10):
 a=a.astype(float).copy()
 for axis in (1,0):
  b=np.swapaxes(a,axis,0); original=b.copy()
  for i in range(k):
   alpha=(1-i/k)*.5; avg=(original[i]+original[-1-i])*.5
   # identical outermost edge, smooth localized transition inward
   b[i]=original[i]*(1-2*alpha)+avg*(2*alpha); b[-1-i]=original[-1-i]*(1-2*alpha)+avg*(2*alpha)
 return np.uint8(np.rint(a).clip(0,255))
# Align horizontal cut points with the original mortar courses instead of blending whole stones.
# Four authored variants have seven comparable complete courses between the dark joints.
rows=[[507,530,556,581,602,626,646,669],[507,531,556,581,600,625,653,669],[507,530,555,581,601,626,646,669],[507,530,556,581,601,626,646,668]]
lefts=[172,389,604,820]
ends=np.rint(np.linspace(0,N,8)).astype(int)
variants=[]
for i,(ys,x) in enumerate(zip(rows,lefts)):
 out=Image.new('RGB',(N,N))
 for r in range(7):
  piece=board.crop((x,ys[r],x+189,ys[r+1])).resize((N,int(ends[r+1]-ends[r])),R)
  out.paste(piece,(0,int(ends[r])))
 variants.append(np.asarray(out).copy())
base=periodic(variants[0],k=2); yy,xx=np.indices((N,N)); d=np.minimum.reduce([xx,yy,N-1-xx,N-1-yy]);
# Preserve row structure; only the outermost two pixels are shared across variants.
w=np.clip((d-2)/3,0,1)[...,None]
for i,name in enumerate(['cobble_A','cobble_B','cobble_C','cobble_D']):
 a=base if i==0 else np.uint8(np.rint(periodic(variants[i],k=2)*w+base*(1-w)))
 save(name,Image.fromarray(a))
# Unmodified original large sample, also delivered as PNG.
save('cobble_original_large',board.crop(crops['cobble_A']))
# Neutral grey reference: extract uninterrupted 2m-sized square of the generated 12x10m panel.
gray=Image.open(D/'references/gray_ground_reference.png').convert('RGB'); print('gray',gray.size)
g=gray.crop((154,104,154+190,104+180)).resize((256,256),R); save('cobble_gray',Image.fromarray(periodic(np.asarray(g))))
# Secondary assets from the board. Decorative/transition crops aren't guaranteed autotile-ready.
for n,sz in [('curb_top',(256,48)),('curb_side',(256,48)),('step_riser',(256,48)),('dirt_transition',(256,256)),('grass_transition',(256,256)),('plaza_emblem',(256,256))]:save(n,crop(n,sz))
# Separate flat surface materials for geometrically correct curb/steps/slope.
for n in ['dirt','grass']:
 t=Image.open(D/'textures'/f'{n}_transition.png'); a=np.asarray(t.crop((185,0,256,256)).resize((256,256),R)); save(n,Image.fromarray(periodic(a)))
materials={}
def mat(name):
 if name not in materials:materials[name]=PBRMaterial(name=name,baseColorTexture=Image.open(D/'textures'/f'{name}.png').convert('RGB'),metallicFactor=0,roughnessFactor=1)
 return materials[name]
def mesh(qs,name):
 v=[]; f=[]; uv=[]
 for p,u,n in qs:
  a=len(v); p=np.asarray(p,float);v.extend(p);uv.extend(u); ff=np.array([[a,a+1,a+2],[a,a+2,a+3]])
  if np.dot(np.cross(p[1]-p[0],p[2]-p[0]),n)<0:ff=ff[:,::-1]
  f.extend(ff)
 return trimesh.Trimesh(vertices=v,faces=f,visual=TextureVisuals(uv=np.array(uv),material=mat(name)),process=False)
U=[(0,1),(1,1),(1,0),(0,0)]
def quad(p,n,u=U):return (p,u,n)
def box(s,name,x0,x1,z0,z1,bottom,top,topmat,sidemat=None,topuv=U):
 sm=sidemat or topmat
 q=quad([(x0,top,z0),(x1,top,z0),(x1,top,z1),(x0,top,z1)],(0,1,0),topuv);s.add_geometry(mesh([q],topmat),node_name=name+'_top')
 sides=[quad([(x0,bottom,z0),(x1,bottom,z0),(x1,top,z0),(x0,top,z0)],(0,0,-1)),quad([(x1,bottom,z0),(x1,bottom,z1),(x1,top,z1),(x1,top,z0)],(1,0,0)),quad([(x1,bottom,z1),(x0,bottom,z1),(x0,top,z1),(x1,top,z1)],(0,0,1)),quad([(x0,bottom,z1),(x0,bottom,z0),(x0,top,z0),(x0,top,z1)],(-1,0,0)),quad([(x0,bottom,z0),(x1,bottom,z0),(x1,bottom,z1),(x0,bottom,z1)],(0,-1,0))]
 s.add_geometry(mesh(sides,sm),node_name=name+'_sides')
def tile(name):
 s=trimesh.Scene();box(s,name,-1,1,-1,1,-.12,0,name,'curb_side');return s
def export(s,path):
 data=s.export(file_type='glb'); magic,ver,_=struct.unpack_from('<4sII',data); jlen,jtype=struct.unpack_from('<II',data,12); j=json.loads(data[20:20+jlen]);rest=data[20+jlen:];j['samplers']=[{'magFilter':9728,'minFilter':9728,'wrapS':33071,'wrapT':33071}];
 for t in j.get('textures',[]):t['sampler']=0
 b=json.dumps(j,separators=(',',':')).encode();b+=b' '*((-len(b))%4);path.write_bytes(struct.pack('<4sII',magic,ver,20+len(b)+len(rest))+struct.pack('<II',len(b),jtype)+b+rest)
def put(s,name):export(s,D/'models'/f'{name}.glb')
for n in ['cobble_A','cobble_B','cobble_C','cobble_D','cobble_gray','dirt_transition','grass_transition','plaza_emblem','dirt','grass']:put(tile(n),n+'_2m')
# Straight curb 2m x .28m and L corner 2m x 2m, 0.16m tall. Non-overlapping legs.
s=trimesh.Scene();box(s,'curb',-1,1,-.14,.14,0,.16,'curb_top','curb_side');put(s,'curb_straight_2m')
s=trimesh.Scene();box(s,'curb_x',-1,1,-1,-.72,0,.16,'curb_top','curb_side');box(s,'curb_z',.72,1,-.72,1,0,.16,'curb_top','curb_side',[(0,0),(0,1),(1,1),(1,0)]);put(s,'curb_corner_2m')
# Four 15cm risers, 50cm treads, real stairs. Height 0.60m.
s=trimesh.Scene()
for i in range(4):box(s,f'step{i}',-1,1,-1+i*.5,-.5+i*.5,0,.15*(i+1),'cobble_A','step_riser',[(0,1-i*.25),(1,1-i*.25),(1,.75-i*.25),(0,.75-i*.25)])
put(s,'stairs_2m_rise_060')
s=trimesh.Scene();box(s,'single_step',-1,1,-.25,.25,0,.15,'cobble_A','step_riser',[(0,1),(1,1),(1,.75),(0,.75)]);put(s,'single_step_2m_rise_015')
# Ramp, 2m wide/long, from y=0 to +0.6 along +Z. Closed wedge.
s=trimesh.Scene();p=[(-1,0,-1),(1,0,-1),(1,.6,1),(-1,.6,1)];s.add_geometry(mesh([quad(p,(0,1,0))],'cobble_A'),node_name='ramp_surface');s.add_geometry(mesh([quad([(-1,0,1),(1,0,1),(1,.6,1),(-1,.6,1)],(0,0,1)),quad([(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],(0,-1,0))],'curb_side'),node_name='ramp_base')
for sign in [-1,1]:
 v=np.array([(sign,0,-1),(sign,0,1),(sign,.6,1)]);f=np.array([[0,1,2]]);f=f if sign<0 else f[:,::-1];s.add_geometry(trimesh.Trimesh(vertices=v,faces=f,visual=TextureVisuals(uv=np.array([(0,0),(1,0),(1,1)]),material=mat('curb_side')),process=False),node_name=f'ramp_side_{sign}')
put(s,'ramp_2m_rise_060')
# 30 actual modules, A-dominant to avoid a moss checkerboard.
s=trimesh.Scene();rng=np.random.default_rng(24)
for i in range(6):
 for k in range(5):
  n=rng.choice(['cobble_A','cobble_B','cobble_C','cobble_D'],p=[.5,.2,.1,.2]);sub=tile(n)
  for node in sub.graph.nodes_geometry:
   tr,g=sub.graph[node];m=sub.geometry[g].copy();m.apply_transform(tr);m.apply_translation([2*i-5,0,2*k-4]);s.add_geometry(m,node_name=f'{i}_{k}_{node}')
put(s,'cobble_test_12x10m')
# Include grey-panel crop as a single reference ground, not asserted tileable.
# Crop removes dimension labels and external border; use original art, no generated preview.
full=gray.crop((155,104,1293,993)).resize((1536,1280),R);save('gray_panel_12x10',full)
s=trimesh.Scene();box(s,'gray_panel',-6,6,-5,5,-.12,0,'gray_panel_12x10','curb_side');put(s,'gray_reference_12x10m')
report={}
for p in sorted((D/'models').glob('*.glb')):
 q=trimesh.load(p,force='scene',process=False);raw=p.read_bytes();l=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+l]);binary=raw[28+l:];matches=[]
 for im in j.get('images',[]):
  v=j['bufferViews'][im['bufferView']];start=v.get('byteOffset',0);data=Image.open(io.BytesIO(binary[start:start+v['byteLength']])).convert('RGB');matches.append(any(data.size==x.size and np.array_equal(np.asarray(data),np.asarray(x)) for x in [Image.open(z).convert('RGB') for z in (D/'textures').glob('*.png')]))
 report[p.name]={'bounds_m':q.bounds.tolist(),'triangles':sum(len(q.geometry[q.graph[n][1]].faces) for n in q.graph.nodes_geometry),'textures':len(j.get('images',[])),'all_embedded_images_match_png':all(matches),'samplers':j['samplers'],'bytes':p.stat().st_size,'reloaded':True}
ims=[np.array(Image.open(D/'textures'/f'cobble_{n}.png')) for n in 'ABCD'];report['variant_border_pixels_equal']=all(np.array_equal(a[d<=2],ims[0][d<=2]) for a in ims);report['opposite_edges_equal']=all(np.array_equal(a[0],a[-1]) and np.array_equal(a[:,0],a[:,-1]) for a in ims);report['godot_runtime_test']=False;report['transition_autotile_verified']=False
(D/'validation.json').write_text(json.dumps(report,indent=2));print('models',len(list((D/'models').glob('*.glb'))), 'border',report['variant_border_pixels_equal'],report['opposite_edges_equal'])
