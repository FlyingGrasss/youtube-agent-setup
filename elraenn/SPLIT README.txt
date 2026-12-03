SPLIT A COMPILATION INTO SHORT CLIPS
===================================

SPLIT.bat cuts a long compilation video into individual short clips at
detected scene changes. Drag the source MP4 onto the bat file, or run:

  SPLIT.bat "path\to\compilation.mp4"

The script itself can also be called directly for more control:

  python .harness\split_scenes.py "video.mp4" --min 15 --target 35 --max 60

Useful options
--------------
  --outdir DIR     choose the output folder
  --threshold N    ContentDetector sensitivity (default 27.0)
  --adaptive       use AdaptiveDetector (fixed threshold 3.0) instead
  --min N          shortest clip in seconds (default 15)
  --target N       preferred clip length in seconds (default 35)
  --max N          longest clip in seconds (default 60)
  --mode copy|precise   see below (default copy)
  --prefix NAME    output file prefix (default clip)
  --dry-run        write only the plan, make no clips
  --stats          also write scenes.csv

COPY vs PRECISE
---------------
copy (default): stream copy with no re-encoding. It is very fast and keeps
original quality, but cuts can only land on keyframes, so a clip may start a
fraction of a second early or late. Good for quick previews.

precise: re-encodes to H.264 (libx264 veryfast, CRF 18) + AAC 192k, yuv420p.
Slower, but cuts are frame accurate. Use it for final footage.

THRESHOLD TUNING
----------------
Higher ContentDetector threshold = fewer, bigger cuts; lower = more cuts.
Try 20-24 for subtle changes and 30-40 if fast motion or flashing causes too
many splits. --adaptive reacts to changes relative to surrounding frames and
ignores its --threshold value (it always uses 3.0).

OUTPUT LOCATION
---------------
By default clips go to:

  elraenn\original clips\RRaenee\split\<video name>\

Files are named clip-001.mp4, clip-002.mp4, and so on (ASCII-safe). A plan.csv
in that folder lists each clip's name, start, end, duration and source scene
indices. With --stats, scenes.csv lists the raw detected scenes.

DRY RUN
-------
Call the script directly with --dry-run (SPLIT.bat only forwards the video path):

  python .harness\split_scenes.py "video.mp4" --dry-run

This writes plan.csv (and scenes.csv with --stats) without creating any videos.
Use it to check cut lengths and counts before rendering.

LEGAL / TOS NOTICE
------------------
Only split videos you own or have explicit permission to edit. Splitting or
reposting third-party content may violate YouTube's Terms of Service and
applicable copyright law. Respect creators' rights and local law. Use at your
own risk.
