```
pip install pytools4windows.moviepymenu
```

Menu interface for common ffmpeg operations.


## Main Menu
```commandline
PyInstaller
[#]- History
[$]- Settings
[r]- image + audio -> mp4
[m]- mp4 -> mp3
[w]- Open Working Directory
[d]- Open Output Directory
[e]- exit
```

### [#] History Menu
List of previously run commands.
### [$] Settings Menu
View and change the settings.
### [r] Create mp4 from an image and audio file
Asks for the path to the image (.jpg, .png, or .gif)
```commandline
Image Path: 
```
Asks for the path to the audio (.wav or .mp3)
```commandline
Audio Path:
```
Then asks for the name of the mp4 to write.
```commandline
(leave empty to use name of audio file)
Mp4 Name: 
```
### [m] Get mp3 from mp4
Asks for the path to the mp4.
```commandline
Mp4 path:
```
Then asks for the name of the mp3 to write. 
```commandline
(leave empty to use name of mp4 file)
Mp3 Name: 
```
### [w] Open Working Directory
Open the saved working directory in explorer.
### [d] Open Output Directory
Open the saved output directory in explorer

## History Menu
```commandline
History
[1]- 
Operation: image + audio -> mp4
Image Path: C:\path\to\image.jpg
Audio Path: C:\path\to\audio.wav
Mp4 Name: Video.mp4
Destination: C:\other\path\to\outpath
[2]- 
Operation: mp4 -> mp3
Mp4 Path: C:\path\to\video.mp4
Mp3 Name: Audio.mp3
Destination: C:\other\path\to\outpath
```

### [*n*] Select Previous Command
Select previously run command.  Only the paths and names provided by the user
will be saved so any changes to the contents themselves will be updated in the ffmpeg operations

## Settings Menu
```commandline
Max History Length: 6
cwd: C:\path\to\files
outpath: C:\path\to\output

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