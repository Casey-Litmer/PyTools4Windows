import subprocess as os
from menucmd.dsl import build_menus
from pytools4windows.pyinstallermenu.utils import *

#==================================================================================
def main():
    # use __file__ on the main script, use get_script_dir for cfg in other file
    path = os.path.join(os.path.dirname(__file__), 'pyinstallermenu.mcmd')

    menus = build_menus(
        path,
        compile_to_py = True,
        generate_spec_file = True,
        imports = {
            "pytools4windows.pyinstallermenu.utils": ["*"]
        }
    )

    menus["main_menu"]()

#==================================================================================
if __name__ == "__main__":
    main()