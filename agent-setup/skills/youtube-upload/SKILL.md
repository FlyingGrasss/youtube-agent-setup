---
name: YouTube Upload
description: Upload the latest finished YouTube Shorts renders to a working file host when new.fileditch.com is unavailable; verifies files, confirms selection, uploads, and returns links.
---

# YouTube Upload

Use when the user asks to upload, share, or send the latest finished YouTube videos, or wants a replacement for `new.fileditch.com`.

## Host status (verified 2026-11-29)

- `new.fileditch.com`: **uploads closed** ("Uploads closed until further notice"). Check <https://new.fileditch.com> first; use it only if it reopens.
- `pomf2.lain.la`: primary fallback. `curl.exe -sS -F "files[]=@<path>" https://pomf2.lain.la/upload.php` returns JSON with `files[0].url`. Max 1 GiB, no account, files kept permanently.
- `uguu.se`: secondary fallback. `curl.exe -sS -F "files[]=@<path>" https://uguu.se/upload.php` returns JSON with `files[0].url`. Max 128 MiB, files expire after 3 hours.
- `tmpfiles.org`: tertiary fallback. `curl.exe -sS -F "file=@<path>" https://tmpfiles.org/api/v1/upload` returns JSON with `data.url`. Max 100 MB, 60 min / 6 h / 24 h / 48 h expiry.
- Avoid: Catbox/Litterbox (blocked in Turkey), `0x0.st` (uploads disabled), `transfer.sh` (timed out), `file.io` (redirect issue).

## Workflow

1. **Find the latest renders.** Default folder (relative to the project root): `elraenn\results after editing\final versions\`. List `.mp4` files sorted by `LastWriteTime` descending. Ask the user to confirm the selection if there is more than one plausible set. Never upload from `original clips` or from experiment folders.
2. **Validate each selected file.** It must be non-empty `.mp4`. Get ffmpeg with `python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"` and probe with `ffmpeg -hide_banner -i <file>`, confirming duration, 1080x1920 video, and an audio stream. Stop if validation fails.
3. **Check Fileditch.** If uploads are still closed, use the fallback order above. Before uploading, explicitly ask the user to approve the exact files, the host, and permanent vs temporary retention. Do not upload without that approval.
4. **Upload.** Use `scripts/upload.ps1 -File <path> -Provider <pomf2|uguu|tmpfiles>` or the direct curl commands above. Allow a generous timeout for large files (up to 10 minutes). Capture the returned URL.
5. **Verify** each URL with `curl.exe -I -L --max-time 30 <url>`; report the HTTP status. Do not claim success if verification fails.
6. **Log** every result in `elraenn\results after editing\uploads.md` (relative to the project root): UTC timestamp, filename, host, URL, size, and expiry.
7. **Return clickable markdown links** to the user, stating the host, expiry, and that the links are public.

## Safety

- Uploads are public. Permanent hosts cannot be undone by us; get explicit confirmation naming the files and host first.
- These clips are third-party stream content. Only upload material the user has the right to share. Never upload originals or unedited source files.
- These hosts are anonymous. Do not write credentials into the skill; if a future host requires auth, ask for a token through an environment variable instead.
- If an upload fails, propose the next host and wait for approval before retrying.

## Helper script

`scripts/upload.ps1` uploads one file and prints the URL. Use `-WhatIf` to show the command without uploading.
