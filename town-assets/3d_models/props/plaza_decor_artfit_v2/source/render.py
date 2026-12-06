from pathlib import Path
import vtk,trimesh,numpy as np
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
D=Path(__file__).resolve().parent.parent
def render(pos,target,name,scale,scene,size=(1400,900),up=(0,1,0)):
 ren=vtk.vtkRenderer();ren.SetBackground(.105,.115,.14); w=vtk.vtkRenderWindow();w.SetOffScreenRendering(1);w.AddRenderer(ren);w.SetSize(*size);w.SetMultiSamples(0)
 for node in scene.graph.nodes_geometry:
  tr,n=scene.graph[node];m=scene.geometry[n].copy();m.apply_transform(tr)
  pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(m.vertices,deep=True));faces=np.c_[np.full(len(m.faces),3),m.faces].astype(np.int64).ravel();cells=vtk.vtkCellArray();cells.SetCells(len(m.faces),numpy_to_vtkIdTypeArray(faces,deep=True));poly=vtk.vtkPolyData();poly.SetPoints(pts);poly.SetPolys(cells);uv=numpy_to_vtk(m.visual.uv.astype(np.float32),deep=True);uv.SetName('TCoords');poly.GetPointData().SetTCoords(uv);norm=numpy_to_vtk(m.vertex_normals.astype(np.float32),deep=True);norm.SetName('Normals');poly.GetPointData().SetNormals(norm)
  mp=vtk.vtkPolyDataMapper();mp.SetInputData(poly);a=vtk.vtkActor();a.SetMapper(mp);p=a.GetProperty();p.SetColor(1,1,1);p.SetAmbient(.72);p.SetDiffuse(.40);p.SetSpecular(0);p.SetInterpolationToFlat()
  tex=m.visual.material.baseColorTexture; im=np.asarray(tex.convert('RGBA'))[::-1].copy();h,ww,c=im.shape;vd=vtk.vtkImageData();vd.SetDimensions(ww,h,1);vd.GetPointData().SetScalars(numpy_to_vtk(im.reshape(-1,c),deep=True));t=vtk.vtkTexture();t.SetInputData(vd);t.InterpolateOff();t.RepeatOn();a.SetTexture(t);ren.AddActor(a)
 for loc,intensity,color in [((-12,25,-30),.75,(1.,.96,.89)),((17,20,5),.32,(.85,.90,1.))]:
  light=vtk.vtkLight();light.SetLightTypeToSceneLight();light.SetPosition(*loc);light.SetFocalPoint(0,3,0);light.SetIntensity(intensity);light.SetColor(*color);ren.AddLight(light)
 cam=ren.GetActiveCamera();cam.SetPosition(*pos);cam.SetFocalPoint(*target);cam.SetViewUp(*up);cam.ParallelProjectionOn();cam.SetParallelScale(scale);ren.ResetCameraClippingRange();w.Render();cap=vtk.vtkWindowToImageFilter();cap.SetInput(w);cap.Update();wr=vtk.vtkPNGWriter();wr.SetInputConnection(cap.GetOutputPort());wr.SetFileName(str(D/'previews'/name));wr.Write();w.Finalize()

def load(n):return trimesh.load(D/'models'/f'{n}.glb',force='scene',process=False)

names=['fountain_small_3m','fountain_round_4m','fountain_wall_4m','memorial_stele','star_armillary_monument','sage_statue','heraldic_banner_pillar','fountain_large_variant_6m']
for n in names:
 s=load(n); h=s.extents[1];w=max(s.extents[0],s.extents[2]); center=s.bounds.mean(axis=0);scale=max(h*.63,w*.60); render(center+np.array([0,0.875,-10]),center,n+'_front.png',scale,s,size=(720,720));render(center+np.array([4.3,4,-10]),center,n+'.png',scale,s,size=(720,720))
from PIL import Image,ImageDraw,ImageFont
for suffix,output in [('_front','overview_front.png'),('','overview.png')]:
 out=Image.new('RGB',(1400,760),(27,29,36));dr=ImageDraw.Draw(out);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
 for i,n in enumerate(names):
  a=Image.open(D/'previews'/f'{n}{suffix}.png').convert('RGB');a.thumbnail((350,340));x=(i%4)*350+(350-a.width)//2;y=(i//4)*380;out.paste(a,(x,y));dr.text(((i%4)*350+12,y+346),n.replace('_',' '),font=font,fill='white')
 out.save(D/'previews'/output)
