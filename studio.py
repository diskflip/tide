"""Local checks and Unreal launcher. No pip packages, downloads or root access."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tomllib
import zipfile

ROOT = Path(__file__).resolve().parent
HOME = Path.home()
UE = HOME / "Engines" / "UE_5.9"
BIN = Path("Engine/Binaries/Linux/UnrealEditor")
os.chdir(ROOT)

def stop(message):
    raise SystemExit(message)

def check():
    for tool in ("git", "codex", "blender", "unzip"):
        if not shutil.which(tool):
            stop(f"Missing {tool}. See README.md for the package list.")
    cfg = tomllib.loads((ROOT / ".codex/config.toml").read_text())
    print("Local settings:", cfg["model"], cfg["model_reasoning_effort"],
          "| Unreal:", cfg["mcp_servers"]["unreal"]["url"])
    if not (ROOT / ".git").exists():
        subprocess.run(["git", "init", "-q", "-b", "main"], check=True)
    for folder in ("Art", "Tools", "Exports", "Review", "Builds"):
        (ROOT / folder).mkdir(exist_ok=True)
    subprocess.run(["codex", "--version"], check=True)
    test = "import bpy; print('BLENDER_OK', bpy.app.version_string, bpy.context.scene.name)"
    subprocess.run(["blender", "--background", "--factory-startup", "--disable-autoexec",
                    "--python-exit-code", "1", "--python-expr", test], check=True)
    print("Workspace:", ROOT, "| free space under home:", shutil.disk_usage(HOME).free // 2**30, "GiB")
    print("Local check passed. Sign in with codex login. Check the live Unreal connection separately with /mcp.")

def get_editor():
    base = Path(os.environ.get("UE_ROOT", str(UE))).expanduser().resolve()
    options = [p for p in [base / BIN, *base.glob("*/" + str(BIN))] if p.is_file()]
    if len(options) != 1:
        stop(f"Expected one Linux editor under {base}. See README.md for extraction and UE_ROOT.")
    editor = options[0]
    if not os.access(editor, os.X_OK):
        stop(f"Editor lacks execute permission. Check permissions on {editor} and the filesystem mount.")
    return editor

def extract():
    if UE.exists() or UE.is_symlink():
        stop(f"Leaving existing {UE} alone. Use python studio.py editor if already extracted.")
    if len(sys.argv) == 3:
        archives = [Path(sys.argv[2]).expanduser().resolve()]
    else:
        archives = [p for p in (HOME / "Downloads").glob("*.zip")
                    if "5.9" in p.name and "linux" in p.name.lower() and "unreal" in p.name.lower()]
    if len(archives) != 1:
        stop("Specify the official ZIP explicitly, e.g. python studio.py extract ~/Downloads/EXACT_FILENAME.zip")
    archive = archives[0]
    with zipfile.ZipFile(archive) as z:
        names = [p for p in z.namelist() if p == str(BIN) or p.endswith("/" + str(BIN))]
        if len(names) != 1:
            stop("No unique Linux UnrealEditor in this ZIP. Use Epic's official Linux installed build.")
        if any(Path(i.filename).is_absolute() or ".." in Path(i.filename).parts for i in z.infolist()):
            stop("Unexpected archive paths. Extraction stopped.")
        version = names[0][:-len(str(BIN))] + "Engine/Build/Build.version"
        if version in z.namelist():
            info = json.loads(z.read(version).decode("utf-8-sig"))
            if (info["MajorVersion"], info["MinorVersion"]) != (5, 9):
                stop("This kit targets Unreal 5.9. Check the ZIP version.")
        size = sum(i.file_size for i in z.infolist())
    UE.parent.mkdir(exist_ok=True, parents=True)
    free = shutil.disk_usage(UE.parent).free
    print(f"Archive: {archive}\nDestination: {UE}\nUnpacked: {size/2**30:.1f} GiB. Free: {free/2**30:.1f} GiB.")
    if free < size:
        stop("Insufficient free space to extract.")
    if input("Confirm this ZIP is from Epic. Type yes to unpack: ").strip() != "yes":
        stop("Cancelled.")
    UE.mkdir()
    subprocess.run(["unzip", "-qn", str(archive), "-d", str(UE)], check=True)
    print("Extracted:", get_editor())

def launch():
    editor = get_editor()
    matches = [*ROOT.glob("*.uproject"), *ROOT.glob("*/*.uproject")]
    if len(matches) > 1:
        stop("Multiple projects detected. Open the intended project in Unreal manually.")
    args = [str(editor)]
    if sys.argv[1] == "play" and not matches:
        stop("No project found.")
    if matches:
        args.append(str(matches[0]))
        if sys.argv[1] == "editor" and os.environ.get("TIDE_MCP_PORT"):
            args.append(f"-ModelContextProtocolPort={int(os.environ['TIDE_MCP_PORT'])}")
        if sys.argv[1] == "play":
            args.extend(["-game", "-windowed", "-ResX=1920", "-ResY=1080", "-vulkan", "-NoSplash"])
            args.extend(sys.argv[2:])
    else:
        args.append("-projectbrowser")
        print("No project yet. When ready, create it with this parent folder:", ROOT)
    sdk = HOME / "Tools" / "emsdk-ue59"
    if (sdk / "emsdk").is_file():
        os.environ.setdefault("WASM_EMSDK_ROOT", str(sdk))
    print("Launching", *args, flush=True)
    os.execv(str(editor), args)

if __name__ == "__main__":
    try:
        actions = {"check": check, "extract": extract, "editor": launch, "play": launch}
        if len(sys.argv) < 2 or sys.argv[1] not in actions:
            stop("Usage: python studio.py check | extract [ZIP] | editor | play")
        actions[sys.argv[1]]()
    except (OSError, subprocess.CalledProcessError, zipfile.BadZipFile, ValueError, KeyError) as exc:
        stop(f"Stopped: {exc}")
