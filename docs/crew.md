# Crew and hatches

## Seats

| Seat | Position | Door |
| --- | --- | --- |
| Driver | Front, in the middle | Left |
| Commander (sensor, except Pionier) | Rear left | Left |
| Gunner (weapon station) | Rear right | Right |

## Protection

Hull, doors, hatches and windows stop fire from rifles and 7.62 mm machine guns, including .50 calibre ball rounds. Armour-piercing .50 calibre rounds go through, and so do modern armour-piercing 7.62 mm rounds (M993). An open door or hatch protects nobody.

![Left door open, with seats and console visible](images/doors.jpg)

## Driver

![Driver's view with instruments and reversing camera screen](images/driver.jpg)

- **Right screen:** live picture of the reversing camera. It switches on when you reverse and stays on for four seconds afterwards.
- **Left panel:** [winch](winch.md) controls on the left, light switch on the right.
- **Right of the instruments:** hazard lights (red button) and engine (rocker switch below).
- **Selector box, to the right of the screen:** handbrake.

    Look at a switch to use it. The usual keys work as well. Only the driver can use lights, handbrake, engine and convoy marker.
- **Convoy marker:** use **Switch convoy marker on** to light the white cross at the rear, so the next vehicle can follow you in the dark. The switch is at the lower left of the dashboard, marked with a white cross.

![Reversing camera picture on the right screen](images/game-driver.jpg)

The JFST has a **thermal reversing camera** that also works in the dark. Two lines show the width of the vehicle, with marks 3, 5 and 10 m behind the camera. They are exact on level ground.

![Thermal picture of the JFST's reversing camera with the two lines](images/game-reverse-jfst.jpg)

## Mirrors

All four side mirrors show a **live picture**. The upper ones look back along the vehicle, the lower ones show the ground beside it. Fold a mirror in and its pictures switch off.

Only a player inside sees the live picture, and only in mirrors in front of them. Everyone else sees plain glass, which saves computing power. In our test all four together cost the driver about 15 % of the frame rate.

## Consoles

![The commander's console with sensor screen, camera panel and joystick](images/console.jpg)

Each rear seat has its own console:

- **Commander** (left): sensor screen, camera panel and joystick. Raise and lower the sensor mast to any height here (not in the Pionier, which has no sensor).
- **Gunner** (right): screen of the weapon sight, keypad and control handle. To aim, look through the sight.

The screens show a **live picture** of the sensor or the weapon station, with the camera and zoom you last used in the sight. On the commander's screen you can watch the view change while the mast rises.

Only the player at the console sees the live picture. Everyone else sees a fixed one, which saves computing power. The live picture costs that player some frames per second: in our test the rate fell from about 60 to just under 50.

### Map screen of the commander

![The commander's map screen beside the sensor console](images/console-map.jpg)

The commander has a second screen to the right of the sensor console. It shows the battle management system **LOST** of the Bundeswehr Mod: a map with your own position, the map markers and the drawings of your side.

1. Look at the red key below the screen and choose **LOST: Switch On**. The system takes a few seconds to start.
2. Look at the screen itself for the other actions:

| Action | Effect |
| --- | --- |
| **Open LOST** | Opens the map in full size, with markers, drawing and measuring tools |
| **LOST Zoom** | Hold the action key and turn the mouse wheel |
| **LOST: Follow Own Position** | Keeps the vehicle in the centre, or lets the map stand still |

Only the commander can use the screen and see its picture. It does not show friendly vehicles by itself, only what somebody has marked on the map.

### Ground sensor reports

Both consoles let you read the reports of the [ground sensors](ground-sensors.md).

![The gunner's console with weapon screen, keypad and handle](images/console-gunner.jpg)

The real Fennek has one console with both screens, which slides between the two seats. In the game the commander aims the sensor and the gunner the weapon, so each seat has the half it needs.

## Hatches

![All three hatches open](images/hatches.jpg)

The driver, the commander and the gunner have a hatch each. Commander and gunner can stand up in theirs. You can look around, but not fire.

| Key (default) | Effect |
| --- | --- |
| Hold ++z++ or ++ctrl++ + mouse wheel up | Look out of the hatch. The lid opens by itself |
| Hold ++z++ or ++ctrl++ + mouse wheel down | Sit down again |

The lid stays open when you sit down. Close it with the action **Close**, or leave the vehicle: then it closes by itself.

![View from the commander's hatch](images/game-hatch.jpg)

!!! warning "Keep hatches closed while the weapon station turns"

    Open lids stand in the way of the weapon. It stops in front of them and cannot turn all the way round.

!!! note "Driver"

    The driver's hatch opens, but the driver cannot stand up in it. The game has no movement for this.
