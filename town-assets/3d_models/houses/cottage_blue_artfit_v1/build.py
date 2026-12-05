from helpers import *
from PIL import ImageOps
# Design coordinates measured on displayed 1100x1375 and 1728x864 views.
def C(im,rect,wh,name):
 a=im.crop(tuple(round(v*(im.width/wh[0] if i%2==0 else im.height/wh[1])) for i,v in enumerate(rect)));a.save(T/(name+'.png'));return a
f=lambda rect,n:C(F,rect,(1100,1375),n)
sd=lambda rect,n:C(S,rect,(1728,864),n)
s=.0062; X=lambda x:(550-x)*s; Y=lambda y:(1137-y)*s
f((89,633,1019,1095),'front_wall');f((392,300,711,700),'front_gable')
f((209,390,331,537),'dormer_front');f((779,390,901,537),'dormer_right')
f((701,333,746,364),'tile');f((705,339,743,353),'roof_under');f((609,263,640,283),'gold');f((438,687,507,703),'wood')
sd((1383,110,1434,205),'chimney_stone');f((878,138,1004,158),'chimney_cap');f((876,163,1002,188),'chimney_top')
f((101,1028,142,1062),'stone');f((478,1110,520,1128),'step_face');f((478,1104,520,1110),'step_top');f((41,1096,1060,1135),'foundation_front')
# sides from four-view source. Lower brick courses included in wall texture.
sd((1171,259,1443,426),'right_wall');sd((319,650,579,817),'left_wall');sd((1095,649,1538,817),'rear_wall')
sd((1279,151,1336,222),'side_dormer');sd((1401,545,1464,614),'rear_dormer')
# Reuse a clean stone sample across uninterrupted step faces, without vertical joints.
for n in ['step_face','step_top']:
 a=Image.open(T/(n+'.png'));w,h=a.size;b=Image.new('RGB',(w*5,h))
 for i in range(5):b.paste(a if i%2==0 else ImageOps.mirror(a),(i*w,0))
 b.save(T/(n+'.png'))
# Wall projection, positive X = screen left viewed from -Z.
lo,hi=X(1019),X(89);z=2.25;e=Y(633);ridge=Y(282);base=Y(1095)
def fp(n,coords,zz,rect):
 a,b,c,d=rect;poly(n,[(X(x),Y(y),zz) for x,y in coords],(0,0,-1),[[(x-a)/(c-a),(d-y)/(d-b)] for x,y in coords])
fp('front_wall',[(89,1095),(1019,1095),(1019,633),(89,633)],-z,(89,633,1019,1095))
quad('rear_wall',[(lo,0,z),(hi,0,z),(hi,e,z),(lo,e,z)],(0,0,1))
quad('left_wall',[(hi,0,z),(hi,0,-z),(hi,e,-z),(hi,e,z)],(1,0,0));quad('right_wall',[(lo,0,-z),(lo,0,z),(lo,e,z),(lo,e,-z)],(-1,0,0))
# foundation front; crop original stone courses, avoiding plants standing outside house.
fp('foundation_front',[(41,1137),(1060,1137),(1060,1095),(41,1095)],-z-.035,(41,1096,1060,1135))
# stone base cap/floor, roof closes upper body
box('stone',(X(1060),0,-z-.02),(X(41),base,-z+.17));box('stone',(lo,0,-z+.02),(hi,.055,z));box('wood',(lo,e-.10,-z+.02),(hi,e,z-.02))
# Stone doorstep geometry aligns with original door opening, one uninterrupted width per step.
for k in range(3):
 w=1.73-k*.10; yy=(Y(1075)/3)*(k+1); zz=-z-.57+.17*k
 box('step_face',(-w/2,0,zz),(w/2,yy,-z-.005),top='step_top')
# Hip roof with true tiled surfaces. Rows and columns measured relative to art.
def tiled(p,rows,cols):
 p=np.array(p,float);slab('roof_under',p,.08,'wood')
 for j in range(rows):
  t=j/rows;u=min(1,(j+1)/rows+.018);a0=p[0]*(1-t)+p[3]*t;b0=p[1]*(1-t)+p[2]*t;a1=p[0]*(1-u)+p[3]*u;b1=p[1]*(1-u)+p[2]*u
  bs=sorted(set([0.,1.]+[float(v) for v in np.arange((-0.5 if j%2 else 0)/cols,1,1/cols) if .005<v<.995]))
  for a,b in zip(bs,bs[1:]):
   if b-a<.005:continue
   a+=.001;b-=.001
   slab('tile',[a0*(1-a)+b0*a+[0,.040,0],a0*(1-b)+b0*b+[0,.040,0],a1*(1-b)+b1*b+[0,.015,0],a1*(1-a)+b1*a+[0,.015,0]],.028,'roof_under')
L,R0=X(1086),X(14); hL,hR=X(961),X(160); Z=2.57; z0=.13
# roof bottom at upper wall, avoid obscuring facade
re=Y(620)
tiled([(R0,re,-Z),(L,re,-Z),(hL,ridge,-z0),(hR,ridge,-z0)],9,21)
tiled([(L,re,Z),(R0,re,Z),(hR,ridge,z0),(hL,ridge,z0)],9,21)
tiled([(R0,re,Z),(R0,re,-Z),(hR,ridge,-z0),(hR,ridge,z0)],9,14)
tiled([(L,re,-Z),(L,re,Z),(hL,ridge,z0),(hL,ridge,-z0)],9,14)
slab('ridge_tile',[(hL,ridge,-z0),(hR,ridge,-z0),(hR,ridge,z0),(hL,ridge,z0)],.05,'wood')
# ridge decor gold, copied from source. eave wooden trim.
box('wood',(L,re-.10,-Z-.03),(R0,re-.01,-Z+.05));box('wood',(L,re-.10,Z-.05),(R0,re-.01,Z+.03))
for xx in (L,R0):box('wood',(xx-.035,re-.10,-Z),(xx+.035,re-.01,Z))
box('gold',(hL,ridge+.045,-.10),(hR,ridge+.085,.10))
for xx in np.linspace(hL+.07,hR-.07,9):box('gold',(xx-.055,ridge+.035,-.14),(xx+.055,ridge+.17,.14))
def finial(x,z,y,sz=1):
 for r0,r1,a,b in [(.10,.10,0,.14),(.09,.05,.14,.21),(.05,.13,.21,.29),(.13,.004,.29,.53)]:
  for j in range(12):
   t=2*np.pi*j/12;v=t+2*np.pi/12;pts=[(x+r0*sz*np.cos(t),y+a*sz,z+r0*sz*np.sin(t)),(x+r0*sz*np.cos(v),y+a*sz,z+r0*sz*np.sin(v)),(x+r1*sz*np.cos(v),y+b*sz,z+r1*sz*np.sin(v)),(x+r1*sz*np.cos(t),y+b*sz,z+r1*sz*np.sin(t))];quad('gold',pts,(np.cos((t+v)/2),0,np.sin((t+v)/2)))
finial(hR,0,ridge+.06,.8)
# central gable artwork, same pixel coordinates as main wall. 3D roof and cheek surfaces.
fg=-2.68
fp('front_gable',[(392,700),(711,700),(711,552),(550,300),(392,552)],fg,(392,300,711,700))
poly('wood',[(X(550)-.18,Y(300),fg+.006),(X(550)+.18,Y(300),fg+.006),(X(550),Y(255),fg+.006)],(0,0,-1),[[0,0],[1,0],[.5,1]])
for px in [392,711]:
 xx=X(px);quad('wood',[(xx,Y(700),fg),(xx,Y(700),-z),(xx,Y(552),-z),(xx,Y(552),fg)],(1 if px==392 else -1,0,0))
quad('wood',[(X(392),Y(700),fg),(X(711),Y(700),fg),(X(711),Y(700),-z),(X(392),Y(700),-z)],(0,-1,0));crossroof(0,1.36,Y(249),Y(594),fg-.07,-.03,9,7)
finial(0,fg,Y(249),1.20)
# Dormers on front. Their face is placed forward of the roof at the lower sill.
def dormer(name,center,rect,front,back,peak,eave_y,bottom,roofhalf):
 a,b,c,d=rect;cx=X(center);w=(c-a)*s/2
 fp(name,[(a,bottom),(c,bottom),(c,eave_y),(center,peak),(a,eave_y)],front,rect)
 for sg in [-1,1]:
  xx=cx+sg*w;quad('wood',[(xx,Y(bottom),front),(xx,Y(bottom),back),(xx,Y(eave_y),back),(xx,Y(eave_y),front)],(sg,0,0))
 crossroof(cx,roofhalf,Y(peak-33),Y(eave_y+12),front-.04,back,4,4);finial(cx,front,Y(peak-33),.65)
dormer('dormer_front',270,(209,390,331,537),-2.18,-.45,390,438,537,.50)
dormer('dormer_right',840,(779,390,901,537),-2.18,-.45,390,438,537,.50)
# rear and side dormers using the appropriate four-view crop; reuse front-local construction then rotate.
def rotated_dormer(name,cx,cz,ang,localfront,localback,sz=.85):
 before={k:len(v) for k,v in parts.items()};w=.34*sz; h0=Y(537);h1=Y(440);h2=Y(394)
 poly(name,[(-w,h0,localfront),(w,h0,localfront),(w,h1,localfront),(0,h2,localfront),(-w,h1,localfront)],(0,0,-1),[[1,0],[0,0],[0,.68],[.5,1],[1,.68]])
 for sg in [-1,1]:
  x=sg*w;quad('wood',[(x,h0,localfront),(x,h0,localback),(x,h1,localback),(x,h1,localfront)],(sg,0,0))
 crossroof(0,w+.13,h2+.18,h1-.03,localfront-.04,localback,4,4)
 m=np.array([[np.cos(ang),0,np.sin(ang)],[0,1,0],[-np.sin(ang),0,np.cos(ang)]])
 for k,vs in parts.items():
  for i in range(before.get(k,0),len(vs)):
   p,fa,u=vs[i];vs[i]=(p@m.T+[cx,0,cz],fa,u)
rotated_dormer('rear_dormer',-1.55,0,np.pi,-2.15,-.46)
# hip sides: small dormer near side roof center, facing outwards
# The side elevations disagree with the front hip silhouette. Use flush roof windows rather than protruding roofs.
for sg in [-1,1]:
 def P(t,zz):
  outer=R0 if sg>0 else L; inner=hR if sg>0 else hL
  return (outer*(1-t)+inner*t+sg*.025,re*(1-t)+ridge*t+.055,zz)
 a,b=.32,.71; half=.25
 poly('side_dormer',[P(a,-half*sg),P(a,half*sg),P(b,half*sg),P(b,-half*sg)],(sg,1,0),[[0,0],[1,0],[1,1],[0,1]])
# front-left projecting window hood; original baked window kept under it.
a,b=X(91),X(393);y0=Y(722);y1=Y(795);zz=-z-.47
for j in range(3):
 t=j/3;u=(j+1)/3;za=-z-.02+t*(zz+z+.02);zb=-z-.02+u*(zz+z+.02);ya=y0+t*(y1-y0);yb=y0+u*(y1-y0)
 for i in range(7):
  aa=b+(a-b)*i/7;bb=b+(a-b)*(i+1)/7;slab('tile',[(bb,yb+.025,zb),(aa,yb+.025,zb),(aa,ya+.01,za),(bb,ya+.01,za)],.035,'wood')
box('wood',(b,y1-.06,zz-.025),(a,y1,zz+.05))
# chimney is a hollow 3D stack, right-hand rear quadrant as front artwork.
cx=X(940);cz=.35;cy=Y(475);top=Y(191)
box('chimney_stone',(cx-.35,cy,cz-.33),(cx+.35,top,cz+.33));box('chimney_cap',(cx-.43,top,cz-.40),(cx+.43,top+.13,cz+.40))
for x in [-.34,.0,.34]:box('chimney_top',(cx+x-.045,top+.13,cz-.31),(cx+x+.045,Y(151),cz+.31))
box('chimney_cap',(cx-.42,Y(151),cz-.39),(cx+.42,Y(135),cz+.39))
# Material export. Embedded originals, nearest sampler. Also geometry-only variant.
# Ridge uses same clean blue tile, not gold repeated across all shingles.
Image.open(T/'tile.png').save(T/'ridge_tile.png')
def export(textured):
 scene=trimesh.Scene()
 for name,items in parts.items():
  vs=[];fs=[];uv=[];off=0
  for p,fa,u in items:vs.append(p);fs.append(fa+off);uv.append(u);off+=len(p)
  mesh=trimesh.Trimesh(vertices=np.concatenate(vs),faces=np.concatenate(fs),process=False)
  col=[205,190,165,255] if name not in ['tile','roof_under','ridge_tile'] else [55,100,125,255]
  mat=PBRMaterial(name=name,baseColorFactor=[255]*4 if textured else col,baseColorTexture=Image.open(T/(name+'.png')) if textured else None,metallicFactor=0,roughnessFactor=1)
  mesh.visual=TextureVisuals(uv=np.concatenate(uv),material=mat);scene.add_geometry(mesh,node_name=name,geom_name=name)
 path=D/('cottage_blue_artfit_v1.glb' if textured else 'cottage_blue_geometry_v1.glb');scene.export(path)
 if textured:
  raw=path.read_bytes();jl,jtype=struct.unpack_from('<II',raw,12);j=json.loads(raw[20:20+jl]);rest=raw[20+jl:];j['samplers']=[{'magFilter':9728,'minFilter':9728,'wrapS':33071,'wrapT':33071}]
  for t in j['textures']:t['sampler']=0
  js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);path.write_bytes(struct.pack('<4sII',b'glTF',2,20+len(js)+len(rest))+struct.pack('<II',len(js),jtype)+js+rest)
 r=trimesh.load(path,force='scene',process=False);print(path.name,r.bounds,sum(len(m.faces) for m in r.geometry.values()));assert all(np.min(m.area_faces)>1e-10 for m in r.geometry.values());return r
r=export(True);g=export(False);assert np.allclose(r.bounds,g.bounds)
(D/'validation.json').write_text(json.dumps({'bounds':r.bounds.tolist(),'dimensions_W_D_H':r.extents[[0,2,1]].tolist(),'triangles':sum(len(m.faces) for m in r.geometry.values()),'materials':len(r.geometry),'sampler':'NEAREST','front':'-Z','up':'Y','godot_tested':False},indent=2))
