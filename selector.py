def get_available_resolutions(video_formats):
    # (width, height) pairs where either side is 1080 or more
    sizes = {(v["width"], v["height"]) for v in video_formats if v["width"] and v["height"]}
    return sorted((s for s in sizes if max(s) >= 1080), key=lambda s: s[0] * s[1])

def has_h264(video_formats, resolution):
    return any(f["vcodec"].startswith("avc1") and (f["width"], f["height"]) == resolution for f in video_formats)

def select_resolution(resolutions, video_formats):
    print("\nAvailable Resolutions:")
    for i, r in enumerate(resolutions):
        note = "" if has_h264(video_formats, r) else "  (no H.264, will re-encode)"
        print(f"{i}. {r[0]}x{r[1]}{note}")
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
    candidates = [v for v in video_formats if (v["width"], v["height"]) == resolution]
    if not candidates:
        print("No video found")
        return None
    pool = [v for v in candidates if v.get("dynamic_range") in (None, "SDR")] or candidates
    # H.264 first so ffmpeg can copy the stream; VP9/AV1 only if no H.264 exists
    pool = [v for v in pool if v["vcodec"].startswith("avc1")] or pool
    # direct downloads report a real size; streaming ones only an inflated peak bitrate
    pool = [v for v in pool if v.get("filesize")] or pool
    best = max(pool, key=score_video_format)
    print(f"\nSelected Video: {best['width']}x{best['height']} | {best['vcodec']}")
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
    # yt-dlp ranks the original language above dubs
    def rank(a):
        pref = a.get("language_preference")
        return -1 if pref is None else pref
    top = max(map(rank, audio_formats))
    pool = [a for a in audio_formats if rank(a) == top]
    # AAC first so ffmpeg can copy the stream; Opus etc. only if no AAC exists
    pool = [a for a in pool if a["acodec"].startswith("mp4a")] or pool
    # DRC tracks have their loudness range compressed
    pool = [a for a in pool if not a.get("format_id", "").endswith("-drc")] or pool
    best = max(pool, key=score_audio_format)
    print(f"Selected Audio: {best['acodec']} ({best['abr']} kbps)")
    return best
