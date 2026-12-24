# TTT Fennek

Bundeswehr Fennek reconnaissance vehicle (KMW 1530 weapon station with 40 mm GMW, MG3 or M2, sensor mast, fitted camouflage cover) for Arma Reforger.

**Status:** not tested in Workbench yet. Models, textures, materials, animations and a first vehicle prefab are linked, but nothing has been imported or driven so far. The turret and weapons are only visual, and the doors have no animation yet.

## Opening the project

1. Install Arma Reforger and Arma Reforger Tools.
2. In the Workbench launcher, add the existing project `addon.gproj` from this folder and open it.
3. Build the resources, either in the Resource Browser or with `python tools/workbench.py import`.

## Tools

All need only Python 3.9 or newer.

| Script | Purpose |
| --- | --- |
| `tools/sync_assets.py` | Copies newly exported models and textures into the addon |
| `tools/build_addon.py` | Writes import settings, materials, animations and prefabs, then checks every link. IDs stay the same on each run |
| `tools/workbench.py` | Starts Workbench, imports everything, checks the scripts and shows log errors |

`build_addon.py` overwrites the files it generates. Change the script instead of editing those files in Workbench.

## Layout

| Folder | Content |
| --- | --- |
| `Assets/Vehicles/Wheeled/Fennek` | Body model; `Turret`, `Weapons`, `VehParts/Wheels`, `Lights`, `Cover` and `Dst` (wreck) hold the other models |
| `Assets/Vehicles/Wheeled/Fennek/Data` | Materials and textures: the paint schemes (NATO, green, sand, winter) and the number plate |
| `Prefabs/Vehicles/Wheeled/Fennek` | Vehicle, turret, weapon and part prefabs |
| `Configs/Editor/PlaceableEntities` | Game Master registration |
| `Language` | String table |
| `UI/Textures/EditorPreviews` | Game Master preview images |
| `Scripts/Game/Fennek` | Action that opens hatches, raises the mast, folds mirrors and moves the console |

The layout, prefabs and animation files are adapted from Bohemia Interactive's [SampleMod_NewCar](https://github.com/BohemiaInteractive/Arma-Reforger-Samples/tree/main/SampleMod_NewCar), used under the [Arma Public License](https://www.bohemia.net/community/licenses/arma-public-license). That licence allows non-commercial use in Arma games only.

## Model notes

- Wheel, suspension, door and steering bones use the same names as the sample car: `v_wheel_l01`, `v_suspension_l01`, `v_door_l01`, `v_steering_wheel`.
- The front wheels steer on `v_rotator_l01` and `v_rotator_r01`.
- Seat and get-in points: `driver_idle`, `passengerl_idle`, `passengerr_idle`, `driver_getin`, `passengerl_getin`, `passengerr_getin`.
- Each lamp has its own glowing surface in `Lights`, positioned relative to the vehicle origin.
- Other moving parts: `v_hatch_driver`, `v_hatch_left`, `v_hatch_gunner`, `v_mast_lift`, `v_sensor_yaw`, `v_sensor_tilt`, `v_mirror_left`, `v_mirror_right`, `v_turret_base`, `v_turret_gun`.
- The mast travels 0.88 m. The gun elevates from -10 to +25 degrees.
- The three weapons share one mounting point (`v_weapon_slot`), so they are interchangeable.
- The reversing camera looks out from `socket_camera_rear`. Its picture belongs on the `Screen_Rear` material, the right-hand monitor on the dashboard. `Screen_Thermal` and `Screen_Map` are the two console displays.
- The console slides 0.24 m to either side on `v_console`.
- The camouflage cover is optional: `Fennek_Cover` attaches to the vehicle origin, the door pieces to the door bones.
- With the mast lowered, the M2 barrel hits the sensor when the turret points about 120 to 135 degrees to the left, so that sector must be blocked.
- With hatches open, the turret hits the driver's and left lids, so traverse has to be limited in game.
- The paint sheet holds one area per vehicle side plus plain areas for wheels, weapon station, sensor and hatch lids. The NATO scheme is traced from photos of real vehicles, which all carry the same pattern.
- Engine torque, gear ratios, springs and dampers are estimates.
- Armour thickness, centre of mass and the positions of engine, fuel tank, fuel cap and exhaust are estimates.
