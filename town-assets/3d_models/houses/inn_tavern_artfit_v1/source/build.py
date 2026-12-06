from helpers import *
from PIL import ImageOps, ImageDraw
import cv2
F=F.resize((1408,1056),Image.Resampling.LANCZOS); S=S.resize((1728,864),Image.Resampling.LANCZOS)
B=Image.open(R/'rear.png').convert('RGB').resize((1728,864),Image.Resampling.LANCZOS)
# Pixel coordinate measurements on elevations; 200 px door height ~2.1m.
s=.0105; X=lambda x:(700-x)*s; Y=lambda y:(1012-y)*s
f=lambda rect,n:crop(F,rect,n)
f((542,177,569,195),'tile');f((550,182,562,187),'roof_under');f((510,139,549,156),'ridge_tile')
f((229,166,282,197),'stone');f((665,530,682,579),'wood');f((200,102,319,130),'chimney_cap');f((219,66,295,98),'chimney_top');f((211,132,305,281),'chimney_stone')
f((153,977,190,993),'step_face');f((153,973,190,977),'step_top');f((498,862,555,1008),'post_stone');f((126,962,485,1010),'terrace_foundation')
# Build a seamless horizontal tread from one uninterrupted stone, avoiding a center stripe.
for n in ['step_face','step_top']:
 Image.open(R/('approved_'+n+'.png')).convert('RGB').save(T/(n+'.png'))
# Front: retain the full painted wall. Regions behind protrusions are concealed by the corresponding 3D part.
f((185,405,1103,1011),'front_wall');f((150,655,245,1011),'left_annex');crop(S,(970,608,1308,751),'terrace_sidewall');f((913,742,1235,932),'terrace_front');f((913,932,1268,1011),'terrace_base')
# repair the tiny white background at the far right edge above the foundation.
base=Image.open(T/'terrace_base.png');base.paste(base.crop((292,0,319,31)),(328,0));base.save(T/'terrace_base.png')
f((630,107,1087,636),'front_gable');f((394,247,535,366),'dormer_front');f((482,603,869,935),'porch_front')
f((929,646,1199,706),'awning_top');f((919,707,1256,741),'awning_valance')
# Foundation and side walls: use clean architectural areas, with lower annex rebuilt separately.
crop(S,(285,350,640,794),'left_wall');crop(S,(1080,360,1441,529),'right_upper');crop(S,(1318,557,1440,794),'right_lower_bay');crop(S,(1465,560,1610,682),'right_annex')
crop(S,(340,546,588,756),'left_annex_side');crop(S,(340,546,588,756),'side_projection')
# Rear service door and storage goods removed, using original wall/stone samples. Keep upper balcony.
rear=B.crop((354,405,1406,818));
# Replace rear door and clutter with a coherent ground-floor wall. Copy a complete
# window bay for the storage area; remove the entry itself using clean stone courses.
# Keep the original upper beam and foundation courses.
block=B.crop((413,602,825,785)); block=block.resize((390,184),Image.Resampling.NEAREST)
rear.paste(block,(905-354,600-405))
# first bay: no door, no new door silhouette. Masonry texture with original horizontal course alignment.
blank=B.crop((524,742,577,783)); ww,hh=blank.size
wall=Image.new('RGB',(133,184))
for yy in range(0,184,hh):
 for xx in range(0,133,ww):wall.paste(blank if (yy//hh)%2==0 else ImageOps.mirror(blank),(xx,yy))
# Upper plaster panel from an original unbroken section, no remnants of an arched door.
wall.paste(B.crop((1018,507,1103,542)).resize((133,35),Image.Resampling.NEAREST),(0,0))
rear.paste(wall,(905-354,600-405))
# cover remnants of the storage canopy with the existing rear beam
beam=B.crop((905,561,1046,598)).resize((257,37),Image.Resampling.NEAREST)
rear.paste(beam,(1047-354,563-405));rear.save(T/'rear_wall.png')
crop(B,(208,595,350,815),'rear_annex');crop(B,(500,236,843,409),'rear_gable');crop(B,(1045,280,1169,385),'dormer_rear');crop(B,(542,500,815,552),'balcony_rail');crop(B,(523,555,850,585),'balcony_floor')
# Sign: remove white connected to crop boundary, preserve white beer foam inside.
a=np.array(F.crop((1100,372,1331,597)).convert('RGBA')); near=(a[:,:,:3].min(2)>218)&((a[:,:,:3].max(2)-a[:,:,:3].min(2))<25); num,lab,stats,cent=cv2.connectedComponentsWithStats(near.astype(np.uint8),8); border=set(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]])-{0};inside=np.zeros(near.shape,np.uint8);cv2.fillPoly(inside,[np.array([[53,92],[81,76],[150,76],[193,91],[204,115],[204,181],[176,207],[76,207],[51,183]])],1);a[:,:,3]=np.where(near & (inside==0),0,255);Image.fromarray(a).save(T/'sign.png')
# Basic projection and geometry. Y up, -Z front. Source x increases toward world -X.
def fp(n,coords,z,rect,back=False):
 a,b,c,d=rect;poly(n,[(X(x),Y(y),z) for x,y in coords],(0,0,1 if back else -1),[[(x-a)/(c-a),(d-y)/(d-b)] for x,y in coords])
def fr(n,r,z):a,b,c,d=r;fp(n,[(a,d),(c,d),(c,b),(a,b)],z,r)
def surface(n,p,norm):poly(n,p,norm,[[0,0],[1,0],[1,1],[0,1]])
lo,hi=X(1103),X(185);zf=-3.25;zb=3.25;e=Y(405);ridge=Y(140)
fr('front_wall',(185,405,1103,1011),zf)
surface('rear_wall',[(lo,0,zb),(hi,0,zb),(hi,e,zb),(lo,e,zb)],(0,0,1))
surface('left_wall',[(hi,0,zb),(hi,0,zf),(hi,e,zf),(hi,e,zb)],(1,0,0))
mid=Y(660)
surface('right_upper',[(lo,mid,zf),(lo,mid,zb),(lo,e,zb),(lo,e,zf)],(-1,0,0))
for i in range(3):
 a=zf+(zb-zf)*i/3;b=zf+(zb-zf)*(i+1)/3;surface('right_lower_bay',[(lo,0,a),(lo,0,b),(lo,mid,b),(lo,mid,a)],(-1,0,0))
box('stone',(lo,0,zf),(hi,.07,zb));box('wood',(lo,e-.09,zf),(hi,e,zb))
# Low left annex.
fr('left_annex',(150,655,245,1011),zf-.08)
xx0,xx1=X(245),X(150);ae=Y(655)
surface('left_annex_side',[(xx1,0,.8),(xx1,0,zf-.08),(xx1,ae,zf-.08),(xx1,ae,.8)],(1,0,0));surface('rear_annex',[(xx0,0,.8),(xx1,0,.8),(xx1,ae,.8),(xx0,ae,.8)],(0,0,1));box('stone',(xx0,0,zf-.08),(xx1,.10,.8))
# Roof shingles in batches; use a clean repeat for tile faces. Hip ends to match side slopes.
def tiled(p,rows,cols):
 p=np.array(p,float);slab('roof_under',p,.08,'wood')
 for j in range(rows):
  t=j/rows;u=min(1,(j+1)/rows+.014);a0=p[0]*(1-t)+p[3]*t;b0=p[1]*(1-t)+p[2]*t;a1=p[0]*(1-u)+p[3]*u;b1=p[1]*(1-u)+p[2]*u
  bs=sorted(set([0.,1.]+[float(v) for v in np.arange((-0.5 if j%2 else 0)/cols,1,1/cols) if .008<v<.992]))
  for a,b in zip(bs,bs[1:]):
   if b-a<.005:continue
   a+=.001;b-=.001
   slab('tile',[a0*(1-a)+b0*a+[0,.035,0],a0*(1-b)+b0*b+[0,.035,0],a1*(1-b)+b1*b+[0,.012,0],a1*(1-a)+b1*a+[0,.012,0]],.028,'roof_under')
L,H=X(1195),X(139);l,h=X(1147),X(365);Z=3.55;re=Y(400);rr=.12
for p,cols in [([(H,re,-Z),(L,re,-Z),(l,ridge,-rr),(h,ridge,-rr)],28), ([(L,re,Z),(H,re,Z),(h,ridge,rr),(l,ridge,rr)],28), ([(H,re,Z),(H,re,-Z),(h,ridge,-rr),(h,ridge,rr)],18), ([(L,re,-Z),(L,re,Z),(l,ridge,rr),(l,ridge,-rr)],18)]:tiled(p,10,cols)
# ridge segments, not metallic ornament
for a,b in zip(np.linspace(l,h,24)[:-1],np.linspace(l,h,24)[1:]):box('ridge_tile',(a,ridge+.015,-.15),(b-.008,ridge+.11,.15))
# Annex roof slopes from main wall toward left.
tiled([(X(115),Y(649),-3.55),(X(115),Y(649),.98),(X(235),Y(535),.98),(X(235),Y(535),-3.55)],5,12)
# Main large cross gable. Its lower façade is projecting, with side return surfaces.
rect=(630,107,1087,636);fp('front_gable',[(630,636),(1087,636),(1087,365),(858,107),(630,365)],-3.68,rect)
for px in (630,1087):
 xx=X(px);surface('wood',[(xx,Y(636),-3.68),(xx,Y(636),zf),(xx,Y(365),zf),(xx,Y(365),-3.68)],(1 if px==630 else -1,0,0))
crossroof(X(858),2.61,Y(67),Y(371),-3.80,.4,10,10)
# close the rear end of the projecting cross gable
fp('front_gable',[(630,365),(1087,365),(858,107)],.4,rect,True)
# Front dormer has face cut to its gable, not a rectangular crop over roof.
rect=(394,247,535,366);fp('dormer_front',[(394,366),(535,366),(535,289),(464,247),(394,289)],-3.02,rect)
crossroof(X(464),.87,Y(210),Y(298),-3.15,-1.12,5,5)
# Rear roof gable and dormer, aligned to main roof and mirror of source position.
def rearfp(n,coords,z,rect):
 a,b,c,d=rect;poly(n,[(lo+(x-354)/1052*(hi-lo),e+(405-y)*s*1.17,z) for x,y in coords],(0,0,1),[[(x-a)/(c-a),(d-y)/(d-b)] for x,y in coords])
rect=(500,236,843,409);rearfp('rear_gable',[(500,409),(843,409),(843,395),(672,236),(500,395)],3.65,rect)
# crossroof function builds from front; for rear use positive Z and reverse trim only approximate.
crossroof(lo+(672-354)/1052*(hi-lo),1.86,e+2.48,e+.04,1.0,3.72,8,7)
rect=(1045,280,1169,385);rearfp('dormer_rear',[(1045,385),(1169,385),(1169,320),(1108,280),(1045,320)],3.05,rect)
crossroof(lo+(1108-354)/1052*(hi-lo),.75,e+1.95,e+.48,1.10,3.17,5,5)
# Porch: project whole entrance surface to its own wall, roof above and step below.
rect=(482,603,869,935);fp('porch_front',[(482,935),(869,935),(869,711),(675,603),(482,711)],-4.12,rect)
for px in (482,869):
 xx=X(px);surface('wood',[(xx,Y(935),-4.12),(xx,Y(935),zf),(xx,Y(711),zf),(xx,Y(711),-4.12)],(1 if px==482 else -1,0,0))
crossroof(X(675),2.19,Y(576),Y(710),-4.27,-3.00,6,4)
# Entrance stone platform and three steps, no center seam.
box('stone',(X(855),0,-4.17),(X(495),Y(935),zf))
for i in range(3):
 ht=Y(935)*(i+1)/3;w=2.76-i*.14;cx=X(675);zz=-5.00+i*.28;box('step_face',(cx-w/2,0,zz),(cx+w/2,ht,-4.13),top='step_top')
for px in [520,830]:box('post_stone',(X(px)-.22,0,-4.85),(X(px)+.22,Y(895),-4.12))
# Terrace projects to the right; lower wall/railing painting on exterior, canopy is a real pitched slab.
fr('terrace_front',(913,742,1235,932),-4.05);fr('terrace_base',(913,932,1268,1011),-4.10)
xl,xr=X(1238),X(913);yt=Y(742);yb=Y(932)
surface('terrace_sidewall',[(xl,yb,-4.05),(xl,yb,-2.70),(xl,yt,-2.70),(xl,yt,-4.05)],(-1,0,0));surface('right_annex',[(xl,0,-2.70),(xr,0,-2.70),(xr,yt,-2.70),(xl,yt,-2.70)],(0,0,1));box('terrace_foundation',(X(1268),0,-4.075),(xr,yb,-2.70))
# Stripe top and valance use their distinct source images, no duplicated painted awning in front wall.
slab('awning_top',[(X(918),Y(707),-4.22),(X(1258),Y(707),-4.22),(X(1258),Y(626),-2.65),(X(918),Y(626),-2.65)],.045,'wood')
fr('awning_valance',(919,707,1256,741),-4.24)
for px in [940,1210]:box('wood',(X(px)-.055,yb,-4.04),(X(px)+.055,Y(741),-3.93))
# Attached sign: actual silhouette plane, behind it a physical timber bracket.
fr('sign',(1100,372,1331,597),-3.56)
box('wood',(X(1327),Y(421),-3.53),(X(1095),Y(402),-3.43))
# Chimneys from original: two separate towers, thick caps.
for px,py,zz in [(257,65,.68),(1026,28,.55)]:
 cx=X(px);top=Y(py+70);base=Y(325);box('chimney_stone',(cx-.47,base,zz-.40),(cx+.47,top,zz+.40));box('chimney_cap',(cx-.59,top,zz-.51),(cx+.59,top+.28,zz+.51));box('chimney_top',(cx-.35,top+.28,zz-.32),(cx+.35,Y(py),zz+.32))
# physical rear balcony, directly textured railing with base.
bl=lo+(475-354)/1052*(hi-lo);bh=lo+(880-354)/1052*(hi-lo);by=e-(555-405)*s*1.17
box('balcony_floor',(bl,by-.15,zb),(bh,by,zb+.48));surface('balcony_rail',[(bl,by,zb+.49),(bh,by,zb+.49),(bh,by+.58,zb+.49),(bl,by+.58,zb+.49)],(0,0,1))
for xx in [bl,bh]:box('wood',(xx-.035,by,zb),(xx+.035,by+.58,zb+.49))
# center at bottom of overall bounding box
allp=np.concatenate([p for items in parts.values() for p,fa,u in items]);center=(allp.min(0)+allp.max(0))/2;center[1]=allp[:,1].min()
for n,items in parts.items():parts[n]=[(p-center,fa,u) for p,fa,u in items]
# Export embedded texture GLB and geometry-only model, set nearest sampler explicitly.
def export(textured):
 scene=trimesh.Scene()
 for name,items in parts.items():
  vs=[];fs=[];uv=[];off=0
  for p,fa,u in items:vs.append(p);fs.append(fa+off);uv.append(u);off+=len(p)
  mesh=trimesh.Trimesh(vertices=np.concatenate(vs),faces=np.concatenate(fs),process=False)
  col=[205,190,165,255] if name not in ['tile','roof_under','ridge_tile'] else [145,56,37,255]
  mat=PBRMaterial(name=name,baseColorFactor=[255]*4 if textured else col,baseColorTexture=Image.open(T/(name+'.png')) if textured else None,metallicFactor=0,roughnessFactor=1,alphaMode='MASK' if textured and name=='sign' else 'OPAQUE',alphaCutoff=.5,doubleSided=name=='sign')
  mesh.visual=TextureVisuals(uv=np.concatenate(uv),material=mat);scene.add_geometry(mesh,node_name=name,geom_name=name)
 path=D/'models'/('inn_tavern_artfit_v1.glb' if textured else 'inn_tavern_geometry_v1.glb');scene.export(path)
 if textured:
  raw=path.read_bytes();jl,jtype=struct.unpack_from('<II',raw,12);j=json.loads(raw[20:20+jl]);rest=raw[20+jl:];j['samplers']=[{'magFilter':9728,'minFilter':9728,'wrapS':33071,'wrapT':33071}]
  for t in j['textures']:t['sampler']=0
  js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);path.write_bytes(struct.pack('<4sII',b'glTF',2,20+len(js)+len(rest))+struct.pack('<II',len(js),jtype)+js+rest)
 r=trimesh.load(path,force='scene',process=False);print(path.name,r.bounds,sum(len(m.faces) for m in r.geometry.values()));return r
r=export(True);g=export(False);assert np.allclose(r.bounds,g.bounds)
(D/'validation.json').write_text(json.dumps({'bounds':r.bounds.tolist(),'dimensions_W_D_H':r.extents[[0,2,1]].tolist(),'triangles':sum(len(m.faces) for m in r.geometry.values()),'materials':len(r.geometry),'sampler':'NEAREST','front':'-Z','up':'Y','godot_tested':False,'glb_reload':True},indent=2))
