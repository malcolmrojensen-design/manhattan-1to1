# Manhattan 1:1 in Minecraft

**All of Manhattan at 1 block = 1 meter, built by Claude Opus 5.6 from one prompt. 37 minutes from the prompt to a playable world in the saves folder.**

![Manhattan from the harbor](images/island.jpg)

| | |
|---|---|
| ![Central Park](images/central-park.jpg) | ![Midtown](images/midtown.jpg) |
| ![Night](images/night.jpg) | ![Brooklyn Bridge](images/brooklyn-bridge.jpg) |

[Map of the whole world](images/map.jpg)

The images are renders made from the world's blocks with a custom voxel renderer. They are not in-game screenshots: the clouds, sunlight, water reflections and lit windows come from the renderer.

## The prompt

Translated from Swedish:

> can you make a singleplayer world that is 1:1 of either chicago or nyc, whichever you think would be cooler, a 1:1 copy of one of them, a big challenge but i'd like it to be roughly 1:1 scale

## Numbers

- 7,680 × 25,088 blocks, about 107 km² of it land
- About 92,000 buildings, including the parts of Brooklyn, Queens and the Bronx next to Manhattan
- About 174,000 trees, 78,000 vehicles and 64,000 street lamps
- One World Trade Center reaches y = 606, so the world uses a custom height of y 16 to 639
- 1.8 GB on disk, generated in about 2 minutes on 2 CPU cores

## Build it

You need Linux or WSL with `g++`, `zlib1g-dev`, `xz-utils` and `python3` with `numpy`.

```bash
bash build.sh
```

Copy the `Manhattan 1-1` folder to `.minecraft/saves` and open it in **Minecraft Java 26.3**. The game will probably warn about experimental settings because of the custom world height. The world has been loaded and checked with the game's own 26.3 code. Newer versions are untested.

You start in Times Square, in creative mode with mobs off.

| Place | Command |
|---|---|
| Times Square | `/tp -504 77 -885` |
| Empire State Building, top | `/tp 0 495 0` |
| One World Trade Center, spire | `/tp -129 607 4567` |
| Brooklyn Bridge | `/tp 1445 112 4569` |
| Central Park | `/tp -277 82 -3091` |
| Statue of Liberty | `/tp -1165 68 8110` |

## What is real and what is not

- **Real:** streets, blocks, building footprints and heights come from open city data. Most Manhattan buildings also have the right roof shape.
- **Generated:** facades, colors, signs, vehicles and most trees are made up by the code from each building's age and type. Buildings have floors but no furniture.
- **Approximated by hand:** some newer towers, the Statue of Liberty, and the towers and cables of the big bridges.
- **Simpler:** the parts of Brooklyn, Queens and the Bronx use data from around 2015.
- **Missing:** New Jersey is water, and the subway has entrances but no tunnels. A few stray road pieces from the map data are left in the water.
- **Rotated:** the map is turned about 29° so the avenues run straight. North in the game is uptown.

## How it works

1. `pipeline/` turns the city data into height, building and surface maps with one cell per square meter. The result is in `data/`, so you don't have to run this step. The scripts are published as they were used, and need the source datasets to run.
2. `src/gen.cpp` turns the maps into blocks and writes Minecraft region files directly.
3. `src/mkworld.py` writes the level files, and `datapack/` raises the world height.
4. `render/` makes the images. It reads textures from your own copy of the game, which is not included.

## Data and credits

- Building footprints: [NYC Open Data](https://data.cityofnewyork.us/City-Government/Building-Footprints/5zhs-2jue), via [manhattan-3d](https://github.com/anchitjaincfa/manhattan-3d)
- 3D building shapes: NYC 3D Building Model (CityGML) and the TUM semantic city model, via [nyc-buildings](https://github.com/rolyatmax/nyc-buildings)
- Streets, parks and water: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), via [fogleman/Manhattan](https://github.com/fogleman/Manhattan)

The files in `data/` contain data derived from OpenStreetMap and are available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). The code is under the MIT License.

Not an official Minecraft product. Not approved by or associated with Mojang or Microsoft.
