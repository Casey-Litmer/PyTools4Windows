import subprocess as sp, os
import wave
from dataclasses import dataclass
from menucmd import Menu, Colors as C
from menucmd.cfgutil import MenuConfig, HistoryData, DirectoryData, ConfigColors
from macrolibs.filemacros import get_script_dir

# Colors
TEXT_COLOR = C.LIGHT_GRAY
DEFAULT_COLOR = C.LIGHT_GREEN + C.BOLD
ERROR_COLOR = C.RED
HISTORY_COLOR = C.CYAN + C.BOLD

#==================================================================================
# CFG
#==================================================================================
@dataclass
class AppConfig(DirectoryData, HistoryData):
    pass

cwd = os.getcwd()

cfg = MenuConfig(
    config_path = os.path.join(get_script_dir(), "config.json"),
    default_config = AppConfig(
        dirs = {
            "cwd": ("w", cwd),
            "outpath": ("d", cwd)
        }
    ),
    colors = ConfigColors(
        settings_color = C.YELLOW + C.BOLD,
        history_color = HISTORY_COLOR
    )
)

#==================================================================================
# User Input
#==================================================================================
def input_path_factory(prompt: str, extensions: list[str]):
    """Creates input prompt for arbitrary paths and verify the extensions and existence."""
    def input_path(config: AppConfig):
        path = ""

        while True:
            path = input(f"{DEFAULT_COLOR}{prompt}{C.END}").strip("\"'")

            # Break if empty
            if not path:
                return Menu.escape

            # Try again if wrong file type
            if not path.endswith(tuple(extensions)):
                if not extensions:
                    ext_text = ""
                elif len(extensions) == 1:
                    ext_text = extensions[0]
                elif len(extensions) == 2:
                    ext_text = f"{extensions[0]} or {extensions[1]}"
                else:
                    ext_text = f"{', '.join(extensions[:-1])}, or {extensions[-1]}"
                print(f"{ERROR_COLOR}'{path}' is not a {ext_text} file.{C.END}")
                continue
                
            # Convert to absolute path
            full_path = os.path.join(config.dirs["cwd"][1], path)
            path = full_path if os.path.exists(full_path) else path

            if not os.path.exists(path):
                print(f"{ERROR_COLOR}Path '{path}' does not exist.{C.END}")
                continue
            break

        return path
    return input_path

#==================================================================================
input_image_path = input_path_factory("Image Path: ", [".jpg", ".png", ".gif"])
input_audio_path = input_path_factory("Audio Path: ", [".wav", ".mp3"])
input_mp4_path = input_path_factory("Mp4 Path: ", ["mp4"])

#==================================================================================
# Album Upload
#==================================================================================
def input_mp4_name(audio_path: str) -> str:
    """Input mp4 name and default to audio file name if empty."""
    print(f"{TEXT_COLOR + C.ITALIC}(leave empty to use name of audio file){C.END}")
    mp4_name = input(f"{DEFAULT_COLOR}Mp4 Name:{C.END} ")
    mp4_name = mp4_name if mp4_name else os.path.basename(audio_path)[:-4]
    mp4_name = mp4_name if mp4_name.endswith('.mp4') else mp4_name + ".mp4"
    return mp4_name

#==================================================================================
def make_command_for_upload_album(config: AppConfig, image_path: str, audio_path: str, mp4_name: str) -> dict:
    """Packs information into format for upload_album and history items."""
    return { 
        "__type__": "upload_album", 
        "image_path": image_path,
        "audio_path": audio_path,
        "mp4_name": mp4_name,
        "outpath": config.dirs["outpath"][1]
    }

#==================================================================================
def upload_album(command: dict):
    """Combine an image and audio file into mp4 for album uploads"""
    image_path = command["image_path"]
    audio_path = command["audio_path"]
    mp4_name = command["mp4_name"]
    output_path = command["outpath"]

    # Make mp4 path
    mp4_path = os.path.join(output_path, mp4_name)

    # Setup Moviepy components
    from moviepy import ImageClip, AudioFileClip
    image_clip = ImageClip(image_path)
    audio_clip = AudioFileClip(audio_path)

    # Set the duration of the image clip to match the audio clip
    image_clip = image_clip.with_duration(audio_clip.duration)

    # Set the audio of the image clip
    video_clip = image_clip.with_audio(audio_clip)

    # Get audio codec and prepare high-quality FFmpeg parameters
    audio_type = audio_path.split('.')[-1]
    audio_codec = {"mp3":"libmp3lame", "wav":"aac"}[audio_type]

    # Build FFmpeg parameters for highest quality audio
    ffmpeg_params = ["-b:a", "320k"]  # Maximum AAC bitrate (320kbps)
        
    # Preserve sample rate for WAV files (44100Hz in your case)
    if audio_type == "wav":
        with wave.open(audio_path, 'rb') as wav_file:
            sample_rate = str(wav_file.getframerate())
        wav_file.close()
        ffmpeg_params.extend(["-ar", sample_rate])

    # Write the final video file with highest quality audio settings
    video_clip.write_videofile(mp4_path,
                                codec="libx264",
                                audio_codec=audio_codec,
                                fps=8,
                                ffmpeg_params=ffmpeg_params
                                )

#==================================================================================
# Rip Audio from mp4
#==================================================================================
def input_mp3_name(mp4_path: str) -> str:
    """Input mp3 name and default to mp4 file name if empty."""
    print(f"{TEXT_COLOR + C.ITALIC}(leave empty to use name of mp4 file){C.END}")
    mp3_name = input(f"{DEFAULT_COLOR}Mp3 Name:{C.END} ")
    mp3_name = mp3_name if mp3_name else os.path.basename(mp4_path)[:-4]
    mp3_name = mp3_name if mp3_name.endswith('.mp3') else mp3_name + ".mp3"
    return mp3_name

#==================================================================================
def make_command_for_rip_audio(config: AppConfig, mp4_path: str, mp3_name: str) -> dict:
    """Packs information into format for rip_audio_from_mp4 and history items."""
    return { 
        "__type__": "rip_audio_from_mp4", 
        "mp4_path": mp4_path,
        "mp3_name": mp3_name,
        "outpath": config.dirs["outpath"][1]
    }

#==================================================================================
def rip_audio_from_mp4(command: dict):
    """Get mp3 from mp4 file"""
    mp4_path = command["mp4_path"]
    mp3_name = command["mp3_name"]
    output_path = command["outpath"]

    # Make mp3 path
    mp3_path = os.path.join(output_path, mp3_name)

    # Setup Moviepy components
    from moviepy import VideoFileClip
    video = VideoFileClip(mp4_path)

    if video.audio:
        video.audio.write_audiofile(mp3_path, codec="libmp3lame")
        print(f"{DEFAULT_COLOR}MP3 saved to {mp3_path}{C.END}")
    else:
        print(f"{ERROR_COLOR}No audio found in the video.{C.END}")

    video.close()

#==================================================================================
# Utils
#==================================================================================
def print_history_item(command: dict[str, str]) -> str:
    """display_as for history menu list"""
    match command["__type__"]:
        case "upload_album":             
            return f"{C.END}\n{HISTORY_COLOR+C.BOLD}Operation: {C.END+TEXT_COLOR+C.ITALIC+C.UNDERLINE}image + audio -> mp4{C.END}" \
                + f"\n{HISTORY_COLOR+C.BOLD}Image Path: {C.END}{command["image_path"]}" \
                + f"\n{HISTORY_COLOR+C.BOLD}Audio Path: {C.END}{command["audio_path"]}" \
                + f"\n{HISTORY_COLOR+C.BOLD}Mp4 Name: {C.END}{command["mp4_name"]}" \
                + f"\n{HISTORY_COLOR+C.BOLD}Destination: {C.END}{command["outpath"]}" 
        case "rip_audio_from_mp4":             
            return f"{C.END}\n{HISTORY_COLOR+C.BOLD}Operation: {C.END+TEXT_COLOR+C.ITALIC+C.UNDERLINE}mp4 -> mp3{C.END}" \
                + f"\n{HISTORY_COLOR+C.BOLD}Mp4 Path: {C.END}{command["mp4_path"]}" \
                + f"\n{HISTORY_COLOR+C.BOLD}Mp3 Name: {C.END}{command["mp3_name"]}" \
                + f"\n{HISTORY_COLOR+C.BOLD}Destination: {C.END}{command["outpath"]}"
        case _:
            return f"{ERROR_COLOR}Error: malformed data{C.END}"

#==================================================================================
def run_from_history(command: dict):
    """Choose operation to run from history item"""
    match command["__type__"]:
        case "upload_album":             
            upload_album(command)
        case "rip_audio_from_mp4":             
            rip_audio_from_mp4(command)
        case _:
            print(f"{ERROR_COLOR}Error: malformed data{C.END}")


#==================================================================================
def open_dir(config: AppConfig, key: str) -> None:
    """Opens directory in explorer"""
    sp.run(["explorer", config.dirs[key][1]])