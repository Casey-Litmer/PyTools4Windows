from menucmd import Menu, yesno_ver, choose_items
from menucmd.dsl import build_menus
import os
from glob import glob
from macrolibs.filemacros import get_script_dir
from macrolibs.typemacros import list_union
from ..pathmenu import get_path, set_path, notify_environment_change
from ..pyinstallermenu import batch, installer, inc_dependencies, open_dir



DEFAULT_EXE_PATH = os.path.join(os.path.expanduser("~"), "pytools4windows")
DIR = os.path.split(get_script_dir())[0]

result = Menu.result

def main():
    menus = build_menus(os.path.join(DIR, "pt4winstaller/pt4winstaller.mcmd"))
    menus.main_menu()
    
#---------------------------------------------------------------------------------------------------------------------

def get_install_location() -> str:
    path = DEFAULT_EXE_PATH
    print("\nDefault Install Location: ")
    print(os.path.split(path)[0] + "\\")

    #Ask for different install location
    if yesno_ver(name = "Use different location?", exit_message = "no"):
        while not os.path.exists(i := input("New Location: ")) and i.strip():
            print(f"{i} does not exist")

        path = os.path.join(i, "pytools4windows") if i.strip() else DEFAULT_EXE_PATH

    return path


def choose_installs(path: str) -> list:
    """Seaches directory for PyTools modules and asks which ones to install"""
    libs = []

    for _dir in os.listdir(DIR):
        #Don't install self!
        if _dir == "pt4winstaller":
            continue

        full_path = os.path.join(DIR, _dir)

        #Check that it is a valid package to be compiled
        if os.path.isdir(full_path) and "__init__.py" in os.listdir(full_path):
            script = os.path.join(full_path, f"{_dir}.py")  #main script MUST have same name as subpackage
            libs.append(script)

    #Install all or choose from a list
    if yesno_ver(name = "Install", yes_message= "All .exe", exit_message = "Specific Exes"):
        return libs
    else:
        return choose_items(libs, name = f"Install Exes to {path}", display_as = lambda x:os.path.basename(x)[:-3])


def batch_list(paths: list[str], outpath: str) -> list[str]:
    exe_paths = []

    for path in paths:
        cwd = os.path.dirname(path)
        config = {"cwd":cwd, "outpath":outpath}
        data = batch(config, path, exe_name="")
        exe_paths.append(data[0])

        dependencies = []

        include = os.path.join(cwd, "__include__.txt")

        #Read from include list and add dependencies
        if os.path.exists(include):

            with open(include, "r") as f:
                lines = f.readlines()
                while lines:
                    line = lines.pop()

                    if line.startswith('*'):  #TODO find a way to generalize this with glob
                        lines.extend(glob(os.path.join(cwd, line)))
                        continue
                    
                    dependencies.append(os.path.join(cwd, line))

            f.close()

        dependencies = inc_dependencies(config, data[0], dependencies=dependencies)

        installer(*data, dependencies=dependencies)

    return exe_paths


def add_paths_to_PATH(exe_paths: list[str]) -> None:
    PATH = list_union(get_path("user"), exe_paths)
    set_path(PATH, "user")
    notify_environment_change()



####################################################################################################################

if __name__ == "__main__":
    main()
