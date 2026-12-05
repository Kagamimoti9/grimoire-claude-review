from helpers import *
from PIL import ImageOps
# Normalized reference coordinates: front and rear 864x432; each side 384x512.
# Source door leaf height is about 63 px -> 2.08 m. Arched transom is additional.
s=.033; X=lambda p:(432-p)*s; Y=lambda p:(425-p)*s

def rc(im,rect,dims,name):
 w,h=im.size; W,H=dims
 a=im.crop(tuple(round(q*(w/W if i%2==0 else h/H)) for i,q in enumerate(rect)))
 a.save(T/(name+'.png'));return a
f=lambda r,n:rc(F,r,(864,432),n)
b=lambda r,n:rc(B,r,(864,432),n)
r=lambda r,n:rc(S,r,(384,512),n)
l=lambda r,n:rc(Q,r,(384,512),n)
# Clean material patches, sampled from the approved art.
f((269,184,284,191),'tile');f((277,191,292,195),'roof_under');f((269,161,284,167),'ridge_tile');f((280,155,288,161),'gold')
b((365,382,412,413),'stone');f((346,291,352,307),'column');f((346,291,352,307),'wood')
f((365,397,499,401),'step_face');b((368,386,379,389),'step_top');b((365,382,389,412),'cheek')
f((132,235,145,241),'eave');f((132,155,147,161),'parapet')
f((56,152,111,170),'tower_cornice');f((48,172,118,413),'tower_front');b((48,172,118,413),'tower_rear')
r((166,209,194,270),'tower_side_top');r((166,286,199,450),'tower_side_lower')
f((319,164,353,413),'turret_front');b((319,164,353,413),'turret_rear');f((319,145,353,164),'turret_cornice')
f((158,176,196,225),'dormer');b((159,176,198,226),'dormer_rear')
# Whole wall panels retain windows, stonework, local shading, fixed planters and ivy.
for name,imfun,rect in [
 ('front_l',f,(120,241,309,414)),('front_r',f,(554,241,743,414)),
 ('rear_l',b,(120,244,310,414)),('rear_r',b,(553,244,743,414)),
 ('front_end_l',f,(15,241,48,414)),('front_end_r',f,(816,241,853,414)),
 ('rear_end_l',b,(15,245,48,414)),('rear_end_r',b,(816,245,853,414)),
 ('right_wall',r,(150,278,299,458)),('left_wall',l,(85,278,233,458)),
 ('central_front',f,(355,75,509,377)),('central_rear',b,(355,95,509,414)),
 ('end_side',r,(306,352,354,458)),('central_side',r,(151,280,299,458)),
 ('spire_tile',f,(76,114,88,122))]:imfun(rect,name)
# use facade UV aligned to source pixel coordinates

def fp(name,x0,x1,y0,y1,z,rear=False):
 a,b0=(X(x1),X(x0)) if rear else (X(x0),X(x1))
 quad(name,[(a,Y(y1),z),(b0,Y(y1),z),(b0,Y(y0),z),(a,Y(y0),z)],(0,0,1 if rear else -1))
def side(name,x,z0,z1,y0,y1,sg):
 a,b0=(z1,z0) if sg==1 else (z0,z1)
 quad(name,[(x,y0,a),(x,y0,b0),(x,y1,b0),(x,y1,a)],(sg,0,0))
def gable(name,coords,rect,z,rear=False):
 a,c,b0,d=rect
 p=[((-X(x) if rear else X(x)),Y(y),z) for x,y in coords]
 poly(name,p,(0,0,1 if rear else -1),[((x-a)/(b0-a),(d-y)/(d-c)) for x,y in coords])
# Main volume: facade art follows the full orthographic image. Tower gaps covered by the tower faces.
lo,hi=X(823),X(41); zf,zr=-4.4,4.4; base=Y(414); eave=Y(239); ridge=Y(160)
for a,b0 in zip(np.linspace(lo-.10,hi+.10,27)[:-1],np.linspace(lo-.10,hi+.10,27)[1:]):
 box('stone',(a,0,zf-.10),(b0,base,zr+.10))
for n,a,b0 in [('front_l',120,309),('front_r',554,743)]:fp(n,a,b0,241,414,zf)
for n,a,b0 in [('rear_l',120,310),('rear_r',553,743)]:fp(n,a,b0,244,414,zr,True)
# Backing surfaces only where covered by tower or central wall. Front wing boundaries filled by towers.
for a,b0 in [(41,120),(309,554),(743,823)]:
 fp('stone',a,b0,239,414,zf+.04);fp('stone',a,b0,239,414,zr-.04,True)
for sg,n in [(1,'left_wall'),(-1,'right_wall')]:
 for a,b0 in [(zf,0),(0,zr)]:side(n,sg*hi,a,b0,base,eave,sg)
# main hipped roof with continuous tile courses.
def tiled(p,rows,cols):
 p=np.array(p,float);slab('roof_under',p,.12,'wood')
 for j in range(rows):
  t0=j/rows;t1=min(1,(j+1)/rows+.016)
  a=p[0]*(1-t0)+p[3]*t0;b0=p[1]*(1-t0)+p[2]*t0;c=p[0]*(1-t1)+p[3]*t1;d=p[1]*(1-t1)+p[2]*t1
  edges=sorted(set([0.,1.]+[float(v) for v in np.arange(-.5/cols if j%2 else 0,1,1/cols) if .003<v<.997]))
  for u,v in zip(edges,edges[1:]):
   if v-u<.002:continue
   u+=.0008;v-=.0008
   slab('tile',[a*(1-u)+b0*u+[0,.049,0],a*(1-v)+b0*v+[0,.049,0],c*(1-v)+d*v+[0,.017,0],c*(1-u)+d*u+[0,.017,0]],.045,'roof_under')
L,R0=lo-.22,hi+.22;Z0,Z1=zf-.23,zr+.23;rl,rr=lo+1.7,hi-1.7;z0,z1=-.22,.22
for p,rows,cols in [([(L,eave,Z0),(R0,eave,Z0),(rr,ridge,z0),(rl,ridge,z0)],11,59), ([(R0,eave,Z1),(L,eave,Z1),(rl,ridge,z1),(rr,ridge,z1)],11,59), ([(L,eave,Z1),(L,eave,Z0),(rl,ridge,z0),(rl,ridge,z1)],10,19), ([(R0,eave,Z0),(R0,eave,Z1),(rr,ridge,z1),(rr,ridge,z0)],10,19)]:tiled(p,rows,cols)
box('ridge_tile',(rl,ridge-.04,z0),(rr,ridge+.09,z1))
for z in [z0-.035,z1+.035]:box('gold',(rl,ridge+.02,z-.045),(rr,ridge+.11,z+.045))
# eaves are thin stone cornices, kept away from painted windows.
for z in [Z0,Z1]:box('eave',(L,eave-.12,z-.08),(R0,eave+.01,z+.08))
for x in [L,R0]:box('eave',(x-.08,eave-.12,Z0),(x+.08,eave+.01,Z1))
# outer low annexes, roof shoulders visible beyond corner towers
for sg in [-1,1]:
 xa,xb=sorted([sg*hi,sg*X(12)]); za,zb=zf+.04,zr-.04
 box('stone',(xa,0,za),(xb,base,zb))
 nn='front_end_l' if sg==1 else 'front_end_r'; nr='rear_end_r' if sg==1 else 'rear_end_l'
 # wall panel mapping is upright on each side
 quad(nn,[(xb,base,za),(xa,base,za),(xa,eave,za),(xb,eave,za)],(0,0,-1))
 quad(nr,[(xa,base,zb),(xb,base,zb),(xb,eave,zb),(xa,eave,zb)],(0,0,1))
 for aa,bb in [(za,0),(0,zb)]:side('left_wall' if sg==1 else 'right_wall',sg*max(abs(xa),abs(xb)),aa,bb,base,eave,sg)
 # shallow lean-to hip roof, same eave, raised inner edge
 xi=sg*hi;xo=sg*X(8)
 tiled([(xo,eave,za-.14),(xo,eave,zb+.14),(xi,Y(185),zb+.14),(xi,Y(185),za-.14)],7,15)
 # close front/rear triangular ends
 for z,sgz in [(za,-1),(zb,1)]:poly('stone',[(xo,eave,z),(xi,eave,z),(xi,Y(185),z)],(0,0,sgz))
# Main central gables. Original glass, columns, banner and door are kept together.
cfront=zf-.42; crear=zr+.42; half=77*s; peak=Y(75); spring=Y(149)
gable('central_front',[(355,377),(509,377),(509,149),(432,75),(355,149)],(355,75,509,377),cfront)
# Rear roof gable adjusted upward to match the shared ridge; keep all UVs in source coordinates.
coords=[(355,414),(509,414),(509,165),(432,95),(355,165)]
yp=lambda y: y if y>=414 else (149+(y-165)*(414-149)/(414-165) if y>=165 else 75+(y-95)*(149-75)/(165-95))
poly('central_rear',[(-X(x),Y(yp(y)),crear) for x,y in coords],(0,0,1),[((x-355)/154,(414-y)/319) for x,y in coords])
# central mass below roof; front has raised entry landing.
box('stone',(-half,0,cfront+.015),(half,Y(377),zf+.08))
for sg in [-1,1]:
 side('column',sg*half,cfront,zf+.1,Y(377),spring,sg)
 side('column',sg*half,zr-.1,crear,base,spring,sg)
# Roof joining front and rear; front apex prioritized, rear gable lower and tucked under roof.
crossroof(0,half+.16,peak+.07,spring+.02,cfront-.10,crear+.10,10,20)
# gold verge and spire finials

def ring(x,z,r,y,N=12):return np.array([(x+r*np.sin(t),y,z-r*np.cos(t)) for t in np.arange(N)*2*np.pi/N-np.pi/N])
def rings(n,x,z,r0,y0,r1,y1,N=12):
 a=ring(x,z,r0,y0,N);b0=ring(x,z,r1,y1,N)
 for k in range(N):
  j=(k+1)%N;quad(n,[a[j],a[k],b0[k],b0[j]],(a[k]+a[j])/2-[x,y0,z])
def finial(x,z,y,sz=1):
 for a,c,b0,d in [(.16,0,.16,.10),(.16,.10,.095,.24),(.095,.24,.135,.34),(.135,.34,.015,.73)]:rings('gold',x,z,a*sz,y+c*sz,b0*sz,y+d*sz,12)
def spire(x,z,r0,y0,y1,N=8):
 for j in range(8):
  t0=j/8;t1=(j+1)/8;rr0=r0*(1-t0)+.09;rr1=r0*(1-t1)+.09
  yy0=y0+(y1-y0)*t0;yy1=y0+(y1-y0)*t1
  rings('tile',x,z,rr0,yy0,rr1,yy1,N)
  rings('roof_under',x,z,rr0+.025,yy0,rr0,yy0+.045,N)
 rings('gold',x,z,r0+.12,y0-.06,r0+.12,y0+.05,N)
 finial(x,z,y1,.85)
# central roof crown, real raised tower with tapered spire, located on central ridge
cy=Y(112); ct=Y(39)
box('stone',(-.69,cy,-3.10),(.69,peak+.12,-1.72));spire(0,-2.41,.98,peak+.12,ct,8)
# square/beveled tower front/back panels from source, plus side textures.
# Towers at both front and rear corners so both elevations remain consistent.
def tower(x,z,w,yh,roof_top,front_name,back_name,cornice,sgz,small=False):
 hw=w/2;depth=hw*1.04; zlo,zhi=z-depth,z+depth
 box('stone',(x-hw-.035,0,zlo-.035),(x+hw+.035,base,zhi+.035))
 # UVs preserved for facade; side walls use stone + arched window bands.
 quad(front_name,[(x+hw,base,zlo),(x-hw,base,zlo),(x-hw,yh,zlo),(x+hw,yh,zlo)],(0,0,-1))
 quad(back_name,[(x-hw,base,zhi),(x+hw,base,zhi),(x+hw,yh,zhi),(x-hw,yh,zhi)],(0,0,1))
 for sg in [-1,1]:
  side('turret_front' if small else 'tower_rear',x+sg*hw,zlo,zhi,base,yh,sg)
 # thin corner pilasters and projecting parapet, not on painted windows
 for xx in [x-hw,x+hw]:
  for zz in [zlo,zhi]:box('column',(xx-.045,base,zz-.045),(xx+.045,yh,zz+.045))
 box(cornice,(x-hw-.09,yh-.045,zlo-.09),(x+hw+.09,yh+.24,zhi+.09))
 spire(x,z,hw*1.17,yh+.24,roof_top,8)
 for xx in [x-hw,x+hw]:
  for zz in [zlo,zhi]:finial(xx,zz,yh+.24,.48 if small else .64)
# main towers span the front and rear source pixels 48..119 etc.
for x in [X(82),X(782)]:
 for z,sgz in [(zf+.68,-1),(zr-.68,1)]:
  tower(x,z,70*s,Y(169),Y(100)-(.57 if sgz==1 else 0),'tower_front','tower_rear','tower_cornice',sgz)
# smaller towers flanking the tall central gables. Their front edges align to central facade.
for x in [X(333),X(531)]:
 for z,sgz in [(zf+.05,-1),(zr-.05,1)]:
  tower(x,z,46*s,Y(164),Y(108)-(.57 if sgz==1 else 0),'turret_front','turret_rear','turret_cornice',sgz,True)
# Door landing and broad stone stairs, with continuous risers (no center seam).
landing=Y(377); ground_z=cfront-2.2
for k in range(9):
 y0=landing*k/9;y1=landing*(k+1)/9; zz=ground_z+2.10*k/9
 box('step_face',(-2.48,y0,zz),(2.48,y1,cfront+.035),top='step_top')
for sg in [-1,1]:
 x=sg*2.64
 for k in range(9):
  zz=ground_z+2.10*k/9;y=landing*(k+1)/9
  box('cheek',(x-.14,0,zz),(x+.14,y+.31,zz+.25))
 for zz,yy in [(ground_z,.62),(cfront-.15,landing+.55)]:box('column',(x-.22,0,zz-.13),(x+.22,yy,zz+.14))
# Dormer face from source; front & rear. Roof is separate geometry.
def dormer(x,z,sg):
 bot=Y(225);top=Y(176);shoulder=Y(193);hw=.52
 pp=[(x+hw,bot,z),(x-hw,bot,z),(x-hw,shoulder,z),(x,top,z),(x+hw,shoulder,z)]
 if sg==1:pp=[(2*x-q[0],q[1],q[2]) for q in pp]
 poly('dormer' if sg==-1 else 'dormer_rear',pp,(0,0,sg),[[0,0],[1,0],[1,.65],[.5,1],[0,.65]])
 for xx,nn in [(x+hw,1),(x-hw,-1)]:quad('stone',[(xx,bot,z),(xx,bot,z-sg*1.35),(xx,shoulder,z-sg*1.35),(xx,shoulder,z)],(nn,0,0))
 za,zb=sorted([z+sg*.09,z-sg*1.35]);crossroof(x,hw+.08,top+.06,shoulder-.03,za,zb,4,4)
 finial(x,z,top+.06,.42)
for px in [176,257,609,689]:
 for sg,z in [(-1,-3.80),(1,3.80)]:dormer(X(px),z,sg)
# Gold-lined ridge and finials between wings.
for x in [X(q) for q in [135,176,219,265,300,564,608,650,695,729]]:
 for z in [z0,z1]:
  box('parapet',(x-.11,ridge,z-.10),(x+.11,ridge+.20,z+.10))
# Export both GLBs. Actual texture sampler and embedded image count verified below.
colors={'stone':[173,154,144,255],'column':[200,177,156,255],'tile':[68,51,116,255],'roof_under':[46,35,82,255],'ridge_tile':[95,72,133,255],'gold':[214,159,65,255]}
def export(textured):
 scene=trimesh.Scene()
 for n,items in parts.items():
  vs=[];fs=[];uvs=[];off=0
  for p,fa,u in items:vs.append(p);fs.append(fa+off);uvs.append(u);off+=len(p)
  m=trimesh.Trimesh(vertices=np.concatenate(vs),faces=np.concatenate(fs),process=False);m.update_faces(m.area_faces>1e-10)
  mat=PBRMaterial(name=n,baseColorFactor=[255]*4 if textured else colors.get(n,[205,184,166,255]),baseColorTexture=Image.open(T/(n+'.png')).convert('RGB') if textured else None,metallicFactor=0,roughnessFactor=1,doubleSided=True)
  m.visual=TextureVisuals(uv=np.concatenate(uvs),material=mat);scene.add_geometry(m,node_name=n,geom_name=n)
 out=D/'models'/('academy_artfit_v1.glb' if textured else 'academy_geometry_v1.glb');scene.export(out)
 raw=out.read_bytes();jl,jtype=struct.unpack_from('<II',raw,12);j=json.loads(raw[20:20+jl]);rest=raw[20+jl:]
 if textured:
  j['samplers']=[{'magFilter':9728,'minFilter':9728,'wrapS':33071,'wrapT':33071}]
  for t in j['textures']:t['sampler']=0
  js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);out.write_bytes(struct.pack('<4sII',b'glTF',2,20+len(js)+len(rest))+struct.pack('<II',len(js),jtype)+js+rest)
 scene=trimesh.load(out,force='scene',process=False);assert all(np.isfinite(m.vertices).all() for m in scene.geometry.values());print(out.name,scene.bounds,sum(len(m.faces) for m in scene.geometry.values()),len(j.get('images',[])),out.stat().st_size);return scene,j,out
ss,j,out=export(True);gg,_,_=export(False);assert np.allclose(ss.bounds,gg.bounds)
(D/'validation.json').write_text(json.dumps({'bounds':ss.bounds.tolist(),'dimensions_W_D_H':ss.extents[[0,2,1]].tolist(),'triangles':sum(len(m.faces) for m in ss.geometry.values()),'materials':len(ss.geometry),'embedded_images':len(j['images']),'all_images_embedded':all('bufferView' in im for im in j['images']),'bytes':out.stat().st_size,'sampler':j['samplers'][0],'front':'-Z','up':'Y','reloaded':True,'godot_tested':False,'ground_props':False},indent=2))
