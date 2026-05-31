#!/usr/bin/env python3
"""
rack_audit.py - Rack space utilization audit from NetBox

Shows used and free rack units (U) per rack, with a visual fill indicator.
Useful for capacity planning before adding new hardware.

Usage:
    python rack_audit.py --url http://localhost:8000 --token <API_TOKEN>
    python rack_audit.py --url http://localhost:8000 --token <API_TOKEN> --site DC-Mannheim
"""

import argparse
import sys

try:
    import pynetbox
except ImportError:
    print("Install pynetbox: pip install pynetbox")
    sys.exit(1)


def audit_racks(nb: pynetbox.api, site: str = None) -> list:
    """Fetch all racks and calculate U utilization."""
    filters = {}
    if site:
        site_obj = nb.dcim.sites.get(name=site)
        if site_obj:
            filters["site_id"] = site_obj.id

    racks = nb.dcim.racks.filter(**filters)
    results = []

    for rack in racks:
        total_u = rack.u_height or 42

        # Sum U-height of all devices in this rack
        devices = nb.dcim.devices.filter(rack_id=rack.id)
        used_u = 0
        device_list = []
        for device in devices:
            device_u = device.device_type.u_height if device.device_type else 1
            used_u += device_u
            device_list.append({
                "name":     device.name,
                "position": device.position,
                "u_height": device_u,
                "role":     str(device.role) if device.role else "-",
            })

        free_u       = max(0, total_u - used_u)
        utilization  = round(used_u / total_u * 100, 1) if total_u > 0 else 0
        bar_filled   = int(utilization / 5)   # 20-char bar
        bar          = "█" * bar_filled + "░" * (20 - bar_filled)

        results.append({
            "rack":        rack.name,
            "site":        str(rack.site),
            "total_u":     total_u,
            "used_u":      used_u,
            "free_u":      free_u,
            "utilization": utilization,
            "bar":         bar,
            "devices":     sorted(device_list, key=lambda x: x["position"] or 0),
            "status":      "FULL"    if utilization >= 95
                           else "HIGH"    if utilization >= 80
                           else "MEDIUM"  if utilization >= 50
                           else "LOW",
        })

    return sorted(results, key=lambda x: x["utilization"], reverse=True)


def print_report(results: list) -> None:
    """Print rack utilization report to terminal."""
    total_u = sum(r["total_u"] for r in results)
    total_used = sum(r["used_u"] for r in results)

    print(f"\n{'RACK':<20} {'SITE':<20} {'TOTAL':>6} {'USED':>6} {'FREE':>6}  UTILIZATION")
    print("-" * 80)

    for r in results:
        status_color = {
            "FULL":   "\033[91m", "HIGH": "\033[93m",
            "MEDIUM": "\033[94m", "LOW":  "\033[92m"
        }.get(r["status"], "")
        reset = "\033[0m"

        print(
            f"{r['rack']:<20} {r['site']:<20} "
            f"{r['total_u']:>5}U {r['used_u']:>5}U {r['free_u']:>5}U  "
            f"{r['bar']} {status_color}{r['utilization']:>5}%{reset}"
        )

    print(f"\nTotal: {total_used}U used / {total_u}U total across {len(results)} racks")
    full = sum(1 for r in results if r["status"] in ("FULL", "HIGH"))
    if full:
        print(f"\033[93mWARNING: {full} rack(s) at 80%+ capacity\033[0m")


def main():
    parser = argparse.ArgumentParser(description="Rack space utilization audit from NetBox")
    parser.add_argument("--url",   required=True)
    parser.add_argument("--token", required=True)
    parser.add_argument("--site",  help="Filter by site name")
    args = parser.parse_args()

    nb = pynetbox.api(args.url, token=args.token)
    results = audit_racks(nb, site=args.site)
    print_report(results)


if __name__ == "__main__":
    main()
