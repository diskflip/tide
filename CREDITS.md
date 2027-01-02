# Tools and assets

Record each AI tool and what it contributed. For third-party work, include the author, source URL, license, changes, and required attribution.

- 2026-12-31 — OpenAI Codex audited local tools, updated workspace instructions and configuration, and adjusted the setup check. No game content.

- 2027-01-01 — OpenAI Codex implemented TIDE's controller, configuration, shaders, texture processing and level through Unreal MCP.
- Moon data from [CGI Moon Kit](https://svs.gsfc.nasa.gov/4720/), NASA Goddard Scientific Visualization Studio, Ernie Wright (USRA), LRO LROC and LOLA teams. NASA public-use imagery under [NASA media guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/). Tools/fields.py converts lroc_color_16bit_srgb_4k.tif and ldem_16_uint.tif into packed grayscale and slope channels. TIDE supplies the lighting and coloration.
- UE 5.9 BasicShapes Cube and Sphere from Epic Games, used under the [Unreal Engine EULA](https://www.unrealengine.com/eula/unreal) with custom materials and scale.

- 2027-01-01 — OpenAI Codex implemented the coastal shelf, tidal controller, mouse correction, materials, wind spectrum and in-editor verification via Unreal MCP. No music or effects added.
- Epic Games [Water plugin](https://dev.epicgames.com/documentation/en-us/unreal-engine/water-system-in-unreal-engine), UE 5.9, [Unreal Engine EULA](https://www.unrealengine.com/eula/unreal). The ocean samples the unmodified T_WaterFlow_01_Foam_Tiled texture for foam.
- 2027-01-01 — OpenAI Codex added the tidal bore profile, layered spray, procedural mist texture and replay shortcut. Verified through Unreal MCP.
- 2027-01-01 — OpenAI Codex replaced the breaking surge with a continuous swell, updated its light transmission and verified the 60-second cycle through Unreal MCP.
- 2027-01-01 — OpenAI Codex implemented the shared travelling wave field, local ripple simulation, Chaos buoyancy and water shading. Temporary PIE checks used the existing Epic cube.
- 2027-01-01 — OpenAI Codex increased wave scale, refined the water field and shading, and added moving sunlight occlusion to the shelf.
- 2027-01-01 — OpenAI Codex created the fortress geometry in Blender (Art/Keep.blend), materials, gate and dry chamber integration, with Unreal MCP for placement and verification.
- Poly Haven [Stone Block Wall](https://polyhaven.com/a/stone_block_wall) by Amal Kumar and [Cobblestone Floor 001](https://polyhaven.com/a/cobblestone_floor_001) by Rob Tuytel, [CC0](https://polyhaven.com/license). Used 2K color and DirectX normal maps with custom tiling, tint and roughness.
- 2027-01-01 — OpenAI Codex created the upper fortress, barracks, watchman and gear in Blender (Art/Watch.blend), animated port silhouettes, runoff and departure logic. Original warning synthesized offline using CMU Flite's Scottish English AWB voice bundled with UE 5.9, with pitch, filtering and echoes applied in FFmpeg. No music.
- 2027-01-01 — OpenAI Codex modeled the original arming sword and trestle in Blender (Art/Sword.blend), authored UE materials and implemented first-person pickup. Table uses Rob Tuytel's [Rough Wood](https://polyhaven.com/a/rough_wood) under [CC0](https://polyhaven.com/license), with tinted 2K albedo and DirectX normal maps.
- 2027-01-01 — OpenAI Codex implemented the grip and diagonal cut animation, temporary equip notice and steel material refinements using existing project assets.
- 2027-01-01 — OpenAI Codex revised the resting guard and animated the sword along a fixed cutting plane with a separate low recovery.
- 2027-01-01 — OpenAI Codex corrected the guard tilt and authored the new grip and blade animation in C++.
- 2027-01-01 — OpenAI Codex retimed the sword swing and added a small camera response on follow-through.
- 2027-01-01 — OpenAI Codex implemented the single retreat and modeled the Moon Stag from the user's concept image in Blender, including the coat, antlers, fittings and stone. Imported through Unreal MCP with existing TIDE materials and new stag materials. No external models or textures added.
- 2027-01-01 — OpenAI Codex modeled six bare trees and the upper keep in Blender, implemented the instanced woodland and shelf relief, and placed and tested them via Unreal MCP. Tree materials reuse Rob Tuytel's CC0 Rough Wood listed above with bark tint, grain and a wet tidemark. Castle reuses the existing TIDE masonry and metal materials.
- 2027-01-01 — OpenAI Codex shaped the headlands, tidal inlets and walking ridge, revised tree placement, authored rock strata using TIDE's existing silt texture and corrected collision caching. Tested through Unreal MCP.
- 2027-01-01 — OpenAI Codex modeled the stone crossing in Blender, placed its lighting and authored a procedural star field, meteors and full moon shading using the existing NASA regolith data and TIDE materials. Verified through Unreal MCP.
- 2027-01-01 — OpenAI Codex extended the wave field, redressed the woodland, built kelp, shell and shingle meshes in Blender and authored salt and algae staining on the crossing with the existing Poly Haven materials and TIDE silt. Verified through Unreal MCP.
- 2027-01-01 — OpenAI Codex expanded the procedural mountain terrain, adjusted the moon, stars and lighting, and removed the bridge and its decorations from Planet. No new third-party assets.
- 2027-01-01 — OpenAI Codex adjusted the field of view and first-person blade offset using native Unreal camera settings.
- 2027-01-02 — OpenAI Codex built the standing start, guardroom and water gate using Blender and Unreal MCP. Poly Haven CC0 textures (2K diffuse, DirectX normal and roughness): [Old Stone Wall 02](https://polyhaven.com/a/old_stone_wall_02) by Charlotte Baglioni, [Rock Face 03](https://polyhaven.com/a/rock_face_03) by Dario Barresi and Rico Cilliers, [Rusty Metal 03](https://polyhaven.com/a/rusty_metal_03) by Amal Kumar.
- 2027-01-02 — OpenAI Codex modeled the outer wards, water stair and gate hardware in Blender, authored wet surfaces and shader-driven drips, and placed them through Unreal MCP. Reuses the credited Poly Haven scans and TIDE silt.
- 2027-01-02 — OpenAI Codex modeled the yew bow, string and fletched arrows in Blender and implemented the draw, flight and surface responses in Unreal C++. Reuses existing materials and the oak trestle.
- 2027-01-02 — OpenAI Codex modeled the two archery gloves and laced vambrace in Blender and animated the draw, release and nocking in Unreal C++. [Brown Leather](https://polyhaven.com/a/brown_leather) by Rob Tuytel, Poly Haven CC0 (2K albedo, DirectX normal and roughness). Grip reference from [Archery 360](https://archery360.com/2026/05/19/form-deep-dive-grip-pressure/).
