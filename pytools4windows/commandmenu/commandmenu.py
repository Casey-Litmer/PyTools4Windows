import subprocess as sp, os
from menucmd import Menu, Bind as B, escape_on
from macrolibs.filemacros import get_script_dir, full_walk, open_json, save_json
from macrolibs.typemacros import list_union


#Get script run location and config path
DIR = get_script_dir()
CONFIG_PATH = os.path.join(os.path.abspath(DIR), "config.json")
DEFAULT_CONFIG = {"outpath":os.getcwd(), "cwd":os.getcwd()}


result = Menu.result

def main():
    #Config load call
    get_json = B(open_json, CONFIG_PATH, DEFAULT_CONFIG)

    main_menu = Menu(name= "PyInstaller")
    settings_menu = Menu(name= "Settings", exit_to= main_menu, end_to= Menu.exit_to, arg_to= show_dirs)
    batch_menu = Menu(name= "Batch", exit_to= main_menu, end_to= Menu.exit_to)



    main_menu.append(
        ("b", "Batch a Script", (batch_menu, get_json)),
        ("s", "Settings", (settings_menu, get_json)),
        ("w", "Open Working Directory", (open_dir, (get_json, "cwd"))),
        ("d", "Open Output Directory", (open_dir, (get_json, "outpath"))),
    )


    input_script_path = B(lambda x: x.strip(), B(input, "Python File Path: "))

    #result[0] = config
    batch_menu.append(
        ("b", "Batch", (
            escape_on, (input_script_path, ""),
            batch, (result[0], result),
            escape_on, (result, None),
            install, result.expand()
        )),
        ("d", "Batch with dependencies", (
            escape_on, (result, ""),
            batch, (result[0], result),
            escape_on, (result, None),
            inc_dependencies, (result[0], B(lambda x:x[0], result)),
            install, (result[-2].expand(), result)
        )),
    )

    settings_menu.append(
        ("w", "Change Working Directory", (change_dir, (result, "cwd"))),
        ("d", "Change Output Directory", (change_dir, (result, "outpath")))
    )


    main_menu()


#----------------------------------------------------------------------------------------------------------------------


#TODO: Refactor into pieces of user-input vs actual runtime
def batch(config: dict, script_path: str) -> tuple | None:
    """Batch a script with or without dependencies"""
    outpath = config["outpath"]
    cwd = config["cwd"]

    #Get full path
    full_path = os.path.join(cwd, script_path)
    script_path = full_path if os.path.exists(full_path) else script_path

    #Break if path does not exist
    if not os.path.exists(script_path):
        print(f"Path '{script_path}' does not exist.")
        return None

    #Get exe name
    print("(leave empty to use name of .py file)")
    exe_name = input("Exe Name: ")
    exe_name = exe_name if exe_name else os.path.basename(script_path)[:-3]

    exe_path = os.path.join(outpath, exe_name)

    return (exe_path, exe_name, script_path)


def install(exe_path: str, exe_name: str, script_path: str, dependencies: list = []) -> None:

    print("Compiling...")

    #Copy Dependencies
    os.mkdir(exe_path)
    for src, dest in dependencies:
        if not os.path.exists(new_dir := os.path.split(dest)[0]):
            os.mkdir(new_dir)
        r = sp.run(["copy", src, dest], check=True, capture_output=True, text=True, shell=True)

        print(r.stdout.strip("\n"))

    #Run
    line = ["--distpath", exe_path, "--workpath", os.path.join(exe_path, "build"), "--specpath", exe_path]
    r = sp.run(["pyinstaller", *line, f"--name={exe_name}", "--onefile", script_path],
           check=True, capture_output=True, text=True)

    print(r.stdout); print(r.stderr)


def inc_dependencies(config: dict, exe_path: str) -> list:
    """"""
    cwd = config["cwd"]

    #Include Dependencies
    dependencies = []  #[(path, new_path),]

    while dep := input("Include Dependency: ").strip():
        full_path = os.path.join(cwd, dep)

        #Break if path does not exist
        if not os.path.exists(full_path):
            print(f"Path '{full_path}' does not exist.")
            return Menu.escape

        #Mirrors path structure in outpath
        new_path = lambda p: os.path.join(exe_path, os.path.relpath(p, start=cwd))

        #Add all subdirs and files to dependency list if dir, else add single path
        if os.path.isdir(full_path):
            dependencies = list_union(dependencies,  #Get full paths for all files and zip with new path
                                      list(zip(files := full_walk(full_path), list(map(new_path, files)))))
        else:
            dependencies = list_union(dependencies, [(full_path, new_path(full_path))])

    return dependencies



#----------------------------------------------------------------------------------------------------------------------

def show_dirs(config: dict) -> dict:
    """arg_to for settings menu.  Takes config struct, prints directories and returns struct."""
    print(f"Working Directory: {config["cwd"]}")
    print(f"Output Directory: {config["outpath"]}")

    return config


#Update config
def change_dir(config: dict, key: str) -> None:
    """Update config paths.  Takes the config struct and stores the user input into the corresponding key."""
    print("('cwd' for current directory)")
    new_dir = input({"cwd":"Working Directory: ", "outpath":"Output Directory: "}[key])
    new_dir = os.getcwd() if new_dir.strip() == "cwd" else new_dir

    save_json(config | {key:new_dir}, CONFIG_PATH)


def open_dir(config: dict, key: str) -> None:
    """key = 'cwd' to open working directory, 'outpath' to open output directory"""
    sp.run(["explorer", config[key]])


#######################################################################################################################

if __name__ == "__main__":
    main()

C:\Users\litme\PycharmProjects\PyTools4Windows>
C:\Users\litme\PycharmProjects\PyTools4Windows>
C:\Users\litme\PycharmProjects\PyTools4Windows>
C:\Users\litme\PycharmProjects\PyTools4Windows>
C:\Users\litme\PycharmProjects\PyTools4Windows>git show 7534d5864b845ad691652d307e58d6ff4ac89ef6
from menucmd import Menu, Bind as B, edit_list, dynamic_wrapper, f_end
import subprocess as sp, os, sys
from re import sub
from macrolibs.filemacros import get_script_dir, open_json, save_json
from macrolibs.typemacros import list_compliment, list_intersect, list_union


#Get mode argument
try:
    mode = sys.argv[1]
except IndexError:
    mode = "global"

if mode not in ("global", "local"):
    raise ValueError(f"{mode} not recognized")

#Get script run location and config path
DIR = os.path.abspath(get_script_dir())
CONFIG_PATH = os.path.join(DIR, "config.json")

#Default config
DEFAULT_STRUCT = {
    "exclude": [],
    "commands": [],
    "memory": [],
    "memory length": 6
}

if mode == "local":
    CONFIG_PATH = os.path.join(os.getcwd(), "commandmenu_config.json")


result = Menu.result

def main():
    main_menu = Menu(name = "Commands", arg_to= dynamic_wrapper(dyn_arg_to))
    settings_menu = Menu(name = "Settings", exit_to= B(main_menu, []), end_to= Menu.exit_to)
    memory_menu = Menu(name = "Memory", exit_to= B(main_menu, []), end_to= Menu.exit_to)

    #Memory manager function (attributed to main_menu)
    main_menu.add_mem = lambda cmd: update_memory(memory_menu, cmd)  # type: ignore
    update_memory(memory_menu, [])

    main_menu.append(
        ("$", "Settings", (settings_menu, ())),
        ("#", "Memory", (memory_menu, ()))
        #(Other items appended via arg_to)
    )

    settings_menu.append(
        ("i", "Include Commands", (inc_commands, ())),
        ("x", "Exclude Commands", (exc_commands, ())),
        ("m", "Change Memory Length", (
            change_memory_length, (),
            update_memory, (memory_menu, [])
        ))
    )

    main_menu([])

#============================================================================================================================
#Removes '[key]' from beginning of string
remove_brackets = lambda k: k[k.index("]")+1:]
#Removes string between #...#
remove_comments = lambda k: sub(r"#.*?#", "", k)

#TODO for later version:  create markdown for returning to specific menu!
#TODO...    Also allow for chains of {"input1"} {"input2"}... etc
#TODO  Perhaps a dsl outside of json....?

def struct_to_items(S: dict, add_mem, **kwargs) -> tuple:
    """Convert command json structs to nested menus"""
    #Appends subcommands.  Menu comp morphism
    append_command = lambda x, xs: x + list(xs.strip().split()) * bool(xs)
    append_user_input = lambda x, xs: x + [xs.strip()] * bool(xs)

    #switches func/args base on input type.
    def val_behaviour(k: str) -> tuple:
        v = S[k]
        #Open new menu
        if isinstance(v, dict):
            new_menu = Menu(**kwargs)                    #<--- change menucmd to have dynamic names  (arg -> name)
            new_menu.add_mem = add_mem  #type: ignore                 #pass main_menu memory func to all nested menus
            new_menu.append(*struct_to_items(v, add_mem, **kwargs))   #recursion call:
            return (new_menu, result[1])                              #convert all nested dicts to nested menu items
        #Ask for input and run
        elif isinstance(v, str):
            q = 0 #q = v[0] == "r"  #this might be necessary (test later)
            return (
                input, v.strip("r"),                                   #get user input
                lambda s:q*"\""+ s +"\""*q, result,                    #add quotes if not 'r' string
                Menu.id, B(append_user_input, result[1], result),      #append to command
                sp.run, (result),                                      #run command
                #print, B(" ".join, result[-2]),                       #print full command (unnecessary)
                B(lambda x: x.add_mem, Menu.self), result[-2],         #update menu memory
                f_end, ()                                              #escape_to = end_to = main_menu
            )
        #Run
        elif v == []:
            return (
                sp.run, result[1],                                     #run full command
                B(lambda x:x.add_mem, Menu.self), result[1],           #update menu memory
                f_end, ()                                              #end chain
            )
        else:
            raise ValueError(f"${v} not recognized")

    #Condenses dict key to menu key
    def format_key(k: str) -> str:
        first_idx = k.index("[") + 1
        second_idx = k.index("]")
        return k[first_idx:second_idx]

    #Dict key to menu item
    format_to_item = lambda x: (
        format_key(x), remove_brackets(x).replace("#",""), (       #key, message, (
            append_command, (result[0].COMMAND,                        #append to command on run
                        remove_comments(remove_brackets(x))),          #also remove #-# text here
            print, B(" ".join, result.NEW_COMMAND))              #display command
            + val_behaviour(x)                                         #append val_behaviour to function chain
    )                                                          #)

    #Return all items
    return tuple(map(format_to_item, S))


#============================================================================================================================
def get_struct() -> dict:
    """#Collect all non-excluded json and return full struct.
    Save config.json.  Return struct.
    Run from 'dyn_arg_to' for dynamic menu appension
    """
    sett = open_json(CONFIG_PATH, DEFAULT_STRUCT)

    #Open all jsons
    S = {}; names = []
    for file in os.listdir(os.path.join(DIR, "jsons")):

        name = os.path.basename(file).strip("json")[:-1]             #name of file
        file_path = os.path.join(DIR, "jsons", file)                 #path of json (must be in relative jsons folder)

        if file[-5:] == ".json" and name != "config":
            json_struct = open_json(file_path); full_name = list(json_struct)[0]          #Get full dictionary
            names.append(full_name)                                                       #Append full_name to list

            if full_name not in sett["exclude"]:
                S = S | json_struct                                                           #Add json to runtime struct
                sett["commands"] = list_union(sett["commands"], [full_name])               #Add new commands to list

    sett["commands"] = list_intersect(sett["commands"], names)    #Remove all non-existent jsons from the list
    sett["exclude"] = list_intersect(sett["exclude"], names)      #|
    save_json(sett, CONFIG_PATH)
    return S


def dyn_arg_to(menu, arg):
    """Updates main_menu items on run via arg_to.  Passes arg to menu command chain."""

    menu.add_mem([])    #Do this to update any changes in the memory length.  Kind of spaghetti-y, I know.
                        #Maybe separate concerns by adding json_open/json_save into the settings menu functions themselves
                        #instead of having them accept and return dict.
    menu.delete(2, len(menu.menu_item_list) - 1)

    #Get current list of commands (updated from settings menu)
    struct = get_struct()

    menu.append(*struct_to_items(struct, menu.add_mem, exit_to=B(menu, []),
                                 end_to=Menu.exit_to, escape_to=Menu.end_to,
                                 ))
    return arg


def update_memory(menu: Menu, command: list[str]) -> None:
    """Method passed to all nested menus.  Takes a self reference, and a command to append
    to the memory list.
    """
    #Get saved memory
    sett = open_json(CONFIG_PATH, DEFAULT_STRUCT)
    length = int(sett["memory length"])
    L = sett["memory"]
    L = list_union([command], L)[:length] if command else L

    #Update Memory menu
    menu.clear()
    menu.append(*[(str(n), " ".join(cmd), (      #[n]- 'command'
        sp.run, cmd,                             #run each command (list[str])
        update_memory, (menu, cmd),              #refresh memory list, ensures same behaviour as manual run
        f_end, ()                                #
    )) for n, cmd in enumerate(L)])              #for all commands in L

    sett["memory"] = L
    save_json(sett, CONFIG_PATH)


#============================================================================================================================
def inc_commands() -> None:
    """Choose which commands to include"""
    sett = open_json(CONFIG_PATH, DEFAULT_STRUCT)
    exclude = sett["exclude"]
    abbr_pairs = {remove_brackets(k):k for k in exclude}
    new = edit_list(list(abbr_pairs), name= "Include:", empty_message= "-*Nothing To Include*-")
    new = [abbr_pairs[n] for n in new]
    sett["exclude"] = new
    save_json(sett, CONFIG_PATH)


def exc_commands() -> None:
    """Choose which commands to exclude"""
    sett = open_json(CONFIG_PATH, DEFAULT_STRUCT)
    commands = sett["commands"]
    exclude = sett["exclude"]
    abbr_pairs = {remove_brackets(k): k for k in commands}
    new = edit_list(list(abbr_pairs), name= "Exclude:", empty_message= "-*Nothing To Exclude*-")
    new = [abbr_pairs[n] for n in new]
    sett["exclude"] = list_union(list_compliment(commands, new), exclude)
    sett["commands"] = new
    save_json(sett, CONFIG_PATH)


def change_memory_length() -> None:
    """Change length of memory menu"""
    sett = open_json(CONFIG_PATH, DEFAULT_STRUCT)
    length = sett["memory length"]
    print("Memory Length: ", length)
    while new_length := input("New Length: ").strip():
        try:
            length = int(new_length)
            break
        except ValueError:
            print("length must be an integer")

    sett["memory length"] = length
    sett["memory"] = sett["memory"][:length]
    save_json(sett, CONFIG_PATH)


####################################################################################################################

if __name__ == "__main__":
    main()