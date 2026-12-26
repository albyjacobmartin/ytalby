import yt_dlp

def get_video_info(url: str):
    ydl_opts = {
        "quiet": True,  # errors and warnings are still shown
        "skip_download": True,
        "noplaylist": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
    return info

def extract_formats(info):
    formats = info.get("formats", [])
    video_formats = []
    audio_formats = []
    for f in formats:
        if f.get("vcodec") and f.get("vcodec") != "none":
            video_formats.append({
                "format_id": f.get("format_id"),
                "ext": f.get("ext"),
                "width": f.get("width"),
                "height": f.get("height"),
                "vcodec": f.get("vcodec"),
                "tbr": f.get("tbr"),
                "filesize": f.get("filesize"),
                "dynamic_range": f.get("dynamic_range"),
            })
        if f.get("acodec") and f.get("acodec") != "none" and f.get("vcodec") == "none":
            audio_formats.append({
                "format_id": f.get("format_id"),
                "ext": f.get("ext"),
                "acodec": f.get("acodec"),
                "abr": f.get("abr"),
                "filesize": f.get("filesize"),
                "language_preference": f.get("language_preference"),
            })
    return video_formats, audio_formats
