"""List meshes, materials, colliders, bones and points of every exported model for the addon generator.
Run: blender -b export/fennek_export.blend -P write_manifest.py"""
import bpy, json, os, re
from mathutils import Vector
out = {}
plain = lambda n: re.sub(r'(_used)?(\.\d{3})?$', '', n)   # same names as in the FBX files
for col in bpy.data.collections:
    if not col.name.startswith("Fennek_"):
        continue
    m = {"meshes": {}, "colliders": {}, "materials": [], "points": {}, "bones": {}}
    for o in sorted(col.all_objects, key=lambda x: x.name):
        p = [round(v, 4) for v in o.matrix_world.translation]
        if o.type == "ARMATURE":
            for b in o.data.bones:
                mw = o.matrix_world @ b.matrix_local
                m["bones"][b.name] = {"pos": [round(v, 4) for v in mw.translation], "parent": b.parent.name if b.parent else None,
                                      "x": [round(v, 3) for v in mw.col[0][:3]], "y": [round(v, 3) for v in mw.col[1][:3]], "z": [round(v, 3) for v in mw.col[2][:3]]}
        elif o.type == "EMPTY":
            m["points"][plain(o.name)] = p
        elif o.type == "MESH":
            mats = [s.material.name for s in o.material_slots if s.material]
            if o.name.startswith("BOXVOL_"):      # volume of the cabin, not visible
                continue
            if re.match(r"(UBX|UCX|USP|UCS|UCL|UTM)_", o.name):
                m["colliders"][plain(o.name)] = {"usage": o.get("usage"), "materials": mats}
            else:
                cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
                m["meshes"][o.name] = {"tris": sum(len(q.vertices) - 2 for q in o.data.polygons),
                                       "min": [round(min(c[i] for c in cs), 3) for i in range(3)], "max": [round(max(c[i] for c in cs), 3) for i in range(3)]}
                m["materials"] = sorted(set(m["materials"]) | set(mats))
    out[col.name] = m
F = os.path.join(os.path.dirname(bpy.data.filepath), "manifest.json")
if os.path.isfile(F):      # written by export_bosa.py and merge_guns.py
    out.update({k: v for k, v in json.load(open(F)).items() if k.startswith("Fennek_BoSA") or k in ("Fennek_M2", "Fennek_MG3", "Fennek_MG5", "Fennek_GMW")})
with open(F, "w") as f:
    json.dump(out, f, indent=1)
print("MANIFEST", len(out))
