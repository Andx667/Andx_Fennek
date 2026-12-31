# Technical notes

!!! info "You do not need this page to play, to run a game or to build a mission"

    It is for people who want to change the mod or build on it, and for those who want to know how close it is to the real vehicle.

Whatever is called `Andx_Core...` comes from **Andx Core**, the shared base of our vehicle mods.

## Weapons

The models are not those of the game, because its weapons are built for hand operation. They are based on models by other artists ([credits](credits.md)). Everything else refers to prefabs of the game, so no other mod is needed:

| Weapon | Based on |
| --- | --- |
| M2 | M2HB |
| MG3, MG5 | Coaxial M240, with their own rate of fire |
| GMW | M203 and its M433 grenade, with 40x53 mm ballistics |
| Smoke | Launcher of the LAV-25 |

- `Andx_FennekLoaderComponent` loads the gun. The game's own reloading needs a gunner with hands on the weapon. Emptied spare magazines stay on board, so that they can be refilled.
- `Andx_FennekGunComponent` on the gun moves belt, cover, bolt, handle and barrel. Every computer does this for itself, from the rounds in the gun and the loading state that the server passes on. The same gun fits both stations: the loader on the turret holds the way of the belt (`m_sBeltPath`). Nothing moves beyond 80 m.
- An ammunition vehicle only hands out items it has in stock, never the magazines of this addon. `build_addon.py` therefore names the matching item of the game for each weapon. There are no 40 mm belts in stock, so the GMW uses the box of the M2.
- `Andx_FennekSightComponent` adds range setting and laser, and shows the picture on a 4:3 screen. For that it hides the round eyepiece in the game's layout for sights and gives it back afterwards.
- **Zoom keys:** the game activates `TurretWeaponMagnificationContext` only for its own turret controllers. `Andx_FennekSightComponent` does it itself while somebody looks through the sight.
- **Free look in the sights:** free look has its own mouse context with a higher priority than the turret's, so the turret does not turn while it is on. The game ends it in the sights of a gunner, but not for a passenger with a connected turret, which is what the commander is. That seat therefore has `ForcedFreeLook 0`, and `Andx_FennekCameraHandler.c` switches free look on in the cabin and off in the sight. It also keeps the sight open while Alt is held, which is both free look and the first half of the zoom keys.
- **Key hints:** `Andx_FennekKeyHints.c` adds zoom, range, laser and camera switch to the game's own list, only while a sight of the Fennek is open.
- **Near targets:** the lens sits beside and below the barrel (`m_fLensRight`, `m_fLensBelow`). Up to 150 m the component measures the distance along the line of sight and turns the lens to the point where the bullet hits. Beyond that the set range counts.
- `HEADS` in `build_addon.py` holds zoom steps, laser range and cameras of both sensor heads. `Andx_FennekZoomFOVInfo` allows steps of any size.
- `Andx_FennekOptionsComponent` holds the two optional functions. Only the server reads the mission header, the vehicle passes the values on to the players. `Andx_FennekSightSwitch` steps over the night sight if it is switched off.
- **Thermal camera:** `Thermal_WhiteHot.emat` (and `Thermal_WhiteHot_Soft.emat` for the older sensor and the reversing camera of the JFST) is a `ThermalImagingEffect`, which the sight sets as effect of the current camera. Without `SimOverrideValues 1` the picture is one even grey. The palette is `Fennek_Thermal_UI`, made by `make_reticle.py`. Bohemia has not finished this effect. `build_addon.py` calculates the angles from the ballistics.

## Model

- Wheel, suspension, door and steering bones use the same names as the sample car: `v_wheel_l01`, `v_suspension_l01`, `v_door_l01`, `v_steering_wheel`.
- The front wheels steer on `v_rotator_l01` and `v_rotator_r01`.
- Seat and get-in points: `driver_idle`, `passengerl_idle`, `passengerr_idle`, `driver_getin`, `passengerl_getin`, `passengerr_getin`.
- **Steering wheel:** `Fennek_Steering_Wheel.siga` reads the game's signal `steering0` (degrees of the front wheels) and turns `v_steering_wheel` half a turn at full lock, as the hands in the crew animations do. Position and tilt of the wheel (20.7 degrees) are fitted to these hands.
- **Crew animations:** `Fennek_crew.asi`, built from `tools/crew_animations.json`, is the list of the BTR-70 with the door clips of the M998. All clips stay in the game. `DOOR_CLIP` in `build_addon.py` holds the entry points and the way each clip covers.
- **Bullets:** the colliders `UTM_FG_*` and `UCX_FG_*` carry `armor_14mm_clamp` (hull, doors, hatches) and `glass_armored_15mm` (windows). The hull mesh has holes at the windows, so each window has a collider of its own.
- Each lamp has its own glowing surface in `Lights`, positioned relative to the vehicle origin.
- Other moving parts: `v_hatch_driver`, `v_hatch_left`, `v_hatch_gunner`, `v_mast_lift`, `v_reel_flap`, `v_sensor_yaw` and `v_sensor_tilt` (in the separate sensor model), `v_mirror_left`, `v_mirror_right`, `v_turret_base`, `v_turret_gun`.
- The mast travels 0.88 m. `Andx_FennekMastAction` moves its signal while the key is held. The animation has no smoothing step: it starts anew with every change, so a mast whose signal changes in every frame would stand still and jump at the end. The gun elevates from -12 to +55 degrees (KMW 1530) or +40 degrees (FLW 200).
- The four weapons share one mounting point (`v_weapon_slot`), so they are interchangeable.
- The reversing camera looks out from `socket_camera_rear`. `Andx_FennekRearCameraComponent` shows its picture on `Screen_Rear`, the right-hand monitor on the dashboard. The lines of the JFST are `Fennek_Width_UI`, calculated by `make_reticle.py` from position and angle of the camera. Change both together. `Screen_Thermal` (commander) and `Screen_Weapon` (gunner) are the two console displays with a fixed picture. For the player at the console `Andx_FennekConsoleScreenComponent` puts a live one in front of it, on a model of its own (`Fennek_Sensor_Screen`, `Fennek_Weapon_Screen`). A render target always fills every surface with the material on the same entity, so it would otherwise appear on the driver's screen as well.
- Mast (`Fennek_Mast`) and sensor (`Fennek_Sensor`, `Fennek_Sensor_BAA2`) are separate models on `v_mast_lift` and `v_sensor_slot`. The Pionier leaves both slots empty and carries `Fennek_PI_Kit` instead.
- The ground sensor has two models, `Fennek_BoSA` and `Fennek_BoSA_Packed`. The script swaps them when the station is picked up.
- **Mirrors:** `Andx_CoreMirrorsComponent` puts a pane (`Mirrors/Fennek_Mirror_...`, made by `model/mirror_panes.py`) in front of each glass and a camera at it, both on the bone of the mirror. A mirror runs only for a local player seated in the vehicle, near the glass and looking its way. It uses the cameras 11 to 14. `MIRRORS` in `build_addon.py` holds direction, field of view, size, pictures per second and range. Four mirrors at 30 pictures and 600 m cost about 40 % of the frame rate, the present settings about 15 % (Workbench, Arland, by day).
- **Exposure of a live picture:** the player's view exposes it once more. `Mirror_View.emat` therefore leaves the light as it is, and `Mirror.emat` has `DisablePrexposure 0`. Otherwise the picture is white by day.
- **Bone numbers** from `GetBoneIndex` can be negative. Only -1 means that there is no such bone.
- Each rear seat has a fixed console. `v_console` marks the commander's (left), `socket_console_commander` the gunner's (right). In the code the left seat is called `Observer`: the name is stored in saved games and stays.
- **Map screen of the commander:** `BWAR_BMSComponent` of the Bundeswehr Mod sits on the vehicle, its screen component on `VehParts/Fennek_BMS_Screen.et`, its four actions on the contexts `bms` and `bms_power`. Seat: `Observer`. The glass is a model of its own, because the component hides the whole entity while the screen is dark. All of it is in `BMS` and `BMS_ACTIONS` in `build_addon.py`. An update of the Bundeswehr Mod that renames these classes breaks the vehicle prefabs.
- Camouflage sits in three slots: `Camouflage` at the vehicle origin, `Camouflage_Door_L` and `Camouflage_Door_R` on the door bones. `Andx_FennekCamouflageComponent` fills them. Only the kind is sent over the network, each machine creates the parts itself. The mesh covers of the windows work the same way in the slot `Window_Covers`. Their mesh is two sheets with different materials: `Window_Mesh` seen from outside, `Window_Mesh_In` seen from the seats.
- Leaves and conifer: prefabs in `VehParts/Foliage` with 230 branches on the hull and 35 to 45 on each door. They only link to plant models of the game. The positions are in `tools/foliage.json`, which a Blender script calculates for each version.
- `Andx_FennekTraverseComponent` keeps the gun out of the sectors where it would hit an open lid. If a lid opens there, the station swings out. The sectors come from collision sweeps of the model in Blender. With closed lids nothing touches.
- The paint sheet holds one area per vehicle side plus plain areas for wheels, weapon station, sensor and hatch lids. The Flecktarn scheme is traced from photos of real vehicles, which all carry the same pattern.

## Systems of the game

`build_addon.py` connects the Fennek to them in `SYSTEMS` and `GAME_ACTIONS`:

- **Sounds:** engine and horn of the Humvee, rain and wheels of the LAV-25 and other wheeled armour.
- **Exhaust smoke:** effect of the LAV-25 at `v_fx_exhaust`. It only starts when a driver starts the engine.
- **AI:** counts as a medium vehicle, so AI soldiers choose their weapons accordingly. The AI driver looks 4 to 6 m ahead instead of 2 to 4 m. With less it moves back and forth on the spot, because its path begins at the seat, which lies on the centre line.
- **Dampening:** `BaseCoverage` of each seat sets how much the cabin muffles sounds from outside. 0.4 as in the BTR-70 and BRDM-2; a seat without it hears the engine as if standing outside.
- **Side:** faction `BWAR` of the Bundeswehr Mod, with its label `FACTION_BWAR` and its crewman as default crew. The camouflage labels `BWAR_CAMO_Flecktarn` and `BWAR_CAMO_Tropentarn` feed that mod's filter in the Game Master. In game modes without this faction the vehicle has no side until someone gets in.
- **Ground and grass:** `Fennek_shadow.et` is the soft shadow under the hull that all vehicles of the game have. `BaseFlattenGrassComponent` presses the grass down while the vehicle moves. A vehicle placed in tall grass has stalks in the cabin until it drives. Bushes and trees are objects of their own and are not affected.
- **Cabin light:** `BOXVOL_Cabin` in the model marks the cabin for the light probe. It has to enclose the floor and the rear wall.
- **Light switches** only work inside `BaseLightManagerComponent`, not in the list with the other actions.
- **Number plate and tactical sign:** `Andx_FennekMarkingsComponent` builds on `Andx_CoreMarkingsComponent` of Andx Core; symbols and paint are its own.
- **Saved games:** `Andx_FennekSerializers.c` stores camouflage, window covers, tape on the number plates, ground sensors that stand outside and their reports. `Car.conf` overrides the file of the same name in the game and adds these entries to the list for all cars. Another mod that overrides the same file may conflict. Read the values in the order in which they were written: the game's format has no names.
- **Conflict:** `BWAR_Vehicles_EntityCatalog.conf` adds the vehicles to the catalogue of the Bundeswehr Mod. `DEPOT` in `tools/build_addon.py` lists the six that depots offer. `Andx_CoreDepotSlot.c` keeps parts without physics out of the game's check for a free parking slot. A scenario needs a `SCR_CampaignFaction` that uses this catalogue; the factions of the Bundeswehr Mod itself are not made for Conflict.

## Multiplayer

- **Server:** the server decides and keeps the values of mast, flap, mirrors and driver's hatch in `Andx_CoreSignalsComponent`; every computer sets its own signals from them. The engine's replicated signals (`AddOrFindMPSignal`) are not used: they take their value from the owner of the vehicle, the driver's computer. Doors and crew hatches follow the state that the game replicates. Carried parts and doors move by timer, because `EOnFrame` is not called on players' computers for vehicles they do not simulate.
- The winch acts on the server and on the driver's computer. It opens the brakes of the vehicle that has to move and closes them afterwards.

## Frame rate

- Live pictures run only for the player who sees them, everyone else sees plain glass or a fixed picture.
- All four mirrors together cost the driver about 15 %. The upper ones draw 25 pictures per second, the lower ones 15.
- The live picture of a console lowered the rate from about 60 to just under 50 for the player sitting there.

## Differences from the real vehicle

- The day sight of the KMW 1530 is a periscope on the real vehicle. In the game it shows its picture on a screen like the other sights.
- The real Fennek has one console with both screens, which slides between the two rear seats. In the game each seat has a fixed one with the half it needs.
- The 1A1 has a reversing camera too, although the real one only came with the 1A2.
- The green night sight and the laser of the KMW 1530 are off by default, because no source mentions them.
- The mirrors show a wider view than flat glass.
- The crew gets in and out with the movements of the game's Humvee, which were not made for the Fennek.
- The branches of the versions with leaves are hazel, hornbeam, willow and fern, those with conifer spruce and pine. The roof is only thinly covered, so that the views stay free.

## Estimates

No reliable public figures were available for these, so they may change:

- Prices in Conflict: 725 lies between the Dingo with weapon station (500) and the Boxer (1200). The Pionier has no sensor and costs as much as the Dingo.
- Engine torque, gear ratios, springs and dampers are estimates.
- Armour is 14 mm steel, windows are 15 mm armoured glass. In the test M855, M80, M61 and .50 ball stayed outside, .50 AP went through, M993 injured the crew.
- Centre of mass and the positions of engine, fuel tank, fuel cap and exhaust are estimates.
- Ground sensors: sources give the 10 km transmission range and what a report contains, but not the detection range or where the sets are stowed. Change `m_fRange` in `Andx_FennekGroundSensorComponent` and `m_iStations` in `Andx_FennekGroundSensorStoreComponent`.
- Winch pull (80 kN), speed (0.4 m/s) and cable length can be changed in `Andx_CoreWinchComponent`.
- Recoil of the guns on the station and the times of the loading animation.
- Zoom steps of sensor and weapon sights, laser range of the sensors.
- Direction and field of view of the mirrors.
- Close-up parts of the outside: shape of the inside of the door hinges, the back of the mirrors, the screws behind the mudflaps, the feet of the handles and aerials, the ribs of the stowage box and the buckles of its straps. The photos do not show them clearly.
