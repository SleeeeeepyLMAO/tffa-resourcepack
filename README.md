# TFFA Resource Pack

Custom animal and food models for the **Throw Food For Animals** Minecraft server (26.3).
The server downloads `tffa_pack.zip` from this repo automatically and players must accept it.

- 176 animals, each with 3 item models: `tffa:<id>_stand`, `tffa:<id>_walk`, `tffa:<id>_sit`.
  The walk model animates its legs on the client with animated textures (4 frames x 3 ticks), so the server does no animation work.
- 54 foods, shown by overriding the vanilla items the game uses for them.

## Rebuilding
```
cd tools
python3 build_all.py      # writes ../pack and ../tffa_pack.zip, prints the sha1
```
`arch.py` has the body archetypes (quadruped, bird, flyer, serpent, lizard, dino, fish, biped, ghost, turtle, crab),
`species.py` the 168 non-Forest animals, `forest.py` the first 8, `foods2.py` all foods.
`blender_preview.py` rebuilds the same boxes in Blender for preview renders.
After a rebuild, point `resource-pack=` in server.properties at the new commit and update `resource-pack-sha1`.
