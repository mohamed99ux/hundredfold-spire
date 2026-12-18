# The Hundredfold Spire

An open world fantasy game in Unity HDRP, made by one student developer, and the free tools used to build it.

![Floor 1](images/Floor1_map.jpg)

The game takes place in a tower of a hundred floors. Each floor is its own land. Floor 1 is a 6 x 6 km kingdom with a capital city, towns, farms, four clans and wild lands. The first part, the walled village of Marrow's End and its land (2 x 2 km), can already be walked in Unity.

![Marrow's End in Unity](images/Marrows_End_in_Unity.jpg)

## What is in this repo

All of it is code. The land is generated from these scripts, not modelled by hand.

| Folder | What it does |
|---|---|
| `blender/` | Python for Blender 4.3. Builds every house, room, wall and fence; lays out the village, roads, fields and hedges on the terrain; checks the result for mistakes; exports it all to Unity. |
| `unity/` | C# editor tools and runtime scripts for Unity 6 HDRP. Builds the scene from the exported data, draws plants and grass with GPU instancing, turns rooms on and off by distance, changes light through the day, and takes test photos. |
| `maps/` | Draws the world maps and the minimap from the same game data, so the map always matches the game. |

### Checks that run on every build
- **Rooms:** every cup, candle and chair must stand on something and not go through walls, furniture or doorways. Faults are moved or removed.
- **The map:** no two things may stand inside each other, and nothing may hang in the air.
- **Stairs:** a simulated walk up every staircase looks for blocked heads and missing floors.
- **In Unity:** the character walks the stairs and through every gate on his own, and the frame rate is measured at each test photo.

## How to run
1. `blender/runall.sh` builds the world data and exports it (Blender 4.3 Python, numpy, OpenCV).
2. Copy `unity/` into `Assets/` of a Unity 6 HDRP project, put the exported `Land` folder next to it, then run **Hundredfold Spire > Build Marrow's End Land**.
3. `maps/paint.py` draws the Floor 1 map (needs `cairocffi`).

Paths inside the scripts still point to the author's working folders; change them at the top of each script.

## Status
Early. Floor 1, step 1 (Marrow's End and its land) is built and playable. Next: Highcrown, the capital.

Textures, the character models and the downloaded building models are not included, because they come from other sources with their own licences.

## Licence
MIT
