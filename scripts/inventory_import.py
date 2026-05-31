#!/usr/bin/env python3
"""
inventory_import.py - Bulk device importer for NetBox

Reads a CSV file and creates/updates device records in NetBox via the REST API.
Idempotent: existing devices are updated, new ones are created.

CSV format (see devices_example.csv):
    name,site,rack,position,device_type,role,ip_address,serial
    core-switch-01,DC-Mannheim,RACK-A01,20,Cisco Catalyst 3750,Core Switch,192.168.1.10/24,FCW1234ABCD

Usage:
    pip install pynetbox
    python inventory_import.py --url http://localhost:8000 --token <API_TOKEN> --csv devices.csv
    python inventory_import.py --url http://localhost:8000 --token <API_TOKEN> --csv devices.csv --dry-run
"""

import argparse
import csv
import sys
from typing import Optional

try:
    import pynetbox
except ImportError:
    print("Install pynetbox: pip install pynetbox")
    sys.exit(1)


def connect(url: str, token: str) -> pynetbox.api:
    """Establish NetBox API connection and verify it."""
    nb = pynetbox.api(url, token=token)
    try:
        nb.status()
        print(f"Connected to NetBox at {url}")
    except Exception as e:
        print(f"Connection failed: {e}")
        sys.exit(1)
    return nb


def get_or_create(nb_endpoint, lookup: dict, data: dict, dry_run: bool = False) -> tuple:
    """
    Look up an object by `lookup` fields. Create it with `data` if not found.
    Returns (object, created: bool).
    """
    existing = nb_endpoint.get(**lookup)
    if existing:
        return existing, False
    if dry_run:
        print(f"  [DRY-RUN] Would create: {data}")
        return None, True
    obj = nb_endpoint.create(data)
    return obj, True


def import_devices(nb: pynetbox.api, csv_path: str, dry_run: bool = False) -> None:
    """Read CSV and import each device into NetBox."""
    created = updated = skipped = errors = 0

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row["name"].strip()
            print(f"\nProcessing: {name}")

            try:
                # Resolve foreign-key references
                site = nb.dcim.sites.get(name=row["site"])
                if not site:
                    print(f"  ERROR: Site '{row['site']}' not found in NetBox — skipping")
                    errors += 1
                    continue

                device_type = nb.dcim.device_types.get(model=row["device_type"])
                if not device_type:
                    print(f"  WARNING: Device type '{row['device_type']}' not found — skipping")
                    errors += 1
                    continue

                role = nb.dcim.device_roles.get(name=row["role"])
                if not role:
                    print(f"  WARNING: Role '{row['role']}' not found — skipping")
                    errors += 1
                    continue

                device_data = {
                    "name":        name,
                    "site":        site.id,
                    "device_type": device_type.id,
                    "role":        role.id,
                    "serial":      row.get("serial", ""),
                    "status":      "active",
                }

                # Rack placement
                if row.get("rack"):
                    rack = nb.dcim.racks.get(name=row["rack"], site_id=site.id)
                    if rack:
                        device_data["rack"]     = rack.id
                        device_data["position"] = int(row.get("position", 1))
                        device_data["face"]     = "front"

                existing = nb.dcim.devices.get(name=name)
                if existing:
                    if not dry_run:
                        existing.update(device_data)
                    print(f"  Updated: {name}")
                    updated += 1
                else:
                    if not dry_run:
                        nb.dcim.devices.create(device_data)
                    print(f"  {'[DRY-RUN] Would create' if dry_run else 'Created'}: {name}")
                    created += 1

            except Exception as e:
                print(f"  ERROR on {name}: {e}")
                errors += 1

    print(f"\n{'='*40}")
    print(f"Import complete:")
    print(f"  Created: {created}")
    print(f"  Updated: {updated}")
    print(f"  Errors:  {errors}")
    if dry_run:
        print("  (DRY-RUN: no changes were written)")


def main():
    parser = argparse.ArgumentParser(description="Bulk device importer for NetBox")
    parser.add_argument("--url",     required=True, help="NetBox URL (e.g. http://localhost:8000)")
    parser.add_argument("--token",   required=True, help="NetBox API token")
    parser.add_argument("--csv",     required=True, help="Path to devices CSV file")
    parser.add_argument("--dry-run", action="store_true", help="Preview without making changes")
    args = parser.parse_args()

    nb = connect(args.url, args.token)
    import_devices(nb, args.csv, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
