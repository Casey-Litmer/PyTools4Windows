from menucmd import Menu, yesno_ver
import os
from macrolibs.filemacros import get_script_dir



DEFAULT_EXE_PATH = os.path.join(os.path.expanduser("~"), "pytools4windows")
DIR = get_script_dir()

result = Menu.result

def main():

    main_menu = Menu("Install pytools4windows")


    main_menu.append(
        ("x", "Install", (
            get_install_location, (),
            choose_installs, ()
        ))
    )

    main_menu()

#---------------------------------------------------------------------------------------------------------------------

def get_install_location() -> str:
    path = DEFAULT_EXE_PATH
    print("Default Install Location: ")
    print(os.path.split(path)[0] + "\\")

    #Ask for different install location
    if yesno_ver(name = "Use different location?", exit_message = "no"):
        while not os.path.exists(i := input("New Location: ")) and i.strip():
            print(f"{i} does not exist")

        path = os.path.join(i, "pytools4windows") if i.strip() else DEFAULT_EXE_PATH

    return path


def choose_installs():
    libs = []

    for _dir in os.listdir(DIR):
        print(_dir)


if __name__ == "__main__":
    main()