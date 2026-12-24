# TTT Fennek

Bundeswehr Fennek reconnaissance vehicle (KMW 1530 weapon station with 40 mm GMW, sensor mast) for Arma Reforger.

**Status:** scaffold. The models are in place but have not been imported in Workbench yet. There are no prefabs, so nothing is playable.

## Opening the project

1. Install Arma Reforger and Arma Reforger Tools.
2. In the Workbench launcher, add the existing project `addon.gproj` from this folder and open it.
3. In the Resource Browser, register and import the four FBX files under `Assets/Vehicles/Wheeled/Fennek`.
4. Assign the materials from `Data` to the slots of the same name.

Commit the `.meta` files Workbench creates. They hold the resource GUIDs that prefabs refer to.

## Layout

| Folder | Content |
| --- | --- |
| `Assets/Vehicles/Wheeled/Fennek` | Body model; `Turret`, `Weapons` and `VehParts/Wheels` hold the other models |
| `Assets/Vehicles/Wheeled/Fennek/Data` | Placeholder materials: plain colours, no textures |
| `Prefabs/Vehicles/Wheeled/Fennek` | Vehicle, turret, weapon and part prefabs |
| `Configs/Editor/PlaceableEntities` | Game Master registration |
| `Language` | String table |
| `UI/Textures/EditorPreviews` | Game Master preview images |
| `tools/sync_fbx.py` | Copies newly exported FBX files into the addon |

The layout follows Bohemia's [SampleMod_NewCar](https://github.com/BohemiaInteractive/Arma-Reforger-Samples/tree/main/SampleMod_NewCar).

## Model notes

- Wheel, suspension, door and steering bones use the same names as the sample car: `v_wheel_l01`, `v_suspension_l01`, `v_door_l01`, `v_steering_wheel`.
- Other moving parts: `v_hatch_driver`, `v_hatch_left`, `v_hatch_gunner`, `v_mast_lift`, `v_sensor_yaw`, `v_sensor_tilt`, `v_mirror_left`, `v_mirror_right`, `v_turret_base`, `v_turret_gun`.
- The mast travels 0.88 m. The gun elevates from -10 to +25 degrees.
- With hatches open, the turret hits the driver's and left lids, so traverse has to be limited in game.
- UVs, armour thickness and the positions of engine and fuel tank are provisional.
