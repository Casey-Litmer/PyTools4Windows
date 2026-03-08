import os, winreg as reg, ctypes
from menucmd import Menu, Colors as C, MenuColors, ItemColors
from macrolibs.typemacros import list_union


#Registry locations
MODES = {
    "user": (reg.HKEY_CURRENT_USER, r"Environment"),
    "sys": (reg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment")
}

list_colors = MenuColors(
    name = C.LIGHT_GRAY + C.BOLD + C.UNDERLINE,
    key = C.WHITE,
    message = C.LIGHT_GREEN + C.ITALIC,
    dash = C.LIGHT_GRAY
)
list_exit_colors = ItemColors(
    key = C.RED + C.BOLD,
    message = C.DARK_GRAY,
    dash = C.LIGHT_GRAY
)

#=================================================================================
# arg_to
#==================================================================================

# path_menu
def change_name(menu: Menu, arg):
    """Updates name and colors of the menu based on arg"""
    menu.name = "Edit " + {"sys":"System","user":"User"}[arg] + " Path"
    key_color = {"sys":C.CYAN+C.BOLD,"user":C.GREEN+C.BOLD}[arg]
    menu.set_colors(colors=MenuColors(key=key_color))
    return arg

#==================================================================================
# Util
#==================================================================================

def get_path(mode: str) -> list | object:
    """
    Returns a list of directories in the PATH variable from the registry.
    'mode' toggles registry location between user and system.
    """
    reg_key= None
    paths  = []

    #Change Mode
    mode_data = MODES[mode]

    try:
        # Open the registry key for user environment variables
        reg_key = reg.OpenKey(mode_data[0], mode_data[1], 0, reg.KEY_ALL_ACCESS)

        # Get the current PATH value
        paths = reg.QueryValueEx(reg_key, "Path")[0].split(os.pathsep)

    except Exception as e:
        print(f"An error occurred: {e}")

    finally:
        if reg_key:
            reg.CloseKey(reg_key)

    #Remove empty lines
    if "\n" in paths:
        paths.remove("\n")
    if "" in paths:
        paths.remove("")

    return paths if paths else Menu.escape


def show_path(paths: list) -> None:
    """prints list of directories and PATH"""
    print("\n")
    for i in paths:
        print(i)
    #print("\nPATH=" + os.pathsep.join(paths) + "\n")


def set_path(paths: list, mode: str):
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


def add_paths() -> list:
    """
    Prompts user for directories to add and returns the list.
    'cwd' for current directory
    '..\\*' for sub directories
    """
    new_paths = []

    print("\n(* for all immediate subdirectories) (non-recursive)")
    print("('cwd' for current directory)")

    while new_path := input("New Path: "):
        # Current directory
        if new_path.strip() == "cwd":
            new_paths.append(os.getcwd())
        # Sub directories
        elif new_path[-1] == "*":
            new_paths += [os.path.join(new_path[:-1], path) for path in os.listdir(new_path[:-1])]
        # Add single path
        else:
            new_paths.append(new_path)

    return new_paths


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