# Origin

## The model

**The 3D model was made from scratch by an AI**, Claude by Anthropic, working from an extensive collection of reference images of the real vehicle. The AI wrote Python scripts that build the vehicle, its weapon stations and the textures in Blender. The only exceptions are the four guns: they are based on models by other artists, listed below. People set the requirements and reviewed the results.

The Blender scripts are in [`model`](model/README.md). The reference images are not part of this repository; [`model/refs`](model/refs/ATTRIBUTION.md) lists them with their sources.

## Material from others

| Material | Source | License |
| --- | --- | --- |
| Vehicle layout, prefabs and animation files, modified | Bohemia Interactive, [SampleMod_NewCar](https://github.com/BohemiaInteractive/Arma-Reforger-Samples/tree/main/SampleMod_NewCar) | [Arma Public License](https://www.bohemia.net/community/licenses/arma-public-license) |
| MG3, modified | [Mg3 Machine Gun](https://sketchfab.com/3d-models/mg3-machine-gun-50075494a92b4400a18a5217dae822d2) by kingstonlee96 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [note](model/third_party/mg3_kingstonlee96/LICENSE.md) |
| MG5, modified | [low-poly HK MG5](https://sketchfab.com/3d-models/low-poly-hk-mg5-ca249a577a5744b8bc7e16ff063a6e5e) by DU1701 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [note](model/third_party/mg5_DU1701/LICENSE.md) |
| M2, modified | [M2 Browning .50 Cal Machine Gun](https://sketchfab.com/3d-models/m2-browning-50-cal-machine-gun-5006cff7b57249fbb2ac7cc64cb9af72) by haoliu95 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [note](model/third_party/m2_haoliu95/LICENSE.md) |
| GMW, modified | [H&K 40mm Grenade Launcher (low-poly)](https://sketchfab.com/3d-models/hk-40mm-grenade-launcher-low-poly-e17e812355b44412ab92b78fae667ad3) by ScurvyWoof | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [note](model/third_party/gmg_ScurvyWoof/LICENSE.md) |

Weapon functions, ammunition, sounds and effects belong to Arma Reforger. The addon refers to them and contains no files from the game.

The map system on the commander's second screen (scripts, layout and screen material) belongs to the [Bundeswehr Mod](https://reforger.armaplatform.com/workshop/59673B087BFF710C). The addon depends on that mod, refers to these parts and contains none of its files.

## References

Used for shape and equipment only. None of these pictures or texts are in the addon.

- Differences between 1A1 and 1A2: [Tank-Masters](http://tank-masters.de/?page_id=401), [Wikipedia](https://en.wikipedia.org/wiki/KNDS_Fennek)
- JFST and Pionier: [Ulrich's Referenzbilder](https://www.ulrichwrede.de/rundgang-um-fahrzeuge/sp%C3%A4hpanzer/fennek/)
- FLW 200 and guns: Wikimedia Commons, such as [FLW 200 with M2 on a Boxer](https://commons.wikimedia.org/wiki/File:FLW_200_Browning_M2_GTK-Boxer_2023.jpg), [MG3](https://commons.wikimedia.org/wiki/File:BWEHR_Maschinengewehr_MG3.jpg), [MG5](https://commons.wikimedia.org/wiki/File:Heckler_%26_Koch_MG5.jpg), [GMW](https://commons.wikimedia.org/wiki/File:HK_GMW.jpg)
- Sensor on a tripod: [Europäische Sicherheit & Technik](https://esut.de/2024/11/meldungen/54720/neue-beobachtungs-und-aufklaerungsausstattung-baa-iii-fuer-spaehwagen-fennek/)

Values that could not be found are estimates. They are listed in the [technical notes](docs/technical.md#estimates).
