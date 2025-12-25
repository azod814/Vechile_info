from __future__ import annotations

from datetime import datetime
from typing import Any, Dict

from .base import BaseProvider, PlateQuery


class DemoProvider(BaseProvider):
    """Demo provider that returns example data.

    This does not query any real external services. It is meant
    as a safe example and a starting point for adding real OSINT
    providers that use legal and allowed data sources.
    """

    name = "demo"

    def lookup(self, query: PlateQuery) -> Dict[str, Any]:
        now = datetime.utcnow().isoformat() + "Z"

        # In a real provider you'd call APIs or search open data sets here.
        # Be sure to obey terms of service and local laws when doing so.
        return {
            "provider": self.name,
            "queried_at": now,
            "query": {
                "plate": query.plate,
                "country": query.country,
            },
            "note": "This is demo data only. Replace DemoProvider with real, legal OSINT sources.",
            "example_findings": [
                {
                    "source": "demo-database",
                    "description": "Example hit for educational purposes.",
                }
            ],
        }
