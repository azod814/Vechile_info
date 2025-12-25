# vehicle-plate-osint

Simple, Kali-friendly OSINT-style helper for experimenting with vehicle
license plate lookups. This project is for legal security research and
educational purposes only. It does **not** connect to any government or
restricted databases.

## Features (current)

- Python CLI tool called `plate-osint`.
- Demo provider that returns example data only (no real-world lookups).
- Pluggable provider design so you can add legal OSINT sources later.

## Quick start (local / Kali)

```bash
# In the project directory
python -m venv .venv
source .venv/bin/activate  # On Kali / Linux
# .venv\Scripts\activate   # On Windows PowerShell

pip install -e .

# Run the tool
plate-osint ABC123 --country US
```

## Adding real providers

To add real data sources, create new modules under
`src/vehicle_plate_osint/providers/` that implement `BaseProvider` from
`providers/base.py`. Only use data sources that you are
legally allowed to query and that respect the target website/API
terms of service.

## Pushing to GitHub

1. Create a new empty repository on GitHub (for example
   `vehicle-plate-osint`).
2. In this project directory, run:

   ```bash
   git add .
   git commit -m "Initial commit"  # add Co-Authored-By if desired
   git branch -M master
   git remote add origin https://github.com/YOUR_USER/vehicle-plate-osint.git
   git push -u origin master
   ```

3. On Kali, you can then clone and use:

   ```bash
   git clone https://github.com/YOUR_USER/vehicle-plate-osint.git
   cd vehicle-plate-osint
   python -m venv .venv
   source .venv/bin/activate
   pip install -e .
   plate-osint ABC123 --country US
   ```

Adjust the repository URL and Python version to your own setup.
