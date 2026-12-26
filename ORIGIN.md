# Origin

## The model

**The 3D model was made from scratch by an AI**, Claude by Anthropic, working from an extensive collection of reference images of the real vehicle. The AI wrote Python scripts that build the vehicle, its weapons and its textures in Blender. No existing 3D model was used or converted. People set the requirements and reviewed the results.

The Blender scripts are in [`model`](model/HANDOVER.md). The reference images are not part of this repository; [`model/refs`](model/refs/ATTRIBUTION.md) lists them with their sources.

## Material from others

| Material | Source | License |
| --- | --- | --- |
| Vehicle layout, prefabs and animation files, modified | Bohemia Interactive, [SampleMod_NewCar](https://github.com/BohemiaInteractive/Arma-Reforger-Samples/tree/main/SampleMod_NewCar) | [Arma Public License](https://www.bohemia.net/community/licenses/arma-public-license) |
| Landscape in the renderings | Poly Haven, [Ehingen Hillside](https://polyhaven.com/a/ehingen_hillside) and [Grass Path 2](https://polyhaven.com/a/grass_path_2) | CC0 |

Weapon functions, ammunition, sounds and effects belong to Arma Reforger. The addon refers to them and contains no files from the game.

The map system on the commander's second screen (scripts, layout and screen material) belongs to the [Bundeswehr Mod](https://reforger.armaplatform.com/workshop/59673B087BFF710C). The addon depends on that mod, refers to these parts and contains none of its files.

## References

Used for shape and equipment only. None of these pictures or texts are in the addon.

- Differences between 1A1 and 1A2: [Tank-Masters](http://tank-masters.de/?page_id=401), [Wikipedia](https://en.wikipedia.org/wiki/KNDS_Fennek)
- JFST and Pionier: [Ulrich's Referenzbilder](https://www.ulrichwrede.de/rundgang-um-fahrzeuge/sp%C3%A4hpanzer/fennek/)
- FLW 200 and guns: Wikimedia Commons, such as [FLW 200 with M2 on a Boxer](https://commons.wikimedia.org/wiki/File:FLW_200_Browning_M2_GTK-Boxer_2023.jpg), [MG3](https://commons.wikimedia.org/wiki/File:BWEHR_Maschinengewehr_MG3.jpg), [MG5](https://commons.wikimedia.org/wiki/File:Heckler_%26_Koch_MG5.jpg), [GMW](https://commons.wikimedia.org/wiki/File:HK_GMW.jpg)
- Sensor on a tripod: [Europäische Sicherheit & Technik](https://esut.de/2024/11/meldungen/54720/neue-beobachtungs-und-aufklaerungsausstattung-baa-iii-fuer-spaehwagen-fennek/)

Values that could not be found are estimates. They are listed in the [technical notes](docs/technical.md#estimates).
