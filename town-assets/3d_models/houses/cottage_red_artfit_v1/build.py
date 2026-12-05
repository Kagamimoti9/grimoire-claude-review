from helpers import *
from PIL import ImageDraw,ImageOps
# Coordinates measured on the selected lower design board, normalized to 1728 x 864.
F=F.resize((1728,864),Image.Resampling.LANCZOS)
S=S.resize((1536,1024),Image.Resampling.LANCZOS)
# Remove central ring by restoring same wood grain directly above it. Add a real edge knob.
grain=F.crop((244,484,277,495)).resize((33,36),Image.Resampling.BILINEAR)
mask0=np.full((36,33),255,np.uint8);mask0[:2,:]=128;mask0[-2:,:]=128;mask0[:,:1]=128;mask0[:,-1:]=128
F.paste(grain,(244,494),Image.fromarray(mask0))
blue=Image.open(R/'blue_knob_reference.png').convert('RGB').resize((1100,1375))
knob=blue.crop((585,942,619,976)).resize((15,15),Image.Resampling.NEAREST)
mask=Image.new('L',(15,15));ImageDraw.Draw(mask).ellipse((0,0,14,14),fill=255)
F.paste(knob,(289,501),mask)
# source material swatches from board
f=lambda rect,n:crop(F,rect,n)
f((178,203,202,222),'tile');f((179,206,200,214),'roof_under');f((178,203,202,222),'ridge_tile')
f((602,703,625,718),'stone');f((692,710,715,727),'wood');f((420,177,432,185),'gold')
f((543,153,590,211),'chimney_stone');f((533,101,596,111),'chimney_cap');f((204,594,220,602),'step_face');f((204,587,220,592),'step_top')
# rebuild behind the protruding bay, not visible in front but needed in side views.
wall=F.crop((102,354,626,579)); stone=Image.open(T/'stone.png').convert('RGB');sw,sh=stone.size
patch=Image.new('RGB',(182,160));
for y in range(0,160,sh):
 for x in range(0,182,sw):patch.paste(stone,(x,y))
wall.paste(patch,(412-102,386-354));wall.save(T/'front_wall.png')
# clean the ground flowers on the extreme left by restricting wall texture to actual structure; foliage on walls stays.
f((104,579,626,603),'foundation_front')
# side surfaces from the larger initial orthographic artwork and rear.
crop(S,(570,294,738,416),'right_wall');crop(S,(883,311,1072,416),'left_wall');crop(S,(1201,281,1484,417),'rear_wall')
crop(S,(1193,418,1491,437),'base_rear');crop(S,(573,417,738,437),'base_right');crop(S,(883,417,1073,437),'base_left')
f((154,262,287,405),'gable_left');f((400,216,600,381),'gable_right');f((320,225,393,310),'dormer_front')
crop(S,(1377,207,1427,262),'dormer_rear')
f((434,433,459,523),'bay_left');f((459,433,544,523),'bay_center');f((544,433,575,523),'bay_right')
f((415,527,590,546),'bay_sill');f((434,546,573,571),'bay_support')
# uninterrupted stone step face, repeat horizontally but no mortar stripe in the centre.
for n in ['step_face','step_top']:
 im=Image.open(T/(n+'.png'));w,h=im.size;out=Image.new('RGB',(w*6,h))
 for i in range(6):out.paste(im if i%2==0 else ImageOps.mirror(im),(i*w,0))
 out.save(T/(n+'.png'))
for n in ['step_face','step_top']:Image.open(R/(n+'.png')).save(T/(n+'.png'))
# Scale from arched door (roughly 2m), rather than numbers printed on concept board.
s=.0118;X=lambda x:(364-x)*s;Y=lambda y:(603-y)*s
z=2.38;lo,hi=X(626),X(102);e=Y(354);ridge=Y(180);base=Y(579)
def fp(n,coords,zz,rect):
 a,b,c,d=rect;poly(n,[(X(x),Y(y),zz) for x,y in coords],(0,0,-1),[[(x-a)/(c-a),(d-y)/(d-b)] for x,y in coords])
fp('front_wall',[(102,579),(626,579),(626,354),(102,354)],-z,(102,354,626,579))
quad('rear_wall',[(lo,base,z),(hi,base,z),(hi,e,z),(lo,e,z)],(0,0,1))
quad('left_wall',[(hi,base,z),(hi,base,-z),(hi,e,-z),(hi,e,z)],(1,0,0));quad('right_wall',[(lo,base,-z),(lo,base,z),(lo,e,z),(lo,e,-z)],(-1,0,0))
fp('foundation_front',[(104,603),(626,603),(626,579),(104,579)],-z-.015,(104,579,626,603))
quad('base_rear',[(lo,0,z),(hi,0,z),(hi,base,z),(lo,base,z)],(0,0,1));quad('base_left',[(hi,0,z),(hi,0,-z),(hi,base,-z),(hi,base,z)],(1,0,0));quad('base_right',[(lo,0,-z),(lo,0,z),(lo,base,z),(lo,base,-z)],(-1,0,0))
box('stone',(lo,0,-z+.015),(hi,.045,z));box('wood',(lo,e-.08,-z+.015),(hi,e,z-.015))
# physical entry stair, centered on door and not on overall building center.
for k in range(2):
 cx=X(259);w=1.72-k*.13;yy=(Y(570)/2)*(k+1);zz=-z-.44+.20*k
 box('step_face',(cx-w/2,0,zz),(cx+w/2,yy,-z-.005),top='step_top')
# Main roof: actual hipped surfaces with individual stepped shingles.
def tiled(p,rows,cols):
 p=np.array(p,float);slab('roof_under',p,.075,'wood')
 for j in range(rows):
  t=j/rows;u=min(1,(j+1)/rows+.014);a0=p[0]*(1-t)+p[3]*t;b0=p[1]*(1-t)+p[2]*t;a1=p[0]*(1-u)+p[3]*u;b1=p[1]*(1-u)+p[2]*u
  bs=sorted(set([0.,1.]+[float(v) for v in np.arange((-0.5 if j%2 else 0)/cols,1,1/cols) if .005<v<.995]))
  for a,b in zip(bs,bs[1:]):
   if b-a<.005:continue
   a+=.001;b-=.001
   slab('tile',[a0*(1-a)+b0*a+[0,.035,0],a0*(1-b)+b0*b+[0,.035,0],a1*(1-b)+b1*b+[0,.012,0],a1*(1-a)+b1*a+[0,.012,0]],.028,'roof_under')
L,H=X(655),X(65);l,h=X(548),X(150);Z=2.64;re=Y(348);rr=.12
for p,cols in [([(H,re,-Z),(L,re,-Z),(l,ridge,-rr),(h,ridge,-rr)],21), ([(L,re,Z),(H,re,Z),(h,ridge,rr),(l,ridge,rr)],21), ([(H,re,Z),(H,re,-Z),(h,ridge,-rr),(h,ridge,rr)],14), ([(L,re,-Z),(L,re,Z),(l,ridge,rr),(l,ridge,-rr)],14)]:tiled(p,9,cols)
box('wood',(L,re-.10,-Z-.035),(H,re-.015,-Z+.04));box('wood',(L,re-.10,Z-.04),(H,re-.015,Z+.035))
box('gold',(l,ridge+.04,-rr),(h,ridge+.10,rr))
for xx in np.linspace(l,h,9):box('gold',(xx-.05,ridge+.035,-.15),(xx+.05,ridge+.14,.15))
def finial(x,z,y,sz=1):
 for r0,r1,a,b in [(.10,.10,0,.12),(.09,.05,.12,.19),(.05,.13,.19,.28),(.13,.004,.28,.52)]:
  for j in range(12):
   t=2*np.pi*j/12;v=t+2*np.pi/12;pts=[(x+r0*sz*np.cos(t),y+a*sz,z+r0*sz*np.sin(t)),(x+r0*sz*np.cos(v),y+a*sz,z+r0*sz*np.sin(v)),(x+r1*sz*np.cos(v),y+b*sz,z+r1*sz*np.sin(v)),(x+r1*sz*np.cos(t),y+b*sz,z+r1*sz*np.sin(t))];quad('gold',pts,(np.cos((t+v)/2),0,np.sin((t+v)/2)))
finial(h,0,ridge+.08,.75)
# Gable faces are directly projected using the selected artwork's pixel coordinates.
def gable(n,rect,center,peak,eave,bottom,front,back,half,roofpeak,rooffoot,rows,cols):
 a,b,c,d=rect;fp(n,[(a,bottom),(c,bottom),(c,eave),(center,peak),(a,eave)],front,rect)
 for px in (a,c):
  xx=X(px);quad('stone',[(xx,Y(bottom),front),(xx,Y(bottom),back),(xx,Y(eave),back),(xx,Y(eave),front)],(1 if px==a else -1,0,0))
 crossroof(X(center),half,Y(roofpeak),Y(rooffoot),front-.055,back,rows,cols)
 finial(X(center),front,Y(roofpeak),.65)
gable('gable_left',(154,262,287,405),220,262,345,405,-2.79,-.45,1.08,232,352,7,7)
gable('gable_right',(400,216,600,381),500,216,333,381,-2.80,-.25,1.36,187,337,9,7)
gable('dormer_front',(320,225,393,310),357,225,260,310,-1.95,-.30,.63,198,268,5,4)
# Back dormer, with its own source material. Small 3D volume rather than painted roof window.
before={k:len(v) for k,v in parts.items()};
quad('dormer_rear',[(-.36,Y(315),-1.87),(.36,Y(315),-1.87),(.36,Y(243),-1.87),(-.36,Y(243),-1.87)],(0,0,-1));crossroof(0,.49,Y(225),Y(260),-1.92,-.48,4,4)
for k,vs in parts.items():
 for i in range(before.get(k,0),len(vs)):
  p,fa,u=vs[i];vs[i]=(p*np.array([-1,1,-1])+[-1.38,0,0],fa,u)
# Bay window: three genuinely different projected facets. Sill and canopy also follow outline.
xs=[415,452,549,590];zs=[-z-.10,-z-.58,-z-.58,-z-.10];yb,yt=Y(526),Y(429)
for i,n in enumerate(['bay_left','bay_center','bay_right']):
 a,b=xs[i:i+2];za,zb=zs[i:i+2];quad(n,[(X(a),yb,za),(X(b),yb,zb),(X(b),yt,zb),(X(a),yt,za)],(0,0,-1))
 # actual projecting stone sill
 qa,qb=X(a),X(b);p=[(qa,yb+.014,za-.035),(qb,yb+.014,zb-.035),(qb,yb+.014,-z+.015),(qa,yb+.014,-z+.015)]
 slab('stone',p,.18,'stone')
 quad('bay_sill',[(qa,yb-.166,za-.038),(qb,yb-.166,zb-.038),(qb,yb+.014,zb-.038),(qa,yb+.014,za-.038)],(0,0,-1))
 # four rows of canopy shingles, matching the bay depth
 a0=np.array([qa,yt+.04,za-.08]);b0=np.array([qb,yt+.04,zb-.08]);a1=np.array([qa*.86+X(502)*.14,Y(382),-z-.025]);b1=np.array([qb*.86+X(502)*.14,Y(382),-z-.025])
 tiled([a0,b0,b1,a1],4,max(2,int(abs(qb-qa)/.29)))
# bay underside brackets and backing
for xx in [X(452),X(551)]:box('stone',(xx-.12,yb-.43,-z-.27),(xx+.12,yb-.16,-z+.015))
# chimney, actual stone body and raised cap
cx=X(568);cz=.62;top=Y(152);box('chimney_stone',(cx-.34,Y(300),cz-.30),(cx+.34,top,cz+.30));box('chimney_cap',(cx-.43,top,cz-.38),(cx+.43,top+.12,cz+.38))
for q in [-.28,0,.28]:box('chimney_stone',(cx+q-.045,top+.12,cz-.26),(cx+q+.045,Y(111),cz+.26))
box('chimney_cap',(cx-.40,Y(111),cz-.35),(cx+.40,Y(100),cz+.35))
# decorative golden crest: use exact artwork silhouette as alpha-masked plane, paired with real ridge.
crest=F.crop((303,117,411,180)).convert('RGBA');arr=np.array(crest);r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2];keep=(r.astype(int)>g.astype(int)+8)&(g>65)&(r>115);arr[:,:,3]=np.where(keep,255,0);Image.fromarray(arr).save(T/'crest.png')
fp('crest',[(303,180),(411,180),(411,117),(303,117)],-.16,(303,117,411,180));
# Export embedded textures. GLB material alpha mask for crest; nearest sampling.
def export(textured):
 scene=trimesh.Scene()
 for name,items in parts.items():
  vs=[];fs=[];uv=[];off=0
  for p,fa,u in items:vs.append(p);fs.append(fa+off);uv.append(u);off+=len(p)
  mesh=trimesh.Trimesh(vertices=np.concatenate(vs),faces=np.concatenate(fs),process=False)
  col=[205,190,165,255] if name not in ['tile','roof_under','ridge_tile'] else [145,56,37,255]
  mat=PBRMaterial(name=name,baseColorFactor=[255]*4 if textured else col,baseColorTexture=Image.open(T/(name+'.png')) if textured else None,metallicFactor=0,roughnessFactor=1,alphaMode='MASK' if textured and name=='crest' else 'OPAQUE',alphaCutoff=.5,doubleSided=name=='crest')
  mesh.visual=TextureVisuals(uv=np.concatenate(uv),material=mat);scene.add_geometry(mesh,node_name=name,geom_name=name)
 path=D/('cottage_red_artfit_v1.glb' if textured else 'cottage_red_geometry_v1.glb');scene.export(path)
 if textured:
  raw=path.read_bytes();jl,jtype=struct.unpack_from('<II',raw,12);j=json.loads(raw[20:20+jl]);rest=raw[20+jl:];j['samplers']=[{'magFilter':9728,'minFilter':9728,'wrapS':33071,'wrapT':33071}]
  for t in j['textures']:t['sampler']=0
  js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);path.write_bytes(struct.pack('<4sII',b'glTF',2,20+len(js)+len(rest))+struct.pack('<II',len(js),jtype)+js+rest)
 r=trimesh.load(path,force='scene',process=False);print(path.name,r.bounds,sum(len(m.faces) for m in r.geometry.values()));assert all(np.min(m.area_faces)>1e-10 for m in r.geometry.values());return r
r=export(True);g=export(False);assert np.allclose(r.bounds,g.bounds)
(D/'validation.json').write_text(json.dumps({'bounds':r.bounds.tolist(),'dimensions_W_D_H':r.extents[[0,2,1]].tolist(),'triangles':sum(len(m.faces) for m in r.geometry.values()),'materials':len(r.geometry),'sampler':'NEAREST','front':'-Z','up':'Y','godot_tested':False},indent=2))
