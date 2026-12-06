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
def grid(names,positions,name,cam,target,scale,size=(1450,950)):
 s=trimesh.Scene()
 for i,(n,pos) in enumerate(zip(names,positions)):
  sub=load(n)
  for node in sub.graph.nodes_geometry:
   tr,g=sub.graph[node];m=sub.geometry[g].copy();m.apply_transform(tr);m.apply_translation(pos);s.add_geometry(m,node_name=f'{i}_{node}')
 render(cam,target,name,scale,s,size,up=(0,0,-1) if name=='water_variants.png' else (0,1,0))
render((9,6,-10),(0,1.2,0),'stone_bridge.png',3.1,load('stone_arch_bridge_4x6m'))
render((6,4,-7),(0,.5,0),'wood_bridge.png',2.15,load('wood_bridge_2x4m'))
render((10,8,-13),(0,.9,0),'canal_demo.png',5.9,load('canal_demo'))
render((12,7,3),(0,.9,0),'canal_arch_view.png',5.6,load('canal_demo'))
grid(['retaining_wall_h050_2m','retaining_wall_h100_2m','retaining_wall_h200_2m','wall_corner_inner_2m','wall_corner_outer_2m','wall_curve_45deg'],[(x,0,z) for z in [-1.4,1.4] for x in [-2.8,0,2.8]],'walls.png',(7,7,-14),(0,.6,0),3.6)
grid(['balustrade_straight_2m','balustrade_end_post','balustrade_corner_inner_2m','balustrade_corner_outer_2m','decorative_flower_post','decorative_lantern_post'],[(x,0,z) for z in [-1.5,1.5] for x in [-2.8,0,2.8]],'railings.png',(5,6,-13),(0,.6,0),3.5)
grid(['stairs_1_steps_2m','stairs_4_steps_2m','stairs_8_steps_2m','ramp_rise060_2m'],[(x,0,z) for z in [-1.8,1.8] for x in [-1.6,1.6]],'stairs_ramp.png',(5,7,-10),(0,.5,0),3.65)
grid(['water_base_2m','water_flow_2m','water_shallow_2m','water_night_2m'],[(x,0,z) for z in [-1.15,1.15] for x in [-1.15,1.15]],'water_variants.png',(0,10,0),(0,0,0),2.5)
