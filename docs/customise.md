# Paint, cover and signs

This page is for mission makers who work in the Arma Reforger Workbench. Players need nothing from here.

## Tactical sign and number plate

![Front of the vehicle with number plate and tactical sign](images/sign.jpg)

1. Place a Fennek in the **World Editor** and select it.
2. In the object properties, open **TTT_FennekMarkingsComponent**.
3. Change the values. The vehicle updates at once, front and rear together.

| Setting | Effect | Example |
| --- | --- | --- |
| **Plate Number** | Six digits after `Y-` | `123456` |
| **Symbol** | Sign in the frame | `Recon` |
| **Echelon** | Unit size above the frame | `Company` |
| **Left** | Up to 2 characters left of the frame | `4` |
| **Right** | Up to 3 characters right of the frame | `L3` |
| **Dark Sign** | Black instead of white, for light paint | on for sand |

Letters A-Z and digits work. Any other character leaves an empty space.

### Symbols

![All symbols that can be shown in the frame](images/symbols.png)

`None` removes the sign completely if you also set the echelon to `None` and clear both texts.

### Echelons

![All unit sizes](images/echelons.png)

!!! tip "One prefab per unit"

    To use the same markings in several missions, create your own prefab that inherits from a Fennek variant and set the values there.

## Paint

The variants cover NATO camouflage, green, sand and winter. To use your own paint, set **Paint** in the same component to your material (`.emat`).

The paint texture has one area for each side of the vehicle. Use `Fennek_Paint_NATO_BCR.tif` in the addon as a template.

## Camouflage cover

![Fennek with fitted camouflage cover](images/cover.jpg)

The variant **Fennek (camouflage cover)** wears a fitted fabric cover. Windows, lights and hatches stay free, and the doors still open.
