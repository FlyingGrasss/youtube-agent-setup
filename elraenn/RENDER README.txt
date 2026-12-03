HOW TO RENDER A NEW CLIP
========================

Easiest: drag the source MP4 onto:
  RENDER NEW.bat

Or from a terminal in this folder:
  RENDER NEW.bat "original clips\Elraenn\3.mp4" --name 4
  python ".harness\one_click.py" "original clips\Elraenn\3.mp4" --limit 10

Output:
  results after editing\final versions\<input name>.mp4
(Upload only from this folder.)

Options (usable after the file on RENDER NEW.bat):
  --name 4          choose a different output name
  --mask path.png   custom watermark mask (white = area to remove)
  --limit 10        test render only the first 10 frames

WHAT IT DOES
------------
- Removes @kesitleraktif using the alpha mask (auto-scaled to the source size).
- 360p sources: Real-ESRGAN x4 to 1440x2560, then Lanczos to 1080x1920. Needs
  .harness\models\RealESRGAN_x4plus.pth, which is not part of the repo.
- 720p/1080p sources: AI upscaling is skipped by design. A direct Lanczos resize
  to 1080x1920 plus mild unsharp is used instead: much faster, and an AI round
  trip adds no useful detail at those resolutions. No model file is needed.
- Burns in @kesitler-dunyasi-1 at the top left.
- Keeps the source fps (30 or 60) and original AAC audio.
- Encodes H.264 NVENC, CQ16, faststart.

These are the same settings used for the approved 1.mp4 and 2.mp4 finals.

LEGAL / TOS NOTICE
------------------
Only render and re-upload content you own or have explicit permission to use.
Respect creators' rights and local law; use these tools at your own risk.
