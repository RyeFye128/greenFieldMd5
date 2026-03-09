"""L0 unit tests for src.operations — happy paths + exception handling."""

import hashlib

import pytest

from src.backend import BlobNotFoundError, MockDataLakeBackend
from src.operations import IntegrityError, create, delete, read

CONTENT = b"hello datalake"
CONTENT_SHA256 = hashlib.sha256(CONTENT).hexdigest()


@pytest.fixture
def local_file(tmp_path):
    p = tmp_path / "payload.txt"
    p.write_bytes(CONTENT)
    return str(p)


@pytest.fixture
def backend():
    # Fresh isolated mock per test — never touch the module-level default_backend.
    return MockDataLakeBackend()


# ---- happy paths -----------------------------------------------------------

def test_create_returns_201(local_file, backend):
    status = create(local_file, CONTENT_SHA256, "my-blob", backend=backend)
    assert status == 201
    assert backend._store["my-blob"] == CONTENT


def test_delete_returns_202(local_file, backend):
    backend.upload_blob("my-blob", CONTENT)
    status = delete(local_file, CONTENT_SHA256, "my-blob", backend=backend)
    assert status == 202
    assert "my-blob" not in backend._store


def test_read_returns_blob_text(local_file, backend):
    backend.upload_blob("my-blob", b"remote contents")
    result = read(local_file, CONTENT_SHA256, "my-blob", backend=backend)
    assert result == "remote contents"


# ---- exception handling ----------------------------------------------------

def test_delete_handles_404_returns_status_code(local_file, backend):
    """delete() catches BlobNotFoundError and surfaces the 404 as an int."""
    status = delete(local_file, CONTENT_SHA256, "does-not-exist", backend=backend)
    assert status == 404


def test_read_raises_on_missing_blob(local_file, backend):
    with pytest.raises(BlobNotFoundError) as exc:
        read(local_file, CONTENT_SHA256, "ghost", backend=backend)
    assert exc.value.status_code == 404


def test_sha256_mismatch_raises_integrity_error(local_file, backend):
    with pytest.raises(IntegrityError) as exc:
        create(local_file, "0" * 64, "my-blob", backend=backend)
    assert exc.value.actual == CONTENT_SHA256
    assert "my-blob" not in backend._store  # upload never happened
