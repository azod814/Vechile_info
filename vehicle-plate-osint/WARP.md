# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project overview

- Python package and CLI tool for OSINT-style experimentation with vehicle license plate lookups.
- Intended for legal security research and educational purposes only; all current data is demo-only and does not query real services.
- Distributed as a `pyproject.toml`-based package using `setuptools`, exposing a console script `plate-osint`.

## Environment & installation

- Recommended Python: `>=3.9` (see `pyproject.toml`).
- Create and activate a virtual environment in the project root, then install in editable mode:

```bash path=null start=null
python -m venv .venv
# On Kali / Linux
source .venv/bin/activate
# On Windows PowerShell
.venv\\Scripts\\Activate.ps1

pip install -e .
```

After installation, the `plate-osint` CLI will be available on your `PATH`.

## Running and manual testing

The main way to exercise the code during development is via the CLI entry point defined in `pyproject.toml` (`vehicle_plate_osint.cli:main`).

- Basic usage:

```bash path=null start=null
plate-osint ABC123 --country US
```

- JSON output instead of pretty text:

```bash path=null start=null
plate-osint ABC123 --country US --format json
```

- Show version (pulled from `vehicle_plate_osint.__version__`):

```bash path=null start=null
plate-osint --version
```

If you prefer to bypass the console script (e.g., in some IDEs), you can invoke the module directly after installing:

```bash path=null start=null
python -m vehicle_plate_osint.cli ABC123 --country US
```

## Build, lint, and tests

- **Build / install:** there is no separate build step beyond standard Python packaging. Use `pip install -e .` (editable install) during development as shown above.
- **Linting:** there is currently no configured linter or formatting tool (no `ruff`, `flake8`, `black`, etc. in `pyproject.toml`). If you introduce one, document the command here.
- **Tests:** there is currently no automated test suite or test configuration in the repository. Future additions (e.g., `pytest` tests under a `tests/` directory) should include explicit instructions and example commands here for running all tests and a single test.

## High-level architecture

### Package layout

- Top-level Python package: `vehicle_plate_osint` under `src/`.
  - `__init__.py`
    - Exposes `__version__ = "0.1.0"` and basic package docstring.
  - `cli.py`
    - Defines the command-line interface and main execution flow.
  - `providers/`
    - Provider abstractions and implementations used by the CLI.

### CLI flow (`vehicle_plate_osint.cli`)

- `build_parser()`
  - Uses `argparse` to define the `plate-osint` CLI.
  - Arguments:
    - Positional `plate`: license plate string (no spaces).
    - Optional `--country`: country/region code (e.g. `US`, `IN`, `EU`).
    - Optional `--format`: one of `json` or `pretty` (default `pretty`).
    - `--version`: prints `plate-osint {__version__}` and exits.

- `run_providers(plate: str, country: Optional[str]) -> List[dict]`
  - Core integration point between the CLI and provider subsystem.
  - Constructs a `PlateQuery` (from `providers.base`) and instantiates the configured providers.
  - Currently hard-coded to `[DemoProvider()]` from `providers.demo`.
  - Calls `provider.lookup(query)` for each provider and collects their JSON-serializable results into a list.

- `main(argv: Optional[List[str]] = None) -> int`
  - Parses arguments via `build_parser()`.
  - Calls `run_providers()` with `plate` and `country` from CLI.
  - Renders output based on `--format`:
    - `json`: prints a `{"results": [...]}` structure via `json.dumps(..., indent=2)`.
    - `pretty`: prints a human-readable summary including plate, optional country, provider name, timestamp, note, and example findings.
  - Returns an integer exit code (0 on success).

This structure keeps CLI concerns (argument parsing and output formatting) separate from provider logic (data acquisition and aggregation).

### Provider subsystem (`vehicle_plate_osint.providers`)

- `providers/__init__.py`
  - Re-exports the provider API surface:
    - `BaseProvider`, `PlateQuery`, `ProviderError`, `DemoProvider`.
  - Intended as the main import path for providers: `from vehicle_plate_osint.providers import DemoProvider, PlateQuery`.

- `providers/base.py`
  - `PlateQuery` (dataclass)
    - Fields:
      - `plate: str` – target license plate.
      - `country: Optional[str] = None` – optional country/region code.
    - Represents a lookup request shared across all providers.
  - `ProviderError(Exception)`
    - Base exception for provider-specific failures.
  - `BaseProvider`
    - Base interface class for all providers.
    - Attributes/methods:
      - `name: str = "base"` – provider identifier.
      - `lookup(self, query: PlateQuery) -> Dict[str, Any]`
        - Abstract method (raises `NotImplementedError` by default).
        - Must return a JSON-serializable dictionary describing findings.

- `providers/demo.py`
  - `DemoProvider(BaseProvider)`
    - Demonstration provider that **does not** call any external APIs or databases.
    - `name = "demo"`.
    - `lookup(self, query: PlateQuery) -> Dict[str, Any]`:
      - Uses `datetime.utcnow().isoformat() + "Z"` for a UTC timestamp.
      - Returns a dictionary containing:
        - `provider`: provider name.
        - `queried_at`: timestamp.
        - `query`: the original `plate` and `country`.
        - `note`: reminder that the data is demo-only.
        - `example_findings`: list of example OSINT-style findings.

The providers module thus defines a clean contract (`BaseProvider.lookup`) and a simple reference implementation (`DemoProvider`) that future providers should follow.

## Extending providers

The intended extension point is the provider subsystem. To add a real OSINT provider while keeping the CLI stable:

1. Create a new module under `src/vehicle_plate_osint/providers/`, e.g. `my_provider.py`.
2. Subclass `BaseProvider` and implement `lookup(self, query: PlateQuery) -> Dict[str, Any]`.
3. Ensure your result is fully JSON-serializable and respects any legal/ToS constraints of upstream data sources.
4. Wire it into the CLI by updating `run_providers` in `cli.py` to include your provider in the `providers` list.

Example sketch of how multiple providers are combined from the CLI layer:

```python path=null start=null
from typing import List, Optional

from .providers import DemoProvider, PlateQuery  # plus your custom providers


def run_providers(plate: str, country: Optional[str]) -> List[dict]:
    query = PlateQuery(plate=plate, country=country)
    providers = [DemoProvider()]  # extend this list with additional providers

    return [provider.lookup(query) for provider in providers]
```

When adding new providers, keep their side effects and network access isolated to provider modules; the CLI should remain a thin orchestrator that simply constructs a `PlateQuery`, invokes providers, and formats results.