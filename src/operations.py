"""
File operations with SHA-256 integrity verification against an ADLS Gen2 backend.

Each operation:
    1. Reads the local file at `file_path`.
    2. Verifies the content's SHA-256 digest against `expected_sha256`.
    3. Dispatches to the (currently mocked) Azure Data Lake backend.

Return values follow Azure Blob REST conventions:
    - create -> 201 (int)
    - delete -> 202 (int)
    - read   -> str (full blob text)
"""

import hashlib
import os

from src.backend import BlobNotFoundError, MockDataLakeBackend, default_backend


class IntegrityError(Exception):
    """Raised when the local file's SHA-256 digest does not match the expected hash."""

    def __init__(self, file_path: str, expected: str, actual: str):
        super().__init__(
            f"SHA-256 mismatch for '{file_path}': expected {expected}, got {actual}"
        )
        self.file_path = file_path
        self.expected = expected
        self.actual = actual


def _load_and_verify(file_path: str, expected_sha256: str) -> bytes:
    """Read the file from disk and raise IntegrityError if its SHA-256 differs."""
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"Local file not found: {file_path}")

    with open(file_path, "rb") as fh:
        data = fh.read()

    actual_sha256 = hashlib.sha256(data).hexdigest()
    if actual_sha256 != expected_sha256:
        raise IntegrityError(file_path, expected_sha256, actual_sha256)

    return data


def create(
    file_path: str,
    expected_sha256: str,
    blob_name: str,
    backend: MockDataLakeBackend = default_backend,
) -> int:
    """Verify local file integrity then upload it as `blob_name`. Returns HTTP status."""
    data = _load_and_verify(file_path, expected_sha256)
    return backend.upload_blob(blob_name, data)


def delete(
    file_path: str,
    expected_sha256: str,
    blob_name: str,
    backend: MockDataLakeBackend = default_backend,
) -> int:
    """Verify local file integrity then delete `blob_name`. Returns HTTP status.

    Backend 404s are caught and surfaced as their status code so callers can
    branch on the int without try/except.
    """
    _load_and_verify(file_path, expected_sha256)
    try:
        return backend.delete_blob(blob_name)
    except BlobNotFoundError as exc:
        return exc.status_code


def read(
    file_path: str,
    expected_sha256: str,
    blob_name: str,
    backend: MockDataLakeBackend = default_backend,
) -> str:
    """Verify local file integrity then read `blob_name` as text.

    Re-raises BlobNotFoundError on 404 — there is no sensible text payload
    to return in that case, so callers must handle the exception.
    """
    _load_and_verify(file_path, expected_sha256)
    remote_bytes = backend.download_blob(blob_name)
    return remote_bytes.decode("utf-8")
