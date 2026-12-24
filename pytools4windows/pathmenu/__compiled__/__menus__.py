from menucmd import *

result = Menu.result
kwargs = Menu.kwargs
self = Menu.self
B = Bind
C = Colors

from pytools4windows.pathmenu.utils import *
from menucmd.builtins import dynamic_wrapper, edit_list

Menu.set_global_colors(colors = MenuColors(name = TITLE_COLOR, message = TEXT_COLOR + C.ITALIC, dash = USER_PATH_COLOR))
Menu.set_global_colors(exit_colors = ItemColors(key = ERROR_COLOR + C.BOLD, message = TEXT_COLOR + C.ITALIC, dash = USER_PATH_COLOR))

main_menu = Menu(
    name = "Edit Path",
)
path_menu = Menu(
    arg_to = dynamic_wrapper(change_name),
    exit_colors = ItemColors(
        message = C.DARK_GRAY,
    ),
)

main_menu.append(
    Item(
        key = 'u',
        message = 'Edit user PATH',
        colors = ItemColors(
            key = USER_PATH_COLOR,
        ),
        funcs = [
            (open_menu, (path_menu, "user",)),
        ]
    ),
    Item(
        key = 's',
        message = 'Edit system PATH',
        colors = ItemColors(
            key = SYSTEM_PATH_COLOR,
        ),
        funcs = [
            (open_menu, (path_menu, "sys",)),
        ]
    ),
)
path_menu.append(
    Item(
        key = 'p',
        message = 'Show PATH',
        funcs = [
            (get_path, (result.MODE,)),
            (show_path, (result.PATH,)),
        ]
    ),
    Item(
        key = 'r',
        message = 'Remove path from PATH',
        funcs = [
            (get_path, (result.MODE,)),
            (edit_list, (result.PATH, Menu.kwargs(name = "Remove Paths:", colors = LIST_COLORS),)),
            (set_path, (result, result.MODE,)),
        ]
    ),
    Item(
        key = 'a',
        message = 'Add paths to PATH',
        funcs = [
            (get_path, (result.MODE,)),
            (add_paths, ()),
            (list_union, (result[1].PATH, result[2].NEW_PATHS,)),
            (set_path, (result, result.MODE,)),
        ]
    ),
)
