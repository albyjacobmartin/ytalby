import subprocess
import os
import re

OUTPUT_DIR = os.environ.get("YTALBY_OUTPUT", "output")  # ytdwnldr.bat points this at the Desktop

def safe_name(title):
    # strip characters Windows does not allow in filenames
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", title).strip(" .")[:100] or "video"

def get_codec(file_path, stream):
    cmd = [
        "ffprobe", "-v", "error",
        "-select_streams", stream,
        "-show_entries", "stream=codec_name",
        "-of", "default=noprint_wrappers=1:nokey=1",
        file_path
    ]
    try:
        return subprocess.check_output(cmd).decode().strip()
    except (OSError, subprocess.CalledProcessError):
        return None

def run_ffmpeg(cmd):
    try:
        subprocess.run(cmd, check=True)
        return True
    except (OSError, subprocess.CalledProcessError):
        print("FFmpeg failed")
        return False

def cleanup(*files):
    for f in files:
        if f and os.path.exists(f):
            os.remove(f)

def process(video_path, audio_path, name):
    """Make name.mp4 (video, or video+audio) or name.m4a (audio only)."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    final = os.path.join(OUTPUT_DIR, name + (".mp4" if video_path else ".m4a"))
    temp = final + ".part"
    cmd = ["ffmpeg", "-y"]
    for p in (video_path, audio_path):
        if p:
            cmd += ["-i", p]
    if video_path:
        if get_codec(video_path, "v:0") == "h264":
            cmd += ["-c:v", "copy"]
        else:
            cmd += ["-c:v", "libx264", "-crf", "18", "-preset", "medium"]
    else:
        cmd += ["-vn"]
    if audio_path:
        if get_codec(audio_path, "a:0") == "aac":
            cmd += ["-c:a", "copy"]
        else:
            cmd += ["-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += ["-an"]
    cmd += ["-f", "mp4", temp]
    if run_ffmpeg(cmd):
        os.replace(temp, final)
        print("Saved:", final)
    else:
        cleanup(temp)
    cleanup(video_path, audio_path)
