from helpers import *
from PIL import ImageDraw,ImageOps
F=F.resize((1100,1376),Image.Resampling.LANCZOS); S=S.resize((1728,864),Image.Resampling.LANCZOS); B=Image.open(R/'rear.png').convert('RGB').resize((1728,864),Image.Resampling.LANCZOS)
# Clean transparent pixels at the silhouette before rectangular facade crops.
from scipy.ndimage import distance_transform_edt
a=np.asarray(Image.open(R/'front.png').convert('RGBA').resize((1100,1376),Image.Resampling.LANCZOS)).copy(); invalid=a[:,:,3]<210; ix=distance_transform_edt(invalid,return_distances=False,return_indices=True); a[invalid,:3]=a[ix[0][invalid],ix[1][invalid],:3]; F=Image.fromarray(a[:,:,:3])
# Original front coordinates measured from the orthographic art. Door ~2.2m.
s=.0086; X=lambda x:(550-x)*s; Y=lambda y:(1094-y)*s
f=lambda rect,n:crop(F,rect,n)
f((660,429,700,455),'tile');f((660,437,676,446),'roof_under');f((620,353,657,368),'ridge_tile');f((46,1000,111,1045),'stone');f((704,721,727,841),'wood');f((886,320,1027,477),'chimney_stone');f((880,247,1029,273),'chimney_cap');f((880,292,1029,313),'chimney_band');f((50,1051,111,1090),'foundation');f((365,1060,500,1087),'step_face')
Image.open(R/'approved_step_top.png').convert('RGB').save(T/'step_top.png')
f((37,711,692,1094),'shop_front');f((270,380,665,694),'front_gable');f((152,452,272,658),'dormer_front');f((751,535,1045,711),'forge_gable');f((696,714,760,1094),'post_left');f((997,714,1065,1094),'post_right')
# Furnace back-wall: preserve flame, remove the painted anvil and pedestal, fill with masonry.
a=F.crop((760,716,998,1065)); patch=F.crop((813,1003,840,1057));
# use furnace side brickwork, with staggered horizontal seams; no anvil baked into the wall
for yy in range(960,1065,40):
 for xx in range(831,958,27):
  p=F.crop((812,1006,839,1046)) if yy>=1000 else F.crop((815,925,842,965));a.paste(p,(xx-760,yy-716))
# restore original hearth lip and keep flame; bottom is behind independent anvil position
a.paste(F.crop((820,945,979,960)),(60,229));a.save(T/'forge_wall.png')
f((292,688,527,710),'gable_beam');f((765,687,1030,710),'forge_beam');f((760,1065,998,1094),'forge_floor_edge')
# Side-wall crops omit props, titles and smoke. Left side has two windows, retaining timber panels.
crop(S,(327,429,650,753),'left_wall');crop(S,(325,265,516,426),'left_gable');crop(S,(1119,272,1393,428),'right_gable');crop(S,(1110,499,1209,747),'shop_return')
# Rear wall: central four bays only, crop sacks from the last bay and replace lower section.
r=B.crop((585,524,1320,796));r.paste(B.crop((1110,698,1192,753)).resize((85,55)),(1235-585,698-524));r.save(T/'rear_wall.png')
crop(B,(1075,250,1330,426),'rear_gable');crop(B,(548,318,688,431),'dormer_rear');crop(B,(1170,610,1280,742),'rear_forge');crop(B,(600,756,735,793),'floor_stone')
# Separate horizontal floor texture, staggered blocks, not a stretched wall strip.
brick=F.crop((46,1000,111,1045)).resize((80,52),Image.Resampling.NEAREST); floor=Image.new('RGB',(480,832))
for j in range(16):
 for i in range(-1,7):
  tile=brick if (i+j)%2 else ImageOps.mirror(brick);floor.paste(tile,(i*80+(40 if j%2 else 0),j*52))
floor.save(T/'floor_top.png')
# Plain supporting beams and masonry courses at the correct aspect ratio.
col=F.crop((46,960,112,1091));col.save(T/'column_stone.png')
F.crop((704,720,727,840)).save(T/'column_wood.png')
# Sign extends above eave; lower painted portion remains in original front. Bracket extracted separately.
a=F.crop((531,674,679,711));a.save(T/'sign_bracket.png')
# independent anvil is excluded from building; furnace remains an integral element.
def front(n,rect,z,coords=None):
 a,b,c,d=rect; coords=coords or [(a,d),(c,d),(c,b),(a,b)];poly(n,[(X(x),Y(y),z) for x,y in coords],(0,0,-1),[[(x-a)/(c-a),(d-y)/(d-b)] for x,y in coords])
def surf(n,p,norm):poly(n,p,norm,[[0,0],[1,0],[1,1],[0,1]])
def sidegable(n,x,frontz,backz,base,peak,norm):
 poly(n,[(x,base,frontz),(x,base,backz),(x,peak,(frontz+backz)/2)],norm,[[0,0],[1,0],[.5,1]])
def tiled(p,rows,cols):
 p=np.array(p,float);slab('roof_under',p,.07,'wood')
 for j in range(rows):
  a=j/rows;b=min(1,(j+1)/rows+.018);l0=p[0]*(1-a)+p[3]*a;r0=p[1]*(1-a)+p[2]*a;l1=p[0]*(1-b)+p[3]*b;r1=p[1]*(1-b)+p[2]*b
  edges=sorted(set([0.,1.]+[float(v) for v in np.arange(-.5/cols if j%2 else 0,1,1/cols) if .007<v<.993]))
  for u,v in zip(edges,edges[1:]):
   if v-u<.005:continue
   u+=.001;v-=.001;slab('tile',[l0*(1-u)+r0*u+[0,.037,0],l0*(1-v)+r0*v+[0,.037,0],l1*(1-v)+r1*v+[0,.014,0],l1*(1-u)+r1*u+[0,.014,0]],.028,'roof_under')
# Shop main solid volume. Front -Z, source left is world +X.
lo,hi=X(692),X(37);zf,zb=-2.9,2.9;e=Y(711);ridge=Y(365)
front('shop_front',(37,711,692,1094),zf)
surf('left_wall',[(hi,0,zb),(hi,0,zf),(hi,e,zf),(hi,e,zb)],(1,0,0))
surf('shop_return',[(lo,0,zf),(lo,0,zb),(lo,e,zb),(lo,e,zf)],(-1,0,0))
# rear art is narrower than front, map to both buildings without stretching too far
surf('rear_wall',[(X(1065),0,zb),(hi,0,zb),(hi,e,zb),(X(1065),e,zb)],(0,0,1))
box('foundation',(lo,0,zf),(hi,.065,zb));box('wood',(lo,e-.09,zf),(hi,e,zb))
# Main roof, ridge along X; actual sloped tiles. Slight hip-like end cap gables.
L,H=X(1090),X(5);l,h=X(900),X(198);Z=3.15
for sg in [-1,1]:
 tiled([(L,e+.025,sg*Z),(H,e+.025,sg*Z),(h,ridge,sg*.06),(l,ridge,sg*.06)],10,27)
# The two hipped ends reproduce the sloping front outline and close the roof volume.
tiled([(H,e+.025,Z),(H,e+.025,-Z),(h,ridge,-.06),(h,ridge,.06)],10,15)
tiled([(L,e+.025,-Z),(L,e+.025,Z),(l,ridge,.06),(l,ridge,-.06)],10,15)
for xx in np.linspace(l,h,19)[:-1]:box('ridge_tile',(xx,ridge+.02,-.10),(xx+(h-l)/18-.012,ridge+.11,.10))
# Central front cross-gable projects in front of main roof, preserved entire wall image.
front('front_gable',(270,380,665,694),-3.25,[(270,694),(665,694),(468,380)])
# fill return between roof edge and front gable using actual timber underlay
crossroof(X(468),1.80,Y(350),Y(705),-3.36,.10,10,9)
# Facade fascia hides the roof lip below the projecting gable.
surf('gable_beam',[(X(665),Y(716),-3.43),(X(270),Y(716),-3.43),(X(270),Y(686),-3.43),(X(665),Y(686),-3.43)],(0,0,-1))
# Front left dormer with triangular face and short roof
front('dormer_front',(152,452,272,658),-2.43,[(152,658),(272,658),(272,520),(212,452),(152,520)])
crossroof(X(212),.68,Y(428),Y(545),-2.56,-.95,5,5)
# rear small gable/dormer approximated from rear illustration
c=X(505); p=[(c-.58,e+.24,2.43),(c+.58,e+.24,2.43),(c+.58,e+1.11,2.43),(c,e+1.65,2.43),(c-.58,e+1.11,2.43)]
poly('dormer_rear',p,(0,0,1),[[0,0],[1,0],[1,.62],[.5,1],[0,.62]])
crossroof(c,.68,e+1.83,e+1.03,1.0,2.55,5,4)
# Forge annex: open front and right side. Actual back and shop side walls, floor, beams and columns.
fl,fh=X(1065),X(692);fz=-3.06; bz=2.9;fe=Y(711);ft=Y(510);cx=X(895)
box('floor_stone',(fl,0,fz),(fh,.14,bz),top='floor_top')
surf('forge_floor_edge',[(X(998),0,fz-.026),(X(760),0,fz-.026),(X(760),.14,fz-.026),(X(998),.14,fz-.026)],(0,0,-1))
# rear wall closes workshop; furnace wall placed behind open front, not at opening plane
front('forge_wall',(760,716,998,1065),-1.86)
# close rear of furnace and its sides as actual masonry block. No frontal occluding face.
fx0,fx1=X(998),X(760);fy=Y(716)
surf('stone',[(fx0,.14,-1.86),(fx0,.14,-.95),(fx0,fy,-.95),(fx0,fy,-1.86)],(-1,0,0));surf('stone',[(fx1,.14,-.95),(fx1,.14,-1.86),(fx1,fy,-1.86),(fx1,fy,-.95)],(1,0,0));box('stone',(fx0,.14,-.96),(fx1,fy,-.84))
# Front pillars are actual 3D columns with original full-height facing, no painted props.
for rect,nam in [((696,714,760,1094),'post_left'),((997,714,1065,1094),'post_right')]:
 a,b,c,d=rect;xl,xh=X(c),X(a);front(nam,rect,fz-.015);box('column_wood',(xl,Y(965),fz),(xh,fe,fz+.36));box('column_stone',(xl,0,fz),(xh,Y(965),fz+.36))
# mid/rear support pillars on open side
for z in [-.12,2.62]:
 box('column_stone',(fl,0,z-.18),(fl+.48,.85,z+.18));box('column_wood',(fl+.06,.85,z-.12),(fl+.42,fe,z+.12))
box('wood',(fl,fe-.20,fz),(fh,fe+.02,fz+.25));box('wood',(fl,fe-.22,fz),(fl+.25,fe+.01,bz));box('wood',(fh-.24,fe-.22,fz),(fh,fe+.01,bz))
# rear and front gable geometry, roof spans full depth of annex.
front('forge_gable',(751,535,1045,711),fz-.05,[(751,711),(1045,711),(895,535)])
# wider gable edges are actual roof trim; roof not a painted flat plane
crossroof(cx,1.57,ft,fe,-3.25,3.10,7,15)
surf('forge_beam',[(X(1040),Y(716),-3.32),(X(750),Y(716),-3.32),(X(750),Y(686),-3.32),(X(1040),Y(686),-3.32)],(0,0,-1))
poly('rear_gable',[(fl,fe,3.10),(fh,fe,3.10),(cx,ft,3.10)],(0,0,1),[[0,0],[1,0],[.5,1]])
# Forge fascia and back upper wall use painted masonry/wood.

# Chimney aligned to furnace, actual stone shaft and copper bands.
c=X(949);z=-1.41;bottom=Y(720);top=Y(315)
box('chimney_stone',(c-.58,bottom,z-.52),(c+.58,Y(477),z+.52));box('chimney_stone',(c-.58,Y(477),z-.52),(c+.58,top,z+.52));box('chimney_band',(c-.64,Y(510),z-.59),(c+.64,Y(477),z+.59));box('chimney_band',(c-.64,top,z-.59),(c+.64,top+.16,z+.59));box('chimney_stone',(c-.51,top+.16,z-.46),(c+.51,Y(273),z+.46));box('chimney_cap',(c-.67,Y(273),z-.63),(c+.67,Y(244),z+.63))
# Door step, front already has original stone texture, small geometric extension.
for i in range(2):box('step_face',(X(505)+i*.02,0,zf-.45+i*.19),(X(364)-i*.02,.095*(i+1),zf+.005),top='step_top')
# bracket portion above the eave; lower sign already in facade.
front('sign_bracket',(531,674,679,711),-3.45)
# Small metal/gold finials reconstructed as solids, rather than baking them into roof.
def finial(x,y,z):
 for a,b,w in [(0,.08,.23),(.08,.17,.16)]:box('chimney_cap',(x-w/2,y+a,z-w/2),(x+w/2,y+b,z+w/2))
 # diamond shape
 vs=[(x,y+.17,z),(x-.10,y+.30,z),(x,y+.30,z-.10),(x+.10,y+.30,z),(x,y+.30,z+.10),(x,y+.47,z)]
 for j in range(4):k=1+j;l=1+(j+1)%4;poly('chimney_cap',[vs[0],vs[k],vs[l]]);poly('chimney_cap',[vs[5],vs[l],vs[k]])
for x,y,z in [(X(468),Y(350),-3.30),(X(212),Y(428),-2.55),(cx,ft,-3.23),(h-.05,ridge,0),(l+.05,ridge,0)]:finial(x,y,z)
# Normalize origin to ground center, meter units.
allp=np.concatenate([p for items in parts.values() for p,fa,u in items]); center=(allp.min(0)+allp.max(0))/2;center[1]=allp[:,1].min()
for n,items in parts.items():parts[n]=[(p-center,fa,u) for p,fa,u in items]
def export(textured):
 scene=trimesh.Scene()
 for n,items in parts.items():
  vs=[];fs=[];uv=[];off=0
  for p,fa,u in items:vs.append(p);fs.append(fa+off);uv.append(u);off+=len(p)
  m=trimesh.Trimesh(vertices=np.concatenate(vs),faces=np.concatenate(fs),process=False)
  color=[110,108,119,255] if n in ['tile','roof_under','ridge_tile'] else [192,176,154,255]
  mat=PBRMaterial(name=n,baseColorFactor=[255]*4 if textured else color,baseColorTexture=Image.open(T/(n+'.png')) if textured else None,metallicFactor=0,roughnessFactor=1)
  m.visual=TextureVisuals(uv=np.concatenate(uv),material=mat);scene.add_geometry(m,node_name=n,geom_name=n)
 path=D/'models'/('equipment_forge_artfit_v1.glb' if textured else 'equipment_forge_geometry_v1.glb');scene.export(path)
 if textured:
  raw=path.read_bytes();jl,jtype=struct.unpack_from('<II',raw,12);j=json.loads(raw[20:20+jl]);rest=raw[20+jl:];j['samplers']=[{'magFilter':9728,'minFilter':9728,'wrapS':33071,'wrapT':33071}]
  for t in j['textures']:t['sampler']=0
  js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);path.write_bytes(struct.pack('<4sII',b'glTF',2,20+len(js)+len(rest))+struct.pack('<II',len(js),jtype)+js+rest)
 r=trimesh.load(path,force='scene',process=False);print(path.name,r.bounds,sum(len(m.faces) for m in r.geometry.values()));return r,path
r,p=export(True);g,gp=export(False);assert np.allclose(r.bounds,g.bounds); matches={m.visual.material.name:np.array_equal(np.asarray(m.visual.material.baseColorTexture.convert('RGBA')),np.asarray(Image.open(T/(m.visual.material.name+'.png')).convert('RGBA'))) for m in r.geometry.values()};assert all(matches.values());
(D/'validation.json').write_text(json.dumps({'bounds':r.bounds.tolist(),'dimensions_W_D_H':r.extents[[0,2,1]].tolist(),'triangles':sum(len(m.faces) for m in r.geometry.values()),'materials':len(r.geometry),'embedded_textures_matching_source':matches,'glb_bytes':p.stat().st_size,'sampler':'NEAREST','front':'-Z','up':'Y','godot_tested':False,'glb_reload':True},indent=2))
