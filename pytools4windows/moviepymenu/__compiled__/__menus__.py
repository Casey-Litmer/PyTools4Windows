from menucmd import *

result = Menu.result
kwargs = Menu.kwargs
self = Menu.self
B = Bind
C = Colors

from pytools4windows.moviepymenu.utils import *

Menu.set_global_colors(colors = MenuColors(name = TEXT_COLOR + C.BOLD + C.ITALIC + C.UNDERLINE, key = DEFAULT_COLOR, message = TEXT_COLOR + C.ITALIC, dash = C.GREEN + C.BOLD))
Menu.set_global_colors(exit_colors = ItemColors(key = ERROR_COLOR + C.BOLD, message = TEXT_COLOR + C.ITALIC, dash = DEFAULT_COLOR))

main_menu = Menu(
    name = "MoviePy Menu",
    arg_to = cfg.get_config(),
)

main_menu.append(
    cfg.history_item(callback = run_from_history, display_as = print_history_item),
    cfg.settings_item(),
    Item(
        key = 'r',
        message = 'image + audio -> mp4',
        funcs = [
            (input_image_path, (result.CONFIG,)),
            (input_audio_path, (result.CONFIG,)),
            (input_mp4_name, (result.AUDIO_PATH,)),
            (make_command_for_upload_album, (result.CONFIG, result[1].IMAGE_PATH, result.AUDIO_PATH, result.MP4_NAME,)),
            (cfg.add_to_history, (result.CONFIG, result.COMMAND,)),
            (cfg.save_config, (result.CONFIG,)),
            (upload_album, (result.COMMAND,)),
        ]
    ),
    Item(
        key = 'm',
        message = 'mp4 -> mp3',
        funcs = [
            (input_mp4_path, (result.CONFIG,)),
            (input_mp3_name, (result.MP4_PATH,)),
            (make_command_for_rip_audio, (result.CONFIG, result.MP4_PATH, result.MP3_NAME,)),
            (cfg.add_to_history, (result.CONFIG, result.COMMAND,)),
            (cfg.save_config, (result.CONFIG,)),
            (rip_audio_from_mp4, (result.COMMAND,)),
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
