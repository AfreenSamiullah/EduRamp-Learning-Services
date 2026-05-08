"""
Abstract base class for all data managers.

"""

from abc import ABC, abstractmethod


class BaseManager(ABC):
    """
    Abstract base class acting as an interface for all entity managers.

    """

    @abstractmethod
    def load(self) -> list:
        """Load all records from persistent storage."""
        pass

    @abstractmethod
    def save(self) -> None:
        """Persist all current records to storage."""
        pass

    @abstractmethod
    def list_all(self) -> list:
        """Return all records as a list of dicts."""
        pass
