from selector import get_available_resolutions, select_video, select_audio, score_video_format
import os
import tempfile
import yt_dlp
import converter
import downloader
from converter import safe_name
from main import estimate_size

vf = [
    {"width": 640, "height": 360, "vcodec": "avc1", "tbr": 1000},
    {"width": 1920, "height": 1080, "vcodec": "avc1.64", "tbr": 2000},
    {"width": 1920, "height": 1080, "vcodec": "vp9", "tbr": 1500},
    {"width": 3840, "height": 2160, "vcodec": "av01", "tbr": None},
    {"width": None, "height": None, "vcodec": "avc1", "tbr": 1},
]
assert get_available_resolutions(vf) == [(1920, 1080), (3840, 2160)]
# listed when either side is 1080+: widescreen film and vertical Short
assert get_available_resolutions([{"width": w, "height": h} for w, h in ((1920, 800), (720, 1280), (640, 360))]) == [(720, 1280), (1920, 800)]
assert score_video_format({"vcodec": "av01", "tbr": None}) == 300  # tbr=None must not crash
assert select_video(vf, (1920, 1080))["vcodec"] == "avc1.64"  # higher bitrate + avc1 beats vp9

af = [{"acodec": "opus", "abr": 100}, {"acodec": "mp4a.40.2", "abr": 129}]
assert select_audio(af)["acodec"] == "mp4a.40.2"
assert select_audio([]) is None
# native codecs win even with a much higher bitrate on the other codec
assert select_audio([{"acodec": "opus", "abr": 250}, {"acodec": "mp4a.40.2", "abr": 48}])["acodec"] == "mp4a.40.2"
assert select_video([{"width": 1920, "height": 1080, "vcodec": "vp9", "tbr": 9000}, {"width": 1920, "height": 1080, "vcodec": "avc1.64", "tbr": 500}], (1920, 1080))["vcodec"] == "avc1.64"
# no H.264 at this height: fall back to the best other codec
assert select_video([{"width": 3840, "height": 2160, "vcodec": "vp9", "tbr": 9000}, {"width": 3840, "height": 2160, "vcodec": "av01", "tbr": 100}], (3840, 2160))["vcodec"] == "vp9"

assert estimate_size({"tbr": None}, {"abr": None}, 100) == "Unknown"  # used to raise TypeError
assert estimate_size({"tbr": 800}, {"abr": 128}, 1024) == "about 113.28 MB"
assert estimate_size({"filesize": 1024 ** 2, "tbr": 9999}, None, 100) == "1.00 MB"  # real size beats bitrate
assert estimate_size({"tbr": None}, {"filesize": 5}, 100) == "Unknown"

# original language beats a dub with a higher bitrate; normal beats DRC
dubs = [
    {"format_id": "140-8", "acodec": "mp4a.40.2", "abr": 130, "language_preference": -1},
    {"format_id": "140-drc", "acodec": "mp4a.40.2", "abr": 129, "language_preference": 10},
    {"format_id": "140-1", "acodec": "mp4a.40.2", "abr": 129, "language_preference": 10},
]
assert select_audio(dubs)["format_id"] == "140-1"

# SDR beats HDR, direct download beats streaming; HDR still used when it is the only one
uhd = {"width": 3840, "height": 2160, "vcodec": "vp09"}
hdr = {**uhd, "tbr": 9000, "filesize": 9, "dynamic_range": "HDR10"}
hls = {**uhd, "tbr": 8000, "filesize": None, "dynamic_range": "SDR"}
direct = {**uhd, "tbr": 4000, "filesize": 5, "dynamic_range": "SDR"}
assert select_video([hdr, hls, direct], (3840, 2160)) is direct
assert select_video([hdr], (3840, 2160)) is hdr

with tempfile.TemporaryDirectory() as tmp:
    converter.OUTPUT_DIR = tmp
    downloader.TEMP_DIR = tmp
    raw = os.path.join(tmp, "raw.m4a")
    open(raw, "w").close()
    converter.get_codec = lambda *a: "aac"

    converter.run_ffmpeg = lambda cmd: False
    assert converter.process(None, raw, "t") is False
    assert os.listdir(tmp) == ["raw.m4a"]  # a failed conversion keeps the download

    def fake_ffmpeg(cmd):
        open(cmd[-1], "w").close()
        return True
    converter.run_ffmpeg = fake_ffmpeg
    open(os.path.join(tmp, "t.m4a"), "w").close()
    assert converter.process(None, raw, "t") is True
    assert sorted(os.listdir(tmp)) == ["t (2).m4a", "t.m4a"]  # no overwrite

    # a failed download removes its own pieces only
    def failing_download(self, urls):
        open(os.path.join(tmp, "a.mp4.part"), "w").close()
        raise yt_dlp.utils.DownloadError("x")
    yt_dlp.YoutubeDL.download = failing_download
    try:
        downloader.download_stream("u", "1", "a.mp4")
        assert False, "should have raised"
    except yt_dlp.utils.DownloadError:
        pass
    assert sorted(os.listdir(tmp)) == ["t (2).m4a", "t.m4a"]

assert safe_name('a<b>:"c"/d?') == "a_b___c__d_"
assert safe_name("...") == "video"
print("ok")
