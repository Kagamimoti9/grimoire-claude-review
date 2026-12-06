from pathlib import Path
import vtk,trimesh,numpy as np
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
D=Path(__file__).resolve().parent.parent
s=trimesh.load(D/'models'/'cobble_test_12x10m.glb',force='scene',process=False)
def render(pos,target,name,scale,scene,size=(1400,900),up=(0,1,0)):
 ren=vtk.vtkRenderer();ren.SetBackground(.105,.115,.14); w=vtk.vtkRenderWindow();w.SetOffScreenRendering(1);w.AddRenderer(ren);w.SetSize(*size);w.SetMultiSamples(0)
 for node in scene.graph.nodes_geometry:
  tr,n=scene.graph[node];m=scene.geometry[n].copy();m.apply_transform(tr)
  pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(m.vertices,deep=True));faces=np.c_[np.full(len(m.faces),3),m.faces].astype(np.int64).ravel();cells=vtk.vtkCellArray();cells.SetCells(len(m.faces),numpy_to_vtkIdTypeArray(faces,deep=True));poly=vtk.vtkPolyData();poly.SetPoints(pts);poly.SetPolys(cells);uv=numpy_to_vtk(m.visual.uv.astype(np.float32),deep=True);uv.SetName('TCoords');poly.GetPointData().SetTCoords(uv);norm=numpy_to_vtk(m.vertex_normals.astype(np.float32),deep=True);norm.SetName('Normals');poly.GetPointData().SetNormals(norm)
  mp=vtk.vtkPolyDataMapper();mp.SetInputData(poly);a=vtk.vtkActor();a.SetMapper(mp);p=a.GetProperty();p.SetColor(1,1,1);p.SetAmbient(.78);p.SetDiffuse(.34);p.SetSpecular(0);p.SetInterpolationToFlat()
  tex=m.visual.material.baseColorTexture; im=np.asarray(tex.convert('RGBA'))[::-1].copy();h,ww,c=im.shape;vd=vtk.vtkImageData();vd.SetDimensions(ww,h,1);vd.GetPointData().SetScalars(numpy_to_vtk(im.reshape(-1,c),deep=True));t=vtk.vtkTexture();t.SetInputData(vd);t.InterpolateOff();t.RepeatOn();a.SetTexture(t);ren.AddActor(a)
 for loc,intensity,color in [((-12,25,-30),.75,(1.,.96,.89)),((17,20,5),.32,(.85,.90,1.))]:
  light=vtk.vtkLight();light.SetLightTypeToSceneLight();light.SetPosition(*loc);light.SetFocalPoint(0,3,0);light.SetIntensity(intensity);light.SetColor(*color);ren.AddLight(light)
 cam=ren.GetActiveCamera();cam.SetPosition(*pos);cam.SetFocalPoint(*target);cam.SetViewUp(*up);cam.ParallelProjectionOn();cam.SetParallelScale(scale);ren.ResetCameraClippingRange();w.Render();cap=vtk.vtkWindowToImageFilter();cap.SetInput(w);cap.Update();wr=vtk.vtkPNGWriter();wr.SetInputConnection(cap.GetOutputPort());wr.SetFileName(str(D/'previews'/name));wr.Write();w.Finalize()
render((0,30,0),(0,0,0),'tile_grid_top.png',5.2,s,(1300,1100),(0,0,-1))
render((0,15,-25),(0,0,0),'tile_grid_perspective.png',5.5,s)
house=trimesh.load(D/'references'/'cottage_blue_artfit_v1.glb',force='scene',process=False)
combined=s.copy()
# Fit house behind a continuous foreground; use the already approved cottage, unmodified.
for node in house.graph.nodes_geometry:
 tr,n=house.graph[node];m=house.geometry[n].copy();m.apply_transform(tr);m.apply_translation([0,-house.bounds[0,1],1.25]);combined.add_geometry(m,node_name='house_'+str(node))
render((0,12,-30),(0,2.1,0),'cottage_comparison.png',4.7,combined)
render((0,5.2,-36),(0,2.05,0),'cottage_front_5deg.png',4.2,combined)
# Additional 3D module previews, from actual exported GLBs.
modules=trimesh.Scene()
for i,n in enumerate(['curb_straight_2m','curb_corner_2m','stairs_2m_rise_060','ramp_2m_rise_060','dirt_transition_2m','grass_transition_2m','plaza_emblem_2m','cobble_gray_2m']):
 sub=trimesh.load(D/'models'/f'{n}.glb',force='scene',process=False)
 for node in sub.graph.nodes_geometry:
  tr,g=sub.graph[node];m=sub.geometry[g].copy();m.apply_transform(tr);m.apply_translation([(i%4-1.5)*2.65,0,(i//4-.5)*3]);modules.add_geometry(m,node_name=f'{i}_{node}')
render((0,13,-20),(0,0,0),'modules.png',4.35,modules,(1500,950))
gray=trimesh.load(D/'models'/'gray_reference_12x10m.glb',force='scene',process=False)
render((0,30,0),(0,0,0),'gray_panel_top.png',5.2,gray,(1300,1100),(0,0,-1))
