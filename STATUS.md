# TIDE • January 1, 2027

Milestone 1 • Planet is the default map. Run `python studio.py play` for Linux Vulkan or `python studio.py editor` to edit. For a fresh checkout build first from the workspace root with `~/Engines/UE_5.9/Engine/Build/BatchFiles/Linux/Build.sh TIDEEditor Linux Development -Project="$PWD/TIDE/TIDE.uproject"`.

- Tune movement and view in TIDE/Config/DefaultGame.ini and the moon in MI_OrbitalSky. Tools contains shader source copies and texture generation.
- Verified Linux build, project reopen, PIE spawn, walking, strafing, sprint, jump, crouch, look input and rendered composition. Corrected mouse gain and pitch after PIE. Standalone Vulkan launched with a 600-frame opening sample. No sustained gameplay benchmark or packaging test.
- Editor MCP verified on loopback. Standalone reported port 8000 unavailable after editor shutdown. Play does not require MCP.
