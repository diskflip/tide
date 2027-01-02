# TIDE • January 1, 2027

Gate watch • Run `python studio.py play` for 1080p Vulkan or `python studio.py editor` for editing. Planet builds the shelf and ocean at play start. For a fresh checkout build with `~/Engines/UE_5.9/Engine/Build/BatchFiles/Linux/Build.sh TIDEEditor Linux Development -Project="$PWD/TIDE/TIDE.uproject"`.

- Top row 1 high (8s), 2 retreat (10s), 3 low (90s), 4 return (20s). Tune ATidalBasin and player settings in TIDE/Config/DefaultGame.ini. Moon controls in MI_OrbitalSky.
- Verified Linux build, PIE phase shortcuts, wet basin traversal, pitch response, underwater transition and rendered high tide and crest. Standalone Vulkan launched. No sustained benchmark or packaging check.
- Travelling swell. 5 replays the approach from the shelf at an angle. The crest target is 360 m. Review/Approach.png shows the latest PIE capture. Sand unchanged.
- ATidalBasin exposes WaterHeight, WaterVelocity, WakeHeight and RegisterHull to Blueprints. Register a simulating rigid body with its world-sized box half extents in cm. The broad sea is prescribed, with approximate currents and a 72 m local ripple simulation.
- Previously verified at the 88 m setting with a temporary 1 m, 480 kg PIE cube. It floated, produced ripples and moved shoreward. Peak sampled immersion lag was about 7 m in the compressed approach. No swimming, arbitrary hull solver or flow around fixed obstacles.
- Verified the larger swell, surface shading, moving shadow and submersion in PIE. Recheck buoyancy at the new scale before adding objects. No damage logic.
- Start seated by the barracks window. Move to rise. Collect the lamp and kit by proximity. The gate seals automatically after departure until the next retreat. Use 3 to walk down to the basin, 4 for the return. Key 5 moves you away from the castle.
- Verified accelerated full cycles inside and outside in PIE, dry chamber, moving window waterline, gate clearance and two-way stair traversal. See Review/{Chamber,Waterline,Keep}.png. Window scattering and interior light are approximations. The ocean masks the room without solving flow around walls.
- Gate watch build passed. In PIE verified automatic kit pickup, attached lantern, dry interior, gate opening and sealing after departure, and runoff (Review/GateWatch.png). High water +45 m covers the new crown. Moon diameter 79°. Creatures are animated window silhouettes. The watchman and his dialogue have been removed from play.
- Arming sword on the oak table by the starting bench. Aim and press E within 2.05 m. Rebuilt Linux module and verified seated and standing pickup, off-target rejection and first-person display in PIE after reopening. No hands, inventory or combat. Review/SwordTable.png and Review/Equipped.png. UE Texture Editor crashed once on shutdown after saving. Reopened successfully using TIDE_MCP_PORT=8017 python studio.py editor.
- E equips with a fading 2.45 s notice. Left-click after drawing performs a 1.02 s diagonal cut. Verified Linux build, notice, revised grip, swing and return to idle in PIE. Verified offscreen windup, fast cut, camera dip and return to original aim in PIE. See Review/SwordGuard.png. Animation only, no hit detection, damage or hands.

- Git checkpoint on main includes the playable tide, keep, equipment and approved sword swing. Generated engine files, Builds and Review stay local.

## Moon Stag
- The tide now retreats once and holds low with surface motion. Keys 4 and 5 still trigger a manual return. Linux build passed. PIE still measured low water at 148 game seconds.
- The white stag stands about 335 m from the gate, slightly right, roughly 290 m tall including antlers. Static pose only. Hunting, moonstone collection and shield restoration remain future work.
- Verified gate rise, three planted hoof contacts and the view outside in PIE (Review/MoonStag.png). Unreal reported some nearly zero mesh tangents and bi-normals. Close-up shading and performance still need review.

## Drowned woodland
- Planet now builds six oak, ash and willow variants as instanced trees around the keep, with a winding opening and sculpted sandbanks. Simple trunk collision only. Art/Woodland.blend and Art/HighKeep.blend are the sources.
- Upper gate towers and a square donjon raise the crown to about 119 m above the sill. High water now starts at +90 m to cover it. Retreat still holds low. The stag clearing and gate foundations retain their original ground heights.
- Linux build passed. PIE verified 1,005 tree instances after reopening, a sample trunk trace, retreat, gate rise, preserved stag footing and smooth bank shading. See Review/Woodland.png and Review/HighKeep.png. Full traversal, manual swell at +90 m and sustained performance untested.

## Gate vista
- A walking ridge descends between tidal channels and layered headlands. The forest thins around the sightline and steep banks (810 instances). Review/Headlands.png shows the landing view.
- Fixed stale Chaos collision by keying the shelf cook to its actual geometry. Linux build passed. Verified relief traces and walked from the landing to 201 m out in accelerated PIE. Re-seated the stag and verified all three planted hooves. Outer cliffs, full traversal and manual return untested.

## Moonlit crossing
- The stag is hidden in game with collision off. The low route skirts the last pier on the right. The new high route climbs a twelve-span crossing to the left and meets the low route near the clearing. The bridge is static and uses complex collision.
- Full moon at 55° apparent diameter and 31° elevation, a luminous star field and one brief meteor per 14-second window. See Review/{Moonrise,Crossing,ShootingStar}.png.
- Linux build passed. In accelerated PIE, walked both routes from the landing past 250 m and verified the stag is hidden, the full moon and a meteor. Night return tide, performance and packaging untested.

## Repeated inundation
- The moon grew and turned a once-dry inhabited valley into tidal ground. Moonstones protect the castle. This is story context, shield gameplay remains future work.
- Offshore grid extends to 6.86 km with 6 m samples through the inner 1.8 km. At low tide the swell builds over 90 seconds about 5 km from the keep. The full crest and high water behind it are reserved for manual return.
- Verified Linux build and PIE. 5,266 trees with four detail levels, 543 shell and weed deposits, kelp on the crossing and steps. See Review/Drowned.png and Review/FloodWood.png. The ocean material emitted temporary missing-input warnings during regeneration, then recompiled and rendered in PIE. Manual return, full traversal after densification and sustained performance remain untested.

## Highlands
- Bridge and lanterns removed from Planet. Dimmer, sparser stars, more ambient light, moon elevation 23°. New mountain ranges, clefts and passes extend over roughly 5 × 4.7 km including tidal areas. Review/Highlands.png shows the gate view. No new wildlife species.
- Linux build passed. Verified the corrected climb from 380 to 475 m in PIE. Outer routes sampled only, full traversal and performance untested.
- World FOV 96° → 120°, blade FOV held at 96° with grip shifted 3 cm right. Linux build passed. Verified both FOVs and idle position with a temporary PIE equip. Swing not retested.

## Water gate • 2027-01-02
- Standing start, low vaulted departure chamber, new gate and bracing, scanned stone and iron, taller upper keep. Preserved sword, cobbles, tide and 120° view. Rear steps are scenery and the crown now rises above high water.
- Verified in Planet PIE on Linux: equipped sword, tide lifted gate, walked through to landing, inspected exterior after extending tower supports. Review/Lock.png and Review/PosternFinal.png. Full castle perimeter and performance untested.

## Seaward ward • 2027-01-02
- Wider asymmetrical fortress, off-axis keep, narrower water stair and outer ironwork. Wet masonry and bark. Removed strip streams from Planet. SM_Eaves has 424 gravity-timed bead sources and secondary splashes using baked surface distances at the near towers and gallery. No fluid solve or wake injection.
- Planet PIE verified standing start, walk through the opening onto stairs, closure and exterior views (Review/WaterExit.png, Review/Curtain.png). Checked changing drops in the first pass. Distant walls, performance and full perimeter traversal untested.

## Archery • 2027-01-02
- Look left at the second trestle and press E for bow and arrows. Hold left mouse to draw, release to loose, Q swaps owned weapons. Unlimited test arrows, 120 s cleanup. Swept point flight, gravity, drag, timber penetration and hard-surface rebounds.
- Linux build passed. Planet PIE verified pickup, full draw, table and instanced oak embedding, stone rebound and settling, sword pickup and Q. Final grip/nock and launch offset built but not rechecked in play after MCP failed to bind 8038. Stopped after two console recovery attempts. Use a fresh loopback MCP port next launch. Water drag, shaft collisions and retrieval are not implemented.

## First-person archery • 2027-01-02
- New fitted gloves, bracers, ash arrow finish and poses for raising, drawing, releasing and nocking. Hands and forearms move independently, fingers use fixed grip poses. Bow uses a shorter camera near plane while equipped. Projectile physics and sword animation unchanged.
- Linux build and Planet PIE passed. Checked ready and full draw, shot into table, automatic nock, sword pickup and Q visibility. Review/LongbowRest.png and Review/LongbowDraw.png. Earlier material editing crash resolved by authoring distinct archer materials. Editor open on loopback 8047. No packaged build check.

## Bare-arm archery • 2027-01-02
- Fitted adult female MakeHuman arms and hands with no gloves or bracers. Corrected inward normals and forearm reach, preserved finger bone lengths. New stave, leather wrap and horn tips replace the banded bow in hand and on the table. Low carry keeps center clear. Release solves a low arc to reachable stationary surfaces along the camera ray, with normal gravity and drag after launch.
- Linux build and Planet PIE passed. Checked pickup, carry, partial and full draw, release and renocking. At 25 m, full draw embedded on center horizontally, 3.7 mm low at the buried point. No persistent test props. Fingers are posed meshes, not individually animated. Moving targets and extreme angles untested. Review/BowFinal.png and Review/BowDisplay.png. Editor loopback 8051.

### January 2 • Bow framing
- Lowered the elbow, softened skin detail and moved the upper limb right of center. Hold fire to nock (0.36 s) and draw (0.79 s). Earlier release cancels during nocking.
- Linux build and Planet PIE checked pickup, lift, full draw, tap cancellation, firing and recovery. Review/Engage.png and Review/Sight.png. Fixed finger poses remain. No new accuracy or impact checks. Editor loopback 8052.

### January 2 • Draw strength and forearm
- Sculpted the wrist and forearm and assigned M_ArcherDermis to both hands. Linux build and Planet PIE passed. Reviewed Review/ArcherFinal.png. Fingers retain fixed poses.
- Speed follows visible string travel from 4 to 37 m/s with a fixed 18 m full-draw zero. Level PIE shots measured 6.08, 20.55 and 36.92 m/s near launch. Half draw fell 2.68 m below aim at 18 m, full draw 3 cm. Airborne test, impacts not retested. Editor loopback 8053, PIE stopped and no dirty packages.

### January 2 • Tracks beyond the gate
- Nine giant cloven hoofprints in M_Shelf lead from 26 m out toward the hidden stag clearing. Reuse Tools/hart_tracks.py in verified Planet to update HartTracks.hlsl. Surface shading only, no change to collision or water. No pickup or reveal.
- Checked low tide in Planet PIE from landing and foot of steps (Review/HartLanding.png and Review/HartStep.png). First print clears the steps. Full route readability untested.

### January 2 • Stranded fish
- 50 fish in pockets along the first 192 m of the gate route. Local water height and 60 m visibility range control exposure. Silverling, CopperBream and ReefPike use mackerel, sea bream and trout markings respectively. Each flexes through a spline with independent pauses, contraction, hop and rebound. Fixed ground anchors, no collision, swimming or damage.
- Linux build and Planet PIE passed. Checked all three appearances, tail movement, low tide near the steps and high tide hiding every fish. Review/Shoal.png and Review/RedBream.png. Editor loopback 8056. Full route and performance untested.

### January 2 • Gate woodland
- Nine Nanite oak, ash and willow meshes with forked roots, fine branches, broken crowns and scanned bark. Larger mature trees close to the castle. Added a younger stand and raised banks along the first 210 m, preserving the walking line and distant clearings. Rebuild via Tools/woodland.py and Tools/place_woodland.py.
- Linux build passed. Reopened Planet and verified Nanite and one trunk collision hull per mesh. Counted 566 stems in the first 200 m by 200 m ahead of the gate. Walked 201 m along the low route in accelerated PIE. See Review/DrownedForest.png and Review/OakBank.png. No sustained frame-time or outer forest test. Editor loopback 8057.
