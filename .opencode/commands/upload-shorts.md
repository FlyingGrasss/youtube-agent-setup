---
description: Check and upload new finished Shorts to YouTube (private by default)
---

Load the `youtube-publish` skill and follow its confirmation workflow. Never
upload until the user has explicitly approved the metadata block.

Run the local uploader dry-run first:

```powershell
python "elraenn\.harness\youtube_upload.py" check --dry-run --max 20
```

Show the planned files, titles, privacy, and body. If the user explicitly asks to
upload, run:

```powershell
python "elraenn\.harness\youtube_upload.py" upload --privacy private --max 10
```

Never use `--privacy public` unless the user explicitly requests it and passes
`--yes`. Never print or commit `client_secret.json`, `token.json`, or logs. If
auth fails, tell the user to run `elraenn\UPLOAD.bat auth` and stop.
