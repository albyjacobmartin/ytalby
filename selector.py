def get_available_resolutions(video_formats):
    return sorted(
        list({v["height"] for v in video_formats if v["height"] and v["height"] >= 1080})
    )

def has_native(formats, key, prefix, height=None):
    return any(f[key].startswith(prefix) and (height is None or f["height"] == height) for f in formats)

def select_resolution(resolutions, video_formats):
    print("\nAvailable Resolutions:")
    for i, r in enumerate(resolutions):
        note = "" if has_native(video_formats, "vcodec", "avc1", r) else "  (no H.264, will re-encode)"
        print(f"{i}. {r}p{note}")
    while True:
        try:
            choice = int(input("\nSelect resolution: "))
            if 0 <= choice < len(resolutions):
                return resolutions[choice]
        except ValueError:
            pass
        print("Invalid choice.")

#VIDEO
def score_video_format(f):
    score = (f.get("tbr") or 0) * 2
    vcodec = f.get("vcodec", "")
    if "av01" in vcodec:
        score += 300
    elif "vp9" in vcodec:
        score += 200
    elif "avc1" in vcodec:
        score += 100
    return score

def select_video(video_formats, resolution):
    candidates = [v for v in video_formats if v["height"] == resolution]
    if not candidates:
        print("No video found")
        return None
    # H.264 first so ffmpeg can copy the stream; VP9/AV1 only if no H.264 exists
    pool = [v for v in candidates if v["vcodec"].startswith("avc1")] or candidates
    best = max(pool, key=score_video_format)
    print(f"\nSelected Video: {best['height']}p | {best['vcodec']}")
    return best

#AUDIO
def score_audio_format(f):
    score = (f.get("abr") or 0) * 2
    acodec = f.get("acodec") or ""
    if "mp4a" in acodec:
        score += 200
    elif "opus" in acodec:
        score += 150
    return score

def select_audio(audio_formats):
    if not audio_formats:
        print("No audio formats found")
        return None
    # AAC first so ffmpeg can copy the stream; Opus etc. only if no AAC exists
    pool = [a for a in audio_formats if a["acodec"].startswith("mp4a")] or audio_formats
    best = max(pool, key=score_audio_format)
    print(f"Selected Audio: {best['acodec']} ({best['abr']} kbps)")
    return best
