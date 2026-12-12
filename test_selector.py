from selector import get_available_resolutions, select_video, select_audio, score_video_format
from converter import safe_name
from main import estimate_size

vf = [
    {"height": 720, "vcodec": "avc1", "tbr": 1000},
    {"height": 1080, "vcodec": "avc1.64", "tbr": 2000},
    {"height": 1080, "vcodec": "vp9", "tbr": 1500},
    {"height": 2160, "vcodec": "av01", "tbr": None},
    {"height": None, "vcodec": "avc1", "tbr": 1},
]
assert get_available_resolutions(vf) == [1080, 2160]  # 1080p+ only, by design
assert score_video_format({"vcodec": "av01", "tbr": None}) == 300  # tbr=None must not crash
assert select_video(vf, 1080)["vcodec"] == "avc1.64"  # higher bitrate + avc1 beats vp9

af = [{"acodec": "opus", "abr": 100}, {"acodec": "mp4a.40.2", "abr": 129}]
assert select_audio(af)["acodec"] == "mp4a.40.2"
assert select_audio([]) is None
# native codecs win even with a much higher bitrate on the other codec
assert select_audio([{"acodec": "opus", "abr": 250}, {"acodec": "mp4a.40.2", "abr": 48}])["acodec"] == "mp4a.40.2"
assert select_video([{"height": 1080, "vcodec": "vp9", "tbr": 9000}, {"height": 1080, "vcodec": "avc1.64", "tbr": 500}], 1080)["vcodec"] == "avc1.64"
# no H.264 at this height: fall back to the best other codec
assert select_video([{"height": 2160, "vcodec": "vp9", "tbr": 9000}, {"height": 2160, "vcodec": "av01", "tbr": 100}], 2160)["vcodec"] == "vp9"

assert estimate_size({"tbr": None}, {"abr": None}, 100) == "Unknown"  # used to raise TypeError
assert estimate_size({"tbr": 800}, {"abr": 128}, 1024) == "116.00 MB"

assert safe_name('a<b>:"c"/d?') == "a_b___c__d_"
assert safe_name("...") == "video"
print("ok")
