"""Write import settings, materials, animations and prefabs of the addon.

Usage: python tools/build_addon.py [export folder]   (default: model/export)
Reads manifest.json from the export folder. Every ID is derived from the file path, so a rerun never changes one.
Structure follows Bohemia's SampleMod_NewCar (Arma Public License, see ORIGIN.md).
"""
import hashlib
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "model" / "export"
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
PREVIEWS = "UI/Textures/EditorPreviews/Fennek"          # in-game pictures for the Game Master menu
PREVIEW = {"PC": "865CD89AB649BDB4", "XBOX_ONE": "695C2F012C2F4577", "XBOX_SERIES": "95AF36FCAEB55435", "PS4": "6A6C8AB20CB27BA5", "PS5": "59E8F4BEF772ED8F", "HEADLESS": "EFB15B79EE1CA4D1"}      # the game's settings for these pictures: sRGB, otherwise the menu shows them too bright. It draws them 4:3
for tif in sorted((ROOT / PREVIEWS).glob("*.tif")):
    meta(f"{PREVIEWS}/{tif.stem}.edds", "TIFFResourceClass", f'   SourceFile "{tif.name}"', {p: f' : "{{{g}}}Configs/System/ResourceTypes/{p}/TextureEntityPreview.conf"' for p, g in PREVIEW.items()})


FACTION = "BWAR"      # Bundeswehr of the Bundeswehr Mod (dependency), which brings flag, label, soldiers and radio settings


# ---------------------------------------------------------------- materials
def tex(name):
    return ref(f"{A}/Data/{name}.edds")


def emat(name, cls="MatPBRBasic", folder="Data", **props):
    path = f"{A}/{folder}/{name}.emat"
    write(path, f"{cls} {{\n" + "".join(f" {k} {v}\n" for k, v in props.items()) + "}")
    meta(path, "EMATResourceClass")
    return path


# Every part has its own place on one of three sheets, the second UV set (see model/bake_surface.py): Hull the painted parts of the body, Ext everything else outside, Int the cabin.
SHEET_METRES = {"Hull": 9.14, "Ext": 10.27, "Int": 7.01}      # 4096 / pixels per metre ("others") in export/logs/surface.txt
SOFT_METRES = 11.80      # the same for "soft parts": felt, cloth and leather, which get less room
SHARED = {"steel": ("{FA742FE6A11B2766}Assets/_SharedData/Metal/ST_Steel_Base_01_BCR.edds", "{C2AC9474786C75F8}Assets/_SharedData/Metal/ST_Steel_Base_01_NMO.edds"),
          "leather": ("{2C2411924177AC7B}Assets/_SharedData/Fabric/ST_Leather_01_BCR.edds", "{D6F07D5F999E24BB}Assets/_SharedData/Fabric/ST_Leather_01_N.edds"),
          "cloth": ("{83D6368ED58C1925}Assets/_SharedData/Fabric/ST_Fabric_SyntheticGrid01_1m_BCR.edds", "{BB0E8D1C0CFB4BBB}Assets/_SharedData/Fabric/ST_Fabric_SyntheticGrid01_1m_NMO.edds"),
          "rubber": ("{B141E00CC94C086A}Assets/_SharedData/Rubber/ST_Rubber_Aged01_1m_BCR.edds", "{89995B9E103B5AF4}Assets/_SharedData/Rubber/ST_Rubber_Aged01_1m_NMO.edds")}      # textures of the game


def surface(sheet, seed, base, dirt, mud, rough, over=None, shade=1.0, tint=True, **more):
    """Material with baked edges, recesses, wear and dirt. base = colour and normal/metal texture of layer 1; over = {layer: (kind, colour, tiles over the sheet, roughness, metalness, strength of its grain)},
    layer 2 where paint is chipped, 3 leather, 4 cloth or rubber"""
    size = SHEET_METRES[sheet]
    uv = lambda key, scale: f'MatUVTransform "{{{guid(seed + key)}}}" {{\n  TilingU {scale:g}\n  TilingV {scale:g}\n }}'
    out = dict(Color_1=f"{shade} {shade} {shade} 1", BCR_1=tex(base[0]), NMO_1=tex(base[1]), Roughness_1=rough, UVSrcGlobalMaps='"UV set 2"', UVSrcGlobNormal='"UV set 2"', GlobalNMOMap=tex(f"Fennek_{sheet}_NMO"), VFXMap=tex(f"Fennek_{sheet}_VFX"), **more)
    if tint:
        out["GlobalMCRMap"] = tex(f"Fennek_{sheet}_MCR")
    if over:
        out["MaskMap"] = tex(f"Fennek_{sheet}_MASK")
        for i, (kind, colour, scale, ro, metal, grain) in over.items():
            out.update({f"Enabled_{i}": 1, f"Color_{i}": colour + " 1", f"BCR_{i}": f'"{SHARED[kind][0]}"', f"NMO_{i}": f'"{SHARED[kind][1]}"', f"UVTransform_{i}": uv(f"layer{i}", scale), f"Roughness_{i}": ro, f"Metalness_{i}": metal, f"DetNormal_{i}": grain})
    out.update(UVSrcDirt='"UV set 2"', DirtOpacity=dirt, DirtLayerSharpness=0.8, DirtColor="0.16 0.135 0.1 1", DirtRoughness=1.6,
               DirtBCRMap='"{366028E90066FC57}Assets/_SharedData/Dirt/ST_Dirt_Sand_BCR.edds"', DirtMaskMap='"{B62129F4BA24B2EA}Assets/_SharedData/DetailMask/ST_Concrete_04_Mask1.edds"', DirtUVTransform=uv("dirt", round(0.7 * size, 2)),
               UVSrcMud='"UV set 2"', MudOpacity=mud, MudColor="0.11 0.098 0.08 1", MudRoughness=2, MudMetalness=0,
               MudBCRMap='"{AE37874A11911124}Assets/_SharedData/Dirt/ST_Mud_01_BCR.edds"', MudNMOMap='"{96EF3CD8C8E643BA}Assets/_SharedData/Dirt/ST_Mud_01_NMO.edds"', MudMaskMap='"{816ABEBED1A52FF3}Assets/_SharedData/DetailMask/ST_Mud_01_Mask.edds"', MudUVTransform=uv("mud", round(0.8 * size, 2)))
    return out


PAINTS = ("Flecktarn", "Green", "Tropentarn", "Winter")
for p in PAINTS:
    for sheet, name, seed in (("Ext", "Paint_Exterior" if p == "Flecktarn" else f"Paint_{p}", "paint"), ("Hull", "Paint_Hull" if p == "Flecktarn" else f"Paint_Hull_{p}", "hull")):
        emat(name, "MatPBRMulti", DisablePriorityProbes=1, **surface(sheet, seed + p, (f"Fennek_Paint_{p}_BCR", "Fennek_Paint_NMO"), 0.11, 0.2, 1.3, {2: ("steel", "0.16 0.155 0.145", 4, 1.2, 0.4, 0.5)}))
RUBBER = {4: ("rubber", "0.045 0.045 0.045", 2 * SHEET_METRES["Ext"], 1.2, 0, 0.25)}
emat("Vehicle_Parts", "MatPBRMulti", DisablePriorityProbes=1, **surface("Ext", "parts", ("Fennek_Ext_BCR", "Fennek_Ext_Metal_NMO"), 0.2, 0.25, 1.1, RUBBER, tint=False))
# no dust on glass, mirrors, guns and the plain-colour parts of weapon stations and sensors: the layer turns black parts brown
emat("Vehicle_Parts_Clean", DisablePriorityProbes=1, Color="0.8 0.8 0.8 1", BCRMap=tex("Fennek_Ext_BCR"), NMOMap=tex("Fennek_Ext_NMO"), RoughnessScale=1.1)
emat("Vehicle_Lens", DisablePriorityProbes=1, BCRMap=tex("Fennek_Parts_BCR"), NMOMap=tex("Fennek_Parts_NMO"))
GUNS = ("M2", "MG3", "MG5", "GMW", "BoSA")      # parts with a baked texture of their own; BoSA is the ground sensor
for g in GUNS:
    emat(f"Gun_{g}", DisablePriorityProbes=1, BCRMap=tex(f"Fennek_Gun_{g}_BCR"), NMOMap=tex(f"Fennek_Gun_{g}_NMO"))
# seen from the seats: lit by the probe of the cabin (needs the volume BOXVOL_Cabin in the model)
CABIN = dict(DisableInteriorProbes=0, DisablePriorityProbes=0)
SEATS = {2: ("leather", "0.15 0.152 0.146", 6 * SOFT_METRES, 1.4, 0, 0.45), 3: ("leather", "0.03 0.03 0.032", 5 * SOFT_METRES, 1.1, 0, 1.0), 4: ("cloth", "0.16 0.155 0.1", 2 * SOFT_METRES, 1.2, 0, 0.8)}      # felt and lining, leather, seat cloth
emat("Paint_Exterior_Int", "MatPBRMulti", **CABIN, **surface("Int", "paintint", ("Fennek_Paint_Flecktarn_BCR", "Fennek_Paint_NMO"), 0.12, 0.02, 1.4, {2: ("steel", "0.16 0.155 0.145", 4, 1.2, 0.4, 0.5)}))
emat("Vehicle_Parts_Int", "MatPBRMulti", **CABIN, **surface("Int", "partsint", ("Fennek_Int_BCR", "Fennek_Int_Metal_NMO"), 0.07, 0.03, 1.1, SEATS, tint=False))
emat("Vehicle_Parts_Floor", "MatPBRMulti", **CABIN, **{**surface("Int", "partsfloor", ("Fennek_Int_BCR", "Fennek_Int_Metal_NMO"), 0.4, 0.45, 1.1, tint=False), "DirtColor": "0.2 0.17 0.13 1", "MudColor": "0.17 0.14 0.1 1"})      # what boots stand on
emat("Number_Plate", BCRMap=tex("Fennek_Plate_BCR"))
emat("Number_Plate_Taped", BCRMap=tex("Fennek_Plate_Tape_BCR"), NMOMap=tex("Fennek_Plate_Tape_NMO"))      # own texture, model/make_tape_texture.py
emat("Wreck_Burnt", BCRMap=tex("Fennek_Wreck_BCR"), NMOMap=tex("Fennek_Paint_NMO"))
emat("Markings", BCRMap=tex("Fennek_Markings_BCA"), OpacityMap=tex("Fennek_Markings_A"), Sort="translucent", BlendMode="AlphaBlend", RoughnessScale=0.7)
for p in ("", "_Tropentarn", "_Winter"):      # the cuts are the same in all three
    emat(f"Camo_Cover{p}", BCRMap=tex(f"Fennek_Cover{p}_BCA"), NMOMap=tex("Fennek_Cover_NMO"), OpacityMap=tex("Fennek_Cover_A"), AlphaTest=0.5, Cull="none")
emat("Interior_Panels", **CABIN, BCRMap=tex("Fennek_Interior_Panels_BCR"), EmissiveMap=tex("Fennek_Interior_Panels_EM"), Emissive="1 1 1 1", EmissiveLV=0.5, EmissiveAbsoluteLV=0)
emat("Screen_Rear", "MatCommon", Color="1 1 1 1", CastShadow=0, ReceiveShadow=0, NoDecals=1, CrossFade=0, AlbedoMap='"$rendertarget"', DisablePrexposure=1, DisableEmptyRTRender=1)    # live picture, see Andx_FennekRearCameraComponent
emat("Mirror", "MatCommon", Color="0.9 0.9 0.9 1", CastShadow=0, ReceiveShadow=0, NoDecals=1, CrossFade=0, AlbedoMap='"$rendertarget"', DisablePrexposure=0, DisableEmptyRTRender=1)      # live picture, see Andx_CoreMirrorsComponent
emat("Mirror_View", "HDREffect", TargetBrightness=0.18, SpeedDarkToBright=20, SpeedBrightToDark=20, ToneMapping="Linear", HDR=0, BloomIntensity=0, Vignette=0)      # leaves the picture unexposed: the driver's own view exposes it together with everything else
# Thermal camera of sensor and weapon sight. Without SimOverrideValues the engine has no temperatures at all and the picture stays one grey
emat("Thermal_WhiteHot", cls="ThermalImagingEffect", TempConversionTex=tex("Fennek_Thermal_UI"), TemperatureConversionMethod="AutomaticLowHighPL", SimOverrideValues=1, DegradeFPS=30)
# older cameras: first sensor head (OPHELIOS) and reversing camera of the JFST
emat("Thermal_WhiteHot_Soft", cls="ThermalImagingEffect", TempConversionTex=tex("Fennek_Thermal_UI"), TemperatureConversionMethod="AutomaticLowHighPL", SimOverrideValues=1, DegradeFPS=25,
     DownsizePercent=38, UpsampleMethod="Bicubic")
emat("Camera_BlackWhite", cls="ColorsEffect", Saturation=0)
# night sight on the console: the game's material for it overexposes the small picture, so this is the normal exposure in the same green
emat("Camera_Night_Console", cls='HDREffect : "{9DEECCABE8357209}Common/Postprocess/HDR.emat"', Saturation=0, ColorizationColor="0.242 1 0.094 0")
emat("Screen_Off", Color="0.01 0.01 0.01 1", RoughnessScale=0.3)     # switched off: Pionier has no sensor
for s in ("Weapon", "Thermal"):
    emat(f"Screen_{s}", Color="0.01 0.01 0.01 1", RoughnessScale=0.3, EmissiveMap=tex(f"Fennek_Screen_{s}_EM"), Emissive="0.4 0.4 0.4 1", EmissiveLV=0, EmissiveAbsoluteLV=0)
# window covers: the mesh is two sheets, dense seen from outside and thin seen from the seats.
# SortBias: the outer one is drawn after the glass, the inner one before it, whatever the angle
for n, a, z in (("Window_Mesh", 1, 10), ("Window_Mesh_In", 0.42, -10)):
    emat(n, BCRMap=tex("Fennek_Window_Mesh_BCA"), OpacityMap=tex("Fennek_Window_Mesh_A"), Sort="translucent", BlendMode="AlphaBlend", SortBias=z, AlphaMul=a, ZWrite=0, CastShadow=0, SpecularMul=0.2)
emat("Glass", "MatPBRBasicGlass", Color="0.13 0.17 0.165 1", ZWrite=0, Sort="translucent", CastShadow=0, AlphaMul=0.3, BlendMode="AlphaBlend", RoughnessScale=0.12, DielectricReflectance=0.05, FresnelPower=1.7, FresnelBias=0.1)
emat("Lamp_Glass", "MatPBRBasicGlass", Color="0.85 0.88 0.88 1", ZWrite=0, Sort="translucent", CastShadow=0, AlphaMul=0.12, BlendMode="AlphaBlend", RoughnessScale=0.1, DielectricReflectance=0.05, FresnelPower=2.5, FresnelBias=0.05)      # clear glass of the headlamps, only close up
LAMPS = {"Lamp_White": "1 0.95 0.86 0", "Lamp_Red": "1 0.05 0.04 0", "Lamp_Amber": "1 0.35 0.04 0"}
for n, c in LAMPS.items():
    emat(n, folder="Lights/Data", Color=c[:-1] + "1", Emissive=c, EmissiveLV=2.5, EmissiveAbsoluteLV=0, RoughnessScale=0.2, **(dict(Sort="translucent", BlendMode="AlphaBlend", AlphaMul=0.12, CastShadow=0) if n == "Lamp_White" else {}))      # white: the lamp behind it shows while it is off
# signs: one material per character or symbol; the vehicle's sign component assigns them
SIGN = {t.stem[:-4]: emat(t.stem[:-4], folder="Data/Signs", BCRMap=tex(f"Signs/{t.stem}"), OpacityMap=tex(f"Signs/{t.stem[:-4]}_A"), Sort="translucent", BlendMode="AlphaBlend", RoughnessScale=0.8)
        for t in sorted((ROOT / A / "Data/Signs").glob("*_BCA.tif"))}
# black tactical sign for light paint
SIGN.update({t + "_Dark": emat(t + "_Dark", folder="Data/Signs", BCRMap=tex(f"Signs/{t}_BCA"), Color="0.02 0.02 0.02 1", OpacityMap=tex(f"Signs/{t}_A"), Sort="translucent", BlendMode="AlphaBlend", RoughnessScale=0.8)
             for t in list(SIGN) if not t.startswith("Plate_") and t not in ("Sign_Blank", "Symbol_None", "Echelon_None")})
if len(SIGN) < 60:
    sys.exit("Sign textures missing: run make_sign_textures.py and tools/sync_assets.py first")
write("Scripts/Game/Fennek/Andx_FennekSignTable.c", """// Written by tools/build_addon.py
//! Material of every character and symbol on the vehicle's signs
class Andx_FennekSignTable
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
MATERIAL = {m: f"{A}/Data/{m}.emat" for m in ("Paint_Exterior", "Paint_Hull", "Lamp_Glass", "Paint_Exterior_Int", "Vehicle_Parts", "Vehicle_Parts_Int", "Vehicle_Parts_Floor", "Vehicle_Parts_Clean", "Vehicle_Lens", *(f"Gun_{g}" for g in GUNS), "Number_Plate", "Wreck_Burnt", "Markings", "Camo_Cover", "Window_Mesh", "Window_Mesh_In", "Interior_Panels", "Screen_Rear", "Mirror", "Screen_Weapon", "Screen_Thermal", "Glass")}
MATERIAL["Screen_BMS"] = f"{A}/Data/Screen_Off.emat"      # the prefab puts the live picture of the Bundeswehr Mod on it
MATERIAL.update({"Sign_Symbol": SIGN["Symbol_Recon"], "Sign_Echelon": SIGN["Echelon_Company"], "Sign_Left1": SIGN["Sign_Blank"], "Sign_Left2": SIGN["Sign_4"],
                 "Sign_Right1": SIGN["Sign_L"], "Sign_Right2": SIGN["Sign_3"], "Sign_Right3": SIGN["Sign_Blank"], **{f"Plate_Digit{i}": SIGN[f"Plate_{i}"] for i in range(1, 7)}})


# ---------------------------------------------------------------- models
GAMEMAT = {"armor_14mm_clamp": "Armor/armor_14mm_clamp", "glass_armored_15mm": "GlassArmored/glass_armored_15mm", "glass_4mm": "Glass/glass_4mm", "metal_1mm": "Metal/metal_1mm", "vehicle_battery": "VehicleParts/vehicle_battery", "differential": "VehicleParts/differential", "driveshaft": "VehicleParts/drive_shaft",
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
    if not m["materials"]:
        sys.exit(f"{name} has no materials in the manifest: check the export")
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


XOB = {n: model("Fennek_" + n, f) for n, f in {"Body": "", "Turret": "Turret", "GMW": "Weapons", "MG3": "Weapons", "M2": "Weapons", "FLW": "Turret", "A1_Kit": "Kits", "A2_Kit": "Kits", "JFST_Kit": "Kits", "PI_Kit": "Kits", "MG5": "Weapons",
                                             "Wreck": "Dst", "Wreck_A2": "Dst", "Wreck_JFST": "Dst", "Wreck_PI": "Dst", "Wreck_PIA2": "Dst", "Mast": "Sensor", "Sensor_BAA2": "Sensor",
                                             "Cover": "Cover", "Cover_Door_L": "Cover", "Cover_Door_R": "Cover", "Window_Covers": "Cover", "Sensor": "Sensor", "Tripod": "Sensor", "Cable": "Sensor", "BoSA": "Sensor", "BoSA_Packed": "Sensor", "Hook": "Winch", "BMS_Screen": "VehParts", "Sensor_Screen": "VehParts", "Weapon_Screen": "VehParts", "Wheel": "VehParts/Wheels",
                                             **{f"Mirror_{n}_{s}": "Mirrors" for n in ("Main", "Low") for s in "LR"}}.items()}
LIGHTS = {n[len("Fennek_Light_"):]: model(n, "Lights", "Lamp_Amber" if "Indicator" in n else "Lamp_Red" if re.search("Rear|Fog", n) else "Lamp_White")
          for n in MAN if n.startswith("Fennek_Light_")}

CREW_LIST = f"{A}/Anims/Fennek_crew.asi"
write(CREW_LIST, 'AnimSetInstanceSource {\n Template "{F72BAD026EB5A506}Assets/Vehicles/Wheeled/BTR70/workspaces/BTR70.ast"\n Lines {\n' + "".join(
    f'  AnimSetInstanceSource_Line "{line}" {{\n   Resource "{clip}"\n  }}\n' for line, clip in json.loads((ROOT / "tools/crew_animations.json").read_text()).items())
    + f' }}\n RBF AnimSetInstanceSourceRBFArray "{{{guid("crewrbf")}}}" {{\n }}\n}}')
meta(CREW_LIST, "AnimSetInstanceResourceClass")
CREW = ref(CREW_LIST)

# ---------------------------------------------------------------- moving parts driven by a signal (0 closed, 1 open)
# name: bone, kind, axis (0 right, 1 up, 2 forward in the game), range, seconds, label. Directions are checked in Workbench.
REAR_SEAT = 0.12      # the crew of the two rear seats sits this far forward (m), so that a thick vest stays in front of the backrest
STEER = 35      # largest angle of the front wheels in degrees
MOVES = {
    "Hatch_Driver": ("v_hatch_driver", "Rotation", 0, 95, 0.9), "Hatch_Left": ("v_hatch_left", "Rotation", 0, 95, 0.9),
    "Mast_Lift": ("v_mast_lift", "Translate", 1, 0.88, 0),      # no smoothing: Andx_FennekMastAction moves the signal at the speed of the mast
    "Reel_Flap": ("v_reel_flap", "Rotation", 0, 85, 1.2),
    "Mirror_Left": ("v_mirror_left", "Rotation", 1, 70, 0.6), "Mirror_Right": ("v_mirror_right", "Rotation", 1, -70, 0.6),
    "Door_L": ("v_door_l01", "Rotation", 1, 70, 0.7), "Door_R": ("v_door_r01", "Rotation", 1, -70, 0.7),
    "Steering_Wheel": ("v_steering_wheel", "Rotation", 1, round(180 / STEER, 3), 0, "steering0"),      # half a turn at full lock, as the hands of the crew animations do
    "Seat_Left": ("passengerl_idle", "Translate", 2, round(0.35 - REAR_SEAT, 3), 0.9),       # moves the occupant under the hatch while looking out
}


def animation(name, bone, kind, axis, rng, secs, signal=None):
    """signal = one that the game sets itself"""
    siga, pap = f"{A}/Anims/Fennek_{name}.siga", f"{A}/Anims/Fennek_{name}.pap"
    signal = signal or f"Fennek_{name}"
    link = lambda i, port=0: f"ConnectionClass connection {{\n id {i}\n port {port}\n}}"
    # The smoother starts again with every change of its input: a part whose signal changes in every frame would stand still and jump at the end.
    # Such parts get secs = 0, the plain chain of the game's own steering wheel
    smoother = f'''  IOPItemOpSmootherClass {{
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
''' if secs else ""
    compiled = f''' compiled IOPCompiledClass {{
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
''' if secs else f''' compiled IOPCompiledClass {{
  visited {{
   133 5 11 6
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
     1 2 4 65536 0 0 0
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
  processed 4
  version 2
 }}
'''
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
    {4 if secs else 2}
   }}
   inputs {{
{indent(link(5), 4)}
{indent(link(1), 4)}
   }}
  }}
{smoother} }}
 Outputs {{
  IOPItemOutputClass {{
   id 2
   name "{signal}"
   tl 216 -7
   input {4 if secs else 3}
  }}
 }}
{compiled}}}''')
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
 model {ref(XOB["Turret" if name in TURRET_MOVES else "Body"])}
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


TURRET_MOVES = {"Hatch_Gunner": ("v_hatch_gunner", "Rotation", 0, 95, 0.9), "Seat_Gunner": ("v_seat_gunner", "Translate", 2, round(0.32 - REAR_SEAT, 3), 0.9)}
PAP = {n: animation(n, *v) for n, v in {**MOVES, **TURRET_MOVES}.items()}


# ---------------------------------------------------------------- prefabs
def prefab(name, folder, text):
    path = "/".join(x for x in (P, folder, name + ".et") if x)
    write(path, text.replace("@ID@", guid(path)))
    meta(path, "EntityTemplateResourceClass")
    return path


def I(key):
    return f'"{{{guid(key)}}}"'


# soft dark patch on the ground under the hull, like every vehicle of the game has one. Only 0.8 m deep: must not reach the cabin floor
SHADOW = prefab("Fennek_shadow", "VehParts", f'''DeferredDecalEntity : "{{2E838C00E0B47DA5}}Prefabs/Vehicles/Core/Vehicle_shadow_base.et" {{
 ID "@ID@"
 Box BoundingVolume {I("shadowbox")} {{
  Size 3.9 7 0.8
 }}
 Material "{{803671986C620359}}Assets/Vehicles/Wheeled/M998/Data/M998_shadow.emat"
}}''')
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


def part(name, folder, xob, extra="", remap=None):
    """remap: (material of the model, material to use instead)"""
    materials = f'''
   Materials {{
    MaterialAssignClass {I(name + "material")} {{
     SourceMaterial "{remap[0]}"
     AssignedMaterial {ref(remap[1])}
    }}
   }}''' if remap else ""
    return prefab(name, folder, f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I(name + "mesh")} {{
   Object {ref(xob)}{materials}
  }}
  Hierarchy {I(name + "hierarchy")} {{
  }}
{extra} }}
}}''')


HIDE = lambda n: f"  Andx_CorePartComponent {I(n + 'hide')} {{\n  }}\n"      # gone on the wreck
COVER = {n: part(f"Fennek_{n}", "VehParts", XOB[n], HIDE(n)) for n in ("Cover", "Cover_Door_L", "Cover_Door_R")}
COVER_PAINT = {p: tuple(part(f"Fennek_{n}_{p}", "VehParts", XOB[n], HIDE(n), ("Camo_Cover", f"{A}/Data/Camo_Cover_{p}.emat")) for n in COVER) for p in ("Tropentarn", "Winter")}      # cover in the colours of the paint
WINDOW_COVERS = part("Fennek_Window_Covers", "VehParts", XOB["Window_Covers"], HIDE("windowcovers"))
# second screen of the commander: map of the battle management system ("LOST") of the Bundeswehr Mod (dependency). Only its components, layout and material are linked, no files copied.
# Its component hides the whole entity while the screen is dark, so the glass is an own model; the dark glass behind it belongs to the body
BMS_SCREEN = prefab("Fennek_BMS_Screen", "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  BWAR_BMSScreenComponent {I("bmsscreen")} {{
   m_aViewerCompartments {{
    "Observer"
   }}
   m_fMapPhysicalWidth 0.2
   m_iDayEmissive 110
   m_iNightEmissive 1
  }}
  MeshObject {I("bmsmesh")} {{
   Object {ref(XOB["BMS_Screen"])}
   Materials {{
    MaterialAssignClass {I("bmsassign")} {{
     SourceMaterial "Screen_BMS"
     AssignedMaterial "{{3C7A9E15B2D84F60}}Assets/Vehicles/Wheeled/Boxer/Modules/ModuleParts/Data/BWAR_Boxer_BMS_Screen.emat"
    }}
   }}
  }}
  Hierarchy {I("bmshierarchy")} {{
  }}
  ParametricMaterialInstanceComponent {I("bmsmaterial")} {{
  }}
 }}
}}''')
# live pictures on the two consoles, only there for the player who sits in front of them: see Andx_FennekConsoleScreenComponent
CONSOLE_SCREEN = {n: prefab(f"Fennek_{n}_Screen", "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I("consolescreenmesh")} {{
   Object {ref(XOB[n + "_Screen"])}
  }}
  Hierarchy {I("consolescreenhierarchy")} {{
  }}
 }}
}}''') for n in ("Sensor", "Weapon")}
# mirrors: outwards and downwards in degrees, vertical field of view, height of the picture in pixels, pictures per second, range of view in metres. Estimates, set by eye from the driver's seat.
# The lower ones are wide-angle mirrors that show the ground beside the vehicle, so their picture ends below the horizon. Four mirrors at 30 pictures and 600 m cost about 40 % of the frame rate
MIRRORS = {"Main": (3, 5, 34, 512, 25, 400), "Low": (12, 32, 60, 256, 15, 100)}


def mirror(n, s):
    m = MAN[f"Fennek_Mirror_{n}_{s}"]; out, down, fov, high, fps, view = MIRRORS[n]; bone = {"L": "v_mirror_left", "R": "v_mirror_right"}[s]; xyz = lambda v: " ".join(f"{round(q, 4):g}" for q in (v[0], v[2], v[1]))
    pane = prefab(f"Fennek_mirror_{n}_{s}", "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I("mirrormesh")} {{
   Object {ref(XOB[f"Mirror_{n}_{s}"])}
  }}
  Hierarchy {I("mirrorhierarchy")} {{
  }}
 }}
}}''')
    return f'''Andx_CoreMirror {I("mirror" + n + s)} {{
 m_sPane {ref(pane)}
 m_sBone "{bone}"
 m_vPosition {xyz([a - b for a, b in zip(m["centre"], MAN["Fennek_Body"]["bones"][bone]["pos"])])}
 m_vFace {xyz(m["face"])}
 m_vAim {180 + out * (1 if s == "L" else -1)} {-down} 0
 m_fFov {fov}
 m_vPixels {round(high * m["size"][0] / m["size"][1])} {high} 0
 m_fDistance 1.7
 m_iFps {fps}
 m_fView {view}
}}'''


MIRROR_SLOTS = "\n".join(mirror(n, s) for n in MIRRORS for s in "LR")
BMS = f'''  BWAR_BMSComponent {I("bms")} {{
   m_aUserCompartments {{
    "Observer"
   }}
   m_OwnSymbol SCR_MilitarySymbol {I("bmssymbol")} {{
    m_Identity BLUFOR
    m_Dimension LAND
    m_Icons 258
   }}
   m_aBootCredits {{
    "Loading map data" "Checking position" "Starting data link"
   }}
  }}
'''      # icons: 256 reconnaissance + 2 motorized
BMS_ACTIONS = [f'''BWAR_BMS{k}UserAction {I("actBms" + k)} {{
 ParentContextList {{
  "{c}"
 }}
 UIInfo SCR_ActionUIInfo {I("actBmsInfo" + k)} {{
  Name "#BWAR-BMS-{n}"
 }}{x}
}}''' for k, c, n, x in (("Open", "bms", "Open", ""), ("Zoom", "bms", "Zoom", "\n Duration -1\n PerformPerFrame 1"), ("Follow", "bms", "FollowOn", ""), ("Power", "bms_power", "PowerOn", ""))]
# vegetation camouflage: branches of the game, placed by place_foliage.py (model scripts). Only links, no files of the game
FOLIAGE = {}
for key, sprigs in json.loads((ROOT / "tools" / "foliage.json").read_text()).items():
    body = "".join(f'''  GenericEntity {{
   ID {I(f"{key}{i}").replace("{", "").replace("}", "")}
   components {{
    MeshObject {I(f"{key}{i}mesh")} {{
     Object "{model}"
    }}
    Hierarchy {I(f"{key}{i}hierarchy")} {{
    }}
   }}
   coords {x:g} {y:g} {z:g}
   angles {pitch:g} {yaw:g} {roll:g}
   scale {scale:g}
  }}
''' for i, (model, x, y, z, pitch, yaw, roll, scale) in enumerate(sprigs))
    FOLIAGE[key] = prefab(f"Fennek_Foliage_{key}", "VehParts/Foliage", f'''GenericEntity {{
 ID "@ID@"
 components {{
  Hierarchy {I(key + "hierarchy")} {{
  }}
{HIDE(key)} }}
 {{
{body} }}
}}''')
CAMO = {"Fabric": lambda role: (COVER["Cover"], COVER["Cover_Door_L"], COVER["Cover_Door_R"]),      # Andx_EFennekCamouflage 1, 2, 3
        "Leaves": lambda role: tuple(FOLIAGE[f"{k}_leaves"] for k in (role, "Door_L", "Door_R")), "Conifer": lambda role: tuple(FOLIAGE[f"{k}_conifer"] for k in (role, "Door_L", "Door_R"))}
CAMO_SLOTS = (("Camouflage", "v_root"), ("Camouflage_Door_L", "v_door_l01"), ("Camouflage_Door_R", "v_door_r01"))
# what only one version carries: smoke launchers at the rear and barrel rest (1A1); bow guard, jammer, rear camera, satellite dome (1A2)
# JFST: rear smoke launchers, antennas, camera housing, intercom. Pionier: stowage box and tray, on top of the kit of its version
KIT = {n: part(f"Fennek_{n}_Kit", "VehParts", XOB[f"{n}_Kit"], HIDE(n + "kit")) for n in ("A1", "A2", "JFST", "PI")}
MAST = part("Fennek_Mast", "Sensor", XOB["Mast"], HIDE("mast"))      # rises with the bone; the Pionier has none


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
# lamp of the convoy marker: a type only counts as switched on if a light has it. It reaches 10 cm, only the white arms glow
slots.append(f'''SCR_LightSlot {I("lightConvoy")} : "{{50D459CD2CEC9DAD}}{CORE}Light_Dashboard.conf" {{
 LightType SearchLight
 LightPositionInfo EntitySlotInfo {I("lightposConvoy")} {{
  Offset -0.32 0.47 -2.365
  Angles 0 0 0
 }}
 LightPrefab "{{47E7444C0693878E}}{CORE}VehicleLight_Dashboard_small.et"
 LightRadiusOverride 0.1
 ParentSurface "Light_Convoy"
}}''')
# light types: 2 low, 8+2 dashboard/low, 16 rear, 32 reverse, 64 brake, 256 hazard and indicator, 512 high, 1024 search light = convoy marker
for n in SURFACE:
    t, on = {"Head": (514, 120), "Park": (2, 10), "Rear": (82, 30), "Fog": (18, 60), "Reverse": (32, 60), "Indicator": (256, 15), "Convoy": (1024, 1)}[n.split("_")[0]]
    side = f"\n LightSide {0 if n.endswith('L') else 1}" if n.startswith("Indicator") else ""
    surfaces.append(f"SCR_EmissiveLightSurfaceSlot Light_{n} {{\n Prefab {ref(SURFACE[n])}\n RegisterDamage 1\n LightType {t}{side}\n EmissiveOnMultiplier {on}\n}}")


def door_actions(key, contexts):
    ctx = " ".join(f'"{c}"' for c in contexts)
    base = "Prefabs/Vehicles/Core/Configs/Actions/ActionUIInfo/ActionUIInfo_"
    return nl.join(f'''{kind}DoorAction SCR_{kind}VehicleDoorUserAction {I(kind + key)} {{
 ParentContextList {{
  {ctx}
 }}
 UIInfo SCR_ActionUIInfo {I(kind + key + "ui")} : "{{{g}}}{base}{kind}.conf" {{
 }}
 "Sort Priority" 5
}}''' for kind, g in (("Open", "6404F19156C91DC4"), ("Close", "9D90716578926759")))


# The door clips of the HMMWV carry the soldier from the entry point to a seat: this far inwards, up and forward (measured between its points). From there the game puts him on his seat
DOOR_CLIP = {"L": ((-1.95, 0, 0.42), (1.404, 0.785, 0.031)), "R": ((1.75, 0, -0.17), (-1.215, 0.819, 0.5))}


def door(side, index, bone):
    entry, way = DOOR_CLIP[side]
    turn = 90 if side == "L" else -90
    seat = " ".join(f"{p + q:.3f}" for p, q in zip(entry, way))
    entry = " ".join(f"{p:g}" for p in entry)
    return f'''CompartmentDoorInfo {I("door" + bone)} {{
 AnimDoorIndex {index}
 ContextName "door_{bone}"
{indent(door_actions(bone, [f"door_{bone}", f"door_{bone}_int"]), 1)}
 EntryPositionInfo PointInfo {I("entry" + bone)} {{
  Offset {entry}
  Angles 0 {turn} 0
 }}
 ExitPositionInfo PointInfo {I("exit" + bone)} {{
  Offset {seat}
 }}
 ExitTeleportPositionInfo PointInfo {I("exittele" + bone)} {{
  Offset {entry}
  Angles 0 {turn} 0
 }}
 AlignDuringGetOut 1
 GetInAligningTeleport 1
 GetOutAligningTeleport 1
 GetInSeatAligningOnEvent 1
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


def signal_action(name, contexts, on, off, cls="Andx_FennekSignalAction"):
    return f'''{cls} {I("act" + name)} {{
 ParentContextList {{
  {" ".join(f'"{c}"' for c in contexts)}
 }}
 m_sSignalName "Fennek_{name}"
 m_sTextOn "{on}"
 m_sTextOff "{off}"
}}'''


# ids of the actions in the game's seat configs: only with these do name, icon and duration carry over
PILOT_IDS = ("5086DB209BDE8253", "509D56667AFC4BD5", "5D0B1D4516F8F592", "509D56667885A8DC", "5D528254D8CE5491", "61089D5E93B44D65")
CARGO_IDS = ("5086CC2FCCAA457D", "509D56665A8C6923", "5D0B1D46E1FC958A", "509D56665850650D", "5D528255CC646B68", "61089D5E00C44348")


def seat_actions(ids, ctx_out, ctx_in, ctx_idle):
    lst = lambda *c: "ParentContextList {\n  " + " ".join(f'"{x}"' for x in c) + "\n }"
    get_in, get_out, jump, switch, casualty_in, casualty_out = ids
    return f'''CompartmentAction SCR_GetInUserAction "{{{get_in}}}" {{
 {lst(ctx_out, ctx_idle)}
}}
GetOutAction SCR_GetOutAction "{{{get_out}}}" {{
 {lst(ctx_in)}
}}
JumpOutAction SCR_JumpOutAction "{{{jump}}}" {{
 {lst(ctx_in)}
}}
SwitchSeatAction SCR_SwitchSeatAction "{{{switch}}}" {{
 {lst(ctx_idle)}
}}
AdditionalActions {{
 SCR_RemoveCasualtyUserAction "{{{casualty_in}}}" {{
  {lst(ctx_idle)}
 }}
 SCR_RemoveCasualtyUserAction "{{{casualty_out}}}" {{
  {lst(ctx_out)}
 }}
}}'''


def game_action(cls, key, conf, contexts=(), more=""):
    """Action as the game's vehicles have it"""
    where = "ParentContextList {\n  " + " ".join(f'"{c}"' for c in contexts) + "\n }" if contexts else ""
    return f'''{cls} {I("gameaction" + key)} : {conf} {{
{" " + where if where else ""}{more}
}}'''


CORE = "Prefabs/Vehicles/Core/"
LIGHT_ACTIONS = [      # work only inside the light component; own classes, because the game offers them to the whole crew
    game_action("Andx_FennekLightsAction", "lights", f'"{{543FB4FCD60B1B36}}{CORE}Lights/UA_Lights.conf"', ["light_switch"]),
    game_action("Andx_FennekHighBeamAction", "highbeam", f'"{{0B4038621E89171C}}{CORE}Lights/UA_HiBeam.conf"', ["light_switch"]),
    game_action("Andx_FennekHazardAction", "hazard", f'"{{89078886B54A5AED}}{CORE}Lights/UA_Hazard.conf"', ["light_hazard"], "\n m_eLightType Hazard")]
GAME_ACTIONS = [
    game_action("SCR_EngineAction", "engineon", f'"{{FEEF05EC7DFE19F2}}{CORE}Configs/Actions/EngineOnAction.conf"'),
    game_action("SCR_EngineAction", "engineoff", f'"{{B67160046438840C}}{CORE}Configs/Actions/EngineOffAction.conf"'),
    game_action("SCR_OpenVehicleStorageAction", "trunk", f'"{{4758882BA3638A5D}}{CORE}Configs/Actions/OpenVehicleStorageAction.conf"', ["door_l01", "door_r01"], '\n "Sort Priority" 16'),
    game_action("SCR_ResourceContainerVehicleLoadAction", "supplyload", '"{A0E53319BFA4E848}Configs/Resources/Supplies/Actions/Supplies_Vehicle_Load.conf"', ["door_l01", "door_r01"]),
    game_action("SCR_ResourceContainerVehicleUnloadAction", "supplyunload", '"{F10C4B3E2E87F15B}Configs/Resources/Supplies/Actions/Supplies_Vehicle_Unload.conf"', ["door_l01", "door_r01"])]
ACTIONS = [*GAME_ACTIONS, *BMS_ACTIONS, signal_action("Hatch_Driver", ["hatch_driver"], "Open hatch", "Close hatch"),
           *(f'''Andx_FennekMastAction {I(f"actMast{k}")} {{
 ParentContextList {{
  "console"
 }}
 Duration -1
 PerformPerFrame 1
 m_bRaise {r}
 m_fTravelTime 6
}}''' for k, r in (("Raise", 1), ("Lower", 0))),
           signal_action("Mirror_Left", ["mirror_left"], "Fold mirror", "Unfold mirror"),
           signal_action("Mirror_Right", ["mirror_right"], "Fold mirror", "Unfold mirror"),
           signal_action("Reel_Flap", ["reel_flap"], "Open cable reel flap", "Close cable reel flap", "Andx_FennekReelFlapAction"),
           *(f'Andx_CoreWinch{k}Action {I("actWinch" + k)} {{\n ParentContextList {{\n  "{c}"\n }}\n}}' for k, c in (("Hook", "winch"), ("Pull", "winch_panel"))),
           f'''Andx_FennekSensorAction {I("actSensor")} {{
 ParentContextList {{
  "reel_flap"
 }}
}}''',
           f'''Andx_FennekConvoyLightAction {I("actConvoyLight")} {{
 ParentContextList {{
  "convoy_switch"
 }}
}}''',
           f'''Andx_FennekGroundSensorStoreAction {I("actBosaStore")} {{
 ParentContextList {{
  "ground_sensor"
 }}
}}''',
           f'''Andx_FennekGroundSensorReadAction {I("actBosaRead")} {{
 ParentContextList {{
  "console" "console_r" "driver_screen" "ground_sensor"
 }}
}}''',
           *(f'''Andx_FennekCamouflageAction {I(f"actCamouflage{k}")} {{
 ParentContextList {{
  "camouflage_l" "camouflage_r"
 }}
 Duration 6
 m_eKind {k}
 m_sText "{text}"
}}''' for k, text in enumerate(("Remove camouflage", "Attach fabric cover", "Attach leaves", "Attach conifer branches"))),
           *(f'''Andx_FennekWindowCoverAction {I(f"actWindowCovers{k}")} {{
 ParentContextList {{
  "window_covers_l" "window_covers_r"
 }}
 Duration 4
 m_bAttach {k}
}}''' for k in (0, 1)),
           *(f'''Andx_CorePlateTapeAction {I(f"actPlateTape{k}")} {{
 ParentContextList {{
  "plate_front" "reel_flap"
 }}
 "Sort Priority" 20
 Duration 5
 m_bTape {k}
}}''' for k in (0, 1))]
CONTEXTS = [context("door_l01", "v_door_l01", "-0.1 0.25 -0.55", 0.6, "0 -90 0"), context("door_r01", "v_door_r01", "0.1 0.25 -0.55", 0.6, "0 90 0"),
            context("door_l01_int", "v_door_l01", "0.1 0.3 -0.5", 0.35, "0 90 0"), context("door_r01_int", "v_door_r01", "-0.1 0.3 -0.5", 0.35, "0 -90 0"),
            context("driver_idle", "driver_idle", "0 0.15 0.15"), context("passenger_l", "passengerl_idle", "0 0.15 0.05"), context("passenger_r", "passengerr_idle", "0 0.15 0.05"),
            context("hatch_driver", "v_hatch_driver", "0.1 0 0.25"), context("hatch_left", "v_hatch_left", "0 0 0.25"), context("console", "v_console", "0 -0.25 -0.05", 0.2), context("console_r", "socket_console_commander", "0 0 0", 0.3),
            context("bms", "v_body", "-0.135 0.93 0.36", 0.13), context("bms_power", "v_body", "-0.2 0.81 0.34", 0.05),
            context("mirror_left", "v_mirror_left", "-0.15 0.1 0", 0.3), context("mirror_right", "v_mirror_right", "0.15 0.1 0", 0.3),
            context("reel_flap", "v_reel_flap", "0 0.2 -0.15", 0.4), context("convoy_switch", "v_body", "-0.43 0.595 1.45", 0.05), context("driver_screen", "v_body", "0.4 0.68 1.45", 0.08), context("winch", "v_body", "0.19 0.3 2.85", 0.4), context("winch_panel", "v_body", "-0.46 0.66 1.46", 0.08), context("light_switch", "v_body", "-0.335 0.69 1.48", 0.06), context("light_hazard", "v_body", "0.21 0.72 1.53", 0.05), context("starter_switch", "v_body", "0.23 0.63 1.53", 0.05), context("handbrake", "v_body", "0.585 0.76 1.31", 0.1), context("fuel_cap", "v_fuel_cap"), context("engine_repair", "v_body", "0 0.9 -2.75", 0.6), context("push", "v_body", "0 0.6 2.7", 0.6),
            context("plate_front", "v_body", "0 0.53 2.8", 0.25, "0 0 0"),
            context("ground_sensor", "v_body", "0.75 0.55 -2.6", 0.4),
            context("camouflage_l", "v_body", "-1.15 1.15 -1.75", 0.6, "0 -90 0"), context("camouflage_r", "v_body", "1.15 1.15 -1.75", 0.6, "0 90 0"),
            context("window_covers_l", "v_body", "-1.2 1.3 1.3", 0.4, "0 -90 0"), context("window_covers_r", "v_body", "1.2 1.3 1.3", 0.4, "0 90 0")]


COVERAGE = 0.4      # how much the cabin dampens engine, wheels and shots outside: as in the BTR-70 and BRDM-2. Without it a seat hears everything as if outside


def occupant(key):
    """Soldier for this seat when the Game Master places the vehicle with its crew or fills it. Crewman of the Bundeswehr Mod."""
    return f'''m_DefaultOccupantData SCR_DefaultOccupantData {I("occupant" + key)} {{
 m_sDefaultOccupantPrefab "{{F75723B07DC7667B}}Prefabs/Characters/Factions/BLUFOR/Bundeswehr/BWAR_Character_Crewman.et"
}}'''


def cargo(key, bone, idle, ctx, door_i, seat, label, extra=""):
    return f'''CargoCompartmentSlot {key} : "{{9BD4548866DA1807}}Prefabs/Vehicles/Core/Configs/CargoCompartment_Base.conf" {{
{indent(seat_actions(CARGO_IDS, "door_" + bone, f"door_{bone}_int", ctx), 1)}
 PassengerPositionInfo EntitySlotInfo "{{699366C6D607AD06}}" {{
  PivotID "{idle}"
  Offset 0 0 {REAR_SEAT}
 }}
 ForcedFreeLook {int(extra != OBSERVER_SEAT)}
 SeatType {seat}
 DoorInfoList {{
  {door_i}
 }}
 UIInfo SCR_ActionUIInfo "{{50870A10CE897250}}" {{
  Name "{label}"
 }}
 BaseCoverage {COVERAGE}
 ContextName "{ctx}"{extra}
{indent(occupant(key), 1)}
}}'''


def wheel(n, i, right):
    return f'''SCR_WheelSlotInfo Wheel_{n} {{
 PivotID "v_wheel_{n.lower()}"{chr(10) + " Angles 0 180 0" if not right else ""}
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

# ---------------------------------------------------------------- working weapons
# Function, sound, ammunition and effects come from the game (only referenced); the models are the Fennek's own.
WEAPONS = f"{P}/Weapons"
CONF = "Configs/Weapons/Ammo/Ammo_Fennek_40x53.conf"


def muzzle(z, up, *extra):
    """Muzzle position in weapon axes, for the shot, the round and the flash."""
    return f'''MuzzleEndPositions {{
 PointInfo "{{B80A64F4B6CFB9BF}}" {{
  PivotID ""
  Offset 0 {up} {z}
 }}
}}
ProjectileSpawnPositions {{
 PointInfo "{{50F64C476EC435CA}}" {{
  PivotID ""
  Offset 0 {up} {z}
 }}
}}'''


def effects(z, up, flash=None, case=None, port=0.05):
    return f'''components {{
 CaseEjectingEffectComponent "{{5122AAD190FCA21D}}" {{
{f"  ParticleEffect {case}{nl}" if case else ""}  EffectPosition EntitySlotInfo "{{513A938439231378}}" {{
   PivotID ""
   Offset 0.05 {up} {port}
  }}
 }}
 SCR_MuzzleEffectComponent "{{C9B3271BB22CDB68}}" {{
{f"  ParticleEffect {flash}{nl}" if flash else ""}  EffectPosition EntitySlotInfo "{{C9B3271BB85B5D32}}" {{
   PivotID ""
   Offset 0 {up} {z}
  }}
 }}
}}'''


nl = "\n"
# Not based on the rifle grenade: that one is replicated and the engine refuses it for automatic weapons. 241 m/s is the
# muzzle velocity of 40x53 mm, the air drag is an estimate.
AMMO = prefab("Ammo_Fennek_40x53_HEDP", "Weapons", f'''Projectile : "{{67FED88E5085F63F}}Prefabs/Weapons/Core/Ammo_Bullet_Base.et" {{
 ID "@ID@"
 components {{
  CollisionTriggerComponent {I("gmwtrigger")} {{
   PROJECTILE_EFFECTS {{
    ExplosionEffect {I("gmwblast")} {{
     EffectPrefab "{{7D969E6B3209529C}}Prefabs/Weapons/Warheads/Warhead_Grenade_HEDP_M433.et"
     ParticleEffect "{{728768DE31C8D1DE}}Particles/Weapon/Explosion_VOG25.ptc"
     SoundEvent "SOUND_EXPLOSION"
    }}
   }}
   "Trigger Offset" 0 0 -0.05
   SafetyDistance 18
  }}
  ShellMoveComponent "{{851AA4A2AE0A5691}}" {{
   InitSpeed 241
   InitSpeedVariation 1
   Mass 0.24
   TimeToLive 16
   TriggerWhenTimeout 1
   BallisticTableConfig ""
   SonicCracks ""
   AirDrag 0.00012
   Diameter 40
  }}
 }}
 SpawnAsCartridge 0
 ProjectileModel "{{D79EBB1BB388141E}}Assets/Weapons/Ammo/Grenades/M433/M433_projectile.xob"
}}''')
write(CONF, f'''MagazineConfig {{
 AmmoResourceArray {{
  {ref(AMMO)}
 }}
}}''')
meta(CONF, "CONFResourceClass")
GMW_MAG = prefab("Magazine_Fennek_40x53_32rnd", "Weapons", f'''GenericEntity : "{{F9E1A46E3ABA116F}}Prefabs/Weapons/Core/Magazine_Base.et" {{
 ID "@ID@"
 components {{
  AICombatPropertiesComponent "{{59CE86D96C332DDF}}" {{
   Priority 25
   PriorityAgainstVehicles 50
  }}
  InventoryMagazineComponent "{{51EED12B803954CC}}" {{
   Attributes SCR_ItemAttributeCollection "{{51EED12B86960275}}" {{
    ItemDisplayName UIInfo "{{51FEE38527BFEA5B}}" {{
     Name "40x53 mm HEDP, 32 rounds"
     Description "Belt for the 40 mm grenade machine gun"
    }}
    m_bVisible 0
   }}
   WeightPerAmmo 0.34
  }}
  MagazineComponent "{{CA6BE4D6B4DAFD69}}" {{
   MagazineWell MagazineWell_Cannon_M242_HEIT {I("gmwwell")} {{
   }}
   UIInfo MagazineUIInfo "{{57126733AA401586}}" {{
    Name "40x53 mm HEDP"
    Description ""
    m_sAmmoCaliber "40x53 mm"
    m_sAmmoType "HEDP"
    m_bShowAmmoTypeText 1
    m_eAmmoTypeFlags 24
   }}
   MaxAmmo 32
   AmmoConfig {ref(CONF)}
   AmmoMapping {{
    {" ".join(["0"] * 32)}
   }}
  }}
 }}
}}''')


def belt_path(n, station):
    """way of the belt as the model has it (model/fennek_guns.py), in the axes of the game"""
    belt = MAN["Fennek_" + n]["belt"]
    return " ".join(f"{x} {z} {belt['y']}" for x, z in belt[station])


# way of gun, barrel, bolt and handle in metres, degrees the cover opens (the M2 is loaded with a closed one), seconds of a shot
MOVES = {"MG3": (0.014, 0.012, 0.05, 0.13, 82, 0.045), "MG5": (0.014, 0, 0.09, 0.1, 80, 0.07), "M2": (0.02, 0.028, 0, 0.16, 0, 0.09), "GMW": (0.022, 0, 0, 0, 70, 0.13)}
# degrees by which one shot can turn the gun: left and right, up and down, then the bias that lets the muzzle climb. Less than on a mount held by hand
KICK = {"MG3": ("0.03 0.06 0", "0 0.1 0"), "MG5": ("0.035 0.07 0", "0 0.1 0"), "GMW": ("0.05 0.14 0", "0 0.12 0")}


def end(n):
    """muzzle: forward, up"""
    return tuple(MAN["Fennek_" + n]["points"]["socket_muzzle_weapon"][1:])


def kick(n):
    return f'''WeaponAimModifiers {{
 SCR_RecoilForceAimModifier {I("kick" + n)} : "{{B6B1CBED54821D6D}}Prefabs/Weapons/Core/Configs/AimModifiers/RecoilForceAimModifier_MountedM60.conf" {{
  m_vRotationOffset {KICK[n][0]}
  m_vDirectionBias {KICK[n][1]}
 }}
}}'''


def weapon_mesh(n):
    belt = MAN["Fennek_" + n]["belt"]
    slide, barrel, bolt, handle, cover, shot = MOVES[n]
    return f'''  Andx_FennekGunComponent {I("gunparts" + n)} {{
   m_iRounds {belt["count"]}
   m_fRoundPitch {belt["round"]}
   m_fFirstRound {belt["first"]}
   m_sBeltPath "{belt_path(n, "FLW")}"
   m_fSlide {slide}
   m_fBarrelTravel {barrel}
   m_fBoltTravel {bolt}
   m_fHandleTravel {handle}
   m_fCoverAngle {cover}
   m_fShotTime {shot}
  }}
  MeshObject "{{CFBAA4B701F95D69}}" {{
   Object {ref(XOB[n])}
  }}
'''


MAG = '''MagazinePosition InventoryStorageSlot "{B80A64F4C834E9CB}" {
 PivotID ""
 Enabled 1
}'''        # must stay enabled, otherwise reloading ends without a new magazine
NAME = lambda text: f'''  SCR_WeaponAttachmentsStorageComponent "{{51F080D5CE45A1A2}}" {{
   Attributes SCR_ItemAttributeCollection "{{51F080D5C64F12C5}}" {{
    ItemDisplayName WeaponUIInfo {text[0]} {{
     Name "{text[1]}"
     Description "{text[2]}"
    }}
   }}
  }}
'''
UI = lambda text: f'''   UIInfo WeaponUIInfo "{{CC3BA6A2C42F09F4}}" {{
    Name "{text[1]}"
    Description "{text[2]}"
    m_bShowWeaponName 1
   }}
'''
M2_MAG = prefab("Magazine_Fennek_M2_100rnd", "Weapons", '''GenericEntity : "{CC7F787C3ECF678F}Prefabs/Weapons/Magazines/Box_127x99_M2_100rnd_4Ball_1Tracer.et" {
 ID "@ID@"
 components {
  MeshObject "{CA6BE4D6A23F8EF0}" {
   Object ""
  }
 }
}''')        # without the game's ammunition box: the weapon model has its own
_t = '"{5222CB07E1D123E9}"', "M2", "12.7 mm heavy machine gun"
M2_SMOKE = f''' CaseEjectingEffectComponent "{{52D4A6D19FE1F420}}" {{
  EffectPosition EntitySlotInfo "{{52D4A6D19A301391}}" {{
   PivotID ""
   Offset 0 {end("M2")[1]} {end("M2")[0]}
  }}
 }}
 CaseEjectingEffectComponent "{{56D2FD459B34A0B8}}" {{
  EffectPosition EntitySlotInfo casing_holder {{
   PivotID ""
   Offset 0.05 0.085 0
  }}
 }}
'''
M2 = prefab("Fennek_M2", "Weapons", f'''GenericEntity : "{{9CF19D872D4D1C00}}Prefabs/Weapons/HeavyWeapons/HMG_M2HB_pintle.et" {{
 ID "@ID@"
 components {{
{weapon_mesh("M2")}  ProcAnimComponent "{{506CDB95EAFBAE76}}" {{
   Enabled 0
  }}
{NAME(_t)}  TurretComponent "{{6D6D283BE816D8C3}}" {{
   Enabled 0
  }}
  WeaponComponent "{{CFBAA4B706BA66E8}}" {{
   components {{
    SightsComponent "{{BB23A637957CFFF8}}" {{
     Enabled 0
    }}
    MuzzleComponent "{{50F64C4591CD7AA6}}" {{
{indent(effects(*end("M2")).rstrip("}") + M2_SMOKE + "}", 5)}
{indent(muzzle(*end("M2")), 5)}
{indent(MAG, 5)}
     MagazineTemplate {ref(M2_MAG)}
    }}
    WeaponAnimationComponent "{{60B4EA76EB15F6E0}}" {{
     Enabled 0
    }}
   }}
{UI(_t)}  }}
 }}
}}''')
_t = '"{5222CB07E1D123E9}"', "MG3", "7.62 mm machine gun"
MG3 = prefab("Fennek_MG3", "Weapons", f'''GenericEntity : "{{D557477145C304EC}}Prefabs/Weapons/MachineGuns/M240/MG_M240_coax_base.et" {{
 ID "@ID@"
 components {{
{weapon_mesh("MG3")}{NAME(_t)}  WeaponComponent "{{CFBAA4B706BA66E8}}" {{
   components {{
    MuzzleComponent "{{50F64C4591CD7AA6}}" {{
{indent(effects(*end("MG3")), 5)}
{indent(muzzle(*end("MG3")), 5)}
{indent(MAG, 5)}
{indent(kick("MG3"), 5)}
     FireModes {{
      BaseFireMode "{{B80A64F4A8EF8333}}" {{
       RoundsPerMinute 1200
      }}
     }}
     MagazineTemplate "{{96DD0591AFDCC579}}Prefabs/Weapons/Magazines/Magazine_M240_Coax/Box_762x51_M240_coax_200rnd_4Ball_1Tracer.et"
    }}
   }}
{UI(_t)}  }}
 }}
}}''')
_t = '"{5222CB07E1D123E9}"', "MG5", "7.62 mm machine gun"
MG5 = prefab("Fennek_MG5", "Weapons", f'''GenericEntity : "{{D557477145C304EC}}Prefabs/Weapons/MachineGuns/M240/MG_M240_coax_base.et" {{
 ID "@ID@"
 components {{
{weapon_mesh("MG5")}{NAME(_t)}  WeaponComponent "{{CFBAA4B706BA66E8}}" {{
   components {{
    MuzzleComponent "{{50F64C4591CD7AA6}}" {{
{indent(effects(*end("MG5")), 5)}
{indent(muzzle(*end("MG5")), 5)}
{indent(MAG, 5)}
{indent(kick("MG5"), 5)}
     FireModes {{
      BaseFireMode "{{B80A64F4A8EF8333}}" {{
       RoundsPerMinute 700
      }}
     }}
     MagazineTemplate "{{96DD0591AFDCC579}}Prefabs/Weapons/Magazines/Magazine_M240_Coax/Box_762x51_M240_coax_200rnd_4Ball_1Tracer.et"
    }}
   }}
{UI(_t)}  }}
 }}
}}''')
_t = '"{5D667A653DFFE3CB}"', "GMW", "40 mm grenade machine gun"
GMW = prefab("Fennek_GMW", "Weapons", f'''GenericEntity : "{{EFC76BFD1984F44D}}Prefabs/Weapons/Core/Cannon_base.et" {{
 ID "@ID@"
 components {{
  WeaponSoundComponent "{{5A8685198A9AEEDD}}" {{
   Filenames {{
    "{{1A619AD876DD71BE}}Sounds/Weapons/Attachments/Underbarrel/M203/Weapons_Attch_Underbarrel_M203_Shot.acp" "{{310B4870AE881477}}Sounds/Weapons/HeavyWeapons/M242/Weapons_HeavyWeapons_M242_Handling.acp"
   }}
  }}
{weapon_mesh("GMW")}{NAME(_t)}  WeaponComponent "{{CFBAA4B706BA66E8}}" {{
   components {{
    SightsComponent "{{BB23A637957CFFF8}}" {{
     Enabled 0
    }}
    MuzzleComponent "{{50F64C4591CD7AA6}}" {{
{indent(effects(*end("GMW")), 5)}
{indent(muzzle(*end("GMW")), 5)}
     ChamberedAmmo 0
     FireModes {{
      BaseFireMode "{{B80A64F4A8EF8333}}" : "{{A512F292D96BCB9F}}Prefabs/Weapons/Core/Configs/FireModes/FireMode_Auto.conf" {{
       RoundsPerMinute 340
      }}
     }}
     MagazineWell MagazineWell_Cannon_M242_HEIT {I("gmwgunwell")} {{
     }}
     DispersionDiameter 1.2
     DispersionRange 400
     UIInfo MuzzleUIInfo "{{2FBBA72C906C627E}}" {{
      m_bShowCaliber 1
      m_sCaliber "40x53 mm"
     }}
     ReloadDuration 15
     AllowWeaponDeployment 0
{indent(MAG, 5)}
{indent(kick("GMW"), 5)}
     MagazineTemplate {ref(GMW_MAG)}
    }}
    WeaponAnimationComponent "{{60B4EA76EB15F6E0}}" {{
     Enabled 0
    }}
   }}
{UI(_t)}  }}
 }}
}}''')

# Smoke, 1A1: six tubes at the rear corners of the hull, fired by the weapon station. Offsets count from the turret slot.
# 1A2: six tubes on the FLW 200, they turn with it. Offsets count from its turning part.
TX, TY, TZ = MAN["Fennek_Body"]["bones"]["v_turret_slot"]["pos"]
FAN = (10, 32, 54)        # a little wider than the tubes look, for a closed wall
_p = MAN["Fennek_Body"]["points"]
TUBES_A1 = [(*(a - b for a, b in zip(_p[f"socket_muzzle_smoke_{s}_{k + 1}"], (TX, TY, TZ))), {"l": -1, "r": 1}[s] * FAN[k]) for k in range(3) for s in "lr"]
_b, _p = MAN["Fennek_FLW"]["bones"]["v_turret_base"]["pos"], MAN["Fennek_FLW"]["points"]
TUBES_A2 = [(*(a - b for a, b in zip(_p[f"socket_flw_muzzle_smoke_{i}"], _b)), a) for i, a in ((1, -FAN[0]), (2, FAN[0]), (4, -FAN[1]), (5, FAN[1]), (0, -FAN[2]), (3, FAN[2]))]


def tube(t):
    return f"  Offset {t[0]:.3f} {t[2]:.3f} {t[1]:.3f}\n  Angles 22 {t[3]} 0"


END_IDS = "B80A64F4B6CFB9BF 6958D70EA20B8BFE 6958D7006C577FC7 6958D701212114B5 6958D7001C4FAB65 6958D701B4AFFD11 6958D700B7A3CAED 6958D70EE250A52A".split()
SPAWN_IDS = "50F64C476EC435CA 6958D70E364102DD 6958D70E35355F8C 6958D70FCBCEF18D 6958D70FC96F38DF 6958D70FCE6EFE7F 6958D70E343B966B 6958D70E376481EC".split()
points = lambda ids, tubes: nl.join(f'PointInfo "{{{g}}}" {{\n  PivotID ""\n{tube(tubes[i % 6])}\n}}' for i, g in enumerate(ids))
SMOKE_MAG = prefab("Magazine_Fennek_Smoke", "Weapons", '''GenericEntity : "{FBB8D5724A9FEF61}Prefabs/Weapons/Magazines/SmokeLauncher_LAV25_L8A1_Magazine.et" {
 ID "@ID@"
 components {
  MagazineComponent "{CA6BE4D6B4DAFD69}" {
   MaxAmmo 6
   AmmoMapping {
    0 0 0 0 0 0
   }
  }
 }
}''')
puff = lambda g, pos, t: f'''SCR_MuzzleEffectComponent "{{{g}}}" {{
 EffectPosition EntitySlotInfo {pos} {{
  PivotID ""
{tube(t)}
 }}
}}'''
SMOKE = {v: prefab(name, "Weapons", f'''GenericEntity : "{{A3DE521CFA1DFFC2}}Prefabs/Weapons/Attachments/SmokeLaunchers/SmokeLauncher_LAV25_L8A1_.et" {{
 ID "@ID@"
 components {{
  WeaponComponent "{{CFBAA4B706BA66E8}}" {{
   components {{
    MuzzleComponent "{{50F64C4591CD7AA6}}" {{
     components {{
{indent(puff("6958D70926AF7B41", "EffectPosition", tubes[2]), 6)}
{indent(puff("C9B3271BB22CDB68", '"{C9B3271BB85B5D32}"', tubes[3]), 6)}
     }}
     MuzzleEndPositions {{
{indent(points(END_IDS, tubes), 6)}
     }}
     ProjectileSpawnPositions {{
{indent(points(SPAWN_IDS, tubes), 6)}
     }}
     FireModes {{
      BaseFireMode "{{B80A64F4A8EF8333}}" {{
       MaxBurst 6
       MaxSalvo 6
      }}
     }}
     MagazinePosition InventoryStorageSlot "{{B80A64F4C834E9CB}}" {{
      Prefab {ref(SMOKE_MAG)}
     }}
     MagazineTemplate {ref(SMOKE_MAG)}
    }}
   }}
  }}
 }}
}}''') for v, name, tubes in (("A1", "Fennek_Smoke", TUBES_A1), ("A2", "Fennek_Smoke_FLW", TUBES_A2))}

# ---------------------------------------------------------------- weapon station: aimed from the right rear seat through the sight
SX, SY, SZ = MAN["Fennek_Body"]["points"]["passengerr_idle"]


def sight_ranges(speed, drag, mass, distances, above=0.36):
    """Angle between barrel and line of sight for each range: flat-fire trajectory with the game's drag (force = drag * speed^2)."""
    out = []
    for d in distances:
        lo, hi = 0.0, 0.7
        for _ in range(40):
            a = (lo + hi) / 2
            x, y, vx, vy, dt = 0.0, 0.0, speed * math.cos(a), speed * math.sin(a), 0.004
            while x < d and y > -200:
                v = math.hypot(vx, vy)
                vx -= drag / mass * v * vx * dt
                vy -= (drag / mass * v * vy + 9.81) * dt
                x += vx * dt
                y += vy * dt
            lo, hi = (a, hi) if y < -above else (lo, a)        # height of the barrel above the lens
        out.append(f"{math.degrees(a):.3f}")
    return f"m_aRanges {{\n {' '.join(map(str, distances))}\n}}\nm_aAngles {{\n {' '.join(out)}\n}}"


NIGHT = '''m_bOptionalSight 1
m_rScopeHDRMaterial "{774A77F36BCB5D41}Common/Postprocess/NightVision/NV_HDR_GreenPhosphor.emat"
m_rScopeGrainMaterial "{84CB4AF59D629394}Common/Postprocess/NightVision/NV_FilmGrain.emat"'''


THERMAL = f'm_sThermalMaterial {ref(f"{A}/Data/Thermal_WhiteHot.emat")}\nm_rScopeGrainMaterial "{{84CB4AF59D629394}}Common/Postprocess/NightVision/NV_FilmGrain.emat"'


def sight(key, prio, extra, bone="v_turret_gun", lens=(0.365, 0.005, 0.2), zoom=(3, 6, 9, 12)):
    at = lambda back=0.0: f'PivotID "{bone}"\n  Offset {lens[0]} {lens[1]} {lens[2] - back:.3f}'
    return f'''Andx_FennekSightComponent {I("sight" + key)} : "{{73632628E1428A0D}}Prefabs/Vehicles/Wheeled/LAV25/Configs/Optics/MainOptic_LAV25.ct" {{
 SightsPosition PointInfo "{{64B2EBD96481BD4D}}" {{
  {at()}
 }}
 SightsPointFront PointInfo "{{64B2EBD96481BC81}}" {{
  {at()}
 }}
 SightsPointRear PointInfo "{{64B2EBD96481BC8E}}" {{
  {at(0.1)}
 }}
 SightsPriority {prio}
 SightsFOVInfo Andx_FennekZoomFOVInfo {I("fov" + key)} {{
  m_fBaseZoom {zoom[0]}
  m_fZoomMax {zoom[-1]}
  m_aZooms {{
   {" ".join(map(str, zoom))}
  }}
 }}
{indent(extra, 1)}
 m_sMountBone "{bone}"
 m_sCamera "{'BAA' if key.startswith('sensor') else 'WAFFENSTATION'}   {'WBG' if key.endswith('thermal') else 'NACHTSICHT' if key.endswith('night') else 'TAGSICHT'}"
 m_sReticleTexture {tex("Fennek_Reticle_UI")}
 m_sReticleGlowTexture ""
 m_bHasIllumination 0
 m_ReticleColor 1 1 1 1
 m_fRollScale 0
 m_fReticleAngularSize 4.584
 m_fReticlePortion 1
 m_fReticleBaseZoom 4
 m_fMagnification {zoom[0]}
}}'''


def weapon_slot(g, key, index, prefab_, pivot):
    ident = f'"{{{g}}}"' if g else I("wslot" + key)
    place = 'InventoryStorageSlot "{0AACE7470E421D82}"' if g else f"InventoryStorageSlot {key}"
    return f'''WeaponSlotComponent {ident} {{
 SignalsSourceAccess SignalsSourceAccessClass {'"{51ACD08AE7410D68}"' if g else I("wsig" + key)} {{
  signalsSuffix "Turret"
 }}
 useAimingType MainTurret
 SharedShotSpanIndex 0
 shouldHandleObstruction 0
 AttachType {place} {{
  PivotID "{pivot}"
  Offset 0 0 0
  Angles 0 0 0
  MergePhysics 1
 }}
 WeaponTemplate {ref(prefab_)}
 WeaponSlotIndex {index}
}}'''


GUNNER = f'''CompartmentAction SCR_GetInUserAction "{{5086CC2CFDD3A05A}}" {{
 ParentContextList {{
  "door_r01" "passenger_r"
 }}
}}
GetOutAction SCR_GetOutAction "{{509D56664FF79DDB}}" {{
 ParentContextList {{
  "door_r01_int"
 }}
}}
JumpOutAction SCR_JumpOutAction "{{5D0B1D47DC1C5730}}" {{
 ParentContextList {{
  "door_r01_int"
 }}
}}
SwitchSeatAction SCR_SwitchSeatAction "{{509D566648F37562}}" {{
 ParentContextList {{
  "passenger_r"
 }}
}}
AdditionalActions {{
 SCR_RemoveCasualtyUserAction "{{5D56867A46DBE769}}" {{
  ParentContextList {{
   "passenger_r"
  }}
 }}
 SCR_RemoveCasualtyUserAction "{{61089D59F48D7BD2}}" {{
  ParentContextList {{
   "door_r01"
  }}
 }}
}}
PassengerPositionInfo EntitySlotInfo "{{B1CB25848A3D93A8}}" {{
 PivotID "v_seat_gunner"
 Offset 0 0 {REAR_SEAT}
}}
ForcedFreeLook 1
SeatType 1
CanTurnOut 1
TurnOutDoorIdx 1
DoorInfoList {{
 0 1
}}
UIInfo SCR_ActionUIInfo "{{50870A10DCCDED83}}" {{
 Name "Gunner (weapon station)"
 m_sIconName "veh_gunner"
}}
BaseCoverage {COVERAGE}
AllowAiming 0'''


def resupply(key, mag, slot, step, cls="SCR_ResupplyTurretBeltSupportStationAction", text="#AR-SupportStation_Resupply_Vehicle_Weapon_ActionName"):
    """At an ammunition vehicle: refills the magazine in the weapon (action of the game)."""
    return f'''{cls} {I("resupply" + key)} {{
 ParentContextList {{
  "door_r01"
 }}
 UIInfo SCR_ActionUIInfo {I("resupplyui" + key)} {{
  Name "{text}"
  m_sIconName "rearm"
 }}
 Duration -0.5
 CanAggregate 1
 PerformPerFrame 1
 m_fLoopActionHoldDuration 0.1
 m_bLowerWeaponOnUse 1
 m_sSoundProject "{{310B4870AE881477}}Sounds/Weapons/HeavyWeapons/M242/Weapons_HeavyWeapons_M242_Handling.acp"
 m_sSoundEventName "SOUND_RELOAD"
 m_ResupplyData SCR_ResupplyItemSupportStationData {I("resupplydata" + key)} {{
  m_sItemPrefab {mag}
 }}
 m_iWeaponSlotID {slot}
 m_iAddBulletsAmount {step}
}}'''


# what an ammunition vehicle hands out: it only accepts items of the game that it has in stock, never the magazines of this addon.
# No vehicle has 40 mm belts, so the grenade launcher takes the box of the M2
M2_BOX = '"{CC7F787C3ECF678F}Prefabs/Weapons/Magazines/Box_127x99_M2_100rnd_4Ball_1Tracer.et"'
SMOKE_BOX = '"{FBB8D5724A9FEF61}Prefabs/Weapons/Magazines/SmokeLauncher_LAV25_L8A1_Magazine.et"'
LID_ZONES = {"1530": [("Driver", 280, 334), ("Left", 188, 265)], "FLW_M2": [("Driver", 256, 296), ("Gunner", 168, 208)], "FLW_GMW": [], "FLW_MG3": [], "FLW_MG5": []}


def turret(name, gun, mag, count, *ballistics, flw=False):
    """KMW 1530 of the 1A1 (hatch turns with it) or FLW 200 of the 1A2 (own bearing in front of the hatch)."""
    t = MAN["Fennek_Turret"]["bones"]
    lens = (0.365, 0.005, 0.2)
    above = t["v_weapon_slot"]["pos"][2] + 0.08 - t["v_turret_gun"]["pos"][2] - lens[1]      # the barrel over the lens
    stock = mag if mag == MG3_BELT else M2_BOX
    if flw:
        b, p = MAN["Fennek_FLW"]["bones"], MAN["Fennek_FLW"]["points"]["socket_flw_camera"]
        g = b["v_turret_gun"]["pos"]
        lens, above = (p[0] - g[0], p[2] - g[2], p[1] - g[1]), b["v_weapon_slot"]["pos"][2] + 0.085 - p[2]
        lens = tuple(round(v, 3) for v in lens)
    ranges = sight_ranges(*ballistics, above=above) + ("" if flw else nl + "m_bOptionalLaser 1")      # no source gives the 1530 a rangefinder
    # sectors where the station would hit an open lid, degrees clockwise from the front (fennek/check_traverse.py)
    ranges += f"\nm_fLensRight {lens[0]}\nm_fLensBelow {above:.3f}\nm_fMuzzleSpeed {ballistics[0]}"      # for near targets
    blocked = LID_ZONES["FLW_" + name.rsplit("_", 1)[1] if flw else "1530"]
    zones = nl.join(f'Andx_FennekTraverseZone {I("zone" + lid)} {{\n m_sSignalName "Fennek_Hatch_{lid}"\n m_fFrom {a}\n m_fTo {b}\n}}' for lid, a, b in blocked)
    return prefab(name, "Turret", f'''Turret : "{{4AD877DEA242E512}}Prefabs/Weapons/Core/Turret_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{51ACD09C4E0B7D16}}" {{
   Object {ref(XOB["FLW" if flw else "Turret"])}
   PixelSizeScale 1
  }}
  MultiFireWeaponManagerComponent "{{51ACD09C55D6C1AD}}" {{
  }}
  RigidBody "{{51ACD09C423F175F}}" {{
   Static 0
   Kinematic 1
  }}
  ProcAnimComponent "{{51ACD09DB14C45C0}}" {{
   Parameters {{
    ProcAnimParams {I("turretaim")} {{
     ResourceName "{{F41BA441BB78161D}}anims/proc/turret.pap"
     BoneNames {{
      "v_turret_base" "v_turret_gun"
     }}
     SimulationDistance 1000
     AlwaysSimulateOwner 1
    }}
{indent(proc("Hatch_Gunner", ref(PAP["Hatch_Gunner"]), ["v_hatch_gunner"]), 4)}
{indent(proc("Seat_Gunner", ref(PAP["Seat_Gunner"]), ["v_seat_gunner"]), 4)}
   }}
  }}
  SCR_BaseCompartmentManagerComponent "{{51ACFBB07A14CFA6}}" {{
   DoorInfoList {{
    CompartmentDoorReference {I("turretdoor")} {{
     AnimDoorIndex 1
    }}
    CompartmentDoorInfo {I("doorhatchgunner")} {{
     AnimDoorIndex 3
     ContextName "hatch_gunner"
{indent(door_actions("hatchgunner", ["hatch_gunner"]), 5)}
     EntryPositionInfo PointInfo {I("entryhatchgunner")} {{
      PivotID "v_hatch_gunner"
      Offset 0 0.1 0.25
     }}
     ExitPositionInfo PointInfo {I("exithatchgunner")} {{
      PivotID "v_hatch_gunner"
     }}
     ExitTeleportPositionInfo PointInfo {I("telehatchgunner")} {{
      PivotID "v_hatch_gunner"
      Offset 0 0.2 0.25
     }}
     GetInAligningTeleport 1
     GetOutAligningTeleport 1
    }}
   }}
   CompartmentSlots {{
    TurretCompartmentSlot TurretCompartment {{
{indent(GUNNER, 5)}
{indent(occupant("gunner"), 5)}
    }}
   }}
  }}
  SCR_BaseHUDComponent "{{51ACD09C5E194510}}" {{
   InfoDisplays {{
    SCR_WeaponInfoVehicle "{{5194B831C2F89FB5}}" {{
    }}
    SCR_WeaponSelectionMenu {I("weaponmenu")} {{
     m_LayoutPath "{{2180D62E7C6F0DFC}}UI/layouts/HUD/WeaponSelection/WeaponSelectionMenu.layout"
    }}
   }}
  }}
  Andx_FennekHatchComponent {I("hatchscript")} {{
   m_sSignalName "Fennek_Hatch_Gunner"
   m_sSeatSignalName "Fennek_Seat_Gunner"
  }}
  Andx_FennekLoaderComponent {I("loader")} {{
   m_fLoadingTime 10
   m_sBeltPath "{belt_path(name.rsplit("_", 1)[1], "FLW" if flw else "1530")}"
  }}
  SCR_UniversalInventoryStorageComponent {I("turretstore")} {{
   MultiSlots {{
    MultiSlotConfiguration {I("turretmags")} {{
     SlotTemplate InventoryStorageSlot Spare {{
      Prefab {mag}
     }}
     NumSlots {count}
    }}
   }}
   m_fMaxWeight 200
  }}
  SCR_VehicleCameraDataComponent "{{51AE850D79DDB1F5}}" {{
   m_fHeight 2.3
  }}
  TurretControllerComponent "{{51ACD09C61C183E4}}" {{
   CanAimOnlyInADS 1
   LimitsHoriz -180 180
   LimitsVert -12 {40 if flw else 55}
   UseVehicleCamera 1
  }}
  Andx_FennekTraverseComponent {I("traverse")} {{
   m_aZones {{
{indent(zones, 4)}
   }}
  }}
  TurretComponent {I("turretcomp")} {{
   components {{
{indent(sight("day", 1, ranges, lens=lens), 4)}
{indent(sight("night", 0, ranges + nl + NIGHT, lens=lens), 4)}
{indent(sight("thermal", 0, ranges + nl + THERMAL, lens=lens), 4)}
   }}
   SignalsSourceAccess SignalsSourceAccessClass {I("turretsig")} {{
    signalsSuffix "Turret"
   }}
   ProvideAimingType MainTurret
   AimingSpeedControls 0.1 0.1
   TurretSpeed 60 45
   TurretAcceleration 200 200
   TurretDeceleration 400 400
   TurretPartSignals {{
    "AimTurnTurret" "AimElevationTurret"
   }}
   TurretSignalsToVehicle 1
  }}
{indent(weapon_slot("51ACD09C6BFEEE6A", "gun", 0, gun, "v_weapon_slot"), 2)}
{indent(weapon_slot(None, "Smoke", 1, SMOKE["A2" if flw else "A1"], "v_turret_base" if flw else ""), 2)}
  SCR_TurretInventoryStorageManagerComponent {I("turretstoremgr")} {{
   Enabled 0
  }}
  ActionsManagerComponent "{{51ACD09C7181BA0B}}" {{
   ActionContexts {{
{indent(context("hatch_gunner", "v_hatch_gunner", "0 0 0.25"), 4)}
{indent(context("gun_outside", "v_weapon_slot", "-0.06 0.08 0.25", 0.2), 4)}
   }}
   additionalActions {{
    Andx_FennekLoadAction {I("loadaction")} {{
     ParentContextList {{
      "gun_outside"
     }}
    }}
{indent(resupply("gun", stock, 0, count, text="Refill weapon station"), 4)}
{indent(resupply("spares", stock, 0, count, "Andx_FennekResupplySparesAction", "Refill spare magazines"), 4)}
{indent(resupply("smoke", SMOKE_BOX, 1, 1), 4)}
   }}
   AllowCrossHierarchy 1
  }}
  CompartmentAnimationComponent "{{5242E42C7B4B2CEE}}" {{
   AnimGraph {CREW_GRAPH}
   AnimInstance "{{F2DBB12250B5F75A}}Assets/Vehicles/Wheeled/BTR70/workspaces/BTR_vehicle.asi"
   AnimInjection AnimationAttachmentInfo "{{5242E42C74AC2BF7}}" {{
    AnimGraph {CREW_GRAPH}
    AnimInstance {CREW}
   }}
  }}
 }}
}}''')


# crew poses of the game's BTR-70 (only referenced); its vehicle half would move the Fennek's own bones.
# Its crew climbs through a hatch in the side, so everything around the doors comes from the HMMWV with its side doors: own list of clips, all of them in the game
CREW_GRAPH = '"{E5D9CB02597071F5}Assets/Vehicles/Wheeled/BTR70/workspaces/BTR70.agr"'
MG3_BELT = '"{96DD0591AFDCC579}Prefabs/Weapons/Magazines/Magazine_M240_Coax/Box_762x51_M240_coax_200rnd_4Ball_1Tracer.et"'
GUNS = {"GMW": (GMW, ref(GMW_MAG), 3, 241, 0.00012, 0.24, range(100, 1600, 100)),
        "MG3": (MG3, MG3_BELT, 5, 856, 0.0000083, 0.00953, range(200, 1300, 100)),
        "MG5": (MG5, MG3_BELT, 5, 856, 0.0000083, 0.00953, range(200, 1300, 100)),
        "M2": (M2, ref(M2_MAG), 4, 890, 0.000028, 0.04579, range(200, 1900, 100))}
TURRETS = {n: turret(f"Fennek_Turret_{n}", *GUNS[n]) for n in ("GMW", "MG3")}                       # KMW 1530; the German one never carried the M2
TURRETS.update({"FLW_" + n: turret(f"Fennek_Turret_FLW_{n}", *GUNS[n], flw=True) for n in GUNS})      # FLW 200
TURRET = TURRETS["GMW"]
AIM_SENSOR = f'''ProcAnimParams {I("sensoraim")} {{
 ResourceName "{{F41BA441BB78161D}}anims/proc/turret.pap"
 BoneNames {{
  "v_sensor_yaw" "v_sensor_tilt"
 }}
 SimulationDistance 1000
 AlwaysSimulateOwner 1
}}'''
OBSERVER = "m_bObserver 1\nm_fLaserReach {}"
# Sensor heads: first one (BAA I, OPHELIOS) with a black and white camera, second one (BAA II, ATTICA) sharper and with more reach. Both have four fields of view, the same for all cameras.
# The magnifications are estimates, no source gives them.
HEADS = {"": ((4, 8, 12, 20), 5000, f'm_sColorMaterial {ref(f"{A}/Data/Camera_BlackWhite.emat")}', THERMAL.replace(ref(f"{A}/Data/Thermal_WhiteHot.emat"), ref(f"{A}/Data/Thermal_WhiteHot_Soft.emat"))),
         "_BAA2": ((4, 8, 16, 28), 10000, "", THERMAL)}


def sensor_turret(name, xob, lens, head):
    zoom, reach, day, thermal = HEADS[head]
    observer = OBSERVER.format(reach)
    LENS = dict(bone="v_sensor_tilt", lens=lens, zoom=zoom)
    return prefab(name, "Sensor", f'''Turret : "{{4AD877DEA242E512}}Prefabs/Weapons/Core/Turret_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{51ACD09C4E0B7D16}}" {{
   Object {ref(xob)}
   PixelSizeScale 1
  }}
  RigidBody "{{51ACD09C423F175F}}" {{
   Static 0
   Kinematic 1
  }}
  ProcAnimComponent "{{51ACD09DB14C45C0}}" {{
   Parameters {{
{indent(AIM_SENSOR, 4)}
   }}
  }}
  SCR_BaseCompartmentManagerComponent "{{51ACFBB07A14CFA6}}" {{
   Enabled 0
  }}
  SCR_BaseHUDComponent "{{51ACD09C5E194510}}" {{
   InfoDisplays {{
    SCR_WeaponInfoVehicle "{{5194B831C2F89FB5}}" {{
     m_eShow 0
    }}
   }}
  }}
  TurretControllerComponent "{{51ACD09C61C183E4}}" {{
   CanAimOnlyInADS 1
   LimitsHoriz -180 180
   LimitsVert -20 25
   GetUpdateEventsWhenEmpty 1
   UniqueTurretName "SensorTurret"
   UseVehicleCamera 1
  }}
  TurretComponent {I("sensorturret")} {{
   components {{
{indent(sight("sensorday", 1, observer + nl + day, **LENS), 4)}
{indent(sight("sensornight", 0, observer + nl + NIGHT, **LENS), 4)}
{indent(sight("sensorthermal", 0, observer + nl + thermal, **LENS), 4)}
   }}
   SignalsSourceAccess SignalsSourceAccessClass {I("sensorsig")} {{
    signalsSuffix "Turret"
   }}
   ProvideAimingType MainTurret
   TurretSpeed 60 40
   TurretAcceleration 200 200
   TurretDeceleration 400 400
   TurretPartSignals {{
    "AimTurnTurret" "AimElevationTurret"
   }}
   UseWeaponSights 0
  }}
  WeaponSlotComponent "{{51ACD09C6BFEEE6A}}" {{
   AllowedRaise "Only raised"
   shouldHandleObstruction 0
   AttachType InventoryStorageSlot "{{0AACE7470E421D82}}" {{
    PivotID "v_sensor_tilt"
    Offset 0 0 0
    MergePhysics 1
   }}
   WeaponTemplate "{{7E1DD1CE4D6A23F4}}Prefabs/Weapons/Core/VehiclePeriscope_DummyWeapon_Base.et"
  }}
  ActionsManagerComponent "{{51ACD09C7181BA0B}}" {{
   AllowCrossHierarchy 1
  }}
  CompartmentAnimationComponent "{{5242E42C7B4B2CEE}}" {{
   Enabled 0
  }}
 }}
}}''')
SENSOR_TURRETS = {n: sensor_turret(f"Fennek_Sensor{n}_Turret", XOB["Sensor" + n], lens, n) for n, lens in (("", (0.115, 0.025, 0.27)), ("_BAA2", (0.10, 0.091, 0.22)))}
SENSORS = {n: part("Fennek_Sensor" + n, "Sensor", XOB["Sensor" + n]) for n in SENSOR_TURRETS}        # on the tripod, turned by Andx_FennekTripodComponent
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
    Andx_CoreHookAction {I("hookaction")} {{
     ParentContextList {{
      "hook"
     }}
    }}
   }}
  }}
  Andx_CoreHookComponent {I("hookscript")} {{
   m_sCablePrefab {ref(f"{P}/Sensor/Fennek_Cable.et")}
  }}
''')
TRIPODS = {n: part("Fennek_Tripod" + n, "Sensor", XOB["Tripod"], f'''  RplComponent {I("tripodrpl")} {{
  }}
  RigidBody {I("tripodbody")} {{
   ModelGeometry 1
   Static 1
  }}
  SlotManagerComponent {I("tripodslots")} {{
   Slots {{
    EntitySlotInfo Sensor {{
     PivotID "v_sensor_slot"
     Prefab {ref(sensor)}
    }}
   }}
  }}
  ActionsManagerComponent {I("tripodactions")} {{
   ActionContexts {{
{indent(context("tripod", "v_sensor_slot", "0 -0.1 0", 0.5), 4)}
   }}
   additionalActions {{
    Andx_FennekTripodAction {I("tripodaction")} {{
     ParentContextList {{
      "tripod"
     }}
    }}
   }}
  }}
  Andx_FennekTripodComponent {I("tripodscript")} {{
   m_sCablePrefab {ref(f"{P}/Sensor/Fennek_Cable.et")}
  }}
''') for n, sensor in SENSORS.items()}
BOSA = part("Fennek_BoSA", "Sensor", XOB["BoSA"], f'''  RplComponent {I("bosarpl")} {{
  }}
  RigidBody {I("bosabody")} {{
   ModelGeometry 1
   Static 1
  }}
  ActionsManagerComponent {I("bosaactions")} {{
   ActionContexts {{
    UserActionContext {I("ctxbosa")} {{
     ContextName "station"
     Position PointInfo {I("ctxposbosa")} {{
      Offset 0 0.2 0.05
     }}
     Radius 0.5
     Omnidirectional 1
    }}
   }}
   additionalActions {{
    Andx_FennekGroundSensorAction {I("bosaaction")} {{
     ParentContextList {{
      "station"
     }}
    }}
    Andx_FennekGroundSensorStowAction {I("bosastow")} {{
     ParentContextList {{
      "station"
     }}
    }}
   }}
  }}
  Andx_FennekGroundSensorComponent {I("bosascript")} {{
   m_sModel {ref(XOB["BoSA"])}
   m_sPackedModel {ref(XOB["BoSA_Packed"])}
  }}
''')
# Engine, gears, mass: Deutz BF6M 2013C with about 179 kW, 6-speed automatic, about 10.4 t, 115 km/h. Torque, ratios, springs: estimates.
PROBE = prefab("Fennek_Probe", "Probes", '''GameEnvironmentProbeEntity : "{79BB71A18DF7E99C}Prefabs/Vehicles/Core/Vehicle_Probe_base.et" {
 ID "@ID@"
 LVReflectionBrightness 0.7
 LVDiffuseBrightness 0.7
 EnableHDRModifications 1
 VisiblePercentWhite 100
 VisiblePercentBlack 40
}''')
OBSERVER_SEAT = '''
 CanTurnOut 1
 TurnOutDoorIdx 2
 AutoConnectToTurret "SensorTurret"
 AutoConnectContextIndices 0x4 0'''
# what the systems of the game need: sounds and smoke of comparable vehicles, side, threat level for AI soldiers, trunk and supplies
WHEEL_SOUNDS = (("L_01", "l01", "{A9997E455F672798}", "l_1"), ("R_01", "r01", "{5CEAEF266CBBF0F1}", "r_1"), ("L_02", "l02", "{A764EF8E1EAC175A}", "l_2"), ("R_02", "r02", "{C5F456BF715CC161}", "r_2"))
wheel_sounds = nl.join(f'''VehicleWheelSound {n} {{
 Filename "{g}Sounds/Vehicles/_SharedData/Wheels/Vehicles_APC_Wheel_{f}.acp"
 SoundPoint PointInfo {I("wheelsound" + n)} {{
  PivotID "v_wheel_{b}"
 }}
}}''' for n, b, g, f in WHEEL_SOUNDS)
MEDICINE = (("A81F501D3EF6F38E", "FieldDressing_01/FieldDressing_US_01"), ("D70216B1B2889129", "Tourniquet_01/Tourniquet_US_01"), ("0D9A5DCF89AE7AA9", "MorphineInjection_01/MorphineInjection_01"))
medicine = nl.join(f'''MultiSlotConfiguration {I("trunkslot%d" % i)} {{
 SlotTemplate InventoryStorageSlot Medicine_{i} {{
  Prefab "{{{g}}}Prefabs/Items/Medicine/{p}.et"
 }}
 NumSlots 4
}}''' for i, (g, p) in enumerate(MEDICINE))
# the path of an AI driver begins at the seat, here on the centre line: with the game's 2 to 4 m ahead the driver kept going back and forth over that first point
# Engine sound of the Humvee: its recordings span 650 to 2765 rpm like this engine, and it plays at the sound point "Engine". That of the LAV-25 (two-stroke) is twice as high,
# distorts under load and has fixed positions for an engine in front
SYSTEMS = f'''SCR_VehicleSoundComponent "{{55C2E66AD4EF2CA6}}" {{
 Filenames + {{
  "{{2E85F3093AF07F42}}Sounds/Vehicles/Wheeled/M998/Vehicles_M998_Engine.acp" "{{B992B5065A62F9CA}}Sounds/Vehicles/_SharedData/Crashes/APC/Vehicles_Crashes_APC.acp" "{{8E7050E89B0183BC}}Sounds/Vehicles/Wheeled/M998/Vehicles_M998_Horn.acp" "{{EB2A9FCC4A07E073}}Sounds/Vehicles/Wheeled/LAV25/Vehicles_LAV25_Rain.acp"
 }}
 SoundPoints {{
  SoundPointInfo Engine {{
   Offset 0 1.2 -1.9
  }}
  SoundPointInfo Horn {{
   Offset 0 0.9 2.6
  }}
  SoundPointInfo FuelTank {{
   Offset -1 1 -1.2
  }}
  SoundPointInfo Supplies {{
   Offset 0 1.2 -0.8
  }}
 }}
 Wheels {{
{indent(wheel_sounds, 2)}
 }}
}}
SCR_MotorExhaustEffectGeneralComponent {I("exhaust")} {{
 ParticleEffect "{{97C365936C10D467}}Particles/Vehicle/Vehicle_smoke_LAV25_exhaust_normal_01.ptc"
 RPMSignal "engineRPM"
 ThrustSignal "engineThrust"
 MaxRPM 2700
 EffectPosition EntitySlotInfo {I("exhaustpos")} {{
  PivotID "v_fx_exhaust"
  Offset 0 0 -0.12
  Angles 0 180 0
 }}
 m_sDamagedParticle "{{838A58A1470EA1CD}}Particles/Vehicle/Vehicle_smoke_LAV25_exhaust_damaged_01.ptc"
}}
SCR_VehicleFactionAffiliationComponent "{{5882CBD9AC741CEC}}" {{
 "faction affiliation" "{FACTION}"
}}
ChimeraAIVehicleControlComponent "{{61C2E46781A66E82}}" {{
 components {{
  AICarMovementComponent "{{61C2E46796C28D80}}" {{
   "Min Prediction Distance" 4
   "Max Prediction Distance" 6
  }}
 }}
}}
SCR_VehiclePerceivableComponent "{{566CD04B8A6107DD}}" {{
 UnitType VehicleMedium
}}
SCR_ResourceComponent {I("supplies")} {{
 m_aContainers {{
  SCR_ResourceContainer {I("suppliescontainer")} {{
   m_eResourceRights FACTION
   m_eStorageType CARGO_VEHICLE
   m_fResourceValueMax 120
  }}
 }}
 m_aConsumers {{
  SCR_ResourceConsumer {I("suppliesload")} : "{{4126DC9D9F44E513}}Configs/Resources/Supplies/Consumers/Consumer_VehicleLoad.conf" {{
   m_ContainerQueue SCR_ResourceConsumerContainerQueue "{{5DB89936A2C600F2}}" {{
    m_StoragePolicies {{
     SCR_ResourceConsumerStoragePolicy "{{5DB89936A0283AA4}}" {{
     }}
    }}
   }}
  }}
  SCR_ResourceConsumer {I("suppliesunload")} : "{{3FF0B8C036F14239}}Configs/Resources/Supplies/Consumers/Consumer_VehicleUnload.conf" {{
  }}
 }}
 m_aGenerators {{
  SCR_ResourceGenerator {I("suppliesloadgen")} : "{{48782547A13061E2}}Configs/Resources/Supplies/Generators/Generator_VehicleLoad.conf" {{
  }}
  SCR_ResourceGenerator {I("suppliesunloadgen")} : "{{F8496BD9E1CE43B3}}Configs/Resources/Supplies/Generators/Generator_VehicleUnload.conf" {{
   m_ContainerQueue SCR_ResourceGeneratorContainerQueue "{{5DB89936887AFD1B}}" {{
    m_StoragePolicies {{
     SCR_ResourceGeneratorStoragePolicy "{{5DB89936845B3E5F}}" {{
     }}
    }}
   }}
  }}
 }}
}}
SCR_UniversalInventoryStorageComponent {I("trunk")} {{
 Attributes SCR_ItemAttributeCollection {I("trunkattributes")} {{
  ItemDisplayName SCR_InventoryUIInfo {I("trunkname")} {{
   Name "#AR-Inventory_Trunk"
   m_aItemHints {{
    SCR_SupplyMoveItemHintUIInfo {I("trunkhintmove")} : "{{C78AD2189E57B6E7}}Configs/Inventory/ItemHints/VehicleSupplyMove_ItemHint.conf" {{
    }}
    SCR_SupplyStoredItemHintUIInfo {I("trunkhintstored")} : "{{1E7BDD22DCA4EA90}}Configs/Inventory/ItemHints/VehicleSupplyStored_ItemHint.conf" {{
    }}
   }}
  }}
  CustomAttributes {{
   PreviewRenderAttributes {I("trunkpreview")} {{
    CameraOrbitAngles -15 -35 0
    CameraDistanceToItem 9.5
    CameraOffset -0.6 -1 0
    FOV 40
    AspectRatio 1
   }}
   SCR_InventoryVehicleVisibilityAttribute {I("trunkvisibility")} {{
    m_bShowForVehicleFactionOnly 1
   }}
  }}
  m_Size SLOT_3x3
  m_bStackable 0
  m_bRefundable 0
 }}
 UseCapacityCoefficient 0
 MaxCumulativeVolume 100000
 MaxItemSize 200 200 200
 MultiSlots {{
{indent(medicine, 2)}
 }}
 m_fMaxWeight 1000
}}'''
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
   LightAction {{
{indent(nl.join(LIGHT_ACTIONS), 4)}
   }}
  }}
  VehicleAnimationComponent "{{50B803EAA459B0AF}}" {{
   AnimInjection AnimationAttachmentInfo "{{50B803EA8AD25BC8}}" {{
    AnimGraph {CREW_GRAPH}
    AnimInstance {CREW}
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
{indent(door("L", 0, "l01"), 4)}
{indent(door("R", 1, "r01"), 4)}
    CompartmentDoorInfo {I("doorhatchleft")} {{
     AnimDoorIndex 3
     ContextName "hatch_left"
{indent(door_actions("hatchleft", ["hatch_left"]), 5)}
     EntryPositionInfo PointInfo {I("entryhatchleft")} {{
      PivotID "v_hatch_left"
      Offset 0 0.1 0.25
     }}
     ExitPositionInfo PointInfo {I("exithatchleft")} {{
      PivotID "passengerl_idle"
     }}
     ExitTeleportPositionInfo PointInfo {I("telehatchleft")} {{
      PivotID "v_hatch_left"
      Offset 0 0.2 0.25
     }}
     GetInAligningTeleport 1
     GetOutAligningTeleport 1
    }}
   }}
   CompartmentSlots {{
    PilotCompartmentSlot PilotCompartment {{
{indent(seat_actions(PILOT_IDS, "door_l01", "door_l01_int", "driver_idle"), 5)}
     PassengerPositionInfo EntitySlotInfo "{{A1CB25848A3D93A8}}" {{
      PivotID "driver_idle"
      Offset -0.012 -0.03 0.04
     }}
     DoorInfoList {{
      0
     }}
     BaseCoverage {COVERAGE}
{indent(occupant("pilot"), 5)}
    }}
{indent(cargo("Observer", "l01", "passengerl_idle", "passenger_l", "0 2", 1, "Commander (sensor)", OBSERVER_SEAT), 4)}
   }}
  }}
  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "Fennek"
    m_sFaction "{FACTION}"
    m_aAuthoredLabels + {{
     TRAIT_ARMOR TRAIT_ARMED TRAIT_OPTICS TRAIT_PASSENGERS_SMALL TRAIT_SUPPLYSTORAGE_SMALL VEHICLE_APC CONTENT_MODDED BWAR_CAMO_Flecktarn
    }}
    m_aAutoLabels {{
     FACTION_BWAR SIZE_M
    }}
    m_EntityBudgetCost {{
     SCR_EntityBudgetValue "{{5EDC86E4AF8908B6}}" {{
      m_Value 725
     }}
    }}
    m_bEditorPlaceAsOneGroup 0
    m_aOccupantFillCompartmentTypes {{
     CARGO PILOT TURRET
    }}
    m_aCrewEntityBudgetCost {{
     SCR_EntityBudgetValue {I("budgetcrew")} {{
      m_BudgetType AI
      m_Value 2
     }}
    }}
    m_aPassengerEntityBudgetCost {{
     SCR_EntityBudgetValue {I("budgetpassenger")} {{
      m_BudgetType AI
      m_Value 1
     }}
    }}
   }}
  }}
{indent(SYSTEMS, 2)}
  BaseFlattenGrassComponent "{{55FCDD8048D3AE17}}" {{
   ParametersCollection {{
    FlattenGrassParametersObject "{{55FCDD804A371EA5}}" {{
     SizeX 3.5
     SizeZ 6.7
    }}
   }}
  }}
  SCR_FuelManagerComponent "{{5622A70CD78A9E2C}}" {{
   FuelNodes {{
    SCR_FuelNode "{{5622A70CD4036C5A}}" {{
     FuelType Diesel
     MaxFuel 230
     m_fInitialFuelTankState 230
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
{indent(axle(0, 0.5, STEER), 5)}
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
  Andx_FennekMarkingsComponent {I("markings")} {{
   m_sTape "{{{guid(f"{A}/Data/Number_Plate_Taped.emat")}}}{A}/Data/Number_Plate_Taped.emat"
   m_sLeft "4"
   m_sRight "L3"
  }}
  Andx_FennekOptionsComponent {I("options")} {{
  }}
  Andx_FennekRearCameraComponent {I("rearcamera")} {{
   m_vPosition {(lambda p: f"{p[0]:.3f} {p[2]:.3f} {p[1]:.3f}")(MAN["Fennek_Body"]["points"]["socket_camera_rear"])}
  }}
  Andx_CoreMirrorsComponent {I("mirrors")} {{
   m_sExposure {ref(f"{A}/Data/Mirror_View.emat")}
   m_aMirrors {{
{indent(MIRROR_SLOTS, 4)}
   }}
  }}
  Andx_FennekConsoleScreenComponent {I("consolescreen")} {{
   m_sNightMaterial {ref(f"{A}/Data/Camera_Night_Console.emat")}
   m_sSensorScreen {ref(CONSOLE_SCREEN["Sensor"])}
   m_sWeaponScreen {ref(CONSOLE_SCREEN["Weapon"])}
   m_sReticle {tex("Fennek_Reticle_UI")}
  }}
  Andx_FennekHatchComponent {I("hatchscript")} {{
   m_sSignalName "Fennek_Hatch_Left"
   m_sSeatSignalName "Fennek_Seat_Left"
  }}
  Andx_CoreSignalsComponent {I("signalvalues")} {{
  }}
  Andx_CoreDoorComponent {I("doors")} {{
   m_aSignals {{
    "Fennek_Door_L" "Fennek_Door_R"
   }}
  }}
{BMS}  Andx_CoreWinchComponent {I("winch")} {{
   m_sHookPrefab {ref(HOOK)}
   m_vFrontEnd 0.19 0.8 2.82
   m_fCableLength 30
   m_fForceWound 80000
   m_fForceUnwound 80000
   m_fSpeed 0.4
  }}
  Andx_FennekSensorComponent {I("sensor")} {{
   m_sTripodPrefab {ref(TRIPODS[""])}
  }}
  Andx_FennekGroundSensorStoreComponent {I("bosastore")} {{
   m_sStationPrefab {ref(BOSA)}
   m_iStations 2
   m_vStowage 0.75 1.05 -3
  }}
  Andx_FennekCamouflageComponent {I("camouflage")} {{
{nl.join(f"   m_s{k}{door} {ref(p)}" for k in CAMO for door, p in zip(("", "DoorL", "DoorR"), CAMO[k]("A1")))}
   m_sWindowCovers {ref(WINDOW_COVERS)}
  }}
  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
{nl.join(f'''    EntitySlotInfo {n} {{
     PivotID "{b}"
     Prefab ""
    }}''' for n, b in (*CAMO_SLOTS, ("Window_Covers", "v_root")))}
    EntitySlotInfo BMS_Screen {{
     PivotID "v_root"
     Prefab {ref(BMS_SCREEN)}
    }}
    EntitySlotInfo ShadowAO {{
     PivotID "v_body"
     Offset 0 -0.6 0
     Angles 90 0 0
     Prefab {ref(SHADOW)}
    }}
    RegisteringComponentSlotInfo Sensor {{
     PivotID "v_sensor_slot"
     Prefab {ref(SENSOR_TURRETS[""])}
     DisablePhysicsInteraction 1
     RegisterDamage 1
     RegisterControllers 1
     RegisterWeapons 1
    }}
{indent(nl.join(wheel(*w) for w in (("L01", 0, False), ("L02", 2, False), ("R01", 1, True), ("R02", 3, True))), 4)}
    EntitySlotInfo Kit {{
     PivotID "v_root"
     Prefab {ref(KIT["A1"])}
    }}
    EntitySlotInfo Mast {{
     PivotID "v_mast_lift"
     Prefab {ref(MAST)}
    }}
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
    SCR_ToggleHandbrakeAction "{{60DE778F7045386D}}" : "{{42CDFCACBE35291A}}Prefabs/Vehicles/Core/Configs/ToggleHandBrakeFromInsideAction.conf" {{
     m_eShownInVehicleState IN_VEHICLE_PILOT
    }}
    SCR_PushVehicleAction "{{60DA85DB5FFC6E4F}}" : "{{CC50486DDD691603}}Prefabs/Vehicles/Core/Configs/PushVehicleAction.conf" {{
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


SYMBOLS = {"JFST": 7, "PI": 8, "PIA2": 8}      # Andx_EFennekSymbol: artillery, engineers


# reversing camera RFK II: thermal picture with the width of the vehicle, field of view and angle as in model/make_reticle.py
JFST_CAMERA = f'''   m_fFov 48
   m_fDim 0.82
   m_sThermalMaterial {ref(f"{A}/Data/Thermal_WhiteHot_Soft.emat")}
   m_sOverlay {tex("Fennek_Width_UI")}
'''


def variant(name, title, paint=None, gun=None, role=None, camo=None):
    """role: None (1A1), A2, JFST, PI (Pionier 1A1), PIA2 (Pionier 1A2)"""
    p = MAN["Fennek_A2_Kit"]["points"]["socket_a2_camera_rear"]
    role_block = f'''  SCR_VehicleDamageManagerComponent "{{141326E9FD94FE40}}" {{
   "Additional hit zones" {{
    SCR_FlammableHitZone Hull {{
     m_pDestructionHandler SCR_DestructionBaseHandler {I("hulldestruction")} {{
      m_sWreckModel {ref(XOB["Wreck_" + role])}
     }}
    }}
   }}
  }}
''' if role else ""
    if role in ("A2", "PIA2", "JFST"):
        role_block += f'''  Andx_FennekRearCameraComponent {I("rearcamera")} {{
   m_vPosition {p[0]:.3f} {p[2]:.3f} {p[1]:.3f}
{JFST_CAMERA if role == "JFST" else ""}  }}
'''
    if role == "JFST":
        role_block += f'''  Andx_FennekSensorComponent {I("sensor")} {{
   m_sTripodPrefab {ref(TRIPODS["_BAA2"])}
  }}
'''
    if role in ("JFST", "PI", "PIA2"):      # the ground sensors belong to the reconnaissance vehicles
        role_block += f'''  Andx_FennekGroundSensorStoreComponent {I("bosastore")} {{
   m_iStations 0
  }}
'''
    paint_block = f'''  MeshObject "{{51DAA09FEFBFC0E7}}" {{
   Materials {{
    MaterialAssignClass {I("variant" + name)} {{
     SourceMaterial "Paint_Hull"
     AssignedMaterial {ref(f"{A}/Data/Paint_Hull_{paint}.emat")}
    }}
   }}
  }}
''' if paint else ""
    marks = ([f'm_sPaint {ref(f"{A}/Data/Paint_{paint}.emat")}', f'm_sHullPaint {ref(f"{A}/Data/Paint_Hull_{paint}.emat")}', f'm_bDarkSign {int(paint in ("Tropentarn", "Winter"))}'] if paint else []) + (
        [f'm_sWheelPaint {ref(f"{A}/Data/Paint_Green.emat")}'] if paint == "Winter" else []) + (      # nobody paints rims white
        [f"m_eSymbol {SYMBOLS[role]}"] if role in SYMBOLS else []) + (
        [f'm_sSensorScreen {ref(f"{A}/Data/Screen_Off.emat")}'] if role in ("PI", "PIA2") else [])      # no sensor, no thermal picture
    if marks:
        paint_block += f'''  Andx_FennekMarkingsComponent {I("markings")} {{
{indent(nl.join(marks), 3)}
  }}
'''
    labels = """    m_aAuthoredLabels {
     ENTITYTYPE_VEHICLE TRAIT_ARMOR TRAIT_ARMED TRAIT_OPTICS TRAIT_PASSENGERS_SMALL TRAIT_SUPPLYSTORAGE_SMALL VEHICLE_APC CONTENT_MODDED BWAR_CAMO_Tropentarn
    }
""" if paint == "Tropentarn" else ""      # filter "camouflage" of the Bundeswehr Mod
    slot = lambda n, prefab_, pivot=None, kind="EntitySlotInfo": f"    {kind} {n} {{\n" + (f"     PivotID \"{pivot}\"\n" if pivot else "") + f"     Prefab {ref(prefab_) if prefab_ else chr(34) * 2}\n    }}\n"
    slots_ = "".join(slot(n, p) for (n, _), p in zip(CAMO_SLOTS, CAMO[camo](role or "A1"))) if camo else ""
    lines = ([f"m_eStart {list(CAMO).index(camo) + 1}"] if camo else []) + ([f"m_s{k} {ref(CAMO[k](role)[0])}" for k in ("Leaves", "Conifer")] if role and paint != "Tropentarn" else []) + (
        ['m_sLeaves ""', 'm_sConifer ""'] if paint == "Tropentarn" else []) + (      # no green branches in the desert
        [f"m_sFabric{k} {ref(c)}" for k, c in zip(("", "DoorL", "DoorR"), COVER_PAINT[paint])] if paint in COVER_PAINT else [])
    if lines:
        role_block += f'''  Andx_FennekCamouflageComponent {I("camouflage")} {{
{indent(nl.join(lines), 3)}
  }}
'''
    if role in ("A2", "PIA2", "JFST"):
        slots_ += slot("Kit", KIT["JFST" if role == "JFST" else "A2"])
    if role in ("PI", "PIA2"):      # stowage box instead of mast and sensor
        slots_ += slot("Role", KIT["PI"], "v_root") + slot("Mast", None) + slot("Sensor", None, kind="RegisteringComponentSlotInfo")
    if role == "JFST":
        slots_ += slot("Sensor", SENSOR_TURRETS["_BAA2"], kind="RegisteringComponentSlotInfo")
    if gun:
        slots_ += slot("Turret", TURRETS[gun], kind="RegisteringComponentSlotInfo")
    slots_block = f'''  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
{slots_}   }}
  }}
''' if slots_ else ""
    return prefab(name, "", f'''Vehicle : {ref(BASE)} {{
 ID "@ID@"
 components {{
{paint_block}  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "{title}"
    m_Image {ref(f"{PREVIEWS}/{name}.edds")}
{labels}{PIONIER_PRICE if role in ("PI", "PIA2") else ""}   }}
  }}
{role_block}{slots_block} }}
}}''')


# Supplies for a vehicle depot in Conflict, under the game's own ID (Vehicle_Base.et): a new ID without a type counts as props in the Game Master.
# Estimates: 725 lies between the Dingo with weapon station (500) and the Boxer (1200) of the Bundeswehr Mod; without the sensor as much as the Dingo
PIONIER_PRICE = """    m_EntityBudgetCost {
     SCR_EntityBudgetValue "{5EDC86E4AF8908B6}" {
      m_Value 500
     }
    }
"""
VARIANTS = [variant("Fennek_1A1", "Fennek 1A1"), variant("Fennek_1A1_MG3", "Fennek 1A1 (MG3)", gun="MG3"), variant("Fennek_1A1_green", "Fennek 1A1 (green)", "Green"),
            variant("Fennek_1A1_tropentarn", "Fennek 1A1 (Tropentarn)", "Tropentarn"), variant("Fennek_1A1_winter", "Fennek 1A1 (winter)", "Winter"), variant("Fennek_1A1_cover", "Fennek 1A1 (camouflage cover)", camo="Fabric"),
            *(variant("Fennek_1A2" + n, "Fennek 1A2" + t, paint, gun="FLW_" + g, role="A2") for n, t, paint, g in (
                ("", "", None, "M2"), ("_GMW", " (GMW)", None, "GMW"), ("_MG3", " (MG3)", None, "MG3"), ("_MG5", " (MG5)", None, "MG5"), ("_tropentarn", " (Tropentarn)", "Tropentarn", "M2"))),
            variant("Fennek_JFST", "Fennek JFST", gun="MG3", role="JFST"), variant("Fennek_JFST_GMW", "Fennek JFST (GMW)", gun="GMW", role="JFST"),
            variant("Fennek_Pionier", "Fennek Pionier", gun="MG3", role="PI"), variant("Fennek_Pionier_1A2", "Fennek Pionier 1A2", gun="FLW_M2", role="PIA2"),
            *(variant(f"{n}_{f}", f"{t} ({f})", paint, gun=g, role=r, camo=f.capitalize()) for n, t, g, r in (
                ("Fennek_1A1", "Fennek 1A1", None, None), ("Fennek_1A2", "Fennek 1A2", "FLW_M2", "A2"), ("Fennek_JFST", "Fennek JFST", "MG3", "JFST"),
                ("Fennek_Pionier", "Fennek Pionier", "MG3", "PI"), ("Fennek_Pionier_1A2", "Fennek Pionier 1A2", "FLW_M2", "PIA2")) for f, paint in (("leaves", None), ("conifer", "Green")))]
REG = "Configs/Editor/PlaceableEntities/Fennek_Vehicles.conf"
write(REG, f'''SCR_PlaceableEntitiesRegistry {{
 m_sAddon "Andx_Fennek"
 m_sSourceDirectory "{{F9291FCE0C1F7605}}Prefabs/Vehicles"
 m_bExposed 1
 m_Prefabs {{
  {" ".join(ref(v) for v in VARIANTS)}
 }}
}}''')
meta(REG, "CONFResourceClass")
# The Game Master only offers what its edit mode lists: add the list to the game's prefab (same path and ID = override)
MODE = "Prefabs/Editor/Modes/EditorModeEdit.et"
write(MODE, f'''SCR_EditorModeEntity : "{{E56F54E533ACE527}}Prefabs/Editor/Modes/EditorModeBase.et" {{
 ID "54F0A77282A3AA3B"
 components {{
  SCR_PlacingEditorComponent "{{5145484399BAA2E7}}" {{
   m_Registries {{
    SCR_PlaceableEntitiesRegistry {I("gamemaster")} : {ref(REG)} {{
    }}
   }}
  }}
 }}
}}''')
meta(MODE, "EntityTemplateResourceClass")
(ROOT / (MODE + ".meta")).write_text((ROOT / (MODE + ".meta")).read_text(encoding="utf-8").replace(guid(MODE), "59EF8ECAE1DCD417"), encoding="utf-8", newline="\n")

# Conflict: vehicle depots offer what the catalogue of a faction lists. Ours are added to that of the Bundeswehr Mod (same path and ID = override).
# A heavy depot has 20 places and the Bundeswehr Mod fills 14 of them: only six, camouflage can be attached in the game. The others are listed without a depot slot, or the game cannot salvage them.
# Never add editor data, or the Game Master lists the vehicle twice
DEPOT = ["Fennek_1A1", "Fennek_1A2", "Fennek_1A2_GMW", "Fennek_JFST", "Fennek_Pionier", "Fennek_Pionier_1A2"]
CATALOGUE = "Configs/EntityCatalog/BWAR/BWAR_Vehicles_EntityCatalog.conf"


def catalogue_entry(path):
    name = Path(path).stem
    slot = f"""   m_aEntityDataList {{
    SCR_EntityCatalogSpawnerData {I("depotslot" + name)} {{
     m_eSlotTypes VEHICLE_MEDIUM
    }}
   }}
""" if name in DEPOT else ""
    return f"  SCR_EntityCatalogEntry {I('depot' + name)} {{\n   m_sEntityPrefab {ref(path)}\n{slot}  }}"


write(CATALOGUE, "SCR_EntityCatalog {\n m_aEntityEntryList {\n" + nl.join(map(catalogue_entry, VARIANTS)) + "\n }\n}")
meta(CATALOGUE, "CONFResourceClass")
(ROOT / (CATALOGUE + ".meta")).write_text((ROOT / (CATALOGUE + ".meta")).read_text(encoding="utf-8").replace(guid(CATALOGUE), "4C76B16758D08561"), encoding="utf-8", newline="\n")

# Saved games: one more line in the game's list for cars. Vehicles without these components skip it
SAVE = "Configs/Systems/Persistence/Configuration/Vehicle/Car.conf"
write(SAVE, f'''EntityPersistenceConfig : "{{C676762C801B4B31}}Configs/Systems/Persistence/Configuration/Vehicle/Vehicle.conf" {{
 ComponentSerializers {{
  Andx_FennekCamouflageComponentSerializer {I("savecamouflage")} {{
  }}
  Andx_FennekGroundSensorStoreComponentSerializer {I("savesensors")} {{
  }}
  Andx_FennekMarkingsComponentSerializer {I("savemarkings")} {{
  }}
 }}
}}''')
meta(SAVE, "CONFResourceClass")
(ROOT / (SAVE + ".meta")).write_text((ROOT / (SAVE + ".meta")).read_text(encoding="utf-8").replace(guid(SAVE), "1F9D595A322F3843"), encoding="utf-8", newline="\n")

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
