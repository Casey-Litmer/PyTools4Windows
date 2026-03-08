import os
from menucmd.dsl import build_menus
from macrolibs.filemacros import get_script_dir
from pytools4windows.pathmenu.utils import *


def main():
    DIR = os.path.abspath(get_script_dir())
    menus = build_menus(os.path.join(DIR, "pathmenu.mcmd"))
    menus['main_menu']()

######################################################################################################################

if __name__ == "__main__":
    main()