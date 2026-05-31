#!/usr/bin/env python3
"""
ip_report.py - IP address utilization report from NetBox

Generates a summary of IP prefix utilization, showing used vs available
addresses per prefix. Useful for capacity planning.

Usage:
    python ip_report.py --url http://localhost:8000 --token <API_TOKEN>
    python ip_report.py --url http://localhost:8000 --token <API_TOKEN> --site DC-Mannheim
    python ip_report.py --url http://localhost:8000 --token <API_TOKEN> --output json
"""

import argparse
import json
import sys
from ipaddress import ip_network

try:
    import pynetbox
except ImportError:
    print("Install pynetbox: pip install pynetbox")
    sys.exit(1)


def get_prefix_utilization(nb: pynetbox.api, site: str = None) -> list:
    """Fetch all prefixes and calculate utilization."""
    filters = {"status": "active"}
    if site:
        filters["site"] = site

    prefixes = nb.ipam.prefixes.filter(**filters)
    results = []

    for prefix in prefixes:
        network     = ip_network(prefix.prefix, strict=False)
        total_hosts = network.num_addresses - 2  # exclude network and broadcast
        if total_hosts <= 0:
            total_hosts = network.num_addresses

        # Count assigned IPs within this prefix
        assigned_ips = nb.ipam.ip_addresses.filter(parent=str(prefix.prefix))
        used = sum(1 for _ in assigned_ips)
        free = max(0, total_hosts - used)
        utilization = round((used / total_hosts * 100), 1) if total_hosts > 0 else 0

        results.append({
            "prefix":      str(prefix.prefix),
            "description": prefix.description or "",
            "vlan":        str(prefix.vlan) if prefix.vlan else "-",
            "total":       total_hosts,
            "used":        used,
            "free":        free,
            "utilization": utilization,
            "status":      "CRITICAL" if utilization >= 90
                           else "WARNING" if utilization >= 75
                           else "OK",
        })

    return sorted(results, key=lambda x: x["utilization"], reverse=True)


def print_text_report(results: list) -> None:
    """Print utilization table to terminal."""
    status_color = {"CRITICAL": "\033[91m", "WARNING": "\033[93m", "OK": "\033[92m"}
    reset = "\033[0m"

    print(f"\n{'PREFIX':<22} {'DESCRIPTION':<25} {'VLAN':<8} {'TOTAL':>6} {'USED':>6} {'FREE':>6} {'%':>6}  STATUS")
    print("-" * 95)

    for r in results:
        color = status_color.get(r["status"], "")
        print(
            f"{r['prefix']:<22} {r['description']:<25} {r['vlan']:<8} "
            f"{r['total']:>6} {r['used']:>6} {r['free']:>6} "
            f"{r['utilization']:>5}%  {color}{r['status']}{reset}"
        )

    critical = sum(1 for r in results if r["status"] == "CRITICAL")
    warning  = sum(1 for r in results if r["status"] == "WARNING")
    print(f"\nTotal prefixes: {len(results)}  |  Critical: {critical}  |  Warning: {warning}")


def main():
    parser = argparse.ArgumentParser(description="IP utilization report from NetBox")
    parser.add_argument("--url",    required=True)
    parser.add_argument("--token",  required=True)
    parser.add_argument("--site",   help="Filter by site name")
    parser.add_argument("--output", choices=["text", "json"], default="text")
    args = parser.parse_args()

    nb = pynetbox.api(args.url, token=args.token)
    results = get_prefix_utilization(nb, site=args.site)

    if args.output == "json":
        print(json.dumps(results, indent=2))
    else:
        print_text_report(results)


if __name__ == "__main__":
    main()
