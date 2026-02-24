from abc import ABC, abstractmethod
from pathlib import Path


class StorageBackend(ABC):
    @abstractmethod
    def save(self, data: bytes, path: str) -> str:
        """Save data and return the storage path."""

    @abstractmethod
    def load(self, path: str) -> bytes:
        """Load data from storage."""

    @abstractmethod
    def delete(self, path: str) -> bool:
        """Delete a file from storage."""

    @abstractmethod
    def exists(self, path: str) -> bool:
        """Check if a file exists."""

    @abstractmethod
    def get_url(self, path: str) -> str:
        """Get a URL/path for serving the file."""
