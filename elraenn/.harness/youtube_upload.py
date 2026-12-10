r"""Upload finished Shorts to YouTube with the YouTube Data API v3.

First-time setup is in UPLOAD_SETUP.md at the repo root.
This script never stores credentials in the repo. By default it uses:
  %LOCALAPPDATA%\youtube-uploader\client_secret.json
  %LOCALAPPDATA%\youtube-uploader\token.json
  %LOCALAPPDATA%\youtube-uploader\state.json
  %LOCALAPPDATA%\youtube-uploader\logs\
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
BASE = Path(__file__).resolve().parent.parent
FINAL_DIR = BASE / "results after editing" / "final versions"
QUEUE_FILE = FINAL_DIR / "upload-queue.json"
DEFAULT_DATA = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "youtube-uploader"
CHUNK = 8 * 1024 * 1024


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def log(msg: str, data_dir: Path) -> None:
    print(msg, flush=True)
    logs = data_dir / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    with open(logs / f"upload-{datetime.now().strftime('%Y%m%d')}.log", "a", encoding="utf-8") as f:
        f.write(f"[{now_utc()}] {msg}\n")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path, default):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def write_text_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def save_json(path: Path, value) -> None:
    write_text_atomic(path, json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def auth(data_dir: Path, client_secret: Path, force: bool) -> int:
    from google_auth_oauthlib.flow import InstalledAppFlow

    token_path = data_dir / "token.json"
    if token_path.exists() and not force:
        print(f"Token already exists: {token_path}")
        print("Use --force to re-authorize.")
        return 0
    if not client_secret.exists():
        print(f"ERROR: client secret not found: {client_secret}")
        print("Download the Desktop OAuth client JSON from Google Cloud and save it there.")
        print("See UPLOAD_SETUP.md.")
        return 2
    flow = InstalledAppFlow.from_client_secrets_file(str(client_secret), SCOPES)
    creds = flow.run_local_server(port=0, prompt="consent")
    write_text_atomic(token_path, creds.to_json())
    print(f"Authorized. Token saved to {token_path}")
    return 0


def credentials(data_dir: Path):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials

    token_path = data_dir / "token.json"
    if not token_path.exists():
        raise RuntimeError(f"No token at {token_path}. Run: python youtube_upload.py auth")
    creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        write_text_atomic(token_path, creds.to_json())
    if not creds.valid:
        raise RuntimeError("Token is invalid. Run: python youtube_upload.py auth --force")
    return creds


def parse_publish_at(value: str | None) -> str | None:
    if not value:
        return None
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        raise ValueError("--publish-at must include a timezone, e.g. 2026-12-06T18:00:00+03:00")
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def load_queue() -> dict:
    return load_json(QUEUE_FILE, {"defaults": {}, "items": {}})


def metadata_for(path: Path, args, queue: dict) -> dict:
    item = queue.get("items", {}).get(path.name, {})
    defaults = queue.get("defaults", {})
    title = args.title or item.get("title") or defaults.get("title") or path.stem
    description = args.description
    if description is None:
        description = item.get("description", defaults.get("description", "#Shorts"))
    tags = args.tags
    if tags is None:
        tags = item.get("tags", defaults.get("tags", ["Shorts"]))
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",") if t.strip()]
    privacy = args.privacy or item.get("privacy") or defaults.get("privacy", "private")
    publish_at = args.publish_at or item.get("publishAt")
    publish_at = parse_publish_at(publish_at)
    if publish_at:
        privacy = "private"
    made_for_kids = item.get("madeForKids", defaults.get("madeForKids", False))
    if args.made_for_kids:
        made_for_kids = True
    if args.not_made_for_kids:
        made_for_kids = False
    return {
        "title": title[:100],
        "description": description,
        "tags": tags[:15],
        "categoryId": args.category or item.get("categoryId") or defaults.get("categoryId", "24"),
        "privacy": privacy,
        "publishAt": publish_at,
        "madeForKids": bool(made_for_kids),
        "thumbnail": args.thumbnail or item.get("thumbnail"),
    }


def body_for(meta: dict) -> dict:
    status = {
        "privacyStatus": meta["privacy"],
        "selfDeclaredMadeForKids": meta["madeForKids"],
    }
    if meta["publishAt"]:
        status["publishAt"] = meta["publishAt"]
    return {
        "snippet": {
            "title": meta["title"],
            "description": meta["description"],
            "tags": meta["tags"],
            "categoryId": meta["categoryId"],
        },
        "status": status,
    }


def inside_final(path: Path, allow_outside: bool) -> Path:
    resolved = path.resolve()
    if not allow_outside:
        try:
            resolved.relative_to(FINAL_DIR.resolve())
        except ValueError:
            raise RuntimeError(f"Refusing path outside final versions: {resolved}")
    return resolved


def candidates(args) -> list[Path]:
    if args.file:
        path = inside_final(Path(args.file), args.allow_outside)
        if not path.is_file():
            raise FileNotFoundError(path)
        return [path]
    folder = inside_final(Path(args.dir) if args.dir else FINAL_DIR, args.allow_outside)
    files = [p for p in folder.glob("*.mp4") if p.is_file() and not p.name.startswith("test")]
    files.sort(key=lambda p: p.stat().st_mtime)
    return files[: args.max] if args.max else files


def plan(args, data_dir: Path) -> list[dict]:
    queue = load_queue()
    state = load_json(data_dir / "state.json", {"uploads": {}})
    out = []
    for path in candidates(args):
        meta = metadata_for(path, args, queue)
        thumb = meta.get("thumbnail")
        if thumb:
            thumb_path = inside_final(Path(thumb), args.allow_outside)
            if not thumb_path.is_file():
                raise RuntimeError(f"Thumbnail not found: {thumb_path}")
            if thumb_path.suffix.lower() not in (".jpg", ".jpeg", ".png"):
                raise RuntimeError(f"Thumbnail must be JPG or PNG: {thumb_path}")
            if thumb_path.stat().st_size > 2 * 1024 * 1024:
                raise RuntimeError(f"Thumbnail must be under 2 MB: {thumb_path}")
            meta["thumbnail"] = str(thumb_path)
        digest = sha256(path)
        key = str(path.resolve())
        prev = state.get("uploads", {}).get(key)
        skip = None
        if prev and prev.get("sha256") == digest:
            skip = "already uploaded"
        elif prev and not args.allow_reupload:
            skip = "filename exists with a different hash; use --allow-reupload"
        out.append({"path": path, "key": key, "meta": meta, "sha256": digest, "skip": skip})
    return out


def print_plan(items: list[dict], data_dir: Path) -> None:
    token = (data_dir / "token.json").exists()
    print(f"Token: {'present' if token else 'MISSING (run auth before live upload)'}")
    for i, item in enumerate(items, 1):
        p: Path = item["path"]
        m = item["meta"]
        print(f"\n[{i}] {p.name}")
        print(f"    {p.stat().st_size / 1048576:.1f} MB | privacy={m['privacy']} | title={m['title']}")
        if m["publishAt"]:
            print(f"    publishAt={m['publishAt']}")
        if m.get("thumbnail"):
            print(f"    thumbnail={m['thumbnail']}")
        if item["skip"]:
            print(f"    SKIP: {item['skip']}")
        print("    body=" + json.dumps(body_for(m), ensure_ascii=False))


def set_thumbnail(youtube, video_id: str, path: Path, retries: int, delay: int, data_dir: Path, name: str) -> bool:
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    for attempt in range(1, retries + 1):
        try:
            youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(str(path), resumable=False),
            ).execute()
            log(f"THUMBNAIL {name}", data_dir)
            return True
        except HttpError as exc:
            reason = str(exc)
            retryable = any(x in reason for x in ("400", "404", "429", "500", "503"))
            if retryable and attempt < retries:
                log(f"THUMBNAIL WAIT {name} ({attempt}/{retries}): {exc}", data_dir)
                time.sleep(delay)
                continue
            log(f"THUMBNAIL FAILED {name}: {exc}", data_dir)
            return False
        except Exception as exc:
            log(f"THUMBNAIL FAILED {name}: {exc}", data_dir)
            return False
    return False


def cmd_check(args, data_dir: Path) -> int:
    try:
        items = plan(args, data_dir)
    except Exception as exc:
        print(f"ERROR: {exc}")
        return 2
    print_plan(items, data_dir)
    return 0


def acquire_lock(data_dir: Path) -> Path:
    lock = data_dir / "upload.lock"
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, str(os.getpid()).encode())
        os.close(fd)
        return lock
    except FileExistsError:
        raise RuntimeError(f"Another upload appears to be running. Delete stale lock if needed: {lock}")


def cmd_upload(args, data_dir: Path) -> int:
    try:
        items = plan(args, data_dir)
    except Exception as exc:
        print(f"ERROR: {exc}")
        return 2
    if not items:
        print("No MP4 files found.")
        return 0
    if args.dry_run:
        print_plan(items, data_dir)
        return 0
    if any(item["meta"]["privacy"] == "public" for item in items) and not args.yes:
        print("ERROR: public uploads require --yes. Default is private.")
        return 2
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    try:
        youtube = build("youtube", "v3", credentials=credentials(data_dir))
    except Exception as exc:
        print(f"ERROR: {exc}")
        return 2

    state_path = data_dir / "state.json"
    state = load_json(state_path, {"uploads": {}})
    failed = 0
    lock = acquire_lock(data_dir)
    try:
        for item in items:
            path: Path = item["path"]
            if item["skip"]:
                log(f"SKIP {path.name}: {item['skip']}", data_dir)
                continue
            meta = item["meta"]
            body = body_for(meta)
            log(f"UPLOAD {path.name} privacy={meta['privacy']}", data_dir)
            media = MediaFileUpload(str(path), chunksize=CHUNK, resumable=True)
            request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
            response = None
            try:
                while response is None:
                    status, response = request.next_chunk()
                    if status:
                        log(f"  {path.name}: {int(status.progress() * 100)}%", data_dir)
                video_id = response["id"]
                state.setdefault("uploads", {})[item["key"]] = {
                    "sha256": item["sha256"],
                    "videoId": video_id,
                    "uploadedAt": now_utc(),
                    "privacy": meta["privacy"],
                }
                save_json(state_path, state)
                log(f"DONE {path.name} -> https://youtu.be/{video_id}", data_dir)
                if meta.get("thumbnail"):
                    ok = set_thumbnail(
                        youtube, video_id, Path(meta["thumbnail"]),
                        args.thumbnail_retries, args.thumbnail_delay, data_dir, path.name,
                    )
                    state["uploads"][item["key"]]["thumbnail"] = ok
                    save_json(state_path, state)
            except HttpError as exc:
                failed += 1
                reason = ""
                try:
                    reason = exc.error_details[0]["reason"]  # type: ignore[index]
                except Exception:
                    reason = str(exc)
                log(f"FAILED {path.name}: {reason}", data_dir)
                if any(x in reason.lower() for x in ("quota", "uploadlimitexceeded", "dailylimitexceeded")):
                    log("Upload quota exhausted; stopping this run.", data_dir)
                    break
    finally:
        try:
            lock.unlink()
        except OSError:
            pass
    return 5 if failed else 0


def cmd_thumbnail(args, data_dir: Path) -> int:
    if not args.video_id or not args.thumbnail:
        print("ERROR: thumbnail requires --video-id and --thumbnail")
        return 2
    thumb = inside_final(Path(args.thumbnail), args.allow_outside)
    if not thumb.is_file():
        print(f"ERROR: thumbnail not found: {thumb}")
        return 2
    if thumb.suffix.lower() not in (".jpg", ".jpeg", ".png"):
        print("ERROR: thumbnail must be JPG or PNG")
        return 2
    if thumb.stat().st_size > 2 * 1024 * 1024:
        print("ERROR: thumbnail must be under 2 MB")
        return 2
    from googleapiclient.discovery import build

    try:
        youtube = build("youtube", "v3", credentials=credentials(data_dir))
    except Exception as exc:
        print(f"ERROR: {exc}")
        return 2
    ok = set_thumbnail(
        youtube, args.video_id, thumb,
        args.thumbnail_retries, args.thumbnail_delay, data_dir, args.video_id,
    )
    return 0 if ok else 5


def cmd_status(args, data_dir: Path) -> int:
    state = load_json(data_dir / "state.json", {"uploads": {}})
    uploads = state.get("uploads", {})
    print(f"Data dir: {data_dir}")
    print(f"Token: {'present' if (data_dir / 'token.json').exists() else 'missing'}")
    print(f"Uploaded files: {len(uploads)}")
    for name, info in sorted(uploads.items()):
        print(f"  {name} -> https://youtu.be/{info.get('videoId')} ({info.get('privacy')})")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Upload finished Shorts to YouTube")
    ap.add_argument("command", choices=["auth", "check", "upload", "status", "thumbnail"])
    ap.add_argument("--file")
    ap.add_argument("--dir")
    ap.add_argument("--max", type=int, default=10)
    ap.add_argument("--all-new", action="store_true", help="scan final versions for new files (default)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--allow-reupload", action="store_true")
    ap.add_argument("--title")
    ap.add_argument("--description")
    ap.add_argument("--tags")
    ap.add_argument("--category", default=None)
    ap.add_argument("--privacy", choices=["private", "unlisted", "public"], default=None)
    ap.add_argument("--publish-at")
    ap.add_argument("--made-for-kids", action="store_true")
    ap.add_argument("--not-made-for-kids", action="store_true")
    ap.add_argument("--thumbnail", help="JPG/PNG under 2 MB; for long videos")
    ap.add_argument("--video-id", help="existing YouTube video ID for the thumbnail command")
    ap.add_argument("--thumbnail-retries", type=int, default=10)
    ap.add_argument("--thumbnail-delay", type=int, default=30)
    ap.add_argument("--allow-outside", action="store_true", help="allow --file/--dir/--thumbnail outside final versions")
    ap.add_argument("--yes", action="store_true")
    ap.add_argument("--data-dir", default=str(DEFAULT_DATA))
    ap.add_argument("--client-secret", default=None)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    data_dir = Path(args.data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    secret = Path(args.client_secret) if args.client_secret else data_dir / "client_secret.json"

    if args.command == "auth":
        return auth(data_dir, secret, args.force)
    if args.command == "check":
        return cmd_check(args, data_dir)
    if args.command == "upload":
        return cmd_upload(args, data_dir)
    if args.command == "status":
        return cmd_status(args, data_dir)
    if args.command == "thumbnail":
        return cmd_thumbnail(args, data_dir)
    return 2


if __name__ == "__main__":
    sys.exit(main())
