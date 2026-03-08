import subprocess as sp, os, sys
from dataclasses import asdict
from menucmd import Menu, Colors as C, ItemColors
from menucmd.builtins import choose_item
from macrolibs.filemacros import full_walk, open_json, save_json, get_script_dir
from macrolibs.typemacros import list_union
from typing import Optional
from ._types import *


#Get script run location and config path
DIR = get_script_dir()
CONFIG_PATH = os.path.join(os.path.abspath(DIR), "config.json")
DEFAULT_CONFIG = asdict(SaveData(
    outpath=os.getcwd(), 
    cwd=os.getcwd(), 
    history_length=6,
    command_history=[]
))

TEXT_COLOR = C.LIGHT_GRAY
DEFAULT_COLOR = C.LIGHT_GREEN + C.BOLD
ERROR_COLOR = C.RED
SETTINGS_COLOR = C.LIGHT_PURPLE + C.BOLD
HISTORY_COLOR = C.CYAN + C.BOLD

#==================================================================================
# User Input
#================================================================================== 

def input_script_path(config: SaveData):
    while True:
        # Get file path (relative or absolute)
        py_file_path = input(f"{DEFAULT_COLOR}Python File Path:{C.END} ").strip()

        # Break if empty
        if not py_file_path:
            return Menu.escape
        
        if not py_file_path.endswith('.py'):
            print(f"{ERROR_COLOR}'{py_file_path}' is not a python script.{C.END}")
            continue
            
        # Convert to absolute path
        full_path = os.path.join(config.cwd, py_file_path)
        py_file_path = full_path if os.path.exists(full_path) else py_file_path

        if not os.path.exists(py_file_path):
            print(f"{ERROR_COLOR}Path '{py_file_path}' does not exist.{C.END}")
            continue
        break

    # Append absolute path and current settings outpath
    config.command_history.append(CommandData(
        py_file_path = py_file_path,
        outpath = config.outpath
    ))
    

def input_exe_name(config: SaveData):
    """Input exe name"""
    py_file_path = config.command_history[-1].py_file_path 

    #Get exe name
    print(f"{TEXT_COLOR + C.ITALIC}(leave empty to use name of .py file){C.END}")
    exe_name = input(f"{DEFAULT_COLOR}Exe Name:{C.END} ")
    exe_name = exe_name[:-4] if exe_name.endswith('.exe') else exe_name

    # Use python script name if empty
    exe_name = exe_name if exe_name else os.path.basename(py_file_path)[:-3] #type: ignore

    config.command_history[-1].exe_name = exe_name


def include_dependencies(config: SaveData):
    """Choose dependencies to add"""
    script_path = config.command_history[-1].py_file_path
    script_dir = os.path.dirname(script_path) #type: ignore
    dependencies = config.command_history[-1].dependencies

    #User input for dependencies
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

    # Add Dependencies (absolute paths)
    config.command_history[-1].dependencies = dependencies


def installer(config: SaveData, command: Optional[CommandData] = None):
    outpath = command.outpath if command else config.outpath
    exe_name = command.exe_name if command else config.command_history[-1].exe_name
    py_file_path = command.py_file_path if command else config.command_history[-1].py_file_path
    dependencies = command.dependencies if command else config.command_history[-1].dependencies

    # Return if pyinstaller is not installed
    if not check_pyinstaller():
        return Menu.escape
    
    for path in { outpath, py_file_path }:
        if not os.path.exists(path): #type: ignore
            print(f"{ERROR_COLOR}Path '{path}' does not exist.{C.END}")
            return Menu.escape
        
    print(f"Compiling {exe_name}...")
    exe_path = os.path.join(outpath, exe_name) #type: ignore

    # Make out_dir
    os.makedirs(exe_path, exist_ok = True)

    script_dir = os.path.dirname(py_file_path) #type: ignore

    #Copy Dependencies (calculate destination based on script_dir/outpath)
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
            # compute dest path mirroring script_dir structure under exe_path
            rel = os.path.relpath(path, start=script_dir)
            dest = os.path.join(exe_path, rel)
            dest_dir = os.path.dirname(dest)
            if not os.path.exists(dest_dir):
                os.makedirs(dest_dir, exist_ok=True)
            r = sp.run(["copy", path, dest], check=True, capture_output=True, text=True, shell=True)
            print(r.stdout.strip("\n"))
    
    #Run
    line = ["--distpath", exe_path, "--workpath", os.path.join(exe_path, "build"), "--specpath", exe_path]
    r = sp.run(["pyinstaller", *line, f"--name={exe_name}", "--onefile", "--console", py_file_path], #type: ignore
           check=True, capture_output=True, text=True) #type: ignore
    
    print(r.stdout); print(r.stderr)

#==================================================================================
# arg_to
#==================================================================================

# main_menu
def get_config(config: Optional[SaveData] = None) -> SaveData:
    """Load config on first menu"""
    if not config:
        json = open_json(CONFIG_PATH, DEFAULT_CONFIG)
        json["command_history"] = list(map(
            lambda x: CommandData(**x), json["command_history"]))   
        config = SaveData(**json)
    return config


# settings_menu
def show_settings(config: SaveData) -> SaveData:
    """Takes config struct, prints directories and returns struct."""
    print('\n')
    print(f"{SETTINGS_COLOR}Working Directory:{C.END} {config.cwd}")
    print(f"{SETTINGS_COLOR}Output Directory:{C.END} {config.outpath}")
    print(f"{SETTINGS_COLOR}Max History Length:{C.END} {config.history_length}")
    return config

#==================================================================================
# Util
#==================================================================================

def save_config(config: SaveData):
    """Save updates to config"""
    config.command_history = list_union([config.command_history], compare_as=asdict)
    config.command_history = config.command_history[:config.history_length]
    save_json(asdict(config), CONFIG_PATH)


def change_dir(config: SaveData, key: str):
    """
    Update config paths.  
    Takes the config struct and stores the user input into the corresponding key.
    """
    # Get new dir
    print(f"{TEXT_COLOR + C.ITALIC}('cwd' for current directory){C.END}")
    new_dir = input(SETTINGS_COLOR + {"cwd":"Working Directory: ", "outpath":"Output Directory: "}[key] + C.END).strip()
    
    # Return on empty
    if not new_dir:
        return
    
    # Substitute cwd
    new_dir = os.getcwd() if new_dir == "cwd" else new_dir

    # Update config
    match key:
        case "cwd":
            config.cwd = new_dir
        case "outpath":
            config.outpath = new_dir
        case _:
            raise KeyError(f"{key} does not exist on SaveData")


def change_history_length(config: SaveData):
    while new_length := input(f"{SETTINGS_COLOR}New Length:{C.END} "):
        if not new_length.strip():
            return
        if not new_length.strip().isdigit():
            print(f"{ERROR_COLOR}{new_length} is not a postive number.{C.END}")
            continue
        config.history_length = int(new_length)
        break
    

def open_dir(config: SaveData, key: str) -> None:
    """Opens directory in explorer"""
    sp.run(["explorer", asdict(config)[key]])


def check_pyinstaller():
    """Checks if pyinstaller is installed and installs it if not."""
    try:
        sp.run(["pyinstaller", "--version"], check=True, capture_output=True)
        return True
    except (sp.CalledProcessError, FileNotFoundError):
        print(f"{TEXT_COLOR}PyInstaller not found. Please install it with pip install pyinstaller{C.END}")
        return False


def get_command_history(config: SaveData) -> str | object:
    """Lists command history.  Escapes if empty."""
    command_history = config.command_history

    # Escape if empty
    if not len(command_history):
        print(f"{ERROR_COLOR + C.BLINK}Command History is Empty.{C.END}")
        return Menu.escape

    # display_as
    def join_command(command):
        return f"\n{HISTORY_COLOR+C.BOLD}Script:{C.END} {command.py_file_path}" \
        + f"\n{HISTORY_COLOR+C.BOLD}Exe Name:{C.END} {command.exe_name}.exe" \
        + f"\n{HISTORY_COLOR+C.BOLD}Destination:{C.END} {command.outpath}" \
        + f"\n{HISTORY_COLOR+C.BOLD}Dependencies:{C.END} {('\n'+' '*14).join(command.dependencies)}" 
            
    # Choose command
    return choose_item(
        command_history, 
        exit_val=Menu.escape, 
        display_as=join_command
    )