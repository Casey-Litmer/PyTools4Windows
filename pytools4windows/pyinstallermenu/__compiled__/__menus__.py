from menucmd import *

result = Menu.result
kwargs = Menu.kwargs
self = Menu.self
B = Bind
C = Colors

from pytools4windows.pyinstallermenu.utils import *

Menu.set_global_colors(colors = MenuColors(name = TEXT_COLOR + C.BOLD + C.ITALIC + C.UNDERLINE, key = DEFAULT_COLOR, message = TEXT_COLOR + C.ITALIC, dash = DEFAULT_COLOR))
Menu.set_global_colors(exit_colors = ItemColors(key = ERROR_COLOR + C.BOLD, message = TEXT_COLOR + C.ITALIC, dash = DEFAULT_COLOR))

main_menu = Menu(
    name = "PyInstaller Menu",
    arg_to = cfg.get_config(),
)
batch_menu = Menu(
    name = "Batch",
    exit_to = to_menu(main_menu),
    escape_to = Menu.exit_to,
    end_to = Menu.exit_to,
)

main_menu.append(
    cfg.history_item(callback = installer, display_as = print_history_item),
    cfg.settings_item(),
    Item(
        key = 'b',
        message = 'Batch a Script',
        funcs = [
            (open_menu, (batch_menu, result.CONFIG,)),
        ]
    ),
    Item(
        key = 'w',
        message = 'Open Working Directory',
        colors = ItemColors(
            key = C.LIGHT_PURPLE + C.BOLD,
        ),
        funcs = [
            (open_dir, (result.CONFIG, "cwd",)),
        ]
    ),
    Item(
        key = 'd',
        message = 'Open Output Directory',
        colors = ItemColors(
            key = C.LIGHT_PURPLE + C.BOLD,
        ),
        funcs = [
            (open_dir, (result.CONFIG, "outpath",)),
        ]
    ),
)
batch_menu.append(
    Item(
        key = 'b',
        message = 'Batch',
        funcs = [
            (input_script_path, (result.CONFIG,)),
            (input_exe_name, (result.ENTRY_FILE_PATH,)),
            (make_command, (result.CONFIG, result.ENTRY_FILE_PATH, result.EXE_NAME,)),
            (cfg.add_to_history, (result.CONFIG, result.COMMAND,)),
            (cfg.save_config, (result.CONFIG,)),
            (installer, (result.COMMAND,)),
        ]
    ),
    Item(
        key = 'd',
        message = 'Batch with dependencies',
        funcs = [
            (input_script_path, (result.CONFIG,)),
            (input_exe_name, (result.ENTRY_FILE_PATH,)),
            (include_dependencies, (result.ENTRY_FILE_PATH,)),
            (make_command, (result.CONFIG, result.ENTRY_FILE_PATH, result[-2].EXE_NAME, result.DEPENDENCIES,)),
            (cfg.add_to_history, (result.CONFIG, result.COMMAND,)),
            (cfg.save_config, (result.CONFIG,)),
            (installer, (result.COMMAND,)),
        ]
    ),
)
