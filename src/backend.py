"""
Mocked Azure Data Lake Storage Gen2 backend.

Stands in for azure-storage-file-datalake until backend funding is available.
Stores blobs in-memory and returns Azure Blob-style results (HTTP status codes
for mutations, raw content for reads).
"""


class BlobNotFoundError(Exception):
    """Raised when a blob does not exist in the backend (HTTP 404 analogue)."""

    def __init__(self, blob_name: str):
        super().__init__(f"Blob '{blob_name}' not found (404).")
        self.blob_name = blob_name
        self.status_code = 404


class MockDataLakeBackend:
    """In-memory stand-in for an ADLS Gen2 file system client."""

    def __init__(self):
        self._store: dict[str, bytes] = {}

    def upload_blob(self, blob_name: str, data: bytes) -> int:
        """Create/overwrite a blob. Returns 201 Created per Azure Blob REST spec."""
        self._store[blob_name] = data
        return 201

    def delete_blob(self, blob_name: str) -> int:
        """Delete a blob. Returns 202 Accepted on success, raises on 404."""
        if blob_name not in self._store:
            raise BlobNotFoundError(blob_name)
        del self._store[blob_name]
        return 202

    def download_blob(self, blob_name: str) -> bytes:
        """Read a blob's full contents. Raises on 404."""
        if blob_name not in self._store:
            raise BlobNotFoundError(blob_name)
        return self._store[blob_name]


# Shared production instance — used by src.operations until real Azure client is wired up.
default_backend = MockDataLakeBackend()
