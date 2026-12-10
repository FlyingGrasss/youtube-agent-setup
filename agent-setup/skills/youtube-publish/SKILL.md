---
name: YouTube Publish
description: Prepare, verify, and upload finished YouTube Shorts and long videos with the YouTube Data API. Always asks the user to confirm metadata before upload, and asks the user to choose a thumbnail for long videos.
---

# YouTube Publish

Use when the user wants to upload a finished file from
`elraenn\results after editing\final versions\` to YouTube.

## Hard rules

- **Never upload before explicit confirmation.** Show the exact metadata and
  wait for the user to reply "evet" or "onay".
- Upload **private** by default. Public or unlisted only when the user explicitly
  asks; public also needs `--yes`.
- Never upload from `original clips`, experiment folders, or `1080x1920_v*`.
- Never print or commit `client_secret.json`, `token.json`, or logs.
- Only upload content the user owns or has permission to publish.

## 1. Identify the file

Get duration and dimensions:

```powershell
python -c "import cv2; c=cv2.VideoCapture(r'<file>'); print(c.get(cv2.CAP_PROP_FRAME_WIDTH), c.get(cv2.CAP_PROP_FRAME_HEIGHT), c.get(cv2.CAP_PROP_FRAME_COUNT)/c.get(cv2.CAP_PROP_FPS))"
```

- **Short:** vertical 9:16 and duration <= 180 seconds.
- **Long video:** anything else, including horizontal video or longer than 180 s.
- For a long video, a thumbnail is required by this workflow.

## 2. Draft metadata in the channel style

Use the last uploaded video as the style reference. Read
`%LOCALAPPDATA%\youtube-uploader\state.json` and the latest log under
`%LOCALAPPDATA%\youtube-uploader\logs\`.

- **Title:** short, natural Turkish phrase from the clip. No clickbait, no
  channel-name stuffing, max 100 characters.
- **Description:**
  - Elraenn Short: `Elraenn ban taleplerini okuyor #Shorts`
  - RRaenee long video: one or two sentences describing the video and credit the
    source; do **not** add `#Shorts` to a long video.
  - Add any credit the user asks for.
- **Tags:** for Shorts include `Shorts` and the streamer (`Elraenn` or
  `RRaenee`); add 2-5 relevant topic tags. Max 15, no misleading tags.
- **Category:** 24 (Entertainment).
- **Made for kids:** false unless the user says otherwise.
- **Privacy:** private unless the user explicitly chooses otherwise.
- **Publish at:** only if the user asks; must include timezone.

## 3. Thumbnail for long videos

Generate three candidates at 20%, 50%, and 80% of the video:

```powershell
$ff = python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"
$out = "elraenn\results after editing\final versions\thumbnails"
New-Item -ItemType Directory -Force -Path $out | Out-Null
& $ff -y -ss <sec1> -i "<video>" -frames:v 1 -vf "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2" -q:v 3 "$out\<stem>-1.jpg"
```

Repeat for `<stem>-2.jpg` and `<stem>-3.jpg`. Show all three to the user and ask
which one to use, or whether they have their own JPG/PNG. The chosen thumbnail
must be under 2 MB and ideally 1280x720. Do not upload until the user picks one.
If the user supplies a thumbnail outside `final versions`, copy it into
`final versions\thumbnails` first, or add `--allow-outside` to the command.

## 4. Confirmation block

Show exactly this information and wait:

```text
Dosya:
Tür: Short / Uzun video
Başlık:
Açıklama:
Etiketler:
Gizlilik: private / unlisted / public
Yayın zamanı:
Thumbnail: (uzun video)
Süre / boyut:
Onaylıyor musun? (evet / hayır)
```

If the user changes anything, update the block and ask again.

## 5. Upload

Run the dry-run first and show the body:

```powershell
$env:PYTHONIOENCODING='utf-8'
cmd /c python "elraenn\.harness\youtube_upload.py" check --dry-run --file "<file>" --title "<title>" --description "<description>" --tags "<tags>" --privacy private --thumbnail "<thumb>"
```

Then upload only after "evet"/"onay":

```powershell
$env:PYTHONIOENCODING='utf-8'
cmd /c python "elraenn\.harness\youtube_upload.py" upload --file "<file>" --title "<title>" --description "<description>" --tags "<tags>" --privacy private --thumbnail "<thumb>"
```

Omit `--thumbnail` for Shorts. If a path contains spaces or Turkish characters,
keep the quotes and use `cmd /c` as shown.

## 6. Verify and report

```powershell
python "elraenn\.harness\youtube_upload.py" status
```

Report the YouTube link, privacy, title, and whether the thumbnail was applied.
The video is private until changed in YouTube Studio. If the thumbnail failed,
retry with:

```powershell
cmd /c python "elraenn\.harness\youtube_upload.py" thumbnail --video-id "<id>" --thumbnail "<thumb>"
```

If auth fails, tell the user to run `elraenn\UPLOAD.bat auth` and stop.
