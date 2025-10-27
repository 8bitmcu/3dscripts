from PySide import QtGui
import FreeCAD
import ImportGui
from FreeCAD import Console
import os
import glob
import MeshPart
import Mesh
import subprocess

########################################################################
# Script to export and post-process STL files in Blender, PrusaSlicer  #
# By default, will use selection. If no selection, will use entire doc #
# Exports only object preprended with an "e-"                          #
########################################################################

folder = str(QtGui.QFileDialog.getExistingDirectory(None, "Select Export Directory"))
exported = 0

def export_object(obj):
    global exported
      
    # Object name must start with "e-" in order to be exported !!!!
    if not obj.Label.startswith("e-"):
        return
      
    objs = []
    objs.append(obj)
    stl = folder+"/"+obj.Label+".stl"
    
    Console.PrintMessage("Exporting " + obj.Label + " to: " + stl + "\n")
    
    # export stl file
    mesh = obj.Document.addObject('Mesh::Feature', f'Mesh_{id}')

    mesh.Mesh = MeshPart.meshFromShape(Shape = obj.Shape, LinearDeflection = 0.1, AngularDeflection = 0.1, Relative = False)
    mesh.Label = obj.Label

    Mesh.export([mesh], stl)
    FreeCAD.activeDocument().removeObject(mesh.Name)
    
    exported = exported + 1


# clean up folder 
files = glob.glob(folder+"/*")
for f in files:
    if os.path.isdir(f):
        continue
    os.remove(f)


sel = FreeCADGui.Selection.getSelection()

# If there are selected items, use those
if len(sel) > 0:
    for obj in sel:
        export_object(obj)
# Otherwise, loop through all document objects
else:
    for obj in FreeCAD.activeDocument().Objects:
        export_object(obj)

print("=== Exported (" + str(exported) + ") files from FreeCAD ===")

# Run blender post-processing script. Path seems relative to home
process = subprocess.Popen(['blender', '--background', '--python', 'git/3dscripts/import-from-freecad.py', '--', folder], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

for line in process.stdout:
    print(line.decode().strip())

for line in process.stderr:
    print(line.decode().strip())
    
