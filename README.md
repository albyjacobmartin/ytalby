# YTAlby - YouTube Downloader (CLI)

A fast and clean YouTube downloader built with Python.

---

## Features

- Video only (MP4 container - H.264 codec)
- Audio only (M4A container - AAC codec)
- Video + Audio merge (MP4 container - H.264 and AAC codec)
- Resolution selection (width or height of 1080 and above)
- Picks the original audio language, not a dub
- Automatic conversion using FFmpeg
- Clean CLI interface
- Safe processing (no corrupted files)
- Temporary file cleanup

---

## Requirements

### 1. FFmpeg (MANDATORY)

Install FFmpeg and add it to PATH.

#### Windows (Command Prompt):

```bash
winget install ffmpeg
```

Verify installation:

```bash
ffmpeg -version
```

### 2. Deno

yt-dlp uses Deno to get past YouTube's JavaScript checks. Without it, some formats may be missing (for example, lower audio quality) or downloads may fail.

#### Windows (Command Prompt):

```bash
winget install DenoLand.Deno
```

Open a new Command Prompt, then verify installation:

```bash
deno --version
```

---

## Usage

1. Create a folder.
2. Download `ytalby.exe` from **Releases** to that folder
3. Run (double click the .exe file):

```bash
ytalby.exe
```
4. When you download and run the release version, windows defender will give a pop up "unrecognized app". Click on "More info", then click on "Run anyway". It will open terminal.

5. Follow instructions:
   - Enter YouTube URL
   - Select mode (video/audio/both)
   - Select resolution
   - Confirm download

6. Once the download is completed, two folders will be generated in the folder: Output and Temp. The Output folder will store the final video or audio file, while the Temp folder will hold the raw downloaded data. This temporary data is used to process and create the final file, after which it will be automatically removed from the Temp folder.
---

## Output

Downloaded files will be saved in:

```
output/
 ├── <video title>_1920x1080.mp4
 ├── <video title>_2560x1440.mp4
 ├── <video title>.m4a
```

Files are named after the video title (and resolution for video). If the name is already taken, ` (2)` is added instead of overwriting.

---

## Alternate usage method (if you are a dev)

### Step 0:

Clone this repo to your device, then install Python 3 and the dependencies:

```bash
pip install -r requirements.txt
```

### Step 1:

Open **ytdwnldr.bat** in a text editor. The path on the `cd` line is the author's own folder, so replace it with the folder where you cloned this repo, or the launcher will not work:

```bash
cd /d "C:\Users\updatethispath\ytalby"
```

If you move the folder later, update this path again and recreate the shortcut from Step 2.

### Step 2:

- Create a shortcut for **ytdwnldr.bat** on Desktop.

- Right click on the shortcut, then click on Properties.

- Click on change icon, a pop up will come, click on OK.

- Another pop up will come, click on Browse.

- select **YouTube_icon.ico** from the folder, click on OK, then Apply, then again OK.

`ytdwnldr.bat` saves the final file to your Desktop (it sets the `YTALBY_OUTPUT` environment variable; to use another folder, edit that line in the `.bat`). It also updates yt-dlp every time it starts, so YouTube changes are picked up automatically.

To run the tests: `python test_selector.py`
---
### Result:

Now you will have a shortcut on Desktop with YouTube icon. when you double click on that shortcut, the terminal will open and you can follow the instruction to download the video or audio that you want. The final file will be saved on Desktop (for easy access). Now you are running from Desktop, and the result will also be saved in Desktop.

---
## How It Works

1. Extract formats using yt-dlp.
2. Select best streams, preferring H.264 (video) and AAC (audio).
3. Download video & audio.
4. If the streams are already H.264 / AAC, they are copied as they are (fast, no quality loss). Otherwise they are converted to H.264 / AAC.
5. Merge into MP4 container.

---

## Notes

- Only resolutions where the width or height is **at least 1080** are listed.
- If the conversion fails, the downloaded files are kept in the Temp folder.
- HDR is used only if there is no standard version; it is converted to 8-bit, so colours may look dull.
- YouTube offers H.264 only up to 1080p. Higher resolutions (1440p, 4K) are marked "no H.264, will re-encode" in the resolution list, and conversion can take a long time.
- FFmpeg must be installed.

---

## Message from Author
If you are having any issues/confusion, feel free to contact me through LinkedIn.
If you like this project, support by giving a star for this repo.
