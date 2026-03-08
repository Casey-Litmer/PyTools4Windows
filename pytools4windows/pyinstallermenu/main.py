import subprocess as os
from menucmd.dsl import build_menus
from pytools4windows.pyinstallermenu.utils import *


def main():
    menus = build_menus(os.path.join(DIR, "pyinstallermenu.mcmd"))
    menus["main_menu"]()

#######################################################################################################################

if __name__ == "__main__":
    main()