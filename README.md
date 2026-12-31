# Andx' Fennek

Bundeswehr Fennek reconnaissance vehicle for Arma Reforger, by the [Andx](https://github.com/Andx667).

![Fennek](workshop/preview.jpg)

| Version | Weapon station | Role |
| --- | --- | --- |
| 1A1 | KMW 1530 | Reconnaissance |
| 1A2 | FLW 200 | Reconnaissance, with bow guard and jammer |
| JFST | KMW 1530 | Fire support |
| Pionier | KMW 1530 or FLW 200 | Engineers |

All have a crew of three, a winch, smoke launchers, a reversing camera, four paint schemes and changeable plates and signs. All but the Pionier carry a sensor mast; the sensor also works on a tripod.

**Get it:** [Workshop page](https://modiscover.eu/mod/1C5C9F3FEE5F81AF), or search for it in the Workshop of the game.

**Requires** the [Bundeswehr Mod](https://reforger.armaplatform.com/workshop/59673B087BFF710C) (about 4 GB) and Andx Core, the shared base of our vehicle mods. The commander's map screen is its battle management system.

**Status:** works in Workbench and on a local dedicated server with one player. Not tested with several players. See the [known limits](docs/known-limits.md).

## Quick start

1. Install Arma Reforger and Arma Reforger Tools. Subscribe to the Bundeswehr Mod in the game's Workshop. Put the repository `Andx_Core` next to this one.
2. In the Workbench launcher, add the existing projects `Andx_Core/addon/addon.gproj` and `addon.gproj`, then open the second.
3. Run `python tools/workbench.py import` to build the resources.
4. Place a prefab from `Prefabs/Vehicles/Wheeled/Fennek`, or pick the Fennek in the Game Master.

## More

- [User guide](https://andx667.github.io/Andx_Fennek/): all vehicles, and separate parts for players, Game Masters and mission makers
- [Contributing](CONTRIBUTING.md): tools, folders and rules
- [Origin](ORIGIN.md): how the model was made by an AI, and its sources
- [Technical notes](docs/technical.md): bones, weapons, components

## License

[Arma Public License](LICENSE): non-commercial use in Arma games only, with attribution.

Exception: the four guns are based on models by kingstonlee96, DU1701, haoliu95 and ScurvyWoof and stay under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), see [Origin](ORIGIN.md#material-from-others).

A fan project, not affiliated with or endorsed by Bohemia Interactive, KNDS or the Bundeswehr.
