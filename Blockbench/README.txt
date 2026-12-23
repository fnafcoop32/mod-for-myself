RIFT LORD - BLOCKBENCH MODEL SOURCE

The Rift Staff and Rift Kunai use Wavefront OBJ meshes, not cuboid-only JSON geometry.
The editable model sources are stored inside the mod resources:

assets/riftlord/models/item/rift_staff.obj
assets/riftlord/models/item/rift_staff.mtl
assets/riftlord/models/item/rift_kunai.obj
assets/riftlord/models/item/rift_kunai.mtl

Textures:
assets/riftlord/textures/item/rift_staff.png
assets/riftlord/textures/item/rift_kunai.png

To edit:
1. Open Blockbench.
2. Create/open a Generic Model project.
3. Import the .OBJ file and keep its matching .MTL beside it.
4. Edit the mesh and UVs.
5. Export the OBJ/MTL pair back into the paths above.
6. Keep the model JSON's NeoForge OBJ loader and texture0 binding.

NeoForge 1.21.1 includes the built-in neoforge:obj model loader, so no additional
rendering library is needed for these mesh assets.
