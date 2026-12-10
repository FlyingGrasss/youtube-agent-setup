# File Index

Repo: <https://github.com/FlyingGrasss/youtube-agent-setup>

## Start here

- [FRIEND_MESSAGE.txt](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/FRIEND_MESSAGE.txt) — Turkish copy-paste message for a friend
- [SETUP.md](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/SETUP.md) — full Windows + OpenCode setup
- [README.md](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/README.md) — project overview
- [UPLOAD_SETUP.md](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/UPLOAD_SETUP.md) — optional YouTube API upload setup

## Everyday launchers

- [DOWNLOAD.bat](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/elraenn/DOWNLOAD.bat) — download links from `urls.txt`
- [SPLIT.bat](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/elraenn/SPLIT.bat) — split a long compilation into clips
- [RENDER NEW.bat](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/elraenn/RENDER%20NEW.bat) — watermark removal + 1080x1920 render
- [UPLOAD.bat](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/elraenn/UPLOAD.bat) — optional YouTube API upload

## Scripts

- [download.py](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/elraenn/.harness/download.py)
- [split_scenes.py](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/elraenn/.harness/split_scenes.py)
- [one_click.py](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/elraenn/.harness/one_click.py)
- [youtube_upload.py](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/elraenn/.harness/youtube_upload.py)
- [make_overlay.py](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/elraenn/.harness/make_overlay.py)

## Watermark assets

- [alpha_1.png](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/elraenn/.harness/alpha_1.png)
- [alpha_2.png](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/elraenn/.harness/alpha_2.png)
- [watermark_overlay.png](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/elraenn/.harness/watermark_overlay.png)

## Agent setup

- [install.ps1](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/agent-setup/install.ps1)
- [opencode.template.jsonc](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/agent-setup/opencode.template.jsonc)
- [agents/](https://github.com/FlyingGrasss/youtube-agent-setup/tree/main/agent-setup/agents)
- [skills/](https://github.com/FlyingGrasss/youtube-agent-setup/tree/main/agent-setup/skills)
- [youtube-publish skill](https://github.com/FlyingGrasss/youtube-agent-setup/blob/main/agent-setup/skills/youtube-publish/SKILL.md)
- [commands/](https://github.com/FlyingGrasss/youtube-agent-setup/tree/main/agent-setup/commands)

## Folders

- [elraenn/](https://github.com/FlyingGrasss/youtube-agent-setup/tree/main/elraenn)
- [original clips/Elraenn/](https://github.com/FlyingGrasss/youtube-agent-setup/tree/main/elraenn/original%20clips/Elraenn)
- [original clips/RRaenee/](https://github.com/FlyingGrasss/youtube-agent-setup/tree/main/elraenn/original%20clips/RRaenee)
- [final versions/](https://github.com/FlyingGrasss/youtube-agent-setup/tree/main/elraenn/results%20after%20editing/final%20versions)

Videos and model weights are intentionally not in Git. The downloader recreates
the videos, and `agent-setup/install.ps1` downloads `RealESRGAN_x4plus.pth` when
an NVIDIA GPU is present.
