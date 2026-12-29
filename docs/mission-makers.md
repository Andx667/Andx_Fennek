# For mission makers

This page is for people who build missions in the **Arma Reforger Workbench**. Players and Game Masters need nothing from here.

## Place a Fennek

The prefabs are in `Prefabs/Vehicles/Wheeled/Fennek`. Drag one into the world. What each version offers is on the page [Vehicles](vehicles.md).

??? info "Names of all 25 prefabs"

    | Vehicle | Prefab |
    | --- | --- |
    | Fennek 1A1 | `Fennek_1A1.et` |
    | Fennek 1A1 (MG3) | `Fennek_1A1_MG3.et` |
    | Fennek 1A1 (green) | `Fennek_1A1_green.et` |
    | Fennek 1A1 (Tropentarn) | `Fennek_1A1_tropentarn.et` |
    | Fennek 1A1 (winter) | `Fennek_1A1_winter.et` |
    | Fennek 1A1 (camouflage cover) | `Fennek_1A1_cover.et` |
    | Fennek 1A1 (leaves) | `Fennek_1A1_leaves.et` |
    | Fennek 1A1 (conifer) | `Fennek_1A1_conifer.et` |
    | Fennek 1A2 | `Fennek_1A2.et` |
    | Fennek 1A2 (GMW) | `Fennek_1A2_GMW.et` |
    | Fennek 1A2 (MG3) | `Fennek_1A2_MG3.et` |
    | Fennek 1A2 (MG5) | `Fennek_1A2_MG5.et` |
    | Fennek 1A2 (Tropentarn) | `Fennek_1A2_tropentarn.et` |
    | Fennek 1A2 (leaves) | `Fennek_1A2_leaves.et` |
    | Fennek 1A2 (conifer) | `Fennek_1A2_conifer.et` |
    | Fennek JFST | `Fennek_JFST.et` |
    | Fennek JFST (GMW) | `Fennek_JFST_GMW.et` |
    | Fennek JFST (leaves) | `Fennek_JFST_leaves.et` |
    | Fennek JFST (conifer) | `Fennek_JFST_conifer.et` |
    | Fennek Pionier | `Fennek_Pionier.et` |
    | Fennek Pionier (leaves) | `Fennek_Pionier_leaves.et` |
    | Fennek Pionier (conifer) | `Fennek_Pionier_conifer.et` |
    | Fennek Pionier 1A2 | `Fennek_Pionier_1A2.et` |
    | Fennek Pionier 1A2 (leaves) | `Fennek_Pionier_1A2_leaves.et` |
    | Fennek Pionier 1A2 (conifer) | `Fennek_Pionier_1A2_conifer.et` |

    `Fennek_Base` is only the foundation of the others. Do not place it.

## How a Fennek starts

Select the vehicle in the **World Editor** and open the component in its object properties.

| Component | Setting | Effect |
| --- | --- | --- |
| **Andx_FennekMarkingsComponent** | see below | Number plate, tactical sign and paint |
| **Andx_FennekCamouflageComponent** | **Window Covers At Start** | Mesh covers on the windows. They appear when the mission starts, not in the editor |
| **Andx_FennekOptionsComponent** | **Night Vision**, **Rangefinder 1530** | [Night sight and laser](#night-sight-and-laser-of-the-1530) |

For a vehicle that starts with fabric cover, leaves or conifer branches, place the version that already wears them.

## Tactical sign and number plate

![Front of the vehicle with number plate and tactical sign](images/sign.jpg)

All of it is in **Andx_FennekMarkingsComponent**. The vehicle updates at once, front and rear together.

| Setting | Effect | Example |
| --- | --- | --- |
| **Plate Number** | Six digits after `Y-` | `123456` |
| **Plate Taped** | Both plates are covered with olive tape at the start | off |
| **Symbol** | Sign in the frame | `Recon` |
| **Echelon** | Unit size above the frame | `Company` |
| **Left** | Up to 2 characters left of the frame | `4` |
| **Right** | Up to 3 characters right of the frame | `L3` |
| **Dark Sign** | Black instead of white, for light paint | on for Tropentarn and winter |

Letters A-Z and digits work. Any other character leaves an empty space.

### Symbols

![All symbols that can be shown in the frame](images/symbols.png)

`None` removes the sign completely if you also set the echelon to `None` and clear both texts.

`FDGOUltras` is the sign of the FDGO Ultras. The mark on top of it is the unit size `Company`. With both texts empty it looks like the original.

### Echelons

![All unit sizes](images/echelons.png)

!!! tip "One prefab per unit"

    To use the same settings in several missions, create your own prefab that inherits from a Fennek version and set the values there.

## Your own paint

Set **Paint** in **Andx_FennekMarkingsComponent** to your material (`.emat`). **Wheel Paint** gives the rims a paint of their own. The paint texture has one area for each side of the vehicle. Use `Fennek_Paint_Flecktarn_BCR.tif` in the mod as a template.

## Night sight and laser of the 1530

Two functions are off by default, because no source mentions them for the real vehicle:

| Setting | Effect |
| --- | --- |
| **Night Vision** | Sensor and weapon sights get a green night sight as a third camera, also on the console screens |
| **Rangefinder 1530** | The KMW 1530 weapon station gets a laser rangefinder |

![Night sight](images/game-night.jpg)

Use the night sight from dusk on. By day it only shows a bright green.

**For one vehicle:** tick the setting in the component **Andx_FennekOptionsComponent** in the World Editor.

**For all vehicles of a mission:** tick **Fennek Night Vision** or **Fennek Rangefinder 1530** in the mission header, group **Fennek**.

**For a server:** add the values to the mission header in the server configuration:

```json
"missionHeader": {
    "m_bFennekNightVision": true,
    "m_bFennekRangefinder1530": true
}
```

!!! note
    The setting for one vehicle is tested. Mission header and server configuration are not tested yet.

## Conflict

Neither this mod nor the Bundeswehr Mod brings a Conflict scenario with the Bundeswehr as a side. In your own scenario the Fennek appears by itself at **heavy vehicle depots** if your faction

1. is a `SCR_CampaignFaction`, and
2. uses the vehicle catalogue of the Bundeswehr Mod, `Configs/EntityCatalog/BWAR/BWAR_Vehicles_EntityCatalog.conf`.

[Vehicles](vehicles.md) lists the prices. Six vehicles are offered, because a depot of the game has only 20 places and the Bundeswehr Mod fills 14 of them.
