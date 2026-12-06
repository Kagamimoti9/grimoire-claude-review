import numpy as np, math, random, json, struct, io, zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import trimesh
from trimesh.visual.material import PBRMaterial
from trimesh.visual.texture import TextureVisuals
from scipy.ndimage import gaussian_filter
from scipy.interpolate import PchipInterpolator
from numba import njit
ROOT=Path(__file__).parent
rng=np.random.default_rng(83)
# Palette approximated visually from the recovered reference, not sampled from original pixels.
SPECS=[('oak_sun',6.4,3.65,.38,[(24,43,36),(43,65,38),(75,95,42),(118,133,51),(169,169,68),(219,200,104)]),('street_tree',5.6,2.0,.23,[(26,44,32),(48,68,31),(79,98,35),(126,136,52),(176,171,69),(220,202,104)]),('fir',6.5,2.35,.25,[(15,38,40),(25,56,52),(43,78,61),(75,104,70),(116,139,85),(166,166,105)]),('blossom',5.3,3.0,.29,[(61,44,42),(100,58,67),(150,80,100),(192,112,130),(231,157,165),(255,215,197)]),('oak_dark',6.2,3.65,.43,[(17,34,36),(29,50,43),(46,75,48),(74,100,59),(112,132,74),(160,166,98)]),('sapling',3.7,1.45,.105,[(37,46,24),(64,76,29),(100,107,30),(151,147,40),(199,187,60),(236,217,101)])]
def rgb(c): return tuple(int(np.clip(x,0,255)) for x in c)
def tex_bark():
    w,h=128,256; y,x=np.indices((h,w)); noise=gaussian_filter(rng.normal(size=(h,w)),(3,0.7)); n=gaussian_filter(rng.normal(size=(h,w)),(11,1.7)); wave=x+3*np.sin(y/26)+1.4*np.sin(y/7+x/21)
    ridge=np.sin(wave*2*np.pi/13)+.50*np.sin(wave*2*np.pi/5.7); s=np.clip(.46+ridge*.15+noise*.23+n*.9,0,1)
    pal=np.array([(39,28,24),(67,44,30),(103,67,40),(143,96,54),(181,130,78),(215,160,99)])
    idx=np.minimum(5,(s*6).astype(int)); im=Image.fromarray(pal[idx].astype('uint8'),'RGB'); d=ImageDraw.Draw(im)
    for _ in range(210):
        a=int(rng.integers(w)); b=int(rng.integers(h)); length=int(rng.integers(3,24)); d.line([(a,b),(a+int(rng.integers(-1,2)),min(h-1,b+length))],fill=rgb(pal[int(rng.integers(1,5))]),width=int(rng.integers(1,3)))
    return im

def foliage_tex(pal,kind):
    # A painterly pixel cluster with alpha silhouette and directional illumination.
    S=128; im=Image.new('RGBA',(S,S)); d=ImageDraw.Draw(im); cx=cy=64
    if kind=='fir':
        # Hanging branch sprays with independent needle strokes.
        for k in range(16):
            a=(k-7.5)*.105; end=(64+math.sin(a)*61,24+math.cos(a)*82); start=(64+(k-7.5)*1.5,19)
            d.line([start,end],fill=pal[1]+(255,),width=7)
            for j in range(15):
                t=.18+.8*j/14; x=start[0]+(end[0]-start[0])*t; y=start[1]+(end[1]-start[1])*t
                length=(1-t)*13+5
                for sign in [-1,1]:
                    c=pal[min(5,max(1,int(4.5-y/38+rng.integers(-1,2))))]; d.line([(x,y),(x+sign*length,y+length*.58)],fill=c+(255,),width=int(rng.integers(1,4)))
        return im
    # lobes and stepped edges instead of a circular disc
    centers=[(64,69,33,29),(42,58,26,22),(86,54,27,23),(60,40,32,24),(31,77,19,17),(96,78,20,17),(69,92,25,15)]
    for x,y,rx,ry in centers: d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=pal[0]+(255,))
    stamps=[]
    for i in range(480):
        x,y,rx,ry=centers[int(rng.integers(len(centers)))]; a=rng.uniform(0,6.283); rr=math.sqrt(rng.uniform()); xx=x+rx*rr*math.cos(a); yy=y+ry*rr*math.sin(a)
        sz=rng.uniform(2.0,7.2); stamps.append((yy,xx,sz))
    # paint bottom-to-top so overlapping clusters read as layered leaves
    for y,x,sz in sorted(stamps,reverse=True):
        light=5.1 - (y-25)*.038 - (x-24)*.011 + rng.normal(0,.72)
        k=int(np.clip(light,1,5)); c=pal[k]; x=int(x);y=int(y);s=int(sz)
        if kind=='blossom' and rng.random()<.7:
            d.polygon([(x-s,y),(x-1,y-s),(x+s,y-1),(x+1,y+s)], fill=pal[max(0,k-1)]+(255,))
            for dx,dy in [(0,-2),(-2,0),(2,0),(0,2)]:
                d.rectangle((x+dx-1,y+dy-1,x+dx+1,y+dy+1),fill=c+(255,))
            if k>=4:d.point((x,y),fill=(255,228,150,255))
        else:
            d.polygon([(x-s,y+1),(x-s//2,y-s),(x+1,y-s//2),(x+s,y-2),(x+s//2,y+2),(x,y+s)],fill=c+(255,))
            if k>1:d.line([(x-s//2,y-1),(x,y-s//2),(x+s//2,y-2)],fill=pal[min(5,k+1)]+(255,),width=1)
    return im

def material(name,im,alpha=False):return PBRMaterial(name=name,baseColorTexture=im,metallicFactor=0.,roughnessFactor=1.,doubleSided=alpha,alphaMode='MASK' if alpha else 'OPAQUE',alphaCutoff=.5 if alpha else None)
def addpart(parts,v,f,uv,mat):
    parts.append((np.asarray(v,dtype=float),np.asarray(f,dtype=int),np.asarray(uv,dtype=float),mat))
def tube(parts,points,radii,mat,sides=11):
    pts=np.array(points,float); v=[]; uv=[]; f=[]; length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    if len(pts)>2:
        ls=np.linspace(0,length[-1],(len(pts)-1)*3+1); pts=PchipInterpolator(length,pts,axis=0)(ls); radii=PchipInterpolator(length,radii)(ls); length=ls
    for i,p in enumerate(pts):
        t=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)];t/=np.linalg.norm(t); a=np.cross(t,[0,0,1.]);
        if np.linalg.norm(a)<.001:a=np.cross(t,[1.,0,0])
        a/=np.linalg.norm(a);b=np.cross(t,a)
        for j in range(sides+1):
            angle=2*np.pi*j/sides; rr=radii[i]*(1+.10*math.sin(angle*5+i*.6)+.045*math.cos(angle*3-i));v.append(p+rr*(a*math.cos(angle)+b*math.sin(angle)));uv.append((j/sides,length[i]/max(.7,length[-1])))
    for i in range(len(pts)-1):
        for j in range(sides):
            a=i*(sides+1)+j;b=a+sides+1;f.extend([(a,a+1,b),(a+1,b+1,b)])
    for i in [0,len(pts)-1]:
        q=len(v);v.append(pts[i]);uv.append((.5,.5)); off=i*(sides+1)
        for j in range(sides):f.append((q,off+j+1,off+j) if i==0 else (q,off+j,off+j+1))
    v=np.asarray(v); v[:,1]=np.maximum(0,v[:,1]); addpart(parts,v,f,uv,mat)
def card(parts,center,sx,sy,angle,tilt,mat,roll=0):
    # Bent fixed 3D leaf surface (not camera-facing billboard).
    right=np.array([math.cos(angle),0,math.sin(angle)]); up=np.array([-math.sin(angle)*math.sin(tilt),math.cos(tilt),math.cos(angle)*math.sin(tilt)]); n=np.cross(right,up)
    rr=right*math.cos(roll)+up*math.sin(roll); uu=up*math.cos(roll)-right*math.sin(roll);v=[];uv=[];f=[]
    for j in range(3):
        for i in range(3):
            u=i/2;w=j/2; v.append(np.array(center)+rr*(u-.5)*sx+uu*(w-.5)*sy+n*(.11*min(sx,sy)*math.sin(math.pi*u)*math.sin(math.pi*w)));uv.append((u,w))
    for j in range(2):
        for i in range(2):
            a=j*3+i;f.extend([(a,a+1,a+3),(a+1,a+4,a+3)])
    addpart(parts,v,f,uv,mat)
def cluster(parts,c,scale,mat,seed,kind):
    rr=np.random.default_rng(seed); c=np.array(c); count=5 if kind!='fir' else 3
    for j in range(count):
        angle=rr.uniform(0,2*np.pi)+j*2.4; offset=np.array([math.cos(angle)*rr.uniform(.08,.38),rr.uniform(-.18,.24),math.sin(angle)*rr.uniform(.08,.38)])*scale
        card(parts,c+offset,scale*rr.uniform(.88,1.25),scale*rr.uniform(.67,1.00),angle,rr.uniform(-.7,.7),mat,rr.uniform(-.3,.3))
    card(parts,c+[0,.14*scale,0],scale*1.10,scale*.95,rr.uniform(0,6.28),1.20,mat)

def tree(spec):
    name,H,W,R,pal=spec; kind=name if name in ('fir','blossom') else 'broad'; r=np.random.default_rng(sum(map(ord,name))*133); parts=[]
    bark=tex_bark(); leaf=foliage_tex(pal,kind); bark.save(ROOT/'textures'/f'{name}_bark.png');leaf.save(ROOT/'textures'/f'{name}_leaf.png'); bm=material(name+'_bark',bark); lm=material(name+'_leaf',leaf,True)
    if name=='blossom': xs=[0,-.12,-.24,-.20,.00,.15,.21];zs=[0,.05,.15,.05,-.03,.03,.12]
    elif name in ('oak_sun','oak_dark'):xs=[0,-.025,-.055,-.035,.04,.08,.12];zs=[0,.07,-.06,-.08,.03,.14,.06]
    else:xs=[0,.012,-.025,.035,.01,-.04,.05];zs=[0,.025,.04,-.03,.06,.04,.08]
    heights=np.array([0,.08,.20,.34,.49,.68,.95])*H; pts=np.c_[np.array(xs)*W,heights,np.array(zs)*W*.65]; radii=R*np.array([1.65,1.08,.9,.77,.55,.32,.025]);tube(parts,pts,radii,bm,14)
    def point(h): return np.array([np.interp(h,heights,pts[:,i]) for i in range(3)])
    for i in range(6):
        a=i*math.pi/3+r.uniform(-.3,.3);dist=R*r.uniform(2.6,4.0);end=np.array([math.cos(a)*dist,.015,math.sin(a)*dist]); tube(parts,[point(H*.075),end*.42+[0,R*.35,0],end],[R*.66,R*.43,R*.035],bm,9)
    if name=='fir':
        for i in range(9):
            h=H*(.22+i*.078); wid=W*(1-i/10)*.94
            for j in range(8):
                a=j*2*np.pi/8+i*.51; d=np.array([math.cos(a),0,math.sin(a)]); base=point(h); end=base+d*wid+[0,-.18*wid,0]; mid=base+d*wid*.53+[0,.13*wid,0]
                tube(parts,[base,mid,end],[R*.24*(1-i/11),R*.13*(1-i/11),.012],bm,7)
                for t in [.52,.84,1.03]:
                    c=base+(end-base)*t+[0,.15*wid,0]; s=wid*1.05*(1.12-.30*t);card(parts,c,s,s*1.02,a+math.pi/2,.18,lm,0);card(parts,c,s*.86,s*.9,a+math.pi/2,1.05,lm,0)
        for j in range(5):card(parts,point(H*.91),W*.42,H*.23,j*math.pi/5,0,lm)
    else:
        n=13 if name.startswith('oak') or name=='blossom' else 10
        for j in range(n):
            t=j/(n-1); h=H*(.29+.50*t); a=([.2,3.02,1.55,4.80][j] if j<4 and name in ('oak_sun','oak_dark','blossom') else j*2.399)+r.uniform(-.24,.24); d=np.array([math.cos(a),0,math.sin(a)]); side=np.array([-d[2],0,d[0]]); reach=W*(.83*(1-.66*t)+.09)*r.uniform(.87,1.12); b=point(h); end=b+d*reach+[0,H*(.12+.06*r.random()),0]; mid=b+d*reach*.44+[0,H*.07,0]; mid2=b+d*reach*.76+[0,H*.13,0]+side*reach*.07
            rootR=R*(.70*(1-t)+.15);tube(parts,[b,mid,mid2,end],[rootR,rootR*.7,rootR*.43,.012],bm,10)
            for k in [-1,1]:
                ep=mid2+(end-mid2)*.65+side*k*reach*.29+[0,H*.075,0];tube(parts,[mid,mid2*.5+ep*.5,ep],[rootR*.51,rootR*.24,.007],bm,8)
                scale=W*(.49 if name.startswith('oak') else .58)*(1-.20*t)*r.uniform(.88,1.12);cluster(parts,ep,scale,lm,j*171+k+500,kind)
            scale=W*(.74 if name.startswith('oak') else .79)*(1-.24*t);cluster(parts,end,scale,lm,700+j,kind)
            if j%2==0:cluster(parts,mid2+[0,H*.11,0],scale*.84,lm,900+j,kind)
        cluster(parts,point(H*.91),W*.69,lm,1551,kind)
    # aggregate by material, preserving seams and UVs; all assets are self-contained.
    meshes=[];scene=trimesh.Scene()
    for mat in [bm,lm]:
        vs=[];fs=[];uvs=[];offset=0
        for v,f,uv,m in parts:
            if m is not mat:continue
            vs.append(v);fs.append(f+offset);uvs.append(uv);offset+=len(v)
        mesh=trimesh.Trimesh(vertices=np.vstack(vs),faces=np.vstack(fs),process=False,visual=TextureVisuals(uv=np.vstack(uvs),material=mat)); scene.add_geometry(mesh,geom_name=mat.name,node_name=mat.name);meshes.append(mesh)
    def sampler(gltf):
        gltf['samplers']=[{'magFilter':9728,'minFilter':9984,'wrapS':10497,'wrapT':10497}]
        for t in gltf.get('textures',[]):t['sampler']=0
    glb=trimesh.exchange.gltf.export_glb(scene,include_normals=True,tree_postprocessor=sampler)
    out=ROOT/'glb'/f'{name}.glb';out.write_bytes(glb)
    return name,meshes,[(np.asarray(bark.convert('RGBA')),False),(np.asarray(leaf),True)],{'name':name,'triangles':sum(len(m.faces) for m in meshes),'bounds_m':np.round(scene.bounds,3).tolist(),'bytes':len(glb)}
@njit(cache=True)
def raster(img,depth,xy,z,uv,norm,faces,tex,alpha):
    H,W=depth.shape; th,tw=tex.shape[:2]
    for f in faces:
        i,j,k=f; x0,y0=xy[i];x1,y1=xy[j];x2,y2=xy[k];den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(den)<1e-7:continue
        xmin=max(0,int(math.floor(min(x0,x1,x2))));xmax=min(W-1,int(math.ceil(max(x0,x1,x2))));ymin=max(0,int(math.floor(min(y0,y1,y2))));ymax=min(H-1,int(math.ceil(max(y0,y1,y2))))
        for y in range(ymin,ymax+1):
            for x in range(xmin,xmax+1):
                a=((y1-y2)*(x+.5-x2)+(x2-x1)*(y+.5-y2))/den;b=((y2-y0)*(x+.5-x2)+(x0-x2)*(y+.5-y2))/den;c=1-a-b
                if min(a,b,c)<0:continue
                zz=a*z[i]+b*z[j]+c*z[k]
                if zz<=depth[y,x]:continue
                u=a*uv[i,0]+b*uv[j,0]+c*uv[k,0];v=a*uv[i,1]+b*uv[j,1]+c*uv[k,1];p=tex[min(th-1,max(0,int((1-v)*(th-1)))),min(tw-1,max(0,int(u*(tw-1))))]
                if alpha and p[3]<128:continue
                shade=a*norm[i]+b*norm[j]+c*norm[k]
                if alpha:shade=.82+.18*abs(shade)
                else:shade=.55+.45*max(0,shade)
                for ch in range(3):img[y,x,ch]=min(255,int(p[ch]*shade))
                depth[y,x]=zz

def render(meshes,texs,angle,size=420):
    a=math.radians(angle);e=math.radians(5);right=np.array([math.cos(a),0,-math.sin(a)]); forward=np.array([math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e)]);up=np.cross(forward,right); allv=np.vstack([m.vertices for m in meshes]); projected=np.c_[allv@right,allv@up]; lo=projected.min(0);hi=projected.max(0); scale=(size-50)/max(hi-lo); center=(hi+lo)/2
    img=np.zeros((size,size,3),np.uint8);img[:]=[27,31,37];depth=np.full((size,size),-1e9);light=np.array([-.55,.75,.38]);light/=np.linalg.norm(light)
    for m,(t,alpha) in zip(meshes,texs):
        xy=np.c_[(m.vertices@right-center[0])*scale+size/2, -(m.vertices@up-center[1])*scale+size/2]; z=m.vertices@forward;raster(img,depth,xy,z,m.visual.uv,m.vertex_normals@light,m.faces,t,alpha)
    return Image.fromarray(img)
def main():
    data=[tree(s) for s in SPECS]; info=[x[3] for x in data]
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
    for angle,name in [(0,'front'),(45,'angle'),(90,'side')]:
        board=Image.new('RGB',(1260,900),(27,31,37)); d=ImageDraw.Draw(board)
        for i,(n,meshes,t,_) in enumerate(data):
            im=render(meshes,t,angle); x=(i%3)*420;y=(i//3)*450;board.paste(im,(x,y));d.text((x+210,y+424),n,font=font,anchor='mt',fill=(225,222,210))
        board.save(ROOT/'preview'/f'{name}.png')
    for x in info:
        p=ROOT/'glb'/f"{x['name']}.glb"; b=p.read_bytes();magic,ver,total=struct.unpack('<4sII',b[:12]); assert magic==b'glTF' and ver==2 and total==len(b);s=trimesh.load(p,force='scene');assert len(s.geometry)==2;assert all(np.isfinite(m.vertices).all() for m in s.geometry.values());x['reimport']='PASS'
    (ROOT/'manifest.json').write_text(json.dumps(info,indent=2)); print(json.dumps(info))
if __name__=='__main__':main()
