import os
import shutil
from pathlib import Path

STORAGE_DIR = Path("storage")
OUTPUT_DIR = Path("output")

for d in [STORAGE_DIR, OUTPUT_DIR]:
    d.mkdir(exist_ok=True)

class FileManager:
    """All file operations in one place. Tools call into this class."""

    def create_file(self, filename: str, content: str = "") -> str:
        path = OUTPUT_DIR / filename
        path.write_text(content, encoding="utf-8")
        return str(path)

    def delete_file(self, filename: str) -> str:
        for base in [OUTPUT_DIR, STORAGE_DIR]:
            path = base / filename
            if path.exists():
                path.unlink()
                return f"Deleted {filename}"
        return f"File {filename} not found"

    def rename_file(self, old_name: str, new_name: str) -> str:
        for base in [OUTPUT_DIR, STORAGE_DIR]:
            old_path = base / old_name
            if old_path.exists():
                new_path = base / new_name
                old_path.rename(new_path)
                return f"Renamed {old_name} → {new_name}"
        return f"File {old_name} not found"

    def move_file(self, filename: str, destination: str) -> str:
        src = OUTPUT_DIR / filename
        if not src.exists():
            src = STORAGE_DIR / filename
        dest = Path(destination) / filename
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dest))
        return f"Moved {filename} to {destination}"

    def list_files(self, directory: str = "output") -> list:
        base = OUTPUT_DIR if directory == "output" else STORAGE_DIR
        return [f.name for f in base.iterdir() if f.is_file()]