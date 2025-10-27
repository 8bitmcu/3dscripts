from PySide import QtGui
import FreeCAD
import ImportGui
from FreeCAD import Console
import os
import glob
import MeshPart
import Mesh


# Exports all the top-level objects in the document as .stp and .stl in their respective folder

doc = FreeCAD.activeDocument()
folder = str(QtGui.QFileDialog.getExistingDirectory(None, "Select Export Directory"))

options = None
if hasattr(ImportGui, "exportOptions"):
  options = ImportGui.exportOptions(".step")

# create if not exists
if not os.path.exists(folder+"/stp/"):
  os.makedirs(folder+"/stp/")

if not os.path.exists(folder+"/stl"):
  os.makedirs(folder+"/stl")

# clean up folders  
files = glob.glob(folder+"/stp/*")
for f in files:
    os.remove(f)
files = glob.glob(folder+"/stl/*")
for f in files:
    os.remove(f)

def export_obj(obj):
  if obj.Label.startswith("_"):
    return
    
  Console.PrintMessage("Exporting " + obj.Label + " | " + str(obj.TypeId) + "\n")
  
  objs = []
  objs.append(obj)
  stp = folder+"/stp/"+obj.Label+".step" 
  stl = folder+"/stl/"+obj.Label+".stl"
  

  # export step file
  ImportGui.export(objs, stp, options)
  
  
  # export stl fiile
  mesh = obj.Document.addObject('Mesh::Feature', f'Mesh_{id}')

  mesh.Mesh = MeshPart.meshFromShape(Shape = obj.Shape, LinearDeflection = 0.1, AngularDeflection = 0.1, Relative = False)
  mesh.Label = obj.Label

  Mesh.export([mesh], stl)
  doc.removeObject(mesh.Name)


for b in doc.Objects:
    
  # Select it in the tree, press Ctrl+Shift+P. In the python console type obj.TypeId
  if b.TypeId == 'PartDesign::Body' or b.TypeId.startswith('Part::Mirroring') or b.TypeId.startswith('Part::Cut'):
    export_obj(b)
  elif not b.InList:
    if b.TypeId == 'App::DocumentObjectGroup':
       for sub_obj in b.Group:
         if hasattr(sub_obj, 'Shape'):
           export_obj(sob_obj)
    else:
      export_obj(b)


Console.PrintWarning("Done exporting!\n")


