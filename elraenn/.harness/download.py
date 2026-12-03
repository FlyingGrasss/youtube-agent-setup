r"""One-command YouTube downloader. See README.txt."""
from __future__ import annotations

import html
import re
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SHORTS_OUT = ROOT / "elraenn" / "original clips" / "Elraenn"
LONGS_OUT = ROOT / "elraenn" / "original clips" / "RRaenee"
ARCHIVE_NAME = "download-archive.txt"
URLS = HERE / "urls.txt"
EXAMPLE_URLS = HERE / "urls.example.txt"

YOUTUBE_RE = re.compile(
    r"https?://(?:www\.)?(?:m\.)?"
    r"(?:youtube\.com/(?:shorts/|watch\?v=)|youtu\.be/)"
    r"[A-Za-z0-9_-]{11}"
)


def output_for(url: str) -> Path:
    """Shorts go to Elraenn; other YouTube links go to RRaenee."""
    return SHORTS_OUT if "/shorts/" in url else LONGS_OUT


def ffmpeg_exe() -> str:
    import imageio_ffmpeg
    return str(imageio_ffmpeg.get_ffmpeg_exe())


def extract_from_docx(path: Path) -> list[str]:
    found = []
    with zipfile.ZipFile(path) as z:
        for name in ("word/document.xml", "word/_rels/document.xml.rels"):
            if name in z.namelist():
                text = html.unescape(
                    re.sub(r"<[^>]*>", " ", z.read(name).decode("utf-8", "replace"))
                )
                found += [m.group(0) for m in YOUTUBE_RE.finditer(text)]
    return list(dict.fromkeys(found))


def collect_urls(args: list[str]) -> list[str]:
    urls = []
    for arg in args:
        p = Path(arg)
        if p.suffix.lower() == ".docx" and p.is_file():
            urls += extract_from_docx(p)
        elif p.suffix.lower() == ".txt" and p.is_file():
            for ln in p.read_text(encoding="utf-8-sig").splitlines():
                if not ln.strip() or ln.lstrip().startswith("#"):
                    continue
                urls += [m.group(0) for m in YOUTUBE_RE.finditer(ln)]
        elif YOUTUBE_RE.match(arg):
            urls.append(arg)
    if not urls:
        # A working copy uses urls.txt; a fresh checkout only has the template.
        source = URLS if URLS.is_file() else EXAMPLE_URLS
        if source.is_file():
            for ln in source.read_text(encoding="utf-8-sig").splitlines():
                if not ln.strip() or ln.lstrip().startswith("#"):
                    continue
                urls += [m.group(0) for m in YOUTUBE_RE.finditer(ln)]
    return list(dict.fromkeys(
        u.replace("http://", "https://") for u in urls if YOUTUBE_RE.search(u)
    ))


def main() -> int:
    dry_run = "--dry-run" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    urls = collect_urls(args)
    if dry_run:
        print("Dry run (no downloads). Planned destinations:")
        for url in urls:
            print(f"  {url} -> {output_for(url)}")
        return 0
    if not urls:
        print("No YouTube URLs found. Copy urls.example.txt to urls.txt and edit it, "
              "or drop a .txt/.docx onto DOWNLOAD.bat")
        return 1
    groups: dict[Path, list[str]] = {}
    for url in urls:
        groups.setdefault(output_for(url), []).append(url)
    ffmpeg = ffmpeg_exe()
    codes = []
    for out, group in groups.items():
        out.mkdir(parents=True, exist_ok=True)
        cmd = [
            sys.executable, "-m", "yt_dlp",
            "--no-config-locations",
            "--js-runtimes", "node",
            "--remote-components", "ejs:github",
            "--ffmpeg-location", ffmpeg,
            "-f", "bv*+ba/b",
            "--merge-output-format", "mp4",
            "--download-archive", str(out / ARCHIVE_NAME),
            "--windows-filenames",
            "--no-playlist",
            "--add-metadata",
            "--socket-timeout", "20",
            "--retries", "5",
            "--ignore-errors",
            "-o", str(out / "%(title)s [%(id)s].%(ext)s"),
            *group,
        ]
        print("Output:", out)
        codes.append(subprocess.call(cmd))
    return next((code for code in codes if code), 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
