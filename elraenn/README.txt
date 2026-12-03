YOUTUBE SHORTS WORKFLOW
=======================

Every path below is relative to this folder (the one containing this README).
Double-click a .bat file, or run the commands from a terminal opened here.

1. DOWNLOAD
   Double-click DOWNLOAD.bat. It reads .harness\urls.txt, one YouTube URL per
   line. A fresh checkout only has .harness\urls.example.txt: copy it to
   urls.txt and replace the sample IDs with your own links.
   /shorts/ links go to original clips\Elraenn\; everything else goes to
   original clips\RRaenee\. Each folder has its own download-archive.txt so
   re-runs skip videos already downloaded. You can also drag a .txt or .docx
   link list onto DOWNLOAD.bat to use that list instead.

2. SPLIT
   Run your scene splitter on the downloaded originals and copy the clips you
   want into original clips\Elraenn\ (or RRaenee\). Keep only the source files
   you actually render.

3. RENDER
   Drag a source MP4 onto RENDER NEW.bat, or run:
     RENDER NEW.bat "original clips\Elraenn\3.mp4" --name 4
   Extra options after the file (--name, --mask, --limit) are forwarded.
   Output: results after editing\final versions\<name>.mp4
   360p sources use Real-ESRGAN x4 and need .harness\models\RealESRGAN_x4plus.pth
   (not included in the repo). 720p/1080p sources use fast Lanczos and need no
   model. See RENDER README.txt for all options.

4. UPLOAD
   Upload ONLY files from results after editing\final versions\. Everything
   else under results after editing\ is previews or experiments.

REQUIREMENTS
------------
Python 3 with yt-dlp, imageio-ffmpeg, opencv-python, numpy, Pillow, torch and
spandrel; Node.js for yt-dlp's JS runtime; an NVENC-capable GPU for the final
encode. No YouTube login or cookies are used.

LIMITATIONS
-----------
Age-restricted, members-only, region-blocked or bot-challenged videos fail;
the downloader continues with the rest of the list.

LEGAL / TOS NOTICE
------------------
Downloading from YouTube may violate YouTube's Terms of Service and applicable
copyright law. Only download content you own or have explicit permission to
download, and respect creators' rights and local law. Use these tools at your
own risk.
