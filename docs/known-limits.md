# Known limits

The functions were tested in the Arma Reforger Workbench and on a local dedicated server with one connected player, who joined after the vehicles were in use. This list will change with every version.

## Not tested

- Several players at the same time, and a bad connection
- Firing the smoke launchers, the map screen, refuelling and rearming on a server
- A whole match of Conflict: only ordering the vehicles at a depot was tested
- Consoles (Xbox, PlayStation)
- The settings for night sight and laser through mission header or server configuration
- Balance of armour and damage

## Missing

| Feature | Reason |
| --- | --- |
| Driver standing in the hatch | The game has no movement for a driver who looks out |
| Finding the Fennek with the search box of the Game Master | Needs a translation table |
| Warm people and engines in the thermal picture | The game does not give them any heat of their own yet, and its thermal effect is unfinished. A game update can change the picture |
| Loose camouflage net | Maybe later |
| Jammer, satellite antenna and infrared lights of the 1A2 | Models only, without a function |
| Antennas, intercom box and cable reel of the JFST; stowage box and tray of the Pionier | Models only, without a function |
| Laser designation for guided weapons by the JFST | Not built. The sensor gives distance and map grid, which you can pass on by radio |

## By design

- You cannot fire from the hatches.
- The mirrors show a wider view than flat glass, and only 400 m (upper) or 100 m (lower) far. The upper ones draw 25 pictures per second, the lower ones 15. This keeps the frame rate up.
- The crew gets in and out with the movements of the game's Humvee. They were not made for the Fennek, so an arm or the backpack can briefly pass through the door frame.
- The commander's map screen shows map markers and drawings, but does not track friendly units. The Bundeswehr Mod does not offer that yet.
- Bushes that the vehicle stands in can reach into the cabin. Tall grass does so only where the vehicle was placed, until it drives off: moving flattens the grass.
- The sensor on the tripod works up to 40 m from the vehicle.
- A saved game keeps camouflage, window covers, tape on the number plates and ground sensors. A sensor on the tripod is back on the mast after loading.
- There is no Conflict scenario with this mod. Heavy vehicle depots offer the Fennek in scenarios in which the Bundeswehr is a side ([prices](getting-started.md#order-one-in-conflict)).
- The ground sensors do not tell friend from foe and cannot be destroyed.
- Each rear seat has a fixed console of its own. The real vehicle has one that slides between the seats.
- The 1A1, 1A2 and JFST have different sensors, as the real ones do. The green night sight and the laser of the KMW 1530 are off by default, see [options](customise.md#night-sight-and-laser-of-the-1530).
- The 1A1 has a reversing camera too, although the real one only came with the 1A2.

## Estimated values

No reliable public figures were available for these, so they may change:

- zoom steps of sensor and weapon sights, laser range of the sensors
- gear ratios, engine torque and suspension
- direction and field of view of the mirrors
- thickness of armour (14 mm steel) and windows (15 mm armoured glass)
- pull, speed and cable length of the winch
- detection range of the ground sensors (150 m) and their number per vehicle (two)

## Report a problem

Open an [issue on GitHub](https://github.com/Andx667/Andx_Fennek/issues) with what you did, what happened and whether you played alone or on a server.
