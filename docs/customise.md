# Paint, cover, signs and options

This page is for mission makers who work in the Arma Reforger Workbench. Players need nothing from here.

## Tactical sign and number plate

![Front of the vehicle with number plate and tactical sign](images/sign.jpg)

1. Place a Fennek in the **World Editor** and select it.
2. In the object properties, open **Andx_FennekMarkingsComponent**.
3. Change the values. The vehicle updates at once, front and rear together.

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

### Echelons

![All unit sizes](images/echelons.png)

!!! tip "One prefab per unit"

    To use the same markings in several missions, create your own prefab that inherits from a Fennek variant and set the values there.

## Paint

The variants cover Flecktarn (green, brown and black), plain green, Tropentarn (the three-colour desert scheme of the Bundeswehr in Afghanistan) and winter (white brushed over the Flecktarn). The fabric cover of the Tropentarn and winter variants has matching colours. To use your own paint, set **Paint** in the same component to your material (`.emat`). **Wheel Paint** gives the rims a paint of their own.

The paint texture has one area for each side of the vehicle. Use `Fennek_Paint_Flecktarn_BCR.tif` in the addon as a template.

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

## Attach camouflage in the game

![Actions for the camouflage at the rear side](images/game-camouflage.jpg)

You can camouflage a Fennek during the game. What it can wear depends on the paint:

| Paint | Fabric cover | Leaves and conifer |
| --- | --- | --- |
| Flecktarn, green | yes | yes |
| Winter | yes, in white | yes |
| Tropentarn | yes, in desert colours | no |

A vehicle wears one kind at a time:

1. Stop the vehicle and get out.
2. Go to the side of the hull, **above a rear wheel**.
3. Choose one of the **Attach** actions and hold the action key for 6 seconds.

**Remove camouflage** at the same place takes it off again. To change the kind, remove the old one first. The paint stays as it is.

Mission makers can set **Start** in the component `Andx_FennekCamouflageComponent`. It must match the parts in the three `Camouflage` slots, so the easiest way is to start from a variant that already wears them.

## Window covers

![Fennek with mesh covers over the windows](images/window-covers.jpg)

Dark mesh covers keep the windows from flashing in the sun. Any Fennek can wear them, also together with camouflage:

1. Stop the vehicle and stand outside, beside the windscreen. Both sides work.
2. Choose **Attach window covers** and hold the action key for four seconds.

The covers go over the windscreen, the side windows and the slits in one step. The crew still sees through them, only a little darker. **Remove window covers** at the same place takes them off again.

Mission makers can tick **Window Covers At Start** in the component `Andx_FennekCamouflageComponent`. The covers appear when the mission starts, not in the editor.

## Tape over the number plates

![Fennek with olive tape over the number plate](images/plate-tape.jpg)

The white plates are easy to see from far away. You can cover them on any Fennek:

1. Stop the vehicle and get out.
2. Go to the **front plate** or to the **rear plate** on the cable reel flap.
3. Choose **Tape over number plate** and hold the action key for five seconds.

This always covers both plates. **Remove tape** at the same places takes it off again.

Mission makers can tick **Plate Taped** in the component `Andx_FennekMarkingsComponent`, so that the vehicle starts with covered plates.

## Camouflage cover

![Fennek with fitted camouflage cover](images/cover.jpg)

The variant **Fennek (camouflage cover)** wears a fitted fabric cover. Windows, lights and hatches stay free, and the doors still open.

## Leaves and conifer

![Fennek with cut branches of leafy trees](images/game-leaves.jpg)

![Fennek with cut branches of spruce and pine](images/game-conifer.jpg)

Every version also comes as a variant covered in cut branches:

- **(leaves)**: hazel, hornbeam, willow and fern on Flecktarn
- **(conifer)**: spruce and pine on green paint

Windows, lights, plates, hatches and the views of sensor and weapon stay free. For that reason the roof is only thinly covered. The branches on the doors move with them, and all of them disappear when the vehicle is destroyed.

!!! note "For looks only"

    The branches do not make it harder for AI soldiers to spot the vehicle.
