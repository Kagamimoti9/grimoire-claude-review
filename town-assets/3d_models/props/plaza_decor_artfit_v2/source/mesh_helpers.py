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
