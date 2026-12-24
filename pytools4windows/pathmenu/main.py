import os
from menucmd.dsl import build_menus

#==================================================================================
def main():
    # use __file__ on the main script, use get_script_dir for cfg in other file
    path = os.path.join(os.path.dirname(__file__), "pathmenu.mcmd")

    menus = build_menus(
        path,
        compile_to_py = True,
        generate_spec_file = True,
        imports = {
            "pytools4windows.pathmenu.utils": ["*"],
            "menucmd.builtins": ["dynamic_wrapper", "edit_list"]
        }
    )

    menus["main_menu"]()

#==================================================================================
if __name__ == "__main__":
    main()