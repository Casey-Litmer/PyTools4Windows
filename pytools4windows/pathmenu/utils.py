import os, winreg as reg, ctypes
from menucmd import Menu, Colors as C, MenuColors, ItemColors
from menucmd.builtins import edit_list
from macrolibs.typemacros import list_union

#==================================================================================
#Registry locations
MODES = {
    "user": (reg.HKEY_CURRENT_USER, r"Environment"),
    "sys": (reg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment")
}

#==================================================================================
# Colors
TEXT_COLOR = C.LIGHT_GRAY
TITLE_COLOR = TEXT_COLOR + C.BOLD + C.UNDERLINE
USER_PATH_COLOR = C.LIGHT_GREEN + C.BOLD
SYSTEM_PATH_COLOR = C.CYAN + C.BOLD
ERROR_COLOR = C.RED

MODE_COLORS = {"sys": SYSTEM_PATH_COLOR, "user": USER_PATH_COLOR}

LIST_COLORS = MenuColors(
    name = TITLE_COLOR,
    message = C.END,
    dash = USER_PATH_COLOR
)

#=================================================================================
# 'path_menu' arg_to
#==================================================================================
def change_name(menu: Menu, arg):
    """Updates name and colors of the menu based on arg"""
    menu.name = "Edit " + {"sys": "System", "user": "User"}[arg] + " Path"
    key_color = MODE_COLORS[arg]
    menu.set_colors(colors = MenuColors(key = key_color))
    LIST_COLORS.key = key_color
    return arg

#==================================================================================
def get_path(mode: str) -> list[str] | object:
    """
    Returns a sorted list of directories in the PATH variable from the registry.
    'mode' toggles registry location between user and system.
    """
    reg_key = None
    paths: list[str] = []

    #Change Mode
    mode_data = MODES[mode]

    try:
        # Open the registry key for user environment variables
        reg_key = reg.OpenKey(mode_data[0], mode_data[1], 0, reg.KEY_ALL_ACCESS)

        # Get the current PATH value
        paths = reg.QueryValueEx(reg_key, "Path")[0].split(os.pathsep)

    except Exception as e:
        print(f"{ERROR_COLOR}An error occurred: {e}{C.END}")

    finally:
        if reg_key:
            reg.CloseKey(reg_key)

    #Remove empty lines
    if "\n" in paths:
        paths.remove("\n")
    if "" in paths:
        paths.remove("")

    return list(sorted(paths)) if paths else Menu.escape

#==================================================================================
def show_path(paths: list[str]) -> None:
    """prints list of directories and PATH"""
    print("\n")
    for path in paths:
        print(path)

#==================================================================================
def set_path(paths: list[str], mode: str):
    """Writes a list of directories to registry PATH variable"""
    #Remove all duplicates (keeps order)
    paths = list_union([[x] for x in paths])

    #Change Mode
    mode_data = MODES[mode]
    reg_key = None

    try:
        # Open the registry key for user environment variables
        reg_key = reg.OpenKey(mode_data[0], mode_data[1], 0, reg.KEY_ALL_ACCESS)

        # Set the new PATH value in the registry
        reg.SetValueEx(reg_key, "Path", 0, reg.REG_EXPAND_SZ, os.pathsep.join(paths))

        #Update system
        notify_environment_change()
        print("PATH updated...\nRestart the session for changes to take effect.")

    except Exception as e:
        print(f"An error occurred: {e}")

    finally:
        if reg_key:
            reg.CloseKey(reg_key)

#==================================================================================
def add_paths() -> list[str]:
    """
    Prompts user for directories to add and returns the sorted list.
    'cwd' for current directory
    '..\\*' for sub directories
    """
    new_paths: list[str] = []

    print(f"\n{TEXT_COLOR + C.ITALIC}(* for all immediate subdirectories) (non-recursive)")
    print(f"('cwd' for current directory){C.END}")

    while new_path := input(f"{LIST_COLORS.key}New Path: {C.END}"):
        # Current directory
        if new_path.strip() == "cwd":
            new_paths.append(os.getcwd())
        # Sub directories
        elif new_path[-1] == "*":
            new_paths += [os.path.join(new_path[:-1], path) for path in os.listdir(new_path[:-1])]
        # Add single path
        else:
            new_paths.append(new_path)

    return list(sorted(new_paths))

#==================================================================================
def notify_environment_change():
    """Broadcasts the WM_SETTINGCHANGE message to notify the system"""
    HWND_BROADCAST = 0xFFFF
    WM_SETTINGCHANGE = 0x1A
    SMTO_ABORTIFHUNG = 0x0002
    r = ctypes.windll.user32.SendMessageTimeoutW(HWND_BROADCAST, WM_SETTINGCHANGE, 0, "Environment", SMTO_ABORTIFHUNG, 5000, None)
    if r:
        print("Environment change broadcast successfully.")
    else:
        print("Failed to broadcast environment change.")