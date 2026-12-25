# TTT Fennek

Bundeswehr Fennek reconnaissance vehicle for Arma Reforger, in two versions: 1A1 with the KMW 1530 weapon station and 1A2 with the FLW 200, bow guard and jammer. The JFST (fire support) and Pionier (engineers) build on them.

**Status:** works in Workbench with one player: driving, crew, doors, hatches, weapons, smoke, sensor, tripod, winch, reversing camera and Game Master. Not tested on a server. Open points: [`docs/known-limits.md`](docs/known-limits.md).

## How the model was made

**The 3D model was made from scratch by an AI**, Claude by Anthropic, working from an extensive collection of reference images of the real vehicle. The AI wrote Python scripts that build the vehicle and its textures in Blender. No existing 3D model was used or converted. People set the requirements and reviewed the results.

The reference images are not part of this repository.

## User guide

The player guide is in `docs/`. To read it locally:

```
pip install zensical==0.1.8
zensical serve
```

The workflow "User guide" publishes it on GitHub Pages. It only runs when started by hand.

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

## Number plate and tactical sign

Select a placed Fennek in the World Editor and open `TTT_FennekMarkingsComponent`:

| Setting | Meaning |
| --- | --- |
| Plate number | Six digits after `Y-` |
| Symbol | Sign in the frame, for example recon, infantry or medical |
| Echelon | Unit size above the frame, from squad to regiment |
| Left, right | Text beside the frame, up to 2 and 3 characters (A-Z, 0-9) |
| Dark sign | Black instead of white, for light paint |

The values can also be set in a prefab, so each unit can have its own variant.

## Sensor tripod

1. Lower the mast and open the left rear flap with the cable reel.
2. Choose "Set up sensor on tripod". The tripod appears behind the vehicle and the sensor leaves the mast.
3. Carry the tripod up to 40 m away and put it down. The cable follows on the ground.
4. To pack up, bring it back to within 5 m of the flap.

The real sensor can also be used on a tripod up to [40 m from the vehicle](https://esut.de/2024/11/meldungen/54720/neue-beobachtungs-und-aufklaerungsausstattung-baa-iii-fuer-spaehwagen-fennek/).

## Winch

1. Take the hook at the front and carry it to a tree, wall or vehicle, up to 30 m away.
2. Choose "Attach hook" while standing in front of it.
3. Choose "Winch in" at the winch panel to the left of the driver. It stops by itself about 2 m before the hook.

Pull (80 kN), speed (0.4 m/s) and cable length are estimates and can be changed in `TTT_FennekWinchComponent`.

## Weapons

The models are our own, because the game's weapons are built for hand operation. Everything else refers to prefabs of the game, so no other mod is needed:

| Weapon | Based on |
| --- | --- |
| M2 | M2HB |
| MG3, MG5 | Coaxial M240, with their own rate of fire |
| GMW | M203 and its M433 grenade, with 40x53 mm ballistics |
| Smoke | Launcher of the LAV-25 |

- `TTT_FennekLoaderComponent` loads the gun. The game's own reloading needs a gunner with hands on the weapon.
- `TTT_FennekSightComponent` adds range setting and laser. `build_addon.py` calculates the angles from the ballistics.

## Test commands

While Workbench runs, `tools/workbench.py tool <command>` controls it. `Scripts/WorkbenchGame/Fennek/TTT_FennekNetApi.c` lists all commands. The most useful ones:

| Command | Effect |
| --- | --- |
| `open <world>`, `play`, `stop` | Load a world, start and end the game |
| `spawn "<prefab> x z"` | Place a vehicle on the ground |
| `drive "gear throttle steering brake"` | Drive it. Gear 0 is reverse, 1 neutral |
| `crew N` | Put the player in seat N |
| `actions`, `act N` | List all actions of the vehicle, run one |
| `cam "x y z tx ty tz fov"`, `shot name` | Set the camera, save a picture |
| `gm Fennek` | Show the Fennek in the Game Master (needs a Game Master world) |

Restart Workbench after a Game Master world. Loading another world right after it crashed Workbench once.

## Layout

| Folder | Content |
| --- | --- |
| `Assets/Vehicles/Wheeled/Fennek` | Body model; `Turret`, `Weapons`, `Sensor`, `Winch`, `VehParts/Wheels`, `Lights`, `Cover` and `Dst` (wreck) hold the other models |
| `Assets/Vehicles/Wheeled/Fennek/Data` | Materials and textures: the paint schemes (NATO, green, sand, winter); `Signs` holds one material per character and symbol |
| `Prefabs/Vehicles/Wheeled/Fennek` | Vehicle, turret, weapon and part prefabs |
| `Configs/Editor/PlaceableEntities` | List of vehicles for the Game Master |
| `Prefabs/Editor/Modes` | Adds this list to the game's edit mode (override) |
| `workshop` | Texts and pictures for the Workshop page |
| `UI/Textures/EditorPreviews` | Game Master preview images |
| `Scripts/Game/Fennek` | Actions for hatches, mast, mirrors, console and flap; signs; sensor tripod; winch; gun sectors; convoy marker. `TTT_FennekSignTable.c` is generated |

The layout, prefabs and animation files are adapted from Bohemia Interactive's [SampleMod_NewCar](https://github.com/BohemiaInteractive/Arma-Reforger-Samples/tree/main/SampleMod_NewCar), used under the [Arma Public License](https://www.bohemia.net/community/licenses/arma-public-license). That licence allows non-commercial use in Arma games only.

## Model notes

- Wheel, suspension, door and steering bones use the same names as the sample car: `v_wheel_l01`, `v_suspension_l01`, `v_door_l01`, `v_steering_wheel`.
- The front wheels steer on `v_rotator_l01` and `v_rotator_r01`.
- Seat and get-in points: `driver_idle`, `passengerl_idle`, `passengerr_idle`, `driver_getin`, `passengerl_getin`, `passengerr_getin`.
- Each lamp has its own glowing surface in `Lights`, positioned relative to the vehicle origin.
- Other moving parts: `v_hatch_driver`, `v_hatch_left`, `v_hatch_gunner`, `v_mast_lift`, `v_reel_flap`, `v_sensor_yaw` and `v_sensor_tilt` (in the separate sensor model), `v_mirror_left`, `v_mirror_right`, `v_turret_base`, `v_turret_gun`.
- The mast travels 0.88 m. The gun elevates from -12 to +55 degrees (KMW 1530) or +40 degrees (FLW 200).
- The four weapons share one mounting point (`v_weapon_slot`), so they are interchangeable.
- The reversing camera looks out from `socket_camera_rear`. `TTT_FennekRearCameraComponent` shows its picture on `Screen_Rear`, the right-hand monitor on the dashboard. `Screen_Thermal` and `Screen_Map` are the two console displays.
- Mast (`Fennek_Mast`) and sensor (`Fennek_Sensor`, `Fennek_Sensor_BAA2`) are separate models on `v_mast_lift` and `v_sensor_slot`. The Pionier leaves both slots empty and carries `Fennek_PI_Kit` instead.
- The console slides 0.24 m to either side on `v_console`.
- The camouflage cover is optional: `Fennek_Cover` attaches to the vehicle origin, the door pieces to the door bones.
- `TTT_FennekTraverseComponent` keeps the gun out of the sectors where it would hit an open lid. If a lid opens there, the station swings out. The sectors come from collision sweeps of the model in Blender. With closed lids nothing touches.
- The paint sheet holds one area per vehicle side plus plain areas for wheels, weapon station, sensor and hatch lids. The NATO scheme is traced from photos of real vehicles, which all carry the same pattern.
- Engine torque, gear ratios, springs and dampers are estimates.
- Armour thickness, centre of mass and the positions of engine, fuel tank, fuel cap and exhaust are estimates.
