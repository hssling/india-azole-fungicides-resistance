"""Hashes and the register of source documents."""
import hashlib
from pathlib import Path


def sha256_lf(path):
    """SHA-256 with CRLF read as LF, so a Windows checkout gives the same hash as the archive."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
