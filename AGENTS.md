# JamStudio

Work solo. No delegation, background agents or nested AI calls. Keep replies and logs short. Read STATUS.md and check Git status before changes. No game project, code, assets or design before January 1, 2027 at midnight Central. Wait for the user's direction to begin.

## Prototype loop

- Make one small, playable change at a time. Wait for feedback before expanding scope. Leave new gameplay features and major art decisions to the user.
- Prefer native UE 5.9 systems for physics, rendering, lighting, movement, animation and procedural generation. Use established tools and libraries when helpful. Keep code concise, modular and efficient. Avoid speculative abstractions and premature optimization.
- Run the smallest useful test. Launch heavy applications only when needed. Avoid repeated screenshots and unnecessary full builds. Stop after two failed fixes and explain the blocker.
- Briefly update STATUS.md on completion. Record AI tools and third-party assets in CREDITS.md. Report verified results and untested work separately. After each major change, verify it, commit the relevant files and push to GitHub (origin/main). The user has authorized these pushes.

## Tools and safety

- Keep changes inside this workspace. Preserve hand edits. Ask before deleting work, installing dependencies, changing global settings, using paid services or publishing.
- Use python studio.py editor with a single project. Keep Unreal MCP on loopback. Before changing Unreal content, use live Unreal MCP to match the editor's project path to this repository's .uproject. Pause editor writes if unverifiable. Use editor tools for binary assets. Never patch them as text.
- Inspect the current level and logs. Use Play In Editor for focused checks. Stop play and check for unsaved work before requesting a normal shutdown of an editor you launched. Never infer live behavior from files.
- Keep original .blend files in Art, reusable Python in Tools, exports in Exports and review images in Review. Run blender --background --factory-startup --python-exit-code 1 --python Tools/script.py or load a specific source file in place of factory startup. Inspect renders when useful.
