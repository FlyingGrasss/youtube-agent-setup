# YouTube Upload Setup

This uploads finished MP4s from
`elraenn\results after editing\final versions\` with the **YouTube Data API v3**.
Default is **private**; it never uploads source clips or experiment folders.

## 1. Google Cloud (one-time)

1. Open <https://console.cloud.google.com/> and create a project.
2. Go to **APIs & Services → Library**, search **YouTube Data API v3**, click
   **Enable**.
3. Go to **APIs & Services → OAuth consent screen**:
   - User type: **External** (personal Google account).
   - Fill app name, support email, developer email.
   - Add scope `https://www.googleapis.com/auth/youtube.upload`.
   - While in **Testing**, add your own Google account as a test user.
4. Go to **Credentials → Create credentials → OAuth client ID**:
   - Application type: **Desktop app**.
   - Download the JSON.
5. Save it as:

   ```text
   %LOCALAPPDATA%\youtube-uploader\client_secret.json
   ```

6. Run the one-time browser consent:

   ```powershell
   .\elraenn\UPLOAD.bat auth
   ```

   The token is saved to
   `%LOCALAPPDATA%\youtube-uploader\token.json`. It never enters Git.

## 2. Check without uploading

```powershell
.\elraenn\UPLOAD.bat check --dry-run --max 20
```

This prints each file, title, privacy, and API body. It makes **zero** upload
calls and does not need the token.

## 3. Upload

Private (recommended default):

```powershell
.\elraenn\UPLOAD.bat upload --privacy private --max 10
```

Unlisted:

```powershell
.\elraenn\UPLOAD.bat upload --privacy unlisted --max 10
```

Public (requires `--yes`):

```powershell
.\elraenn\UPLOAD.bat upload --privacy public --yes --max 1
```

Long video with a thumbnail (JPG/PNG, under 2 MB):

```powershell
.\elraenn\UPLOAD.bat upload --file "<long video>.mp4" --title "<title>" --privacy private --thumbnail "<thumbnail>.jpg"
```

Scheduled publish (private until the time):

```powershell
.\elraenn\UPLOAD.bat upload --publish-at "2026-12-06T18:00:00+03:00" --max 1
```

Metadata overrides live in
`elraenn\results after editing\final versions\upload-queue.json`. Example:

```json
{
  "items": {
    "akrostiş yapmış ｜ Elraenn ban taleplerini okuyor.mp4": {
      "title": "Akrostiş yapmış",
      "description": "Elraenn ban taleplerini okuyor #Shorts",
      "tags": ["Shorts", "Elraenn"]
    }
  }
}
```

## 4. Unattended runs

The PC must be awake, and the OAuth token must still be valid. Windows Task
Scheduler example (run daily at 03:00):

```powershell
schtasks /Create /SC DAILY /TN "YouTube Shorts Upload" /ST 03:00 /TR "python \"C:\Desktop\youtube\elraenn\.harness\youtube_upload.py\" upload --privacy private --max 10"
```

Or create an OpenCode automation with the same command. Keep it **private** by
default; do not schedule public uploads without an explicit decision.

Check results:

```powershell
.\elraenn\UPLOAD.bat status
```

## 5. Limits and failure modes

- YouTube API uploads use a separate bucket: **100 uploads/day**, 100/minute.
- Default quota is 10,000 units/day; an upload costs 1 unit in that bucket.
- If the OAuth app stays in **Testing**, refresh tokens expire after 7 days.
  For long-term unattended use, publish the app (OAuth consent screen →
  **Publish app**). You may see an “unverified app” warning; that is normal for
  personal use. If Google requires verification for your account, complete it or
  re-run `auth` weekly.
- `quotaExceeded` stops the batch; the reset is midnight Pacific time.
- `invalid_grant` / expired token: run `UPLOAD.bat auth --force`.
- Copyright/duplicate/community rejections are reported by YouTube; the script
  does not delete or edit existing videos.

## 6. Sharing with another person

You can give someone the same OAuth **client secret** privately; it is not a
per-user token. Each person still authorizes their own Google account, and their
`token.json` stays on their own PC.

1. In your Google Cloud project, add their Gmail address under
   **Google Auth Platform → Audience → Test users** (or publish the app to
   Production). If you skip this, they get `403 access_denied`.
2. Send them `client_secret.json` privately. Never put it in the repo or chat.
3. On their PC, save it as
   `%LOCALAPPDATA%\youtube-uploader\client_secret.json`.
4. They run `elraenn\UPLOAD.bat auth` and approve with **their own** Google
   account. Do not copy your `token.json` to them.
5. Both users share the project quota (100 uploads/day).

## 7. Security

- Never commit `client_secret.json`, `token.json`, `state.json`, or logs.
- The script only reads `final versions\` by default.
- Only upload content you own or have permission to publish.
