import bpy
import os
import sys
import re
import glob
from bpy.props import StringProperty, CollectionProperty, BoolProperty
from bpy_extras.io_utils import ImportHelper

############################################################
# Script to post-process files exported from FreeCAD with  #
# specific names for sequential operations                 #
############################################################

def search_object(collection, search_str):
    for o in collection:
        if o.name.startswith(search_str):
            return o
    return None

def process_folder(folder):
    directory = folder

    # Get all selected files
    selected_files = []
    for file in os.listdir(directory):
        if file.endswith('.stl'):
            selected_files.append(directory + "/" + file)

    # Import STL files
    for filepath in selected_files:
        bpy.ops.wm.stl_import(filepath=filepath)

    print(f"\n=== Imported ({len(selected_files)}) files into Blender ===")

    # Process STL files
    objects = bpy.data.objects
    for o in objects:

        # Find an object with the same name but with _X_OP appended to it,
        # Where X starts at 1, and is incremented and OP is the Blender operation to perform
        num = 1
        obj = search_object(objects, o.name + "_" + str(num) + "_")

        while obj != None:
            # our blender operation name, as defined in the filename
            op = obj.name.replace(o.name + "_" + str(num) + "_", "")

            if op == 'add':
                print("->  Performing boolean additive operation to " + o.name + " using " + obj.name)
                bool_op = o.modifiers.new(type="BOOLEAN", name='bool add')
                bool_op.object = obj
                bool_op.operation = 'UNION'
                obj.hide_set(True)

            elif op == 'add_m':
                print("->  Performing boolean additive operation to " + o.name + " using " + obj.name)
                bool_op = o.modifiers.new(type="BOOLEAN", name='bool addm')
                bool_op.object = obj
                bool_op.operation = 'UNION'
                bool_op.solver = 'MANIFOLD'
                obj.hide_set(True)

            elif op == 'rm':
                print("->  Performing boolean substractive operation to " + o.name + " using " + obj.name)
                bool_op = o.modifiers.new(type="BOOLEAN", name='bool rm')
                bool_op.object = obj
                bool_op.operation = 'DIFFERENCE'
                obj.hide_set(True)

            elif op == 'rm_m':
                print("->  Performing boolean substractive operation to " + o.name + " using " + obj.name)
                bool_op = o.modifiers.new(type="BOOLEAN", name='bool rmm')
                bool_op.object = obj
                bool_op.operation = 'DIFFERENCE'
                bool_op.solver = 'MANIFOLD'
                obj.hide_set(True)

            else:
                print("!!! Operand: " + op + " not defined !!!")

            num = num + 1
            obj = search_object(objects, o.name + "_" + str(num) + "_")



    # Remove all files in the directory
    files = glob.glob(directory+"/*")
    for f in files:
        if os.path.isdir(f):
            continue
        os.remove(f)


    # Export all visible objects to STL
    exported = 0
    for o in objects:
        if o.hide_get() == True:
            continue

        # remove the e- prefix from the name
        name = re.sub(r'^e-', "", o.name)
        stl_path = directory + "/" + name + ".stl"
        print("Exporting " + o.name + " to " + stl_path)

        o.select_set(True)
        bpy.ops.wm.stl_export(filepath=stl_path, export_selected_objects=True)
        o.select_set(False)
        exported = exported + 1

    print("=== Exported (" + str(exported) + ") files from Blender ===")




class OBJECT_OT_MultiFileSelector(bpy.types.Operator, ImportHelper):
    """Browse and select multiple files"""
    bl_idname = "object.multi_file_selector"
    bl_label = "Select Folder"
    bl_options = {'REGISTER', 'UNDO'}

    # Define this to tell 'fileselect_add' that we want a directoy
    directory: StringProperty(
        name="Outdir Path",
        description="Process FreeCAD files"
    )

    # Filters folders
    filter_folder: BoolProperty(
        default=True,
        options={"HIDDEN"}
    )

    def execute(self, context):
        process_folder(self.directory)
        return {'FINISHED'}

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}



def register():
    bpy.utils.register_class(OBJECT_OT_MultiFileSelector)


def unregister():
    bpy.utils.unregister_class(OBJECT_OT_MultiFileSelector)


if __name__ == "__main__":

    # Select all objects in the document
    for o in bpy.data.objects:
        o.hide_set(False)
        o.select_set(True)

    # Delete objects
    bpy.ops.object.delete()

    # Running script externally? Use the first arg after -- as the input folder
    if '--' in sys.argv:
        argv = sys.argv[sys.argv.index("--") + 1:]  # get all args after "--"

        process_folder(argv[0])

    # Running script within Blender? Show folder picker
    else:
        register()
        bpy.ops.object.multi_file_selector('INVOKE_DEFAULT')


