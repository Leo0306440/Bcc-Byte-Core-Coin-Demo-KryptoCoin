"""Optional GitHub update checker for the local BCC learning application.

Only program files are updated. User demo data lives outside the repository in
the home directory and is never part of the downloaded archive.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil
import tempfile
import urllib.request
import zipfile

OWNER = "Leo0306440"
REPOSITORY = "Bcc-Byte-Core-Coin-Demo-KryptoCoin"
BRANCH = "main"
VERSION_URL = f"https://raw.githubusercontent.com/{OWNER}/{REPOSITORY}/{BRANCH}/VERSION"
ARCHIVE_URL = f"https://codeload.github.com/{OWNER}/{REPOSITORY}/zip/refs/heads/{BRANCH}"
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path.home() / ".bcc_bytecore_demo"
USER_AGENT = "BCC-Local-Learning-Lab-Update-Checker"
ALLOWED_ROOT_FILES = {"README.md", "pyproject.toml", "VERSION"}
ALLOWED_DIRS = {"bcc", "docs", "tests"}


def _read_url(url: str, timeout: int = 5) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def _version_tuple(value: str) -> tuple[int, ...]:
    parts = value.strip().split(".")
    if not parts or any(not part.isdigit() for part in parts):
        raise ValueError(f"Invalid BCC version: {value!r}")
    return tuple(int(part) for part in parts)


def check_for_update() -> dict:
    """Return latest version and whether it is newer than the installed VERSION."""
    local_version = (PROJECT_ROOT / "VERSION").read_text(encoding="utf-8").strip()
    remote_version = _read_url(VERSION_URL).decode("utf-8").strip()
    available = _version_tuple(remote_version) > _version_tuple(local_version)
    return {"current_version": local_version, "version": remote_version, "available": available}


def install_update() -> None:
    """Download latest source, back up overwritten project files, then update them."""
    archive = _read_url(ARCHIVE_URL, timeout=30)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    backup_root = DATA_DIR / "update_backups" / datetime.now().strftime("%Y%m%d_%H%M%S")

    with tempfile.TemporaryDirectory(prefix="bcc_update_") as temporary:
        archive_path = Path(temporary) / "bcc.zip"
        extract_root = Path(temporary) / "extracted"
        archive_path.write_bytes(archive)
        with zipfile.ZipFile(archive_path) as bundle:
            bundle.extractall(extract_root)

        roots = [p for p in extract_root.iterdir() if p.is_dir()]
        if len(roots) != 1:
            raise RuntimeError("Unexpected GitHub archive structure.")
        source_root = roots[0]
        files_to_copy = []
        for path in source_root.rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            relative = path.relative_to(source_root)
            if relative.parts[0] in ALLOWED_DIRS or (len(relative.parts) == 1 and relative.name in ALLOWED_ROOT_FILES):
                files_to_copy.append((path, relative))
        if not any(relative == Path("bcc/updater.py") for _, relative in files_to_copy):
            raise RuntimeError("The downloaded archive does not contain the BCC updater.")
        for source, relative in files_to_copy:
            destination = PROJECT_ROOT / relative
            if destination.exists():
                backup = backup_root / relative
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(destination, backup)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
