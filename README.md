# YouTube Shorts Workspace

A Windows toolkit for turning long YouTube compilations into clean,
watermark-free 1080x1920 Shorts.

## What it does

- **Download** videos from a URL list with `yt-dlp`; Shorts links and long
  videos go into separate source folders and already-downloaded IDs are skipped.
- **Split** long compilations into individual short clips with PySceneDetect.
  Copy mode is fast but keyframe-bound; precise mode re-encodes for exact cuts.
- **Render** a clip to 1080x1920: remove the old watermark, upscale low-resolution
  sources, burn in the new `@kesitler-dunyasi-1` label, and keep the original fps
  and audio.
- **Upload** finished files from `final versions\` with the YouTube Data API
  (private by default; optional scheduled publish). The `youtube-publish` skill
  requires your confirmation of title, description, tags, privacy, and thumbnail
  before every upload. See `UPLOAD_SETUP.md`.

The visible launchers live in `elraenn\` (`DOWNLOAD.bat`, `SPLIT.bat`,
`RENDER NEW.bat`). The scripts, URL list, masks, and optional models live in the
hidden `elraenn\.harness\` folder; you normally do not edit them by hand.

## Folder structure

```text
youtube\
  README.md, SETUP.md, requirements.txt, .gitignore
  agent-setup\                 installer and OpenCode agent/skill templates
  elraenn\
    DOWNLOAD.bat, SPLIT.bat, RENDER NEW.bat
    .harness\                  scripts, URL list, masks, models
    original clips\
      Elraenn\                 downloaded Shorts
      RRaenee\                 downloaded long videos
    results after editing\
      final versions\          the ONLY folder to upload from
  possible videos\             local link documents (not tracked)
```

Empty folders are kept in Git with `.gitkeep` files. Videos, models, and generated
stills are ignored; recreate them with the downloader and renderer.

## Quick start

If you are sending this to a friend, send **[FRIEND_MESSAGE.txt](FRIEND_MESSAGE.txt)** — it contains the repo link and the exact prompt to paste into their OpenCode agent. Direct links to every tool are in **[FILES.md](FILES.md)**.

See **[SETUP.md](SETUP.md)** for the full paste-to-your-agent guide: prerequisites,
install, OpenCode App connection, MCP check, GitHub steps, and safe test renders.

Everyday flow: put links in `elraenn\.harness\urls.txt` → run `DOWNLOAD.bat` →
run `SPLIT.bat` on a compilation → drag a clip onto `RENDER NEW.bat` → upload only
from `elraenn\results after editing\final versions\`.

## Requirements

- Windows, Python 3.10+, Node.js.
- Downloading/splitting: `yt-dlp`, `imageio-ffmpeg`, `opencv-python-headless`,
  `numpy`, `pillow`, `scenedetect`.
- Rendering: NVIDIA GPU with CUDA + NVENC, PyTorch, `spandrel`, and the
  Real-ESRGAN x4 model (the installer handles these after you approve).

## Not in Git

- MP4/MKV/MOV and audio files.
- Model weights (`*.pth`, `*.onnx`, etc.).
- Generated frames, previews, comparison images, logs, and download archives.
- Your personal URL lists and `possible videos\` documents.

## Legal / TOS note

Downloading from YouTube may violate YouTube's Terms of Service and applicable
copyright law. Only download content you own or have explicit permission to use,
respect creators' rights and local law, and use these tools at your own risk.
