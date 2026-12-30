# Andx' Fennek (Andx_Fennek)

Arma Reforger mod: the Bundeswehr's Fennek reconnaissance vehicle in 25 variants. Everything is made by scripts: Blender scripts build the model, a Python generator writes the prefabs. This file holds the working rules and what was learned, also as a starting point for the next vehicle.

- **Prefix**: `Andx_Fennek`. Own project of Andx, not a TTT release
- **Hard dependency**: Bundeswehr Mod (BWmod, `59673B087BFF710C`) for faction, crew and map screen. Refer to its files, never copy them. The BWmod team agreed on 2026-12-26: naming them is optional, the licence of this addon is free to choose
- **Andx Core** (`FF96AC6B3F21D326`, `../Andx_Core`): scripts shared with the other vehicle mods, called `Andx_Core...`. Change them there, and test the other mods as well. It has to be on the Workshop before a version of this mod that uses it is published
- **Docs**: `docs/technical.md` (how the vehicle works), `model/README.md` (model pipeline), `CONTRIBUTING.md` (folders, test commands), `docs/known-limits.md` (what is untested)
- **Two working copies**: `../Andx_Fennek` stays on `main`, releases are uploaded from there. Work happens in `../fennek_dev`, a git worktree of the same repository
- **Never tested**: several players at once, a bad connection, consoles, the options in mission header and server configuration

## Goals (Andx, for all of their mods)

- Highest possible quality in textures, models and features, without forgetting user experience and actual playability.
- Where feasible, choose the server authoritative solution: the server decides and simulates, clients send inputs and show the result.

## Rules

1. **Never edit generated files.** Prefabs, `.emat`, animations and `.meta` come from `tools/build_addon.py`. Change the generator and run it.
2. **Keep IDs stable.** `guid()` hashes a fixed seed (`TTT_Fennek:`, keep it despite the rename) and the path. Renaming a path changes its ID, so don't rename after the first Workshop release.
3. **The model scripts exist once**, in `model/`, and run there; `model/export` stays out of git. The old folder `../fennek` only holds reference photos (`refs`) and outdated copies: never copy anything back from it. Keep the line endings (some files are CRLF).
4. **Reuse the game by reference**: sounds, effects, ammunition, detail textures, plants, crew poses. Copy no files from the game or other mods. Reference photos are never published.
5. **Use real names and real differences.** Flecktarn, not NATO; Tropentarn, not desert; no branches on Tropentarn. Look up what each version really carries. Mark every guess in `docs/technical.md` under Estimates.
6. **Say what was tested and how.** "Compiles" is not "works in the game", and Workbench is not a server.
7. Commit, push, merge or publish only when asked. Every release is a GitHub release first, then the same commit goes on the Workshop under the same version number (see Releases in `CONTRIBUTING.md`). Work on a branch, one topic per pull request. The guide goes online only through the workflow `docs.yml`, started by hand.
8. A change players notice also needs `docs/` and the texts in `workshop/`, all in English only.

## Workflow

| Changed | Run |
| --- | --- |
| Scripts | restart Workbench, `tools/workbench.py validate` |
| Prefabs, materials | `tools/build_addon.py`, restart Workbench, `tools/workbench.py import .emat .et` |
| Textures only | the `make_*.py` script, `tools/sync_assets.py`, `tools/build_addon.py`, `import .edds` |
| Model | `model/build_all.sh` or `rebuild.sh`, `sync_assets.py`, `build_addon.py`, `import .edds .emat .xob .et .conf` |

- On this machine game and tools are on E:. Set `REFORGER_TOOLS` (`E:\SteamLibrary\steamapps\common\Arma Reforger Tools`), or `workbench.py start` fails with "file not found".
- Close Workbench before baking (8 GB of graphics memory, the bakes hang) and before running the generator (it locks files).
- An import rewrites every `.meta`. Afterwards close Workbench, run `git restore -- '*.meta'`, then `build_addon.py` again, and check `git status`. Changes to `.meta` files that are not committed yet come back only if the generator writes them.
- Wait for the export to finish before syncing. Check that `export/manifest.json` is new.
- Run `make_palette_texture.py` after every export: a new plain colour shifts all the others.
- Only stop the Workbench you started (its command line contains `Andx_Fennek_workbench.ini`). Never close the user's.

## Finding out how the game does it

Look at a comparable vehicle of the game before building anything. Most hard problems here were a setting every game vehicle has and nothing reports as missing.

- Class members: `api_search` of enfusion-mcp. Its `game_read` and `asset_search` came back empty here.
- Game files: read the `data*.pak` files directly with a small Python script (`FORM`/`PAC1`, `FILE` chunk with the file tree, zlib). Extract to a scratch folder only.
- Names and scale of bones, seats and points follow Bohemia's sample `SampleMod_NewCar`.
- Don't call something impossible after a short look. Thermal imaging was written off that way and does work.

## Engine facts

**Axes and model**
- Game: x right, y up, z forward. Blender: x right, y forward, z up. `manifest.json` positions are in Blender order. Prefab `angles X Y Z` have the opposite sign of the usual matrices for pitch and roll.
- An offset with a `PivotID` counts from that bone, not from the ground.
- Colliders: `UCX_`, `UBX_`, `UTM_` with a `usage` property. `BOXVOL_Cabin` must enclose floor, rear wall and hatch undersides, or they get the blue light of the sky.
- Every `_FG_` collider needs a real armour material: `metal_1mm` lets rifle rounds through both sides. Windows need colliders of their own. The engine silently drops thin `UCX_` shapes, so use `UTM_` there and check with the `trace` and `shoot` tool commands.
- The two farthest LODs need their cabin materials assigned as well, or the cabin takes camouflage colours at a distance.
- For scale: the body has 190,000 triangles at LOD 0, then 104,000, 32,000, 16,000 and 6,000; a wheel 27,000 and then 9,000.
- The close-up parts (`model/fennek_closeup.py`) exist only in LOD 0. Measured on a graphics card with 4 GB, ten 1A1 of 1.3.0 against ten new ones in turns, flat test world: from about 10 m 0.7 to 0.8 ms more per frame (70 to 66 fps), at 25 and 70 m no difference. For some seconds the rate sometimes halves, with either model: repeat the rounds and look at the course, not at one value. Graphics memory was not compared.
- The glowing disc of the headlamp (`Lamp_White`) is translucent, or it hides the bowl behind it while the lamp is off.
- The tool command `user` brings a new soldier: the one before drops what they carried.

**Materials**
- Normal maps are DirectX style (green points down). Opacity is read from the red channel, so alpha needs its own `_A` texture.
- `MatPBRMulti` with baked sheets for hull, other outside parts and cabin in the second UV set brought the surfaces up to the level of the game. The MCR overlay multiplies strongly: stay close to 0.5.
- The dust layer turns black parts and glass brown: give them a material without it.
- See-through surfaces in front of each other need `SortBias`; `ZWrite` did not help.
- Leave see-through panels (signs) out of bakes, and open every lid before baking what is behind it.

**Vehicle**
- The engine brings two default axles with fixed IDs (`AXLE_IDS`). Reuse these IDs: with others the empty default axles remain and stop the simulation ("Tyre - configuration is missing!").
- Easy to miss: `BaseCoverage` per seat (dampens outside noise, 0.3 to 0.4 in the game's armoured vehicles), the `ShadowAO` slot, `BaseFlattenGrassComponent`. `ClutterOccluder` does nothing on vehicles.
- `MaxFuel` alone spawns a nearly empty tank: set `m_fInitialFuelTankState` too.
- The steering wheel does not turn by itself: drive its bone with the signal `steering0` (degrees).
- Crew clips can be mixed from several vehicles with an own `.asi` (class `AnimSetInstanceResourceClass`). The entry point must fit the clip's way: check with picture sequences and a new soldier each time, because one whose vehicle was deleted keeps sitting.
- A render target camera needs the HDR exposure effect, or its picture is far too dark.
- An own sight must activate `TurretWeaponMagnificationContext` itself, or the zoom keys do nothing. Test functions through the input action, not only by calling the script. Simulated key presses and mouse movements do not reach the game in the Workbench, and setting an action by hand skips the priority of the contexts. So also look at which contexts are active (`connect`).
- Free look (Alt, or `ForcedFreeLook` of a seat) takes the mouse from a turret and closes its sight. A passenger with a connected turret needs free look switched off in the sight by script.
- An action inherited from the game keeps its GUID (`"{60DA85DB5FFC6E4F}"` for pushing). With a new GUID it becomes a second action without a name. Search the output of `look` for `''`.
- An AI driver's path begins at the seat. With the game's look-ahead of 2 to 4 m it rocked back and forth; 4 to 6 m works.
- Take the engine sound from a vehicle with a similar rev range and engine position.
- When the vehicle is destroyed only the hull is swapped. Attached parts must hide themselves (`Andx_CorePartComponent`), and actions must check for a wreck.
- Thick vests reach through the backrest: the rear crew sits 12 cm ahead of the seat points (`REAR_SEAT` in `tools/build_addon.py`), and turning out moves them that much less (`Seat_Left`, `Seat_Gunner`).

**Actions**
- Inside a vehicle an action is only found if the line of sight enters its sphere from outside. Keep the radius smaller than the distance to the eye.
- Use the action IDs of the game's seat configs, or name, icon and duration are lost.
- A held action runs about 30 times per second. Send steps to the server, not every frame.
- Vehicles carry an `InventoryItemComponent` too: test for `Vehicle` first.

**Sights and screens**
- A render target fills every surface with that material on the same entity: each live screen needs its own small model.
- Thermal picture: `ThermalImagingEffect` with `SimOverrideValues 1`, otherwise it is one even grey. People and engines have no heat in the game; adding it is Bohemia's job.
- The layout of the sight is shared with other weapons: give back everything you hide.

**Weapons**
- The game's reloading needs hands on the gun; a remote station needs its own loader (`Andx_FennekLoaderComponent`).
- An ammunition vehicle only hands out items it has in stock, never magazines of the mod.
- The engine refuses replicated grenades in automatic weapons.
- The guns are built apart from the vehicle: `model/build_guns.sh`, a minute for all four. They are models by other artists (CC BY 4.0, `model/third_party`): name them wherever the mod is published.
- Belts run through `belt_path()` in `model/fennek_guns.py`, one way per station. The model lies in the pose of the FLW 200, `Andx_FennekGunComponent` puts it on the way of the 1530. Muzzle points come from the manifest, so change only the model.
- The loader empties the gun as soon as it starts. Whatever shows the ammunition has to keep the old belt until it is taken out.

**Multiplayer (tested on a local dedicated server with one client, 2026-12-27)**
- The server decides. Replicate the state (`RplProp`), not the parts: each machine creates attached parts itself, and late joiners get the same result.
- Saved games: a `ScriptedComponentSerializer` per component, entered in an override of `Car.conf`. Read values in the order they were written. Another mod overriding that file may conflict.
- Test everything that moves or acts on a server with a client: Workbench is both at once and hides the faults. Packed addon, start files and test helper: `../fennek_testserver` (never publish the helper `FN_NetTest`).
- Clients never get `EOnFrame` or `EOnFixedFrame` for vehicles they do not simulate. Move visible things with `CallLater(Tick, 0, true, owner)` and remove it in `OnDelete`. Turrets are the exception that works: the gunner's computer owns the turret.
- The server keeps simulating a vehicle that a client drives and corrects the client. Forces and brakes must work on both: `IsOwner() || Replication.IsServer()`.
- The game brakes a car that stands still, also with a driver. `GetPersistentHandBrake` is what the driver has set.
- Do not use replicated signals (`AddOrFindMPSignal`). They take their value from the owner of the vehicle: while a player sits at the wheel (turret: at the gun), the server's changes are lost, without an error message. A signal registered only at its first use also loses the first change. Keep values in `Andx_CoreSignalsComponent.Set(vehicle, signal, value, pace)`, server only.
- `animation(..., secs)`: for a part whose signal changes in every frame use 0. The smoother starts again with every change, the part stands still and jumps at the end. Measure the bone, not the signal: both looked right at the end.

**Game Master**
- Vehicles appear through a registry added to `EditorModeEdit.et` (override with the game's own ID). A faction catalogue entry with editor data lists them a second time.
- Conflict: entries in `BWAR_Vehicles_EntityCatalog.conf` with spawner data only (`DEPOT`). Heavy depots take `TRAIT_ARMOR`, light ones cars and trucks; each has 20 places for all mods. Price: `m_EntityBudgetCost` under the game's ID `{5EDC86E4AF8908B6}`, a new ID counts as props. `Andx_CoreDepotSlot.c`: the game's check of a parking slot otherwise raises a slow script error for every part without physics.

## Testing in Workbench

`tools/workbench.py tool <command>` drives the running game through `Andx_FennekNetApi.c`. `model/session_helpers/game_pictures.py` shows how to stage scenes and takes all pictures.

- **Restart instead of reloading.** Workbench crashes when scripts are reloaded or a world is opened again after playing. New prefabs and new test commands also need a restart.
- `validate` can report success while the test commands are broken. If they answer "Undefined API func", read the console log.
- Give a placed vehicle 2 to 3 seconds to settle. It floats until something wakes its physics (`fill`, `drive`). Several "failures" were only this.
- The world only moves near the camera and stands still while no soldier is controlled and the Game Master is closed.
- `drive` keeps holding brakes and engine: don't use it in tests of AI drivers or the engine switch.
- Move the test soldier away before blowing something up, and use a fresh one if they died.
- A soldier facing away or an untouched texture right after loading (chrome look) is not a bug of the mod.
- Saved games need a world with `SCR_PersistenceSystem`: add it with a temporary `ChimeraSystemsConfig.conf` and remove that afterwards. Don't test with JSON: it hides a wrong reading order and `DeserializeSpawn` crashes. Use `PersistenceSystem.Save` and `RequestSpawn` (collection "Vehicle").
- Test the real key press as well as the command, and look at the picture. Check every variant after a change to shared parts.
- `place` puts a vehicle into the world as in a mission, `pick` takes it over in the game. Never save a world after `place`.
- Every vehicle at a spot flattens the grass for the next one: test grass in the cabin on a fresh spot after a restart.

## Starting the next vehicle

1. **Check first:** no such mod on the Workshop, not planned by the BWmod team, enough reference pictures from all sides, inside and with open doors. List every picture with its source and licence from day one.
2. **Decide early,** because it was reworked later here: final mod name, prefix and camouflage names, variants and what each really carries, crew roles per seat, BWmod as a dependency.
3. **Own project:** new addon GUID, prefix and `guid()` seed. Never reuse those of the Fennek.
4. **Get it driving early.** Rough model with the right bones, then into Workbench: axles, seats, doors, collision. Only then details, interior and weapons.
5. **Plan surfaces before detailing:** second UV set, one sheet outside, one for the cabin. This was retrofitted here and meant renewing every picture.
6. **Take pictures in the game,** not in Blender: rendered ones had to be replaced.
7. **Play with several people on a server early.** For the Fennek a local server with one client already found four faults that Workbench had hidden.

What can be carried over:

| Part | Where |
| --- | --- |
| Generator helpers (`guid`, `meta`, `emat`, `surface`, `context`, `light`, `door`, `axle`) and link check | `tools/build_addon.py`; one long file, split helpers from vehicle data when reusing it |
| Workbench control and import | `tools/workbench.py`, `Andx_FennekNetApi.c` |
| Export, baking, textures, camouflage pattern, checks for collisions of moving parts | `model/` |
| FLW 200, MG3, MG5, M2, GMW with sight, loader and moving parts | `Turret`, `Weapons`, `Andx_FennekSightComponent`, `Andx_FennekLoaderComponent`, `Andx_FennekGunComponent`; the guns are CC BY 4.0 |
| Plates, tactical signs, tape, camouflage, winch, reversing camera, convoy marker | components in `Scripts/Game/Fennek` |

These scripts have the Fennek's names, bones and sizes built in. Two mods with the same class names clash, so rename them in a copy; with a third vehicle a shared base mod would be worth considering.

- **Protected car (Eagle):** close to the Fennek. Most of the table applies, without mast, tripod and ground sensors.
- **Truck:** done as `Andx_KAT1`. More than two axles, cargo bed, supplies, cabins and trailer: see `../Andx_KAT1/CLAUDE.md`.
