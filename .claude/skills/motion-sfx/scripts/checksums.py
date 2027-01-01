"""Regenerate the distribution checksum manifest after intentional changes."""
from pathlib import Path
import hashlib

root = Path(__file__).resolve().parents[1]
files = [f for f in root.rglob("*") if f.is_file()
         and not any(part in (".git", "__pycache__") for part in f.relative_to(root).parts)
         and f.name != "SHA256.txt"]
(root / "SHA256.txt").write_text(
    "\n".join(hashlib.sha256(f.read_bytes()).hexdigest() + "  " +
              f.relative_to(root).as_posix() for f in sorted(files)), encoding="utf-8")
print(f"Recorded {len(files)} file hashes.")
