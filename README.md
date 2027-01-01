# JamStudio on CachyOS

One local Codex session, one Unreal editor and Blender on demand. The workspace contains tooling only. There is no game, engine binary or AI login in this ZIP. For the January jam, save project creation, game-specific prompts, design documents, code and assets until January 1, 2027 at midnight Central.

## 1. Prepare the tools

Download the official Unreal Engine **5.9.x Linux installed build ZIP** from [Epic](https://www.unrealengine.com/en-US/linux) into ~/Downloads. Sign in with your Epic account. Leave the ZIP intact. The engine and its caches need substantial disk space.

Run these commands in your terminal. They work in Fish and Bash. The package command uses current installed repository databases. If your system is out of date, complete your normal CachyOS update first. Avoid refreshing package databases without a full upgrade.

```sh
sudo pacman -S --needed git python unzip blender openai-codex
mkdir -p ~/Projects
unzip -n ~/Downloads/JamStudio.zip -d ~/Projects
cd ~/Projects/JamStudio
python studio.py check
codex login
```

Use an empty destination the first time. If ~/Projects/JamStudio already exists, extract the kit to a fresh parent folder instead. Inspect studio.py, AGENTS.md and .codex/config.toml before trusting the folder. The check initializes local Git, creates work folders, runs Codex's version command and tests Blender Python without saving a scene. Use the ChatGPT sign-in option. If already signed in, verify with `codex login status` instead.

## 2. Install Unreal locally

From ~/Projects/JamStudio run the following after Epic's download finishes.

```sh
python studio.py extract
python studio.py editor
```

Confirm the archive is the one you downloaded from Epic before typing yes. If detection fails, append the absolute path of the ZIP to the extract command. You can drag it into the terminal after typing the command and a space. The script checks available space and unpacks under ~/Engines/UE_5.9. It declines to replace an existing engine. Keep extra room for shader and build caches. To use another installation, skip extraction and run `env UE_ROOT=/absolute/path/to/UE_5.9 python studio.py editor`. The chosen directory should contain Engine.

If the editor fails to start, run `nvidia-smi` and check the last lines printed by Unreal. Epic tests specific Linux distributions. CachyOS can differ from its documented environment. If the monitor goes blank during initial shader setup, check the log before starting a second editor.

## 3. Connect one project

Once the jam opens, choose Games → Blank → Blueprint without Starter Content. Set the location to ~/Projects/JamStudio using the folder picker. Name the project Game or choose another short name. Unreal should create a folder one level below JamStudio. Verify the .uproject is there.

Open Edit → Plugins, enable Unreal MCP and All Toolsets, then restart the editor. In Edit → Editor Preferences → Agentic Workflows → Model Context Protocol verify the server is running at http://127.0.0.1:8000/mcp. If the port is taken, use another free loopback port in both the editor and .codex/config.toml. Keep only the intended project open. Local processes can call this unauthenticated server. Never expose it to the network. Quit the editor when done. The Codex shell sandbox does not restrict what the editor itself can do.

In a second terminal run the following while the editor stays open.

```sh
cd ~/Projects/JamStudio
codex
```

Trust only this workspace after reviewing it. Use /model to verify Astra is available on your account, /status to inspect usage, and /mcp to confirm unreal is connected. If the server is missing, check /debug-config for trusted project settings, then restart Codex after the editor starts. If Astra isn't available, pick an available model in /model and change or remove the model line in .codex/config.toml to persist that choice. The setup uses the external CLI. No second agent in Unreal Assistant is needed.

### Read-only test

> Use the unreal MCP connection to report the open project path and current level. Use Blender in background mode to print bpy.app.version_string. Report each result or failure in one line. Do not change or save anything.

Check the path against the .uproject. File inspection alone cannot verify a live connection. Blender runs on demand from the command line, so it will not appear in /mcp. The agent can operate on saved .blend files, export meshes and inspect renders. Save any hand edits first. The agent cannot see unsaved changes in an open Blender window.

### First checkpoint

Once the empty project opens correctly, save and close it. Inspect Git status before committing. If Git requests a name and email, set them locally for this repository. Keep dated history throughout development. Git history on this disk is not an off-device backup.

```sh
git status --short
git add .gitignore .codex/config.toml AGENTS.md README.md STATUS.md CREDITS.md studio.py Game/Game.uproject Game/Config Game/Content
git diff --cached --stat
git commit -m "Record clean Unreal project and local tooling"
```

Use the paths you created. If Game/Content is empty or absent, omit it. Review the staged list before the commit. Include new source, art and exports as needed in later commits.

## 4. Test the browser build early

Unreal's Wasm target is experimental. Before producing substantial content, check that your Linux distribution of Unreal includes the Wasm platform and web libraries. The release guide specifies Emscripten 6.0.10. These optional commands install it in a separate directory if you do not already have a compatible SDK. Run each command only after the previous one succeeds.

```sh
mkdir -p ~/Tools
git clone https://github.com/emscripten-core/emsdk.git ~/Tools/emsdk-ue59
cd ~/Tools/emsdk-ue59
./emsdk install 6.0.10
./emsdk activate 6.0.10
cd ~/Projects/JamStudio
python studio.py editor
```

Close the editor before relaunching it. The launcher sets WASM_EMSDK_ROOT for that process if the SDK is present and the variable is unset. Check Platforms → Wasm for SDK status. Try Package Project into Builds, then test with Local Browser and test the packaged export on the intended host. If the target is absent, verify engine web libraries before troubleshooting Emscripten. A source build with Wasm support or access to a Windows packaging machine may be needed. A Linux-only executable is ineligible. Keep the jam ZIP at or below 512 MiB and check itch.io's separate browser limits.

## Daily use

In one terminal run `cd ~/Projects/JamStudio` then `python studio.py editor`. In a second terminal change to that folder and run `codex`. The launcher opens the one project it finds. Keep instructions short, check /status and start fresh sessions from STATUS.md. Medium effort and disabling agent delegation reduce unnecessary work. They do not impose a hard token cap.

## References

- [Unreal MCP settings and limitations](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor)
- [Epic's Linux build instructions](https://dev.epicgames.com/documentation/unreal-engine/linux-development-quickstart-for-unreal-engine)
- [UE 5.9 web build notes](https://github.com/UnrealEngine/UnrealEngine/blob/release/Engine/Platforms/Wasm/Docs/GettingStarted.md)
- [Blender Python background jobs](https://docs.blender.org/api/main/info_tips_and_tricks.html)
- [Codex project MCP](https://learn.chatgpt.com/docs/extend/mcp)
- [Official competition rules](https://joinaigamejam.com/#/rules)
