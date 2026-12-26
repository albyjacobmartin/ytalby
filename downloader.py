import yt_dlp
import glob
import os
import uuid

TEMP_DIR = "temp"

def generate_filename(prefix, ext):
    return f"{prefix}_{uuid.uuid4().hex[:8]}.{ext}"

def download_stream(url, format_id, filename):
    os.makedirs(TEMP_DIR, exist_ok=True)
    ydl_opts = {
        "format": format_id,
        "outtmpl": os.path.join(TEMP_DIR, filename),
        "noplaylist": True,
        "quiet": True,  # errors and warnings are still shown
        "noprogress": False,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            ydl.download([url])
        except yt_dlp.utils.DownloadError:
            for leftover in glob.glob(os.path.join(TEMP_DIR, filename + "*")):
                os.remove(leftover)
            raise

def download_video(url, video_format):
    filename = generate_filename("video", video_format.get("ext", "mp4"))
    print("\nDownloading video...")
    download_stream(url, video_format["format_id"], filename)
    return os.path.join(TEMP_DIR, filename)

def download_audio(url, audio_format):
    filename = generate_filename("audio", audio_format.get("ext", "m4a"))
    print("Downloading audio...")
    download_stream(url, audio_format["format_id"], filename)
    return os.path.join(TEMP_DIR, filename)