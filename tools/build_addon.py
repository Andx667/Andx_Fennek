"""Write import settings, materials, animations and prefabs of the addon.

Usage: python tools/build_addon.py [export folder]   (default: ../fennek/export next to this repo)
Reads manifest.json from the export folder. Every ID is derived from the file path, so a rerun never changes one.
Structure follows Bohemia's SampleMod_NewCar (Arma Public License, see README).
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "fennek" / "export"
MAN = json.loads((SRC / "manifest.json").read_text())
A = "Assets/Vehicles/Wheeled/Fennek"
P = "Prefabs/Vehicles/Wheeled/Fennek"
PLATFORMS = ("XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")
written = set()


def guid(key):
    """Stable 16-digit ID."""
    return hashlib.sha256(("TTT_Fennek:" + key).encode()).hexdigest()[:16].upper()


def ref(path):
    return f'"{{{guid(path)}}}{path}"'


def write(path, text):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    text = text.rstrip() + "\n"
    if not target.is_file() or target.read_text(encoding="utf-8") != text:
        target.write_text(text, encoding="utf-8", newline="\n")
        print("wrote", path)
    written.add(path)


def meta(path, cls, body="", per_platform=None):
    """Meta file that registers a resource. body = settings on PC, inherited by the other platforms."""
    out = ["MetaFileClass {", f" Name {ref(path)}", " Configurations {", f"  {cls} PC{(per_platform or {}).get('PC', '')} {{", body, "  }"]
    for p in PLATFORMS:
        extra = (per_platform or {}).get(p, "")
        out += [f"  {cls} {p}{extra or ' : PC'} {{", body if extra else "", "  }"]
    write(path + ".meta", "\n".join(x for x in out + [" }", "}"] if x))


def indent(text, n):
    return "\n".join(" " * n + line if line else line for line in text.strip("\n").split("\n"))


# ---------------------------------------------------------------- textures
COLOR = {"PC": "EAB5DE3219F9CBA8", "XBOX_ONE": "91D862F89991BFBE", "XBOX_SERIES": "5FEAED1642ECE679", "PS4": "12273E1A0928F0C4", "HEADLESS": "BEAF5CD0C438676E"}
NORMAL = {"PC": "A968DA7F9A1E3A3E", "XBOX_ONE": "7F6A4D372443A88D", "PS4": "29DF4A6CBBABE916", "HEADLESS": "AFD658E4D0EB5FBC"}
for tif in sorted((ROOT / A / "Data").rglob("*.tif")):
    kind = tif.stem.rsplit("_", 1)[1]
    table, conf = (NORMAL, "TextureNType") if kind == "NMO" else (COLOR, "TextureColorMap") if kind in ("BCR", "BCA") else ({}, "")
    pp = {p: f' : "{{{g}}}Configs/System/ResourceTypes/{p}/{conf}.conf"' for p, g in table.items()}
    meta(tif.with_suffix(".edds").relative_to(ROOT).as_posix(), "TIFFResourceClass", f'   SourceFile "{tif.name}"', pp)


# ---------------------------------------------------------------- materials
def tex(name):
    return ref(f"{A}/Data/{name}.edds")


def emat(name, cls="MatPBRBasic", folder="Data", **props):
    path = f"{A}/{folder}/{name}.emat"
    write(path, f"{cls} {{\n" + "".join(f" {k} {v}\n" for k, v in props.items()) + "}")
    meta(path, "EMATResourceClass")
    return path


PAINTS = ("NATO", "Green", "Sand", "Winter")
for p in PAINTS:
    emat("Paint_Exterior" if p == "NATO" else f"Paint_{p}", BCRMap=tex(f"Fennek_Paint_{p}_BCR"), NMOMap=tex("Fennek_Paint_NMO"), DisablePriorityProbes=1, RoughnessScale=1.4, SpecularMul=0.3)
emat("Vehicle_Parts", BCRMap=tex("Fennek_Parts_BCR"), NMOMap=tex("Fennek_Parts_NMO"), DisablePriorityProbes=1, RoughnessScale=1.2, SpecularMul=0.5)
emat("Vehicle_Parts_Int", BCRMap=tex("Fennek_Parts_BCR"), NMOMap=tex("Fennek_Parts_NMO"), RoughnessScale=1.2, SpecularMul=0.5)
emat("Number_Plate", BCRMap=tex("Fennek_Plate_BCR"))
emat("Wreck_Burnt", BCRMap=tex("Fennek_Wreck_BCR"), NMOMap=tex("Fennek_Paint_NMO"))
emat("Markings", BCRMap=tex("Fennek_Markings_BCA"), OpacityMap=tex("Fennek_Markings_A"), Sort="translucent", BlendMode="AlphaBlend", RoughnessScale=0.7)
emat("Camo_Cover", BCRMap=tex("Fennek_Cover_BCA"), NMOMap=tex("Fennek_Cover_NMO"), OpacityMap=tex("Fennek_Cover_A"), AlphaTest=0.5, Cull="none")
emat("Interior_Panels", BCRMap=tex("Fennek_Interior_Panels_BCR"), EmissiveMap=tex("Fennek_Interior_Panels_EM"), Emissive="1 1 1 1", EmissiveLV=2)
for s in ("Rear", "Map", "Thermal"):
    emat(f"Screen_{s}", Color="0.01 0.01 0.01 1", RoughnessScale=0.3, EmissiveMap=tex(f"Fennek_Screen_{s}_EM"), Emissive="1 1 1 1", EmissiveLV=4)
emat("Glass", "MatPBRBasicGlass", Color="0.13 0.17 0.165 1", ZWrite=0, Sort="translucent", CastShadow=0, AlphaMul=0.3, BlendMode="AlphaBlend", RoughnessScale=0.12, DielectricReflectance=0.05, FresnelPower=1.7, FresnelBias=0.1)
LAMPS = {"Lamp_White": "1 0.95 0.86 0", "Lamp_Red": "1 0.05 0.04 0", "Lamp_Amber": "1 0.35 0.04 0"}
for n, c in LAMPS.items():
    emat(n, folder="Lights/Data", Color=c[:-1] + "1", Emissive=c, EmissiveLV=8.4, EmissiveAbsoluteLV=0, RoughnessScale=0.2)
# signs: one material per character or symbol; the vehicle's sign component assigns them
SIGN = {t.stem[:-4]: emat(t.stem[:-4], folder="Data/Signs", BCRMap=tex(f"Signs/{t.stem}"), OpacityMap=tex(f"Signs/{t.stem[:-4]}_A"), Sort="translucent", BlendMode="AlphaBlend", RoughnessScale=0.8)
        for t in sorted((ROOT / A / "Data/Signs").glob("*_BCA.tif"))}
if len(SIGN) < 60:
    sys.exit("Sign textures missing: run make_sign_textures.py and tools/sync_assets.py first")
write("Scripts/Game/Fennek/TTT_FennekSignTable.c", """// Written by tools/build_addon.py
//! Material of every character and symbol on the vehicle's signs
class TTT_FennekSignTable
{
	protected static ref map<string, ResourceName> s_mMaterials;

	//------------------------------------------------------------------------------------------------
	static ResourceName Get(string key)
	{
		if (!s_mMaterials)
			Fill();

		ResourceName material;
		s_mMaterials.Find(key, material);
		return material;
	}

	//------------------------------------------------------------------------------------------------
	protected static void Fill()
	{
		s_mMaterials = new map<string, ResourceName>();
""" + "".join(f"\t\ts_mMaterials.Insert(\"{k}\", {ref(p)});\n" for k, p in SIGN.items()) + "\t}\n}")
MATERIAL = {m: f"{A}/Data/{m}.emat" for m in ("Paint_Exterior", "Vehicle_Parts", "Vehicle_Parts_Int", "Number_Plate", "Wreck_Burnt", "Markings", "Camo_Cover", "Interior_Panels", "Screen_Rear", "Screen_Map", "Screen_Thermal", "Glass")}
MATERIAL.update({"Sign_Symbol": SIGN["Symbol_Recon"], "Sign_Echelon": SIGN["Echelon_Company"], "Sign_Left1": SIGN["Sign_Blank"], "Sign_Left2": SIGN["Sign_4"],
                 "Sign_Right1": SIGN["Sign_L"], "Sign_Right2": SIGN["Sign_3"], "Sign_Right3": SIGN["Sign_Blank"], **{f"Plate_Digit{i}": SIGN[f"Plate_{i}"] for i in range(1, 7)}})


# ---------------------------------------------------------------- models
GAMEMAT = {"glass_4mm": "Glass/glass_4mm", "metal_1mm": "Metal/metal_1mm", "vehicle_battery": "VehicleParts/vehicle_battery", "differential": "VehicleParts/differential", "driveshaft": "VehicleParts/driveshaft",
           "engine": "VehicleParts/engine", "fuel_tank": "VehicleParts/fuel_tank", "rubber_tire": "rubber_tire", "rubber_tire_4mm_min": "RubberTire/rubber_tire_4mm_min"}
COMMON = {"PC": "0877E7C4BB2B2C9A", "XBOX_ONE": "9D5B6207F7628CE2", "XBOX_SERIES": "DD9F02115C764647", "PS4": "53EC476BC921D99A", "HEADLESS": "3A5B3356978039E8"}


def surface(name):
    base, g = name.rsplit("_", 1)
    return f'"{{{g}}}Common/Materials/Game/{GAMEMAT[base]}.gamemat"'


def model(name, folder="", lamp=None):
    """Import settings of one FBX: materials, colliders, skinning."""
    m = MAN[name]
    path = "/".join(x for x in (A, folder, name + ".xob") if x)
    if not (ROOT / path).with_suffix(".fbx").is_file():
        sys.exit(f"Missing {path[:-4]}.fbx: run tools/sync_assets.py first")
    t = [f'SourceFile "{name}.fbx"', "MergeMeshes 0"] + (["ExportSkinning 1"] if m["bones"] else ["ExportSceneHierarchy 1"]) + ["MaterialAssigns {"]
    for mat in m["materials"]:
        target = f"{A}/Lights/Data/{lamp}.emat" if lamp else MATERIAL[mat]
        t += [f' MaterialAssignClass "{{{guid(path + mat)}}}" {{', f'  SourceMaterial "{mat}"', f"  AssignedMaterial {ref(target)}", " }"]
    t += ["}"]
    if m["colliders"]:
        t += ["GeometryParams {"]
        for c, v in m["colliders"].items():
            t += [f" GeometryParam {c} {{", f'  LayerPreset "{v["usage"]}"', "  SurfaceProperties {"] + [f"   {surface(s)}" for s in v["materials"]] + ["  }", "  Mass 0", "  Margin 0", " }"]
        t += ["}"]
    body = "\n".join("   " + x for x in t)
    out = ["MetaFileClass {", f" Name {ref(path)}", " Configurations {"]
    for p, g in COMMON.items():
        out += [f"  FBXResourceClass {p}{'' if p == 'PC' else ' : PC'} {{"] + ([body] if p == "PC" else [])
        out += [f'   Common TXOCommonClass "{{{guid(path + p)}}}" : "{{{g}}}Configs/System/ResourceTypes/{p}/MeshObjectCommon.conf" {{', "   }", "  }"]
    write(path + ".meta", "\n".join(out + ["  FBXResourceClass PS5 : PC {", "  }", " }", "}"]))
    return path


XOB = {n: model("Fennek_" + n, f) for n, f in {"Body": "", "Turret": "Turret", "GMW": "Weapons", "MG3": "Weapons", "M2": "Weapons", "Wreck": "Dst",
                                             "Cover": "Cover", "Cover_Door_L": "Cover", "Cover_Door_R": "Cover", "Sensor": "Sensor", "Tripod": "Sensor", "Cable": "Sensor", "Hook": "Winch", "Wheel": "VehParts/Wheels"}.items()}
LIGHTS = {n[len("Fennek_Light_"):]: model(n, "Lights", "Lamp_Amber" if "Indicator" in n else "Lamp_Red" if re.search("Rear|Fog", n) else "Lamp_White")
          for n in MAN if n.startswith("Fennek_Light_")}

# ---------------------------------------------------------------- moving parts driven by a signal (0 closed, 1 open)
# name: bone, kind, axis (0 right, 1 up, 2 forward in the game), range, seconds, label. Directions are checked in Workbench.
MOVES = {
    "Hatch_Driver": ("v_hatch_driver", "Rotation", 0, 95, 0.9), "Hatch_Left": ("v_hatch_left", "Rotation", 0, 95, 0.9),
    "Mast_Lift": ("v_mast_lift", "Translate", 1, 0.88, 6), "Reel_Flap": ("v_reel_flap", "Rotation", 0, 85, 1.2),
    "Mirror_Left": ("v_mirror_left", "Rotation", 1, 70, 0.6), "Mirror_Right": ("v_mirror_right", "Rotation", 1, -70, 0.6), "Console": ("v_console", "Translate", 0, 0.24, 1),
    "Door_L": ("v_door_l01", "Rotation", 1, 70, 0.7), "Door_R": ("v_door_r01", "Rotation", 1, -70, 0.7),
}


def animation(name, bone, kind, axis, rng, secs):
    siga, pap = f"{A}/Anims/Fennek_{name}.siga", f"{A}/Anims/Fennek_{name}.pap"
    signal = f"Fennek_{name}"
    link = lambda i, port=0: f"ConnectionClass connection {{\n id {i}\n port {port}\n}}"
    write(siga, f'''ProcAnimSignalResClass {{
 Inputs {{
  IOPItemInputClass {{
   id 1
   name "{signal}"
   tl -253 -15
   children {{
    3
   }}
  }}
  IOPInputValueClass {{
   id 5
   name "Value 5"
   tl -249 -186
   children {{
    3
   }}
   value {rng}
  }}
 }}
 Ops {{
  IOPItemOpMulClass {{
   id 3
   name "Mul 3"
   tl -54 -153
   children {{
    4
   }}
   inputs {{
{indent(link(5), 4)}
{indent(link(1), 4)}
   }}
  }}
  IOPItemOpSmootherClass {{
   id 4
   name "Smoother 4"
   tl 119 -111
   children {{
    2
   }}
   inputs {{
{indent(link(3), 4)}
   }}
   "Fade In Time" {int(secs * 1000)}
   "Fade Out Time" {int(secs * 1000)}
   "Fade In Type" "S-curve"
   "Fade Out Type" "S-curve"
  }}
 }}
 Outputs {{
  IOPItemOutputClass {{
   id 2
   name "{signal}"
   tl 216 -7
   input 4
  }}
 }}
 compiled IOPCompiledClass {{
  visited {{
   133 5 11 135 6
  }}
  ins {{
   IOPCompiledIn {{
    data {{
     1 3
    }}
   }}
   IOPCompiledIn {{
    data {{
     1 3
    }}
   }}
  }}
  ops {{
   IOPCompiledOp {{
    data {{
     1 65539 4 65536 0 0 0
    }}
   }}
   IOPCompiledOp {{
    data {{
     1 2 2 1 0
    }}
   }}
  }}
  outs {{
   IOPCompiledOut {{
    data {{
     0
    }}
   }}
  }}
  processed 5
  version 2
  ops_reeval_list {{
   1
  }}
 }}
}}''')
    meta(siga, "ProcAnimSignalResourceClass")

    def iop(port, conn_id, target, target_port):
        return f"""IOPConnectionClass iopConnection {{
 port {port}
 conn {{
  ConnectionsClass connections {{
   id {conn_id}
   links {{
{indent(link(target, target_port), 4)}
   }}
  }}
 }}
}}"""
    write(pap, f'''ProcAnimProjectClass {{
 signals {{
  SignalClass {{
   id 1028
   name "Signal 1"
   tl 394 -820
   res {ref(siga)}
   inputsport {{
    1
   }}
   outputsport {{
    2
   }}
   inputvalues {{
    0
   }}
   inputvaluesmin {{
    0
   }}
   inputvaluesmax {{
    1
   }}
  }}
 }}
 funcs {{
  {kind}SetClass {{
   id 2054
   name "{kind}Set 2054"
   tl 884 -862
   funcs {{
{indent(iop(0, 2, 4102, 0), 4)}
{indent(iop(1, 2, 3078, 0), 4)}
   }}
   UpdateCollider 1
  }}
  {kind}MakeClass {{
   id 3078
   name "{kind}Make 3078"
   tl 660 -814
   iops {{
{indent(iop(axis, 0, 1028, 2), 4)}
   }}
   outs {{
    2054
   }}
  }}
  BoneClass {{
   id 4102
   name "Bone 4102"
   version 0
   tl 652 -1014
   outs {{
    2054
   }}
   bone "{bone}"
  }}
 }}
 model {ref(XOB["Turret" if name in TURRET_MOVES else "Sensor" if name in SENSOR_MOVES else "Body"])}
 version 1
 compiled ProcAnimCompiledClass {{
  visited {{
   257 129 1
  }}
  ops {{
   ProcAnimCompiledOp {{
    data {{
     0 4 131072 0 65536 0
    }}
   }}
   ProcAnimCompiledOp {{
    data {{
     1 0 0
    }}
   }}
   ProcAnimCompiledOp {{
    data {{
     1 0 0
    }}
   }}
  }}
  version 2
  argsize 5
 }}
}}''')
    meta(pap, "ProcAnimProjectResourceClass")
    return pap


TURRET_MOVES = {"Hatch_Gunner": ("v_hatch_gunner", "Rotation", 0, 95, 0.9)}
SENSOR_MOVES = {"Sensor_Yaw": ("v_sensor_yaw", "Rotation", 1, 1, 0.2), "Sensor_Tilt": ("v_sensor_tilt", "Rotation", 0, 1, 0.2)}      # used once the operator can aim the sensor
PAP = {n: animation(n, *v) for n, v in {**MOVES, **TURRET_MOVES, **SENSOR_MOVES}.items()}


# ---------------------------------------------------------------- prefabs
def prefab(name, folder, text):
    path = "/".join(x for x in (P, folder, name + ".et") if x)
    write(path, text.replace("@ID@", guid(path)))
    meta(path, "EntityTemplateResourceClass")
    return path


def I(key):
    return f'"{{{guid(key)}}}"'


WHEEL = prefab("Fennek_wheel", "VehParts", f'''GenericEntity : "{{8DB4EEC64B2C8A08}}Prefabs/Vehicles/Core/VehicleWheel_base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object {ref(XOB["Wheel"])}
  }}
  SCR_DamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
    SCR_WheelHitZone Wheel : "{{47C1960CC52E85C0}}Prefabs/Vehicles/Core/Configs/HitZones/Wheel_Offroad.conf" {{
     HZDefault 1
     m_pDestructionHandler SCR_DestructionBaseHandler {I("wheel_destruction")} {{
      m_bAllowHideWreck 0
     }}
    }}
   }}
  }}
 }}
}}''')
SURFACE = {n: prefab(f"Fennek_ES_{n}", "Lights", f'''GameEntity : "{{A50B7F75B249F351}}Prefabs/Vehicles/Core/Lights/VehicleEmissiveSurface_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{54DEF48745980A1F}}" {{
   Object {ref(x)}
  }}
 }}
}}''') for n, x in LIGHTS.items()}


def part(name, folder, xob, extra=""):
    return prefab(name, folder, f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(name + "mesh")} {{
   Object {ref(xob)}
  }}
  Hierarchy {I(name + "hierarchy")} {{
  }}
{extra} }}
}}''')


for n in ("GMW", "MG3", "M2"):
    part(f"Fennek_{n}_static", "Weapons", XOB[n])
COVER = {n: part(f"Fennek_{n}", "VehParts", XOB[n]) for n in ("Cover", "Cover_Door_L", "Cover_Door_R")}


# lights: game light type, slot config, bone or point, angles, surface
def light(key, conf, pivot, angles, surf, sound=False, off=None):
    where = f'PivotID "{pivot}"\n  ' if pivot else ""
    clicks = '\n m_sLightOnEventName "SOUND_TURNSIGNAL_ON"\n m_sLightOffEventName "SOUND_TURNSIGNAL_OFF"' if sound else ""
    return f'''SCR_LightSlot {I("light" + key)} : "{conf}" {{
 LightPositionInfo EntitySlotInfo {I("lightpos" + key)} {{
  {where}Offset {off or "0 0 0"}
  Angles {angles}
 }}
 ParentSurface "Light_{surf}"{clicks}
}}'''


def centre(n):
    """Lamp centre in game axes (right, up, forward)."""
    b = next(iter(MAN["Fennek_Light_" + n]["meshes"].values()))
    x, y, z = ((b["min"][i] + b["max"][i]) / 2 for i in range(3))
    return f"{x:.3f} {z:.3f} {y:.3f}"


CORE = "Prefabs/Vehicles/Core/Lights/"
HEAD, HIGH, REAR, BRAKE, REV = (f"{{{g}}}{CORE}Light_{n}.conf" for g, n in (("89853FD0B72E39A1", "Head"), ("FCCBB28A48232EE4", "HiBeam"), ("88DADCB91DCE5E4A", "Rear"), ("3F796555FD10152A", "Brake"), ("52D07EA07DAD27F4", "Reverse")))
HAZ = {"L": f"{{2F2322478D3C2660}}{CORE}Light_HazardLeft.conf", "R": f"{{40762EC709F75183}}{CORE}Light_HazardRight.conf"}
slots, surfaces = [], []
for s, yaw in (("L", -3), ("R", 3)):
    slots += [light("low" + s, HEAD, "v_light_F" + s, f"-8 {yaw} 0", "Head_" + s), light("high" + s, HIGH, "v_light_F" + s, f"-2 {yaw / 2} 0", "Head_" + s),
              light("rear" + s, REAR, "v_light_R" + s, "0 180 0", "Rear_" + s), light("brake" + s, BRAKE, "v_light_R" + s, "0 180 0", "Rear_" + s),
              light("rev" + s, REV, None, "0 180 0", "Reverse_" + s, off=centre("Reverse_" + s)),
              light("indF" + s, HAZ[s], None, "0 0 0", "Indicator_F" + s, s == "L", centre("Indicator_F" + s)), light("indR" + s, HAZ[s], None, "0 180 0", "Indicator_R" + s, off=centre("Indicator_R" + s))]
# light types: 2 low, 8+2 dashboard/low, 16 rear, 32 reverse, 64 brake, 256 hazard and indicator, 512 high
for n in SURFACE:
    t, on = {"Head": (514, 120), "Park": (2, 10), "Rear": (82, 30), "Fog": (18, 60), "Reverse": (32, 60), "Indicator": (256, 15)}[n.split("_")[0]]
    side = f"\n LightSide {0 if n.endswith('L') else 1}" if n.startswith("Indicator") else ""
    surfaces.append(f"SCR_EmissiveLightSurfaceSlot Light_{n} {{\n Prefab {ref(SURFACE[n])}\n RegisterDamage 1\n LightType {t}{side}\n EmissiveOnMultiplier {on}\n}}")


def door(side, index, bone, getin, idle):
    ctx = f'"door_{bone}" "door_{bone}_int"'
    base = "Prefabs/Vehicles/Core/Configs/Actions/ActionUIInfo/ActionUIInfo_"
    act = lambda kind, g: f'''{kind}DoorAction SCR_{kind}VehicleDoorUserAction {I(kind + bone)} {{
 ParentContextList {{
  {ctx}
 }}
 UIInfo SCR_ActionUIInfo {I(kind + bone + "ui")} : "{{{g}}}{base}{kind}.conf" {{
 }}
 "Sort Priority" 5
}}'''
    return f'''CompartmentDoorInfo {I("door" + bone)} {{
 AnimDoorIndex {index}
 ContextName "door_{bone}"
{indent(act("Open", "6404F19156C91DC4"), 1)}
{indent(act("Close", "9D90716578926759"), 1)}
 EntryPositionInfo PointInfo {I("entry" + bone)} {{
  PivotID "{getin}"
 }}
 ExitPositionInfo PointInfo {I("exit" + bone)} {{
  PivotID "{getin}"
 }}
 AccessibilitySettings CompartmentAccessibilityContext {I("access" + bone)} {{
  BBHalfExtents 0.4 0.4 0.005
  TraceOffset 0 0.7 1
  ExcludePhysicsLayer 262144
 }}
}}'''


def context(name, pivot, offset="0 0 0", radius=0.4, angles=None):
    one_side = f"\n  Angles {angles}" if angles else ""
    return f'''UserActionContext {I("ctx" + name)} {{
 ContextName "{name}"
 Position PointInfo {I("ctxpos" + name)} {{
  PivotID "{pivot}"
  Offset {offset}{one_side}
 }}
 Radius {radius}
 Omnidirectional {0 if angles else 1}
}}'''


def signal_action(name, contexts, on, off):
    return f'''TTT_FennekSignalAction {I("act" + name)} {{
 ParentContextList {{
  {" ".join(f'"{c}"' for c in contexts)}
 }}
 m_sSignalName "Fennek_{name}"
 m_sTextOn "{on}"
 m_sTextOff "{off}"
}}'''


def seat_actions(key, ctx_out, ctx_in, ctx_idle):
    lst = lambda *c: "ParentContextList {\n  " + " ".join(f'"{x}"' for x in c) + "\n }"
    return f'''CompartmentAction SCR_GetInUserAction {{getin}} {{
 {lst(ctx_out, ctx_idle)}
}}
GetOutAction SCR_GetOutAction {{getout}} {{
 {lst(ctx_in)}
}}
SwitchSeatAction SCR_SwitchSeatAction {{switch}} {{
 {lst(ctx_idle)}
}}'''.replace("{getin}", I("in" + key)).replace("{getout}", I("out" + key)).replace("{switch}", I("sw" + key))


ACTIONS = [signal_action("Hatch_Driver", ["hatch_driver"], "Open hatch", "Close hatch"), signal_action("Hatch_Left", ["hatch_left"], "Open hatch", "Close hatch"),
           signal_action("Mast_Lift", ["console"], "Raise sensor mast", "Lower sensor mast"), signal_action("Mirror_Left", ["mirror_left"], "Fold mirror", "Unfold mirror"),
           signal_action("Mirror_Right", ["mirror_right"], "Fold mirror", "Unfold mirror"), signal_action("Console", ["console"], "Slide console right", "Slide console back"),
           signal_action("Reel_Flap", ["reel_flap"], "Open cable reel flap", "Close cable reel flap"),
           *(f'TTT_FennekWinch{k}Action {I("actWinch" + k)} {{\n ParentContextList {{\n  "{c}"\n }}\n}}' for k, c in (("Hook", "winch"), ("Pull", "winch_panel"))),
           f'''TTT_FennekSensorAction {I("actSensor")} {{
 ParentContextList {{
  "reel_flap"
 }}
}}''']
CONTEXTS = [context("door_l01", "v_door_l01", "-0.1 0.25 -0.55", 0.6, "0 -90 0"), context("door_r01", "v_door_r01", "0.1 0.25 -0.55", 0.6, "0 90 0"),
            context("door_l01_int", "v_door_l01", "0.1 0.3 -0.5", 0.35, "0 90 0"), context("door_r01_int", "v_door_r01", "-0.1 0.3 -0.5", 0.35, "0 -90 0"),
            context("driver_idle", "driver_idle", "0 0.15 0.15"), context("passenger_l", "passengerl_idle", "0 0.15 0.05"), context("passenger_r", "passengerr_idle", "0 0.15 0.05"),
            context("hatch_driver", "v_hatch_driver", "0.1 0 0.25"), context("hatch_left", "v_hatch_left", "0 0 0.25"), context("console", "v_console", "0 -0.25 -0.05", 0.3),
            context("mirror_left", "v_mirror_left", "-0.15 0.1 0", 0.3), context("mirror_right", "v_mirror_right", "0.15 0.1 0", 0.3),
            context("reel_flap", "v_reel_flap", "0 0.2 -0.15", 0.4), context("winch", "v_body", "0.19 0.3 2.85", 0.4), context("winch_panel", "v_body", "-0.45 0.68 1.45", 0.25), context("fuel_cap", "v_fuel_cap"), context("engine_repair", "v_body", "0 0.9 -2.75", 0.6), context("push", "v_body", "0 0.6 2.7", 0.6)]


def cargo(key, bone, idle, ctx, door_i, seat, label):
    return f'''CargoCompartmentSlot {key} : "{{9BD4548866DA1807}}Prefabs/Vehicles/Core/Configs/CargoCompartment_Base.conf" {{
{indent(seat_actions(key, "door_" + bone, f"door_{bone}_int", ctx), 1)}
 PassengerPositionInfo EntitySlotInfo {I("pos" + key)} {{
  PivotID "{idle}"
 }}
 ForcedFreeLook 1
 SeatType {seat}
 DoorInfoList {{
  {door_i}
 }}
 UIInfo UIInfo {I("ui" + key)} {{
  Name "{label}"
 }}
 ContextName "{ctx}"
}}'''


def wheel(n, i, right):
    return f'''SCR_WheelSlotInfo Wheel_{n} {{
 PivotID "v_wheel_{n.lower()}"{chr(10) + " Angles 0 180 0" if right else ""}
 MergePhysics 1
 Prefab {ref(WHEEL)}
 DisablePhysicsInteraction 1
 RegisterDamage 1
 m_iWheelIndex {i}
}}'''


# The engine supplies two default axles with these ids. Axles with other ids are added to them instead of replacing
# them, and the empty default ones then stop the simulation ("Tyre - configuration is missing!").
AXLE_IDS = "4D8B26DF957A8E1C", "4D8B26DF8CF2F3D8"


def axle(i, share, steer):
    n = i + 1
    steering = (f''' Steering Steering {I("steering0")} : "{{514DB4EDCDD73877}}Prefabs/Vehicles/Core/Configs/Steering/Steering_Hydraulic_Armored.conf" {{
  SteeringRatio 22
  PowerSteeringFactor 0.7
 }}''' if steer else f''' Steering Steering {I(f"steering{i}")} : "{{2D65BD5AB26950B0}}Prefabs/Vehicles/Core/Configs/Steering/Steering_NonSteeringAxle.conf" {{
 }}''')
    kingpin = f'''
 KingpinAxes {{
  AxisPosition {I("kingpin")} {{
   PivotID "v_rotator_l01"
  }}
 }}''' if steer else ""
    return f'''Axle "{{{AXLE_IDS[i]}}}" {{
 TorqueShare {share}
 Differential Differential Diff_0{n} {{
  Parent "Diff_Centre"
  Type LSD
  Ratio 6.5
  Strength 0.6
  Output0 "Wheel_L0{n}"
  Output1 "Wheel_R0{n}"
 }}
{steering}
 Suspension Suspension {I(f"susp{i}")} {{
  MaxSteeringAngle {steer}
  SpringRate 210
  CompressionDamper 9000
  RelaxationDamper 13000
  MaxTravelUp 0.14
  MaxTravelDown 0.12
 }}
 Wheel Wheel {I(f"whl{i}")} {{
  Parent "Diff_0{n}"
  Radius 0.51
  Mass 95
  BrakeTorque 9000
 }}
 Tyre Tyre {I(f"tyre{i}")} : "{{753E4702500A4043}}Prefabs/Vehicles/Core/Configs/VehicleSimulationTire_Truck_Offroad.conf" {{
  Tread 0.9
 }}
 Swaybar Swaybar {I(f"swaybar{i}")} {{
  Stiffness {(9000, 6000)[i]}
 }}
 WheelPositions {{
  WheelPosition Wheel_L0{n} {{
   PivotID "v_wheel_l0{n}"
  }}
  WheelPosition Wheel_R0{n} {{
   PivotID "v_wheel_r0{n}"
  }}
 }}{kingpin}
}}'''


def proc(key, res, bones):
    return f'ProcAnimParams {I("proc" + key)} {{\n ResourceName {res}\n BoneNames {{\n  {" ".join(chr(34) + b + chr(34) for b in bones)}\n }}\n}}'


SUSP, ROLL = '"{FEFBB47B33FB500F}anims/proc/wheel_suspension.pap"', '"{21E337B6F88155D7}anims/proc/wheel.pap"'
PROCS = [proc("l01", SUSP, ["v_wheel_l01", "v_suspension_l01", "v_rotator_l01"]), proc("r01", SUSP, ["v_wheel_r01", "v_suspension_r01", "v_rotator_r01"]),
         proc("l02", ROLL, ["v_wheel_l02"]), proc("r02", ROLL, ["v_wheel_r02"])] + [proc(n, ref(PAP[n]), [v[0]]) for n, v in MOVES.items()]

TURRET = part("Fennek_turret_static", "Turret", XOB["Turret"], f'''  SlotManagerComponent {I("turretslots")} {{
   Slots {{
    EntitySlotInfo Weapon {{
     PivotID "v_weapon_slot"
     Prefab {ref(f"{P}/Weapons/Fennek_GMW_static.et")}
    }}
   }}
  }}
''')
nl = "\n"
part("Fennek_Sensor", "Sensor", XOB["Sensor"])
part("Fennek_Cable", "Sensor", XOB["Cable"])
HOOK_CONTEXT = f'''UserActionContext {I("ctxhook")} {{
 ContextName "hook"
 Position PointInfo {I("ctxposhook")} {{
  Offset 0 0 0
 }}
 Radius 0.5
 Omnidirectional 1
}}'''
HOOK = part("Fennek_Hook", "Winch", XOB["Hook"], f'''  RplComponent {I("hookrpl")} {{
  }}
  ActionsManagerComponent {I("hookactions")} {{
   ActionContexts {{
{indent(HOOK_CONTEXT, 4)}
   }}
   additionalActions {{
    TTT_FennekHookAction {I("hookaction")} {{
     ParentContextList {{
      "hook"
     }}
    }}
   }}
  }}
  TTT_FennekHookComponent {I("hookscript")} {{
   m_sCablePrefab {ref(f"{P}/Sensor/Fennek_Cable.et")}
  }}
''')
TRIPOD = part("Fennek_Tripod", "Sensor", XOB["Tripod"], f'''  RplComponent {I("tripodrpl")} {{
  }}
  RigidBody {I("tripodbody")} {{
   ModelGeometry 1
   Static 1
  }}
  SlotManagerComponent {I("tripodslots")} {{
   Slots {{
    EntitySlotInfo Sensor {{
     PivotID "v_sensor_slot"
     Prefab {ref(f"{P}/Sensor/Fennek_Sensor.et")}
    }}
   }}
  }}
  ActionsManagerComponent {I("tripodactions")} {{
   ActionContexts {{
{indent(context("tripod", "v_sensor_slot", "0 -0.1 0", 0.5), 4)}
   }}
   additionalActions {{
    TTT_FennekTripodAction {I("tripodaction")} {{
     ParentContextList {{
      "tripod"
     }}
    }}
   }}
  }}
  TTT_FennekTripodComponent {I("tripodscript")} {{
   m_sCablePrefab {ref(f"{P}/Sensor/Fennek_Cable.et")}
  }}
''')
# Engine, gears, mass: Deutz BF6M 2013C with about 179 kW, 6-speed automatic, about 10.4 t, 115 km/h. Torque, ratios, springs: estimates.
PROBE = prefab("Fennek_Probe", "Probes", '''GameEnvironmentProbeEntity : "{79BB71A18DF7E99C}Prefabs/Vehicles/Core/Vehicle_Probe_base.et" {
 ID "@ID@"
 EnableHDRModifications 1
 VisiblePercentWhite 100
 VisiblePercentBlack 40
}''')
# crew poses of the game's BTR-70 (only referenced), seats 0, 2 and 3; its vehicle half would move the Fennek's own bones
CREW_GRAPH = '"{E5D9CB02597071F5}Assets/Vehicles/Wheeled/BTR70/workspaces/BTR70.agr"'
BASE = prefab("Fennek_Base", "", f'''Vehicle : "{{1F9BB80C3EC3C891}}Prefabs/Vehicles/Core/Wheeled_Car_Base.et" {{
 ID "@ID@"
 components {{
  BaseLightManagerComponent "{{51E210F17D2534F7}}" {{
   LightSlots {{
{indent(nl.join(slots), 4)}
   }}
   EmissiveSurfaceSlots {{
{indent(nl.join(surfaces), 4)}
   }}
  }}
  VehicleAnimationComponent "{{50B803EAA459B0AF}}" {{
   AnimInjection AnimationAttachmentInfo "{{50B803EA8AD25BC8}}" {{
    AnimGraph {CREW_GRAPH}
    AnimInstance "{{5F52A6DF918B0033}}Assets/Vehicles/Wheeled/BTR70/workspaces/BTR_player.asi"
   }}
  }}
  MeshObject "{{51DAA09FEFBFC0E7}}" {{
   Object {ref(XOB["Body"])}
  }}
  RigidBody "{{51DAA09FECF52BBF}}" {{
   Mass 10000
  }}
  SCR_BaseCompartmentManagerComponent "{{20FB66C5DCB8DF72}}" {{
   DoorInfoList {{
{indent(door("L", 0, "l01", "driver_getin", "driver_idle"), 4)}
{indent(door("R", 1, "r01", "passengerr_getin", "passengerr_idle"), 4)}
   }}
   CompartmentSlots {{
    PilotCompartmentSlot PilotCompartment {{
{indent(seat_actions("driver", "door_l01", "door_l01_int", "driver_idle"), 5)}
     PassengerPositionInfo EntitySlotInfo "{{A1CB25848A3D93A8}}" {{
      PivotID "driver_idle"
      Offset 0 -0.03 0.04
     }}
     DoorInfoList {{
      0
     }}
    }}
{indent(cargo("Observer", "l01", "passengerl_idle", "passenger_l", 0, 2, "#AR-VehiclePosition_LeftSeat"), 4)}
{indent(cargo("Commander", "r01", "passengerr_idle", "passenger_r", 1, 3, "#AR-VehiclePosition_RightSeat"), 4)}
   }}
  }}
  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableEntityUIInfo "{{5298E609432D192D}}" {{
    Name "Fennek"
    m_sFaction "US"
    m_aAuthoredLabels + {{
     1001
    }}
   }}
  }}
  SCR_FuelManagerComponent "{{5622A70CD78A9E2C}}" {{
   FuelNodes {{
    SCR_FuelNode "{{5622A70CD4036C5A}}" {{
     FuelType Diesel
     MaxFuel 230
     FuelCapPosition EntitySlotInfo Fuel {{
      PivotID "v_fuel_cap"
     }}
    }}
   }}
  }}
  SCR_VehicleDamageManagerComponent "{{141326E9FD94FE40}}" {{
   "Additional hit zones" {{
    SCR_FlammableHitZone Hull {{
     m_pDestructionHandler SCR_DestructionBaseHandler {I("hulldestruction")} {{
      m_sWreckModel {ref(XOB["Wreck"])}
      m_iWreckDelay 1
     }}
    }}
    SCR_EngineHitZone Engine_01 : "{{DB320D81F22770CA}}Prefabs/Vehicles/Core/Configs/HitZones/Engine_Offroad.conf" {{
     ColliderNames {{
      "UCX_FG_Engine"
     }}
    }}
    SCR_GearboxHitZone Gearbox_01 : "{{106D4BF77CC9DA12}}Prefabs/Vehicles/Core/Configs/HitZones/Gearbox_Offroad.conf" {{
     ColliderNames {{
      "UCX_FG_Gearbox"
     }}
    }}
    SCR_FuelHitZone FuelTank_01 : "{{156AA0C3CAAA880F}}Prefabs/Vehicles/Core/Configs/HitZones/FuelTank_Offroad.conf" {{
     ColliderNames {{
      "UCX_FG_FuelTank"
     }}
    }}
    SCR_BatteryHitZone Battery_01 : "{{AA309D7C68080A94}}Prefabs/Vehicles/Core/Configs/HitZones/Battery.conf" {{
     ColliderNames {{
      "UCX_FG_Battery"
     }}
    }}
   }}
  }}
  VehicleWheeledSimulation "{{731B26FCA2F19855}}" {{
   Simulation Wheeled "{{4D8B26DEA5F25978}}" {{
    Engine Engine Engine {{
     Inertia 1.6
     MaxPower 179
     MaxTorque 900
     RpmMaxPower 2300
     RpmMaxTorque 1400
     Steepness 20
     RpmRedline 2500
     RpmMax 2700
     Output "Clutch"
    }}
    Clutch Clutch Clutch {{
     MaxClutchTorque 1800
     Output "Gearbox"
    }}
    Gearbox Gearbox Gearbox {{
     Forward {{
      3.43 2.01 1.42 1 0.83 0.59
     }}
     Reverse 4.84
     Output "Diff_Centre"
    }}
    Differentials {{
     Differential Diff_Centre {{
      Parent "Gearbox"
      Type LSD
      Ratio 1
      Strength 0.8
      Output0 "Diff_01"
      Output1 "Diff_02"
     }}
    }}
    Axles {{
{indent(axle(0, 0.5, 35), 5)}
{indent(axle(1, 0.5, 0), 5)}
    }}
    Aerodynamics Aerodynamics {I("aero")} {{
     ReferenceArea 4.2
     DragCoefficient 0.75
    }}
    TyreModel Pacejka2002 {I("pacejka")} : "{{FEB0A9D4EBF18E95}}Prefabs/Vehicles/Core/Configs/Pacejka/Pacejka2002_MilitaryVehicle_80s.conf" {{
     NominalLoad 25500
     NominalRadius 0.51
    }}
   }}
  }}
  BaseVehicleNodeComponent "{{20FB66C5B2237133}}" {{
   components {{
    SCR_CarControllerComponent "{{20FB66C5BC92275B}}" {{
     AirIntakes {{
      PointInfo {I("intake")} {{
       Offset 0 1.6 -1.9
      }}
     }}
     ThrottleCurve {{
      1800 1 2400 0.6 2700 0
     }}
     ClutchUncoupleTime 0.2
     ClutchCoupleTime 0.2
     Latency 0.3
     UpShiftRpm 2200
     DownShiftRpm 1200
    }}
   }}
  }}
  CarProcAnimComponent "{{A201E6A6F82F2CDA}}" {{
   Parameters {{
{indent(nl.join(PROCS), 4)}
   }}
  }}
  TTT_FennekMarkingsComponent {I("markings")} {{
  }}
  TTT_FennekDoorComponent {I("doors")} {{
   m_aSignals {{
    "Fennek_Door_L" "Fennek_Door_R"
   }}
  }}
  TTT_FennekWinchComponent {I("winch")} {{
   m_sHookPrefab {ref(HOOK)}
  }}
  TTT_FennekSensorComponent {I("sensor")} {{
   m_sTripodPrefab {ref(TRIPOD)}
  }}
  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
    EntitySlotInfo Sensor {{
     PivotID "v_sensor_slot"
     Prefab {ref(f"{P}/Sensor/Fennek_Sensor.et")}
     DisablePhysicsInteraction 1
    }}
{indent(nl.join(wheel(*w) for w in (("L01", 0, False), ("L02", 2, False), ("R01", 1, True), ("R02", 3, True))), 4)}
    RegisteringComponentSlotInfo Turret {{
     PivotID "v_turret_slot"
     Prefab {ref(TURRET)}
     DisablePhysicsInteraction 1
     RegisterActions 1
     RegisterDamage 1
     RegisterControllers 1
     RegisterWeapons 1
     RegisterCompartments 1
    }}
   }}
  }}
  ActionsManagerComponent "{{C97BE5489221AE18}}" {{
   ActionContexts {{
{indent(nl.join(CONTEXTS), 4)}
   }}
   additionalActions {{
    SCR_PushVehicleAction {I("push")} {{
     ParentContextList {{
      "push" "engine_repair"
     }}
    }}
{indent(nl.join(ACTIONS), 4)}
   }}
  }}
 }}
 {{
  GameEnvironmentProbeEntity : {ref(PROBE)} {{
   ID "{guid("probe child")}"
   coords 0 1.45 0.1
  }}
 }}
}}''')


def variant(name, title, paint=None, cover=False):
    paint_block = f'''  MeshObject "{{51DAA09FEFBFC0E7}}" {{
   Materials {{
    MaterialAssignClass {I("variant" + name)} {{
     SourceMaterial "Paint_Exterior"
     AssignedMaterial {ref(f"{A}/Data/Paint_{paint}.emat")}
    }}
   }}
  }}
  TTT_FennekMarkingsComponent {I("markings")} {{
   m_sPaint {ref(f"{A}/Data/Paint_{paint}.emat")}
  }}
''' if paint else ""
    slot = lambda n, pivot: f"    EntitySlotInfo {n} {{\n     PivotID \"{pivot}\"\n     Prefab {ref(COVER[n])}\n    }}\n"
    cover_block = f'''  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
{slot("Cover", "v_root")}{slot("Cover_Door_L", "v_door_l01")}{slot("Cover_Door_R", "v_door_r01")}   }}
  }}
''' if cover else ""
    return prefab(name, "", f'''Vehicle : {ref(BASE)} {{
 ID "@ID@"
 components {{
{paint_block}  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableEntityUIInfo "{{5298E609432D192D}}" {{
    Name "{title}"
   }}
  }}
{cover_block} }}
}}''')


VARIANTS = [variant("Fennek_1A2", "Fennek"), variant("Fennek_1A2_green", "Fennek (green)", "Green"), variant("Fennek_1A2_sand", "Fennek (sand)", "Sand"),
            variant("Fennek_1A2_winter", "Fennek (winter)", "Winter"), variant("Fennek_1A2_cover", "Fennek (camouflage cover)", cover=True)]
REG = "Configs/Editor/PlaceableEntities/Fennek_Vehicles.conf"
write(REG, f'''SCR_PlaceableEntitiesRegistry {{
 m_sAddon "TTT_Fennek"
 m_sSourceDirectory "{{F9291FCE0C1F7605}}Prefabs/Vehicles"
 m_Prefabs {{
  {" ".join(ref(v) for v in VARIANTS)}
 }}
}}''')
meta(REG, "CONFResourceClass")

# ---------------------------------------------------------------- checks: every own ID used must exist, braces must match
names, bad = {}, []
for f in ROOT.rglob("*.meta"):
    m = re.search(r'Name "\{([0-9A-F]{16})\}([^"]+)"', f.read_text(encoding="utf-8"))
    if m.group(1) in names:
        bad.append(f"duplicate ID {m.group(1)}: {f}")
    names[m.group(1)] = m.group(2)
bones = {b for m in MAN.values() for b in (*m["bones"], *m["points"])}
for path in sorted(written):
    text = (ROOT / path).read_text(encoding="utf-8")
    if text.count("{") != text.count("}"):
        bad.append(f"unbalanced braces: {path}")
    for g, target in re.findall(r'"\{([0-9A-F]{16})\}([^"]*Fennek[^"]*)"', text):
        if names.get(g) != target:
            bad.append(f"{path}: broken link to {target}")
    bad += [f"{path}: unknown pivot {b}" for b in re.findall(r'PivotID "([^"]+)"', text) if b not in bones]
print(f"{len(written)} files, {len(names)} registered resources")
sys.exit("\n".join(bad) if bad else 0)
