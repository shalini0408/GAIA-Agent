from pathlib import Path

EXTENSIONS = {
    ".mp3": "audio", ".wav": "audio", ".m4a": "audio", ".ogg": "audio",
    ".png": "image", ".jpg": "image", ".jpeg": "image", ".webp": "image",
    ".xlsx": "excel", ".csv": "excel", ".py": "python",
    ".txt": "text", ".md": "text", ".pdf": "pdf",
    ".mp4": "video", ".webm": "video",
}


def attachment_kind(filename):
    if not filename:
        return None
    return EXTENSIONS.get(Path(filename).suffix.lower(), "unsupported")


def download_attachment(task_id, filename):
    import requests
    from config import BASE_URL, ROOT, TIMEOUT
    from uuid import UUID
    task_id = str(UUID(task_id))
    with requests.get(f"{BASE_URL}/files/{task_id}", timeout=TIMEOUT, stream=True) as r:
        if r.status_code == 404:
            name = Path(filename).name
            local = ROOT / "attachments" / name
            if Path(name).stem == task_id and local.is_file() and not local.is_symlink():
                with local.open("rb") as source:
                    data = source.read(20 * 1024 * 1024 + 1)
                if not data or len(data) > 20 * 1024 * 1024:
                    raise ValueError(f"Local attachment must be nonempty and at most 20 MB: {local}")
                print(f"Using local attachment: {local}", flush=True)
                return name, data
            raise FileNotFoundError(
                f"Scoring server returned HTTP 404 for task {task_id}. "
                + (f"Place the original file at {local} and retry."
                   if Path(name).stem == task_id else "Retry when the file is available.")
            )
        r.raise_for_status()
        content = bytearray()
        for chunk in r.iter_content(65536):
            content.extend(chunk)
            if len(content) > 20 * 1024 * 1024:
                raise ValueError("Attachment exceeds this project's 20 MB limit.")
    if not content:
        raise ValueError("Empty attachment.")
    return Path(filename).name, bytes(content)
