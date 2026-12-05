import vtk,trimesh,numpy as np
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
from pathlib import Path
from PIL import Image,ImageDraw
D=Path(__file__).parent
s=trimesh.load(D/'cottage_green_artfit_v1.glb',force='scene',process=False)
def render(pos,name,scale=3.0,size=(960,900),lit=True):
 ren=vtk.vtkRenderer();ren.SetBackground(.105,.115,.14);ren.SetUseSSAO(False)
 w=vtk.vtkRenderWindow();w.SetOffScreenRendering(1);w.AddRenderer(ren);w.SetSize(*size);w.SetMultiSamples(0)
 for n,m in s.geometry.items():
  pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(m.vertices,deep=True));faces=np.c_[np.full(len(m.faces),3),m.faces].astype(np.int64).ravel();cells=vtk.vtkCellArray();cells.SetCells(len(m.faces),numpy_to_vtkIdTypeArray(faces,deep=True));poly=vtk.vtkPolyData();poly.SetPoints(pts);poly.SetPolys(cells);uv=numpy_to_vtk(m.visual.uv.astype(np.float32),deep=True);uv.SetName('TCoords');poly.GetPointData().SetTCoords(uv);norm=numpy_to_vtk(m.vertex_normals.astype(np.float32),deep=True);norm.SetName('Normals');poly.GetPointData().SetNormals(norm)
  mp=vtk.vtkPolyDataMapper();mp.SetInputData(poly);a=vtk.vtkActor();a.SetMapper(mp);p=a.GetProperty();p.SetColor(1,1,1);p.SetAmbient(.64 if lit else 1);p.SetDiffuse(.43 if lit else 0);p.SetSpecular(0);p.SetInterpolationToPhong();pixels=np.asarray(m.visual.material.baseColorTexture.convert('RGB'));h,ww=pixels.shape[:2];img=vtk.vtkImageData();img.SetDimensions(ww,h,1);img.GetPointData().SetScalars(numpy_to_vtk(np.ascontiguousarray(pixels[::-1]).reshape(-1,3),deep=True));t=vtk.vtkTexture();t.SetInputData(img);t.InterpolateOff();t.SetRepeat(m.visual.material.name=='wood');a.SetTexture(t);ren.AddActor(a)
 for loc,intensity,color in [((-7,10,-10),.78,(1.,.96,.89)),((8,6,0),.30,(.85,.90,1.))]:
  l=vtk.vtkLight();l.SetLightTypeToSceneLight();l.SetPosition(*loc);l.SetFocalPoint(0,3.25,0);l.SetIntensity(intensity);l.SetColor(*color);ren.AddLight(l)
 cam=ren.GetActiveCamera();cam.SetPosition(*pos);cam.SetFocalPoint(0,3.25,0);cam.SetViewUp(0,1,0);cam.ParallelProjectionOn();cam.SetParallelScale(scale);ren.ResetCameraClippingRange();w.Render();cap=vtk.vtkWindowToImageFilter();cap.SetInput(w);cap.Update();wr=vtk.vtkPNGWriter();wr.SetInputConnection(cap.GetOutputPort());wr.SetFileName(str(D/name));wr.Write();w.Finalize()
render((0,3.25+14*np.tan(np.deg2rad(5)),-14),'front_5deg.png',4.2,size=(1100,900),lit=False)
render((8,5.7,-13),'preview.png',4.35,size=(1100,900),lit=True)
render((-8,5.7,-13),'other_side.png',4.35,size=(1100,900),lit=True)
render((8,5.7,13),'rear.png',4.35,size=(1100,900),lit=True)
