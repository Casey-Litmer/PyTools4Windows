```
pip install pytools4windows.pyinstallermenu
```

Menu interface for pyinstaller with custom dependency copying.

**Must be run inside the venv being compiled!**

## Main Menu
```commandline
PyInstaller
[#]- History
[$]- Settings
[b]- Batch a Script
[w]- Open Working Directory
[d]- Open Output Directory
[e]- exit
```

### [#] History Menu
List of previously run commands.
### [$] Settings Menu
View and change the settings.
### [b] Batch menu
Batch a python script to exe.
### [w] Open cwd
Open the saved working directory in explorer.
### [d] Open Output Directory
Open the saved output directory in explorer


## Batch Menu
```commandline
Batch
[b]- Batch
[d]- Batch with dependencies
[e]- exit
```

### [b] Batch
Asks for the file path of the python script to be compiled.  *(full or relative)*
Must include .py in name.
```commandline
Python File Path:
```

Then asks for the name of the exe to compile to.  This will also be the name of the folder it creates in the `Output Directory.`

```
(leave empty to use name of .py file)
Exe Name:
```

### [d] Batch With Dependencies
Has an additional prompt to include files or directories ***parallel*** to the script to be compiled.
*(full or relative)*
The menu will enter into a loop of requesting files until the user enters a blank line.

```commandline
Include Dependency: path1
Include Dependency: path2
Include Dependency:
```
The compiler will copy the file structure exactly into the `Output Directory` containing the .exe

For example:

```commandline
Working Directory/          --->      Output Directory/
    script.py               --->          exe_name/
    dependency1             --->              exe_name.exe
    subdir/                 --->              dependency1
        dependency2         --->              subdir/
        dependency3         --->                  dependency2
                            --->                  dependency3
```

***Dependencies outside of the `Working Directory` will not work!***

## History Menu
```commandline
History
[1]- 
Script: C:\path\to\main.spec
Exe Name: Program3.exe
Destination: C:\other\path\to\outpath
[2]- 
Script: C:\path\to\main.py
Exe Name: Program2.exe
Destination: C:\other\path\to\outpath
Dependencies: C:\path\to\dependency.file
              C:\path\to\dependencies
```

### [*n*] Select Previous Command
Select previously run command.  Only the paths and names provided by the user
will be saved so any changes to the contents themselves will be updated in the 
compiled exe.

## Settings Menu
```commandline
Max History Length: 6
cwd: C:\Users\{username}\PycharmProjects\PyTools4Windows\project
outpath: C:\Users\{username}\PyTools4Windows

[h]- Command History Length
[w]- cwd
[d]- outpath
[e]- exit
```

### [w] Change Working Directory
Changes the directory that the python script and dependencies are contained in.
*(full path)*
```
('cwd' for current directory)
New cwd:
```
Enter `cwd` to assign the current woring directory.

### [d] Change Output Directory
Changes the directory to compile to.  *(full path)*
```
('cwd' for current directory)
New outpath:
```
Enter `cwd` to assign the current woring directory.