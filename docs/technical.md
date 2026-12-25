# Technical notes

For people who change the addon.

## Weapons

The models are our own, because the game's weapons are built for hand operation. Everything else refers to prefabs of the game, so no other mod is needed:

| Weapon | Based on |
| --- | --- |
| M2 | M2HB |
| MG3, MG5 | Coaxial M240, with their own rate of fire |
| GMW | M203 and its M433 grenade, with 40x53 mm ballistics |
| Smoke | Launcher of the LAV-25 |

- `TTT_FennekLoaderComponent` loads the gun. The game's own reloading needs a gunner with hands on the weapon. Emptied spare magazines stay on board, so that they can be refilled.
- An ammunition vehicle only hands out items it has in stock, never the magazines of this addon. `build_addon.py` therefore names the matching item of the game for each weapon. There are no 40 mm belts in stock, so the GMW uses the box of the M2.
- `TTT_FennekSightComponent` adds range setting and laser. `build_addon.py` calculates the angles from the ballistics.

## Model

- Wheel, suspension, door and steering bones use the same names as the sample car: `v_wheel_l01`, `v_suspension_l01`, `v_door_l01`, `v_steering_wheel`.
- The front wheels steer on `v_rotator_l01` and `v_rotator_r01`.
- Seat and get-in points: `driver_idle`, `passengerl_idle`, `passengerr_idle`, `driver_getin`, `passengerl_getin`, `passengerr_getin`.
- Each lamp has its own glowing surface in `Lights`, positioned relative to the vehicle origin.
- Other moving parts: `v_hatch_driver`, `v_hatch_left`, `v_hatch_gunner`, `v_mast_lift`, `v_reel_flap`, `v_sensor_yaw` and `v_sensor_tilt` (in the separate sensor model), `v_mirror_left`, `v_mirror_right`, `v_turret_base`, `v_turret_gun`.
- The mast travels 0.88 m. The gun elevates from -12 to +55 degrees (KMW 1530) or +40 degrees (FLW 200).
- The four weapons share one mounting point (`v_weapon_slot`), so they are interchangeable.
- The reversing camera looks out from `socket_camera_rear`. `TTT_FennekRearCameraComponent` shows its picture on `Screen_Rear`, the right-hand monitor on the dashboard. `Screen_Thermal` and `Screen_Map` are the two console displays.
- Mast (`Fennek_Mast`) and sensor (`Fennek_Sensor`, `Fennek_Sensor_BAA2`) are separate models on `v_mast_lift` and `v_sensor_slot`. The Pionier leaves both slots empty and carries `Fennek_PI_Kit` instead.
- The ground sensor has two models, `Fennek_BoSA` and `Fennek_BoSA_Packed`. The script swaps them when the station is picked up.
- Each rear seat has a fixed console. `v_console` marks the observer's, `socket_console_commander` the commander's.
- Camouflage sits in three slots: `Camouflage` at the vehicle origin, `Camouflage_Door_L` and `Camouflage_Door_R` on the door bones. `TTT_FennekCamouflageComponent` fills them. Only the kind is sent over the network, each machine creates the parts itself. The mesh covers of the windows work the same way in the slot `Window_Covers`. Their mesh is two sheets with different materials: `Window_Mesh` seen from outside, `Window_Mesh_In` seen from the seats.
- Leaves and conifer: prefabs in `VehParts/Foliage` with 230 branches on the hull and 40 to 50 on each door. They only link to plant models of the game. The positions are in `tools/foliage.json`, which a Blender script calculates for each version.
- `TTT_FennekTraverseComponent` keeps the gun out of the sectors where it would hit an open lid. If a lid opens there, the station swings out. The sectors come from collision sweeps of the model in Blender. With closed lids nothing touches.
- The paint sheet holds one area per vehicle side plus plain areas for wheels, weapon station, sensor and hatch lids. The NATO scheme is traced from photos of real vehicles, which all carry the same pattern.

## Systems of the game

`build_addon.py` connects the Fennek to them in `SYSTEMS` and `GAME_ACTIONS`:

- **Sounds:** engine, rain and wheels of the LAV-25 and other wheeled armour, horn of the Humvee.
- **Exhaust smoke:** effect of the LAV-25 at `v_fx_exhaust`. It only starts when a driver starts the engine.
- **AI:** counts as a medium vehicle, so AI soldiers choose their weapons accordingly. The AI driver looks 4 to 6 m ahead instead of 2 to 4 m. With less it moves back and forth on the spot, because its path begins at the seat, which lies on the centre line.
- **Side:** US. Default crew: US vehicle crew.
- **Light switches** only work inside `BaseLightManagerComponent`, not in the list with the other actions.
- **Saved games:** `TTT_FennekSerializers.c` stores camouflage, window covers, ground sensors that stand outside and their reports. `Car.conf` overrides the file of the same name in the game and adds these two entries to the list for all cars. Another mod that overrides the same file may conflict. Read the values in the order in which they were written: the game's format has no names.

## Estimates

- Engine torque, gear ratios, springs and dampers are estimates.
- Armour thickness, centre of mass and the positions of engine, fuel tank, fuel cap and exhaust are estimates.
- Ground sensors: sources give the 10 km transmission range and what a report contains, but not the detection range or where the sets are stowed. Change `m_fRange` in `TTT_FennekGroundSensorComponent` and `m_iStations` in `TTT_FennekGroundSensorStoreComponent`.
- Winch pull (80 kN), speed (0.4 m/s) and cable length can be changed in `TTT_FennekWinchComponent`.
