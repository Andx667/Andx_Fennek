# Contributing

Bug reports, corrections from people who know the real vehicle, and pull requests are welcome.

## Reporting a problem

Name the version (for example 1A2 with MG5), what you did, what happened, and whether it was Workbench, single player or a server. A screenshot helps. Check the [known limits](docs/known-limits.md) first.

## Making a change

1. Set up the project as described in the [README](README.md#quick-start).
2. Work on a branch and keep each pull request to one topic.
3. **Do not edit generated files.** `tools/build_addon.py` overwrites materials, prefabs, animations and import settings. Change the script instead.
4. Test in Workbench: `python tools/workbench.py import` must finish without errors, then drive and fire the version you changed.
5. Update the guide in `docs` if players will notice the change.

The scripts that build the model in Blender are in [`model`](model/README.md). For changes to the shape of the vehicle, open an issue first.

Only contribute work you made yourself or may pass on. List material from others in [ORIGIN.md](ORIGIN.md). Contributions are published under the [Arma Public License](LICENSE). Do not add files from the game or from other mods.

## Tools

All need only Python 3.9 or newer, except `sync_assets.py`, which also needs Pillow.

| Script | Purpose |
| --- | --- |
| `tools/sync_assets.py` | Copies newly exported models and textures into the addon |
| `tools/build_addon.py` | Writes import settings, materials, animations and prefabs, then checks every link. IDs stay the same on each run |
| `tools/foliage.json` | No script: positions of the branches, written by `model/place_foliage.py` |
| `tools/workbench.py` | Starts Workbench, imports everything, checks the scripts and shows log errors. Looks for the Bundeswehr Mod in the game's `addons` folder; set `REFORGER_MODS` if yours is elsewhere |

## Folders

| Folder | Content |
| --- | --- |
| `Assets/Vehicles/Wheeled/Fennek` | Body model; `Turret`, `Weapons`, `Sensor`, `Winch`, `VehParts/Wheels`, `Lights`, `Cover` and `Dst` (wreck) hold the other models |
| `Assets/Vehicles/Wheeled/Fennek/Data` | Materials and textures: the paint schemes (Flecktarn, green, Tropentarn, winter); `Signs` holds one material per character and symbol |
| `Prefabs/Vehicles/Wheeled/Fennek` | Vehicle, turret, weapon and part prefabs |
| `Configs/Editor/PlaceableEntities` | List of vehicles for the Game Master |
| `Prefabs/Editor/Modes` | Adds this list to the game's edit mode (override) |
| `workshop` | Texts and pictures for the Workshop page |
| `UI/Textures/EditorPreviews` | Game Master preview images |
| `Scripts/Game/Fennek` | Actions for hatches, mast, mirrors, console and flap; signs; sensor tripod; winch; gun sectors; convoy marker. `Andx_FennekSignTable.c` is generated |

## Test commands

While Workbench runs, `tools/workbench.py tool <command>` controls it. `Scripts/WorkbenchGame/Fennek/Andx_FennekNetApi.c` lists all commands. The most useful ones:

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

## User guide

```
pip install zensical==0.1.8
zensical serve
```

The workflow "User guide" publishes it on GitHub Pages. It only runs when started by hand.

## Releases

A GitHub release is mandatory and comes first. The Workshop then gets the same release.

1. Put the version and its changes at the top of `workshop/changelog.txt`, merge into `main` and push.
2. Create the GitHub release on that commit: tag `v1.2.3`, title `1.2.3`, text from the changelog.
3. Check out the tag in the folder the release is uploaded from. Run `python tools/workbench.py start`, then `python tools/workbench.py import`. Opening the project is not enough: git holds no built models and textures, and Workbench publishes an empty mod without a warning.
4. Run `python tools/workbench.py check`. Go on only if it says `ready to publish`.
5. Publish on the Workshop under the same version number, with the texts from `workshop/`. As soon as Workbench has made the package, `python tools/workbench.py check package` compares its size with the models and textures.
6. Compare version and size on the Workshop page with the GitHub release and with the size from step 4. A page that shows only a few MB is an empty mod. If the upload failed, repeat it from the same tag. If something had to change, make a new version.
