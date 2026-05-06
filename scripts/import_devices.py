#!/usr/bin/env python3
"""
NetBox Device Import Script

Imports devices from CSV file into NetBox via API.
"""

import csv
import argparse
import requests
from requests.auth import HTTPTokenAuth


def load_csv(filepath: str) -> list:
    """Load device data from CSV file."""
    devices = []
    with open(filepath, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            devices.append(row)
    return devices


def get_netbox_id(api_url: str, token: str, endpoint: str, name: str) -> int:
    """Get NetBox object ID by name."""
    headers = {"Authorization": f"Token {token}"}
    response = requests.get(
        f"{api_url}/{endpoint}/?name={name}",
        headers=headers
    )

    if response.status_code == 200:
        results = response.json().get("results", [])
        if results:
            return results[0]["id"]
    return None


def import_device(api_url: str, token: str, device: dict, dry_run: bool = False) -> dict:
    """Import a single device into NetBox."""
    headers = {
        "Authorization": f"Token {token}",
        "Content-Type": "application/json",
    }

    # Map CSV fields to API payload
    payload = {
        "name": device["name"],
        "device_type": device.get("device_type_slug", ""),
        "role": device.get("role_slug", ""),
        "site": device.get("site_slug", ""),
        "location": device.get("location", ""),
        "serial": device.get("serial", ""),
        "status": device.get("status", "active"),
    }

    if dry_run:
        print(f"[DRY RUN] Would create: {payload}")
        return {"status": "dry_run", "device": device["name"]}

    try:
        response = requests.post(
            f"{api_url}/api/dcim/devices/",
            headers=headers,
            json=payload
        )

        if response.status_code == 201:
            return {"status": "success", "device": device["name"]}
        else:
            return {
                "status": "error",
                "device": device["name"],
                "error": response.text
            }

    except Exception as e:
        return {"status": "error", "device": device["name"], "error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="Import devices into NetBox")
    parser.add_argument("--file", required=True, help="CSV file path")
    parser.add_argument("--api-url", default="http://localhost:8000", help="NetBox API URL")
    parser.add_argument("--token", required=True, help="NetBox API token")
    parser.add_argument("--dry-run", action="store_true", help="Preview without creating")

    args = parser.parse_args()

    devices = load_csv(args.file)
    print(f"Loaded {len(devices)} devices from {args.file}")

    results = []
    for device in devices:
        result = import_device(args.api_url, args.token, device, args.dry_run)
        results.append(result)

        if result["status"] == "success":
            print(f"[OK] {result['device']}")
        elif result["status"] == "error":
            print(f"[ERROR] {result['device']}: {result.get('error')}")
        else:
            print(f"[DRY RUN] {result['device']}")

    success_count = sum(1 for r in results if r["status"] == "success")
    print(f"\nSummary: {success_count}/{len(results)} imported successfully")


if __name__ == "__main__":
    main()