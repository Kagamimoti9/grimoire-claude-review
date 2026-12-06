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
from PIL import Image,ImageDraw,ImageFont
import json
names=list(json.loads((D/'validation.json').read_text()))
for n in names:
 s=load(n);c=s.bounds.mean(axis=0);scale=max(s.extents[1],s.extents[0],s.extents[2])*.66
 for label,cam in [('front',(0,.087,-1)),('angle',(.70,.42,-1)),('side',(1,.13,0)),('back',(-.56,.28,1))]:
  render(c+np.array(cam)*20,c,f'{n}_{label}.png',scale,s,size=(460,460))
 print('rendered',n,flush=True)
for typ in ['front','angle','side','back']:
 canvas=Image.new('RGB',(1500,662),(27,29,36));draw=ImageDraw.Draw(canvas);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
 for i,n in enumerate(names):
  im=Image.open(D/'previews'/f'{n}_{typ}.png').convert('RGB').resize((300,300),Image.Resampling.LANCZOS);x=i%5*300;y=i//5*331;canvas.paste(im,(x,y));draw.text((x+150,y+304),n.replace('rievel_',''),anchor='mt',font=font,fill='#dedbd1')
 canvas.save(D/'previews'/f'overview_{typ}.png')
