r"""
ONE-CLICK FINAL RENDER
=====================
Run from this folder, or pass a path relative to it:
  python ".harness\one_click.py" "original clips\Elraenn\3.mp4"

Or simply drag the source MP4 onto RENDER NEW.bat (extra options are forwarded).

Optional:
  --name 4          output name (default: input filename without extension)
  --mask path.png   custom watermark alpha mask (white = area to remove)
  --limit 10        render only the first N frames (test)

Output goes to: results after editing\final versions\<name>.mp4

What it does (same settings as the approved v2 finals):
  1. Removes the @kesitleraktif watermark with content-aware inpainting.
  2. 360p sources: AI-upscale with Real-ESRGAN x4 to 1440x2560, then Lanczos to
     1080x1920. Needs .harness\models\RealESRGAN_x4plus.pth (not in a fresh clone).
     720p+ sources: direct Lanczos 1080x1920 with mild unsharp (fast; no useful
     detail is gained by an AI round trip, and no model file is needed).
  3. Burns in the @kesitler-dunyasi-1 watermark at the top left.
  4. Encodes H.264 NVENC CQ16 with original AAC audio and the source fps.
"""

import argparse
import os
import subprocess
import sys

import cv2
import imageio_ffmpeg
import numpy as np
import torch
from PIL import Image
from spandrel import ModelLoader

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(BASE, ".harness")
MODELS = os.path.join(WORK, "models")
OVERLAY = os.path.join(WORK, "watermark_overlay.png")
FINAL_DIR = os.path.join(BASE, "results after editing", "final versions")
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
OUT_W, OUT_H = 1080, 1920


def load_mask(path, src_w, src_h):
    m = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if m is None:
        raise FileNotFoundError(f"Mask not found: {path}")
    if m.shape != (src_h, src_w):
        m = cv2.resize(m, (src_w, src_h), interpolation=cv2.INTER_NEAREST)
    m = (m > 8).astype(np.uint8) * 255
    return cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=1)


def pick_mask(stem, src_w, src_h, custom):
    if custom:
        return load_mask(custom, src_w, src_h)
    named = os.path.join(WORK, f"alpha_{stem}.png")
    if os.path.exists(named):
        return load_mask(named, src_w, src_h)
    return load_mask(os.path.join(WORK, "alpha_1.png"), src_w, src_h)


def pick_model(src_h):
    # 720p sources only need a 1.5x enlargement; AI adds no useful detail and
    # costs ~1 hour. Use fast Lanczos for those.
    if src_h >= 720:
        return None, "Lanczos + mild unsharp (fast)"
    name = "RealESRGAN_x4plus.pth"
    sd = torch.load(os.path.join(MODELS, name), map_location="cpu", weights_only=True)
    model = ModelLoader().load_from_state_dict(sd).eval().cuda().half()
    return model, name


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", help="source mp4 path")
    ap.add_argument("--name", default=None, help="output filename without extension")
    ap.add_argument("--mask", default=None, help="custom watermark alpha mask")
    ap.add_argument("--limit", type=int, default=None, help="render only N frames (test)")
    args = ap.parse_args()

    src = os.path.abspath(args.input)
    if not os.path.isfile(src):
        raise FileNotFoundError(src)
    stem = args.name or os.path.splitext(os.path.basename(src))[0]

    cap = cv2.VideoCapture(src)
    src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    fps = round(fps)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if args.limit:
        total = min(total, args.limit)
    cap.release()
    print(f"source: {src_w}x{src_h} @ {fps}fps, {total} frames")

    os.makedirs(FINAL_DIR, exist_ok=True)
    out = os.path.join(FINAL_DIR, stem + ".mp4")
    mask = pick_mask(os.path.splitext(os.path.basename(src))[0], src_w, src_h, args.mask)
    model, model_name = pick_model(src_h)
    overlay = Image.open(OVERLAY).convert("RGBA")
    print(f"model: {model_name}; output: {out}")

    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OUT_W}x{OUT_H}", "-r", str(fps), "-i", "-",
           "-i", src,
           "-map", "0:v", "-map", "1:a", "-frames:v", str(total), "-shortest",
           "-c:v", "h264_nvenc", "-preset", "p4", "-cq", "16", "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    cap = cv2.VideoCapture(src)
    try:
        for i in range(total):
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.inpaint(frame, mask, 3, cv2.INPAINT_TELEA)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            if model is None:
                arr = cv2.resize(rgb, (OUT_W, OUT_H), interpolation=cv2.INTER_LANCZOS4)
                blur = cv2.GaussianBlur(arr, (0, 0), 1.0)
                d = np.clip(arr.astype(np.int16) - blur.astype(np.int16), -9, 9)
                adj = np.rint(d.astype(np.float32) * 0.35).astype(np.int16)
                arr = np.clip(arr.astype(np.int16) + adj, 0, 255).astype(np.uint8)
            else:
                t = torch.from_numpy(rgb).permute(2, 0, 1).half().div(255).unsqueeze(0).cuda()
                with torch.inference_mode():
                    o = model(t)
                arr = o.squeeze(0).clamp(0, 1).permute(1, 2, 0).mul(255).round().byte().cpu().numpy()
                arr = cv2.resize(arr, (OUT_W, OUT_H), interpolation=cv2.INTER_LANCZOS4)
            final = np.array(Image.alpha_composite(Image.fromarray(arr).convert("RGBA"), overlay).convert("RGB"))
            proc.stdin.write(final.tobytes())
            if (i + 1) % 200 == 0:
                print(f"  {i+1}/{total}", flush=True)
    finally:
        cap.release()
        if proc.stdin:
            proc.stdin.close()
    rc = proc.wait()
    print(f"done rc={rc} {out} size={os.path.getsize(out) if os.path.exists(out) else 0}")
    if rc != 0:
        sys.exit(rc)


if __name__ == "__main__":
    main()
