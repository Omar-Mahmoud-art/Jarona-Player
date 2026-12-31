![JARONA](https://i.postimg.cc/HL68fvFn/JARONA.jpg)
# JARONA PLAYER
A simple music player project I made mostly to learn QT
> (yes i am a deltarune fan)
## WHAT DOES IT OFFER
1. A ui made with **QT designer** (it is hella good idk why people don't use it)
2. the ability to play music and even upload lyrics
3. the ability to download music from youtube and soundcloud and probably way more *(haven't tested)*

![Screenshot-2026-12-21-002707.png](https://github.com/Omar-Mahmoud-art/Jarona-Player/blob/main/IMAGES/Screenshot%202026-12-31%20092546.png?raw=true)

4. Auto lyrics selection and lyrical mode (which i am proud of)
5. Simple to use UI

![Screenshot-2026-12-21-002757.png](https://github.com/Omar-Mahmoud-art/Jarona-Player/blob/main/IMAGES/Screenshot%202026-12-31%20092727.png?raw=true)

-# image of lyrical mode (top right)

6. Playlists and saving playlists
7. shuffling
8. Drag and drop audio into it
9. The ability to play audio as a default audio player
10. **TART SUGGESTION** - Download playlists
11. **TART SUGGESTION** - Loop a specific part of a song
## How to set it up
- Download the demo in releases
- open JaronaPlayer.exe
- Enjoy

## How it was made?
- So, I used python with PyQT6 for the main windows and UI
- and I also used yt dlp (with its own ffmpeg feature) to get stream links and download music along with their subtitles/lyrics online
- not to mention the default python libraries (such as sys, os, urllib, html, and so on)
- I made it with visual studio code
- I also made the ui with QT designer
> QT DESIGNER >>>> MANUAL PYQT *or at least i think so i didn't try manual pyqt lol*
- The entire project took about 4 days of work *(technically a week with 2 days off)*

## Download?
- in the releases Page
- **"Final Demo"** it is called
- Download the **jaronaplayer.exe** file
- After it downloads open it
- I am pretty sure you don't have to install anything else

## If you wanna build it form scratch
- You must have [python](https://www.python.org/downloads/) installed (idk if a specific version is required but i built it with python 3.15.2)
- You also should install pyqt6, ytdlp and superqt
```
pip install PyQt6 yt-dlp superqt
```
- You should also install ffmpeg (the exe packages it but since you are building from source then you have to install it)
```
winget install Gyan.FFmpeg
```
- Copy ffmpeg.exe and ffprobe.exe from its directory to the code directory
- Also install [deno's](https://github.com/denoland/deno) js runtime and copy deno.exe into the directory
- Install pyinstaller
```
pip install pyinstaller
```
- Build with this command:
```
PyInstaller --noconsole --onefile --name "JaronaPlayer" --icon=JARONA.ico --add-data "lyrical.ui;." --add-data "LYRICS.ui;." --add-data "OPEN.ui;." --add-data "JARONA.png;." --add-binary "ffmpeg.exe;." --add-binary "ffprobe.exe;." --add-binary "deno.exe;." --collect-all yt_dlp --collect-all yt_dlp_ejs --collect-all superqt --collect-data PyQt6 --hidden-import PyQt6.QtMultimedia --hidden-import PyQt6.QtOpenGLWidgets --hidden-import certifi jarona.py
```

## OTHER STUFF I WOULD ADD IF I CAME BACK TO IT
- Probably better UI
- the visualizer thing that i wrote about in past releases
- video cabability
- fix the lyrical mode bugs

## AI DISCLOSURE
- I used AI to understand how some QT commands work
- I also used AI for the resource_path helper
- I didn't use (or at least lazily use) ctrl + c and ctrl + v when it came to using AI to learn
- I lessened on using AI around day 3 after I got used to how QT worked

## Extras
- this genuinely started off as me simply learning QT but i eventually grew to love it with all my heart
- some parts can be a little buggy and some parts aren't polished in a way I wanted
- I will come back to it but i have other projects I wanna work on and I am too busy but i am not abandoning it.
