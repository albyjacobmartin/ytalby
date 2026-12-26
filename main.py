from yt_dlp.utils import DownloadError
from extractor import get_video_info, extract_formats
from downloader import download_video, download_audio
from selector import get_available_resolutions, select_resolution, select_video, select_audio
from converter import process, safe_name, cleanup

def estimate_size(video, audio, duration):
    total, prefix = 0, ""
    for stream, rate in ((video, "tbr"), (audio, "abr")):
        if not stream:
            continue
        size = stream.get("filesize")
        if not size:
            size = (stream.get(rate) or 0) * 1000 / 8 * duration
            prefix = "about "
        if not size:
            return "Unknown"
        total += size
    return f"{prefix}{total / 1024 ** 2:.2f} MB"

def confirm():
    return input("\nProceed? (y/n): ").lower() == "y"

def select_mode():
    print("\nMode:\n1. Video\n2. Audio\n3. Both")
    while True:
        m = input("Choice: ")
        if m in ["1", "2", "3"]:
            return m

def main():
    print("\n==== YouTube Downloader ====\n")
    url = input("Enter URL:\n> ").strip()
    if not url:
        print("Invalid URL")
        return
    print("\nFetching info...")
    try:
        info = get_video_info(url)
    except DownloadError:
        return  # yt-dlp has already printed the reason
    video_formats, audio_formats = extract_formats(info)
    duration = info.get("duration") or 0
    mode = select_mode()
    video = None
    audio = None
    name = safe_name(info.get("title") or "video")
    if mode in ["1", "3"]:
        resolutions = get_available_resolutions(video_formats)
        if not resolutions:
            print("No resolution with a side of 1080 or more available")
            return
        res = select_resolution(resolutions, video_formats)
        video = select_video(video_formats, res)
        if not video:
            return
        name += f"_{res[0]}x{res[1]}"
    if mode in ["2", "3"]:
        audio = select_audio(audio_formats)
        if not audio:
            return
    print(f"\nDownload size: {estimate_size(video, audio, duration)}")
    if not confirm():
        print("Cancelled.")
        return
    video_path = None
    try:
        video_path = download_video(url, video) if video else None
        audio_path = download_audio(url, audio) if audio else None
    except DownloadError:
        cleanup(video_path)
        print("\nDownload failed, nothing was saved.")
        return
    print("\nProcessing...")
    if process(video_path, audio_path, name):
        print("\nDone!")

if __name__ == "__main__":
    main()
