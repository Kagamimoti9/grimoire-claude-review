from helpers import *
from PIL import ImageDraw,ImageOps
import shutil
# Source: latest approved 1536x1024 design sheet, upper orthographic panels.
F=F.resize((1536,1024)); S=F.copy()
# Remove ring and add round brass knob from approved blue house reference.
F.paste(F.crop((207,332,225,356)),(207,362))
blue=Image.open(R/'blue_knob_reference.png').convert('RGB').resize((1100,1375)); knob=blue.crop((585,942,619,976)).resize((11,11),Image.Resampling.LANCZOS)
m=Image.new('L',(11,11));ImageDraw.Draw(m).ellipse((0,0,10,10),fill=255);F.paste(knob,(211,371),m)
# Clear swatches of a single tile and wood / stone; avoid board frames.
for n,rect in {'tile':(1311,545,1341,570),'roof_under':(1313,548,1337,564),'ridge_tile':(1311,545,1341,570),'stone':(1374,533,1427,599),'wood':(285,299,388,306),'gold':(151,153,176,159),'chimney_stone':(1374,533,1427,599),'chimney_cap':(374,91,420,99),'chimney_top':(374,102,420,110),'front_right':(264,273,417,428),'front_left':(106,273,126,428),'porch':(126,243,263,428),'annex_front':(52,339,105,426),'left_wall':(878,289,1010,427),'right_wall':(597,287,731,428),'rear_wall':(1213,295,1483,427),'left_gable':(878,201,1010,289),'right_gable':(597,223,731,287),'dormer_front':(295,175,374,255),'dormer_rear':(1348,180,1410,259),'foundation_front':(270,428,416,444),'base_side':(609,427,732,443),'base_rear':(1214,428,1482,444)}.items():crop(F,rect,n)
# Clean texture edges: front's lowest row is replaced with dedicated stone geometry.
from PIL import ImageEnhance
patch=F.crop((1379,535,1406,546))
strip=Image.new('RGB',(patch.width*4,patch.height))
for i in range(4):strip.paste(patch if i%2==0 else ImageOps.mirror(patch),(i*patch.width,0))
arr=np.array(strip);arr[0]=np.minimum(arr[0].astype(float)*1.22,255).astype('uint8');arr[-1]=(arr[-1]*.82).astype('uint8');strip=Image.fromarray(arr)
strip.save(T/'step_face.png')
ImageEnhance.Brightness(strip).enhance(1.17).save(T/'step_top.png')
# Chimney masonry: repeat at the scale of the narrow shaft, not one enlarged stone patch.
ch=Image.open(T/'chimney_stone.png'); ch=ch.crop((0,0,ch.width,57)); tall=Image.new('RGB',(ch.width,ch.height*3))
for i in range(3):tall.paste(ch,(0,ch.height*i))
tall.save(T/'chimney_stone.png')
# Door from y=321..416, scale gives 1.81 m. Map left screen to +X, front -Z.
s=.019; X=lambda x:(231-x)*s;Y=lambda y:(444-y)*s
z=2.25;lo=X(417);hi=X(106);e=Y(273);base=Y(428);ridge=Y(155)
def fp(n,coords,zz,rect):
 a,b,c,d=rect;poly(n,[(X(x),Y(y),zz) for x,y in coords],(0,0,-1),[[(x-a)/(c-a),(d-y)/(d-b)] for x,y in coords])
def face_rect(n,rect,zz):
 a,b,c,d=rect;fp(n,[(a,d),(c,d),(c,b),(a,b)],zz,rect)
# Main walls. Behind the porch is a plain wall, invisible from the front.
face_rect('front_right',(264,273,417,428),-z)
face_rect('front_left',(106,273,126,428),-z)
quad('stone',[(X(126),base,-z),(X(264),base,-z),(X(264),e,-z),(X(126),e,-z)],(0,0,-1))
quad('rear_wall',[(lo,base,z),(hi,base,z),(hi,e,z),(lo,e,z)],(0,0,1))
quad('left_wall',[(hi,base,z),(hi,base,-z),(hi,e,-z),(hi,e,z)],(1,0,0))
quad('right_wall',[(lo,base,-z),(lo,base,z),(lo,e,z),(lo,e,-z)],(-1,0,0))
# Closed foundation with wall-specific textures.
box('stone',(lo,0,-z+.01),(hi,base-.01,z-.01))
quad('foundation_front',[(hi,0,-z),(lo,0,-z),(lo,base,-z),(hi,base,-z)],(0,0,-1))
quad('base_rear',[(lo,0,z),(hi,0,z),(hi,base,z),(lo,base,z)],(0,0,1))
quad('base_side',[(hi,0,z),(hi,0,-z),(hi,base,-z),(hi,base,z)],(1,0,0));quad('base_side',[(lo,0,-z),(lo,0,z),(lo,base,z),(lo,base,-z)],(-1,0,0))
box('wood',(lo,e-.045,-z+.015),(hi,e,z-.015))
# Main hip roof, shingle geometry; roof top slope defined from elevation.
def tiled(p,rows,cols):
 p=np.array(p,float);slab('roof_under',p,.075,'wood')
 for j in range(rows):
  t=j/rows;u=min(1,(j+1)/rows+.012);a0=p[0]*(1-t)+p[3]*t;b0=p[1]*(1-t)+p[2]*t;a1=p[0]*(1-u)+p[3]*u;b1=p[1]*(1-u)+p[2]*u
  edges=sorted(set([0.,1.]+[float(v) for v in np.arange((-0.5 if j%2 else 0)/cols,1,1/cols) if .008<v<.992]))
  for a,b in zip(edges,edges[1:]):
   if b-a<.008:continue
   a+=.0015;b-=.0015
   slab('tile',[a0*(1-a)+b0*a+[0,.035,0],a0*(1-b)+b0*b+[0,.035,0],a1*(1-b)+b1*b+[0,.012,0],a1*(1-a)+b1*a+[0,.012,0]],.029,'roof_under')
L,H=X(438),X(83);l,h=X(384),X(119);Z=2.57;re=Y(269);rr=.12
for p,c in [([(H,re,-Z),(L,re,-Z),(l,ridge,-rr),(h,ridge,-rr)],18), ([(L,re,Z),(H,re,Z),(h,ridge,rr),(l,ridge,rr)],18), ([(H,re,Z),(H,re,-Z),(h,ridge,-rr),(h,ridge,rr)],13), ([(L,re,-Z),(L,re,Z),(l,ridge,rr),(l,ridge,-rr)],13)]:tiled(p,9,c)
box('wood',(L,re-.12,-Z-.015),(H,re-.035,-Z+.04));box('wood',(L,re-.12,Z-.04),(H,re-.035,Z+.015));box('gold',(l,ridge+.035,-rr),(h,ridge+.095,rr))
for xx in np.linspace(l,h,10):box('gold',(xx-.045,ridge+.025,-.15),(xx+.045,ridge+.13,.15))
def finial(x,z,y,sz=1):
 for r0,r1,a,b in [(.10,.10,0,.10),(.09,.05,.10,.16),(.05,.12,.16,.24),(.12,.006,.24,.44)]:
  for j in range(10):
   t=2*np.pi*j/10;v=t+2*np.pi/10;quad('gold',[(x+r0*sz*np.cos(t),y+a*sz,z+r0*sz*np.sin(t)),(x+r0*sz*np.cos(v),y+a*sz,z+r0*sz*np.sin(v)),(x+r1*sz*np.cos(v),y+b*sz,z+r1*sz*np.sin(v)),(x+r1*sz*np.cos(t),y+b*sz,z+r1*sz*np.sin(t))],(np.cos((t+v)/2),0,np.sin((t+v)/2)))
finial(h,0,ridge+.09,.78)
# Project main porch including the door, lamp, local shadows and gable timber onto its own front plane.
front=-2.80;back=-1.92;cx=X(196)
fp('porch',[(126,428),(263,428),(263,298),(196,243),(126,298)],front,(126,243,263,428))
for px in (126,263):
 xx=X(px);quad('stone',[(xx,base,front),(xx,base,back),(xx,Y(298),back),(xx,Y(298),front)],(1 if px==126 else -1,0,0))
box('stone',(X(263),0,front+.012),(X(126),base-.01,back));crossroof(cx,1.49,Y(234),Y(295),front-.08,back,6,5);finial(cx,front,Y(234),.65)
# Door threshold at y=416, two stone steps, no central dark seam.
for k in range(2):
 w=2.02-k*.14;yy=Y(416)*(k+1)/2;zz=front-.43+.20*k
 box('step_face',(cx-w/2,0,zz),(cx+w/2,yy,front-.005),top='step_top')
# Left annex: lower mono-pitch roof and integrated timber face.
ax0,ax1=X(105),X(52);az=-2.14;ab=.40;ae=Y(339);at=Y(288)
face_rect('annex_front',(52,339,105,426),az)
quad('left_wall',[(ax1,base,ab),(ax1,base,az),(ax1,ae,az),(ax1,ae,ab)],(1,0,0))
quad('stone',[(ax0,base,az),(ax0,base,ab),(ax0,ae,ab),(ax0,ae,az)],(-1,0,0))
quad('left_wall',[(ax0,base,ab),(ax1,base,ab),(ax1,ae,ab),(ax0,ae,ab)],(0,0,1))
box('stone',(ax0,0,az+.01),(ax1,base,ab));
# Close the upper wedge beneath the annex's sloped roof.
for xx,sg in [(ax1,1),(ax0,-1)]:poly('wood',[(xx,ae,az),(xx,ae,ab),(xx,at,ab)],(sg,0,0))
quad('wood',[(ax0,ae,ab),(ax1,ae,ab),(ax1,at,ab),(ax0,at,ab)],(0,0,1))
tiled([(ax1+.18,ae+.025,az-.20),(ax0-.05,ae+.025,az-.20),(ax0-.05,at,ab+.05),(ax1+.18,at,ab+.05)],5,4)
# Front dormer is a small gabled volume with the source window kept as one coherent face.
def dormer(n,rect,center,peak,eave,bottom,fr,bk,half,rp,rf):
 a,b,c,d=rect;fp(n,[(a,bottom),(c,bottom),(c,eave),(center,peak),(a,eave)],fr,rect)
 for px in (a,c):
  xx=X(px);quad('wood',[(xx,Y(bottom),fr),(xx,Y(bottom),bk),(xx,Y(eave),bk),(xx,Y(eave),fr)],(1 if px==a else -1,0,0))
 crossroof(X(center),half,Y(rp),Y(rf),fr-.045,bk,5,4);finial(X(center),fr,Y(rp),.55)
dormer('dormer_front',(295,175,374,255),334,175,219,255,-2.12,-.72,.94,164,218)
# Side gables from side elevations: integrate over the hip, no duplicate roof windows.
def sidegable(n,sign,center,half,peak,eave):
 xx=(H-.025 if sign>0 else L+.025);inner=xx-sign*1.65;frontz=center-half;backz=center+half
 pts=[(xx,eave,frontz),(xx,eave,backz),(xx,peak,center)]
 if sign>0:uv=[[1,0],[0,0],[.5,1]]
 else:uv=[[0,0],[1,0],[.5,1]]
 poly(n,pts,(sign,0,0),uv)
 for side in [-1,1]:
  edge=center+side*(half+.13);tiled([(xx+sign*.045,eave-.015,edge),(inner,eave-.015,edge),(inner,peak+.08,center),(xx+sign*.045,peak+.08,center)],6,5)
sidegable('left_gable',1,0,1.47,Y(180),re);sidegable('right_gable',-1,0,1.47,Y(180),re)
# Back roof window, rotate a dedicated dormer through 180 degrees.
before={k:len(v) for k,v in parts.items()}
poly('dormer_rear',[(-.57,Y(259),-2.44),(.57,Y(259),-2.44),(.57,Y(211),-2.44),(0,Y(180),-2.44),(-.57,Y(211),-2.44)],(0,0,-1),[[0,0],[1,0],[1,.61],[.5,1],[0,.61]])
for xx,sg in [(-.57,-1),(.57,1)]:quad('wood',[(xx,Y(259),-2.44),(xx,Y(259),-.70),(xx,Y(211),-.70),(xx,Y(211),-2.44)],(sg,0,0))
crossroof(0,.69,Y(175),Y(211),-2.50,-.70,4,4)
for k,vs in parts.items():
 for i in range(before.get(k,0),len(vs)):
  p,fa,u=vs[i];vs[i]=(p*np.array([-1,1,-1])+[.9,0,0],fa,u)
# Chimney: projected masonry, open vent gap, three supporting posts, stone cap.
cx=X(398);cz=.54;ct=Y(128)
box('chimney_stone',(cx-.39,Y(251),cz-.34),(cx+.39,ct,cz+.34));box('stone',(cx-.47,ct,cz-.43),(cx+.47,ct+.14,cz+.43))
for q in [-.29,0,.29]:box('chimney_top',(cx+q-.058,ct+.14,cz-.28),(cx+q+.058,Y(100),cz+.28))
box('chimney_cap',(cx-.46,Y(100),cz-.38),(cx+.46,Y(89),cz+.38))
# Shift footprint center to origin, preserve Y=0.
allv=np.concatenate([p for vs in parts.values() for p,_,_ in vs]);offset=(allv.min(0)+allv.max(0))/2;offset[1]=allv[:,1].min()
for k,vs in parts.items():parts[k]=[(p-offset,fa,u) for p,fa,u in vs]
def export(textured):
 scene=trimesh.Scene()
 for name,items in parts.items():
  vs=[];fs=[];uv=[];off=0
  for p,fa,u in items:vs.append(p);fs.append(fa+off);uv.append(u);off+=len(p)
  mesh=trimesh.Trimesh(vertices=np.concatenate(vs),faces=np.concatenate(fs),process=False)
  col=[205,190,165,255] if name not in ('tile','roof_under','ridge_tile') else [83,113,59,255]
  mat=PBRMaterial(name=name,baseColorFactor=[255]*4 if textured else col,baseColorTexture=Image.open(T/(name+'.png')) if textured else None,metallicFactor=0,roughnessFactor=1)
  mesh.visual=TextureVisuals(uv=np.concatenate(uv),material=mat);scene.add_geometry(mesh,node_name=name,geom_name=name)
 path=D/('cottage_green_artfit_v1.glb' if textured else 'cottage_green_geometry_v1.glb');scene.export(path)
 raw=path.read_bytes();jl,jtype=struct.unpack_from('<II',raw,12);j=json.loads(raw[20:20+jl]);rest=raw[20+jl:]
 if textured:
  j['samplers']=[{'magFilter':9728,'minFilter':9728,'wrapS':33071,'wrapT':33071}]
  for t in j['textures']:t['sampler']=0
  js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);path.write_bytes(struct.pack('<4sII',b'glTF',2,20+len(js)+len(rest))+struct.pack('<II',len(js),jtype)+js+rest)
 r=trimesh.load(path,force='scene',process=False);assert all(np.min(m.area_faces)>1e-10 for m in r.geometry.values());return r,j,path
r,j,path=export(True);g,_,_=export(False);assert np.allclose(r.bounds,g.bounds)
report={'glb_reload':True,'bounds':r.bounds.tolist(),'dimensions_W_D_H':r.extents[[0,2,1]].tolist(),'triangles':sum(len(m.faces) for m in r.geometry.values()),'materials':len(j['materials']),'embedded_images':len(j['images']),'all_images_embedded':all('bufferView' in im for im in j['images']),'sampler':j['samplers'],'bytes':path.stat().st_size,'front':'-Z','up':'Y','godot_tested':False,'source':'approved concept board crops','nondegenerate_triangles':True}
(D/'validation.json').write_text(json.dumps(report,indent=2));print(report)
