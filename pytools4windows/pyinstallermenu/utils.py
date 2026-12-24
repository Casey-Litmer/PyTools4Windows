import subprocess as sp, os
from shutil import rmtree
from dataclasses import dataclass
from menucmd import Menu, Colors as C
from menucmd.cfgutil import HistoryData, DirectoryData, MenuConfig, ConfigColors
from macrolibs.filemacros import full_walk, get_script_dir

#==================================================================================
# Colors
TEXT_COLOR = C.LIGHT_GRAY
DEFAULT_COLOR = C.LIGHT_GREEN + C.BOLD
ERROR_COLOR = C.RED
HISTORY_COLOR = C.CYAN + C.BOLD

#==================================================================================
# CFG
#==================================================================================
@dataclass
class AppConfig(HistoryData, DirectoryData):
    pass

cwd = os.getcwd()

cfg = MenuConfig(
    config_path = os.path.join(get_script_dir(), "config.json"),
    default_config = AppConfig(
        dirs = {
            "cwd": ("w", cwd),
            "outpath": ("d", cwd),
        }
    ),
    colors = ConfigColors(
        settings_color = C.YELLOW + C.BOLD,
        history_color = HISTORY_COLOR
    )
)

#==================================================================================
# User Input
#================================================================================== 
def input_script_path(config: AppConfig):
    """Input .py entrypoint or .spec file.  Returns full path of file."""
    entry_file_path = ""

    while True:
        # Get file path (relative or absolute)
        entry_file_path = input(f"{DEFAULT_COLOR}Python or Spec File Path:{C.END} ").strip("\"'")

        # Break if empty
        if not entry_file_path:
            return Menu.escape
        
        if not entry_file_path.endswith('.py') and not entry_file_path.endswith('.spec'):
            print(f"{ERROR_COLOR}'{entry_file_path}' is not a python script or spec file.{C.END}")
            continue
            
        # Convert to absolute path
        full_path = os.path.join(config.dirs["cwd"][1], entry_file_path)
        entry_file_path = full_path if os.path.exists(full_path) else entry_file_path

        if not os.path.exists(entry_file_path):
            print(f"{ERROR_COLOR}Path '{entry_file_path}' does not exist.{C.END}")
            continue
        break

    return entry_file_path

#==================================================================================
def input_exe_name(entry_file_path: str):
    """Input exe name and default to entrypoint file name if empty."""
    #Get exe name
    print(f"{TEXT_COLOR + C.ITALIC}(leave empty to use name of .py file){C.END}")
    exe_name = input(f"{DEFAULT_COLOR}Exe Name:{C.END} ")
    exe_name = exe_name[:-4] if exe_name.endswith('.exe') else exe_name

    # Use python script name if empty
    extension_len = 3 if entry_file_path.endswith('.py') else 5
    exe_name = exe_name if exe_name else os.path.basename(entry_file_path)[:-extension_len]

    return exe_name

#==================================================================================
def include_dependencies(entry_file_path: str) -> list[str]:
    """Choose dependencies to add"""
    script_dir = os.path.dirname(entry_file_path)
    dependencies = []
    #dependencies = config.history[0]["dependencies"]

    # User input for dependencies
    while dep := input(f"{DEFAULT_COLOR}Include Dependency:{C.END} ").strip():
        # Break if empty
        if not dep:
            break 

        # Convert to absolute path relative to script_dir
        full_path = os.path.join(script_dir, dep)
        full_path = full_path if os.path.exists(full_path) else dep

        # Continue if path does not exist
        if not os.path.exists(full_path):
            print(f"{ERROR_COLOR}Path '{full_path}' does not exist.{C.END}")
            continue

        dependencies.append(full_path)

    return dependencies

#==================================================================================
def make_command(config: AppConfig, entry_file_path: str, exe_name: str, dependencies: list[str] = []) -> dict:
    """Packs information into format for installer and history items"""
    return {
        "entry_file_path": entry_file_path,
        "exe_name": exe_name,
        "dependencies": dependencies,
        "cwd": config.dirs["cwd"][1],
        "outpath": config.dirs["outpath"][1]
    }

#==================================================================================
def installer(command: dict):
    """Create exe"""
    entry_file_path = command["entry_file_path"]
    exe_name = command["exe_name"]
    dependencies = command["dependencies"]
    cwd = command["cwd"]
    outpath = command["outpath"]

    # Return if pyinstaller is not installed
    if not check_pyinstaller():
        return Menu.escape
    
    for path in { outpath, entry_file_path }:
        if not os.path.exists(path):
            print(f"{ERROR_COLOR}Path '{path}' does not exist.{C.END}")
            return Menu.escape
        
    print(f"Compiling {exe_name}...")
    exe_folder_path = os.path.join(outpath, exe_name) 

    # Make out_dir
    os.makedirs(exe_folder_path, exist_ok = True)

    script_dir = os.path.dirname(entry_file_path) 

    # Copy Dependencies (calculate destination based on script_dir/outpath)
    for dep_path in dependencies:
        # Escape on path not exist
        if not os.path.exists(dep_path):
            print(f"{ERROR_COLOR}Path '{dep_path}' does not exist.{C.END}")
            return Menu.escape

        # Expand all subdirectories
        all_paths = [dep_path]
        if os.path.isdir(dep_path):
            all_paths = full_walk(dep_path)

        for path in all_paths:
            # compute dest path mirroring script_dir structure under exe_folder_path
            rel = os.path.relpath(path, start=script_dir)
            dest = os.path.join(exe_folder_path, rel)
            dest_dir = os.path.dirname(dest)
            if not os.path.exists(dest_dir):
                os.makedirs(dest_dir, exist_ok=True)
            r = sp.run(["copy", path, dest], check=True, capture_output=True, text=True, shell=True)
            print(r.stdout.strip("\n"))
    
    # Run on py file
    if entry_file_path.endswith('.py'):
        line = ["--distpath", exe_folder_path, "--workpath", os.path.join(cwd, "build"), "--specpath", exe_folder_path]
        r = sp.run(["pyinstaller", *line, f"--name={exe_name}", "--onefile", "--console", entry_file_path],
            check=True, capture_output=True, text=True)
        
    # Run on spec file
    elif entry_file_path.endswith('.spec'):
        line = ["--distpath", exe_folder_path, "--workpath", os.path.join(exe_folder_path, "build")]
        r = sp.run(["pyinstaller", *line, entry_file_path],
            check=True, capture_output=True, text=True) 
        
        # Remove build folder
        rmtree(os.path.join(exe_folder_path, "build"))
        
        # Rename output exe to match exe_name inside the dist folder
        spec_stem = os.path.splitext(os.path.basename(entry_file_path))[0]
        built_exe = os.path.join(exe_folder_path, spec_stem + ".exe")
        final_exe = os.path.join(exe_folder_path, f"{exe_name}.exe")

        if os.path.exists(built_exe) and built_exe != final_exe:
            os.replace(built_exe, final_exe)

    print(r.stdout); print(r.stderr)
    
#==================================================================================
def open_dir(config: AppConfig, key: str) -> None:
    """Opens directory in explorer"""
    sp.run(["explorer", config.dirs[key][1]])

#==================================================================================
def check_pyinstaller():
    """Checks if pyinstaller is installed and installs it if not."""
    try:
        sp.run(["pyinstaller", "--version"], check=True, capture_output=True)
        return True
    except (sp.CalledProcessError, FileNotFoundError):
        print(f"{TEXT_COLOR}PyInstaller not found. Please install it with pip install pyinstaller{C.END}")
        return False

#==================================================================================
def print_history_item(command: dict[str, str]) -> str:
    """display_as for history menu list"""
    item = f"{C.END}\n{HISTORY_COLOR+C.BOLD}Script:{C.END} {command["entry_file_path"]}" \
        + f"\n{HISTORY_COLOR+C.BOLD}Exe Name:{C.END} {command["exe_name"]}.exe" \
        + f"\n{HISTORY_COLOR+C.BOLD}Destination:{C.END} {command["outpath"]}"
    if len(command["dependencies"]):
        item += f"\n{HISTORY_COLOR+C.BOLD}Dependencies:{C.END} {('\n'+' '*14).join(command["dependencies"])}" 
    return item