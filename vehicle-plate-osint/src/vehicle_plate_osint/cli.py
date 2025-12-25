from __future__ import annotations

import argparse
import json
from typing import List, Optional

from . import __version__
from .providers import DemoProvider, PlateQuery


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="plate-osint",
        description=(
            "Vehicle license plate OSINT helper. "
            "Uses pluggable providers (demo only by default)."
        ),
    )

    parser.add_argument(
        "plate",
        help="License plate string to look up (no spaces).",
    )
    parser.add_argument(
        "--country",
        help="Optional country/region code (e.g. US, IN, EU).",
        default=None,
    )
    parser.add_argument(
        "--format",
        choices=["json", "pretty"],
        default="pretty",
        help="Output format (json or pretty). Default: pretty.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"plate-osint {__version__}",
    )

    return parser


def run_providers(plate: str, country: Optional[str]) -> List[dict]:
    """Run all configured providers and collect their results.

    For now we only use DemoProvider. Later you can extend this
    to include other providers that query legal OSINT sources.
    """

    query = PlateQuery(plate=plate, country=country)
    providers = [DemoProvider()]

    results = []
    for provider in providers:
        results.append(provider.lookup(query))
    return results


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    results = run_providers(args.plate, args.country)

    if args.format == "json":
        print(json.dumps({"results": results}, indent=2))
    else:
        print("=== plate-osint results ===")
        print(f"Plate   : {args.plate}")
        if args.country:
            print(f"Country : {args.country}")
        print("")
        for item in results:
            print(f"Provider: {item.get('provider')}")
            print(f"Queried : {item.get('queried_at')}")
            print(f"Note    : {item.get('note')}")
            print("Example findings:")
            for finding in item.get("example_findings", []):
                print(f"  - [{finding.get('source')}] {finding.get('description')}")
            print("-")

    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
