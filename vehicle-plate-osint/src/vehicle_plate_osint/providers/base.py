from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class PlateQuery:
    """Represents a license plate lookup request."""

    plate: str
    country: Optional[str] = None


class ProviderError(Exception):
    """Base exception for provider-related errors."""


class BaseProvider:
    """Base interface for plate OSINT providers.

    Concrete providers should implement :meth:`lookup` and return
    a JSON-serializable dictionary containing any information
    they were able to discover.
    """

    name: str = "base"

    def lookup(self, query: PlateQuery) -> Dict[str, Any]:  # pragma: no cover - interface
        raise NotImplementedError
