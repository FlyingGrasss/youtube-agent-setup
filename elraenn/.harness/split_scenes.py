"""Split a long compilation video into individual short clips.

Detects scene cuts with PySceneDetect 0.7.3, groups adjacent scenes into clips
of a useful length, and writes each clip with the ffmpeg binary shipped by
imageio-ffmpeg. Only the Python standard library, PySceneDetect and
imageio-ffmpeg are required.

Examples:
    python split_scenes.py "video.mp4" --dry-run
    python split_scenes.py "video.mp4" --mode precise --min 15 --target 35 --max 60
    python split_scenes.py "video.mp4" --adaptive --stats
"""

from __future__ import annotations

import argparse
import csv
import math
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_SPLIT_ROOT = REPO_ROOT / "elraenn" / "original clips" / "RRaenee" / "split"

EPS = 1e-4
INVALID_NAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


@dataclass
class ClipPlan:
    """One planned output clip."""

    name: str
    start: float
    end: float
    scene_label: str

    @property
    def duration(self) -> float:
        return self.end - self.start


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Split a compilation video into short clips at detected scene boundaries.",
        epilog=(
            "Examples:\n"
            "  %(prog)s video.mp4 --dry-run\n"
            "  %(prog)s video.mp4 --min 15 --target 35 --max 60\n"
            "  %(prog)s video.mp4 --adaptive --mode precise --stats"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("input", help="path to the long source video")
    parser.add_argument(
        "--outdir",
        help=(
            "output folder (default: elraenn/original clips/RRaenee/split/<video name>)"
        ),
    )
    parser.add_argument(
        "--threshold", type=float, default=27.0,
        help="ContentDetector threshold (default: 27.0; higher = fewer cuts)",
    )
    parser.add_argument(
        "--adaptive", action="store_true",
        help="use AdaptiveDetector instead of ContentDetector (threshold 3.0)",
    )
    parser.add_argument("--min", type=float, default=15.0, help="minimum clip seconds (default: 15)")
    parser.add_argument("--target", type=float, default=35.0, help="target clip seconds (default: 35)")
    parser.add_argument("--max", type=float, default=60.0, help="maximum clip seconds (default: 60)")
    parser.add_argument(
        "--mode", choices=("copy", "precise"), default="copy",
        help="stream copy (fast, cut on keyframes) or re-encode (frame accurate) (default: copy)",
    )
    parser.add_argument("--prefix", default="clip", help="output name prefix (default: clip)")
    parser.add_argument(
        "--dry-run", action="store_true",
        help="write the plan CSV only; do not create any clips",
    )
    parser.add_argument(
        "--stats", action="store_true",
        help="also write scenes.csv with the detected scene boundaries",
    )
    args = parser.parse_args(argv)
    if args.min <= 0:
        parser.error("--min must be greater than 0")
    if args.max < args.min:
        parser.error("--max must be greater than or equal to --min")
    if args.threshold <= 0:
        parser.error("--threshold must be greater than 0")
    return args


def safe_name(text: str, fallback: str = "clip") -> str:
    """Return a short ASCII-safe, Windows-safe name component."""
    cleaned = INVALID_NAME_CHARS.sub("", text).strip().strip(".")
    cleaned = "".join(ch if ord(ch) < 128 else "_" for ch in cleaned)
    return cleaned or fallback


def detect_scenes(src: Path, threshold: float, adaptive: bool) -> list[tuple[float, float]]:
    """Return detected scenes as (start_seconds, end_seconds) pairs."""
    try:
        from scenedetect import AdaptiveDetector, ContentDetector, detect
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise RuntimeError("PySceneDetect 0.7.3 is required (pip install scenedetect==0.7.3)") from exc

    detector = (
        AdaptiveDetector(adaptive_threshold=3.0)
        if adaptive
        else ContentDetector(threshold=threshold)
    )
    try:
        # start_in_scene=True makes a video with no detected cuts yield one
        # full-length scene instead of an empty list (PySceneDetect 0.7.x).
        found = detect(str(src), detector, start_in_scene=True)
    except Exception as exc:
        raise RuntimeError(f"scene detection failed for {src}: {exc}") from exc

    scenes = [(float(start.seconds), float(end.seconds)) for start, end in found]
    if not scenes:
        raise RuntimeError(f"no scenes found in {src}; is it a readable video file?")
    return scenes


def build_plan(
    scenes: list[tuple[float, float]],
    min_len: float,
    target: float,
    max_len: float,
    prefix: str,
) -> list[ClipPlan]:
    """Merge/split scenes into clips in [min_len, max_len], aiming for target."""
    raw: list[tuple[float, float, str]] = []
    current: tuple[float, float, str] | None = None

    for index, (start, end) in enumerate(scenes, start=1):
        length = end - start
        if length > max_len + EPS:
            # One scene is longer than the cap: split it into even, capped chunks.
            if current is not None:
                raw.append(current)
                current = None
            parts = max(1, math.ceil(length / max_len))
            chunk = length / parts
            for part in range(parts):
                chunk_start = start + part * chunk
                chunk_end = end if part == parts - 1 else chunk_start + chunk
                raw.append((chunk_start, chunk_end, f"{index} (part {part + 1}/{parts})"))
            continue

        if current is None:
            current = (start, end, str(index))
            continue

        current_start, _, current_label = current
        if end - current_start > max_len + EPS:
            raw.append(current)
            current = (start, end, str(index))
        else:
            current = (current_start, end, f"{current_label},{index}")
            if end - current_start >= target - EPS:
                raw.append(current)
                current = None

    if current is not None:
        raw.append(current)

    # Absorb too-short clips into a neighbour whenever the cap allows it.
    i = 0
    while i < len(raw):
        start, end, label = raw[i]
        duration = end - start
        if duration >= min_len - EPS:
            i += 1
            continue
        prev_ok = i > 0 and (raw[i - 1][1] - raw[i - 1][0]) + duration <= max_len + EPS
        next_ok = i + 1 < len(raw) and (raw[i + 1][1] - raw[i + 1][0]) + duration <= max_len + EPS
        if prev_ok:
            p_start, _, p_label = raw[i - 1]
            raw[i - 1] = (p_start, end, f"{p_label},{label}")
            del raw[i]
            i = max(0, i - 1)
        elif next_ok:
            n_start, n_end, n_label = raw[i + 1]
            raw[i] = (start, n_end, f"{label},{n_label}")
            del raw[i + 1]
        else:
            # Unavoidable short clip (e.g. the whole source is shorter than --min).
            i += 1

    name_prefix = safe_name(prefix)
    return [
        ClipPlan(
            name=f"{name_prefix}-{number:03d}.mp4",
            start=start,
            end=end,
            scene_label=label,
        )
        for number, (start, end, label) in enumerate(raw, start=1)
    ]


def write_csvs(
    outdir: Path,
    scenes: list[tuple[float, float]],
    plan: list[ClipPlan],
    stats: bool,
) -> tuple[Path, Path | None]:
    """Write plan.csv (always) and scenes.csv (with --stats) into outdir."""
    plan_path = outdir / "plan.csv"
    with plan_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["clip", "start", "end", "duration", "source_scene_indices"])
        for clip in plan:
            writer.writerow([
                clip.name,
                f"{clip.start:.3f}",
                f"{clip.end:.3f}",
                f"{clip.duration:.3f}",
                clip.scene_label,
            ])

    scenes_path: Path | None = None
    if stats:
        scenes_path = outdir / "scenes.csv"
        with scenes_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["scene", "start", "end", "duration"])
            for number, (start, end) in enumerate(scenes, start=1):
                writer.writerow([number, f"{start:.3f}", f"{end:.3f}", f"{end - start:.3f}"])
    return plan_path, scenes_path


def get_ffmpeg() -> str:
    """Locate the ffmpeg binary bundled with imageio-ffmpeg."""
    try:
        import imageio_ffmpeg
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise RuntimeError("imageio-ffmpeg is required (pip install imageio-ffmpeg)") from exc
    exe = imageio_ffmpeg.get_ffmpeg_exe()
    if not exe or not Path(exe).is_file():
        raise RuntimeError(f"ffmpeg binary not found at {exe!r}")
    return exe


def probe_duration(path: Path, ffmpeg: str) -> float:
    """Read a media file's container duration from ffmpeg's stream info."""
    result = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", result.stderr or "")
    if not match:
        return 0.0
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def run_ffmpeg(cmd: list[str], name: str) -> None:
    result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        detail = (result.stderr or "").strip().splitlines()
        tail = detail[-3:] if detail else ["no ffmpeg error output"]
        raise RuntimeError(f"ffmpeg failed for {name}: " + " | ".join(tail))


def render(plan: list[ClipPlan], src: Path, outdir: Path, mode: str, ffmpeg: str) -> None:
    """Render every planned clip with ffmpeg."""
    total = len(plan)
    for number, clip in enumerate(plan, start=1):
        out_path = outdir / clip.name
        common = [
            ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-ss", f"{clip.start:.3f}", "-i", str(src), "-t", f"{clip.duration:.3f}",
        ]
        if mode == "copy":
            cmd = common + [
                "-c", "copy",
                "-avoid_negative_ts", "make_zero",
                "-movflags", "+faststart",
            ]
        else:
            cmd = common + [
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart",
            ]
        cmd.append(str(out_path))
        print(f"[{number}/{total}] {clip.name}  {clip.start:.2f}s -> {clip.end:.2f}s "
              f"({clip.duration:.2f}s, scenes {clip.scene_label})", flush=True)
        run_ffmpeg(cmd, clip.name)

        actual = probe_duration(out_path, ffmpeg)
        tolerance = max(1.0, clip.duration * 0.2)
        if actual <= 0:
            raise RuntimeError(f"ffmpeg produced an unreadable or empty clip: {out_path}")
        if actual > clip.duration + tolerance:
            if mode != "copy":
                raise RuntimeError(
                    f"{clip.name} is {actual:.2f}s but should be {clip.duration:.2f}s"
                )
            # Some ffmpeg builds ignore -t in stream-copy mode when
            # -avoid_negative_ts make_zero is set, writing the whole source.
            # Retry the same copy cut without that muxing flag.
            print(f"  note: {clip.name} was overlong; retrying copy without -avoid_negative_ts", flush=True)
            fallback = common + ["-c", "copy", "-movflags", "+faststart", str(out_path)]
            run_ffmpeg(fallback, clip.name)
            actual = probe_duration(out_path, ffmpeg)
            if actual <= 0 or actual > clip.duration + tolerance:
                raise RuntimeError(
                    f"{clip.name} is {actual:.2f}s but should be {clip.duration:.2f}s"
                )


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        src = Path(str(args.input).strip().strip('"')).expanduser()
        if not src.is_file():
            raise RuntimeError(f"input video not found: {src}")

        if args.outdir:
            outdir = Path(args.outdir).expanduser()
        else:
            outdir = DEFAULT_SPLIT_ROOT / safe_name(src.stem)
        outdir = outdir.resolve()
        target = min(max(args.target, args.min), args.max)

        print(f"Input:    {src}")
        print(f"Output:   {outdir}")
        print(f"Detector: {'AdaptiveDetector (threshold 3.0)' if args.adaptive else f'ContentDetector (threshold {args.threshold})'}")
        print(f"Clips:    min {args.min:g}s / target {target:g}s / max {args.max:g}s / mode {args.mode}")

        scenes = detect_scenes(src, args.threshold, args.adaptive)
        print(f"Detected {len(scenes)} scene(s).", flush=True)
        plan = build_plan(scenes, args.min, target, args.max, args.prefix)
        if not plan:
            raise RuntimeError("no clips could be planned from the detected scenes")

        outdir.mkdir(parents=True, exist_ok=True)
        plan_path, scenes_path = write_csvs(outdir, scenes, plan, args.stats)
        print(f"Plan:     {plan_path}")
        if scenes_path is not None:
            print(f"Scenes:   {scenes_path}")

        if args.dry_run:
            for clip in plan:
                print(f"  {clip.name}  {clip.start:.2f}s -> {clip.end:.2f}s "
                      f"({clip.duration:.2f}s, scenes {clip.scene_label})")
            print(f"Dry run: planned {len(plan)} clip(s); no video files were written.")
        else:
            ffmpeg = get_ffmpeg()
            render(plan, src, outdir, args.mode, ffmpeg)
            print(f"Done: wrote {len(plan)} clip(s) to {outdir}")
        return 0
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
