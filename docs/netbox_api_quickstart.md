# NetBox API Quick Start

NetBox exposes a full REST API. All operations possible in the UI can be
automated via the API. This guide covers the most common use cases.

## Authentication

Generate an API token: **Admin → Profile → API Tokens → Add Token**

```bash
# Test connectivity
curl -s -H "Authorization: Token YOUR_TOKEN" \
     http://localhost:8000/api/status/ | python3 -m json.tool
```

---

## pynetbox (Python client)

```bash
pip install pynetbox
```

```python
import pynetbox

nb = pynetbox.api("http://localhost:8000", token="YOUR_TOKEN")

# List all sites
for site in nb.dcim.sites.all():
    print(site.name, site.status)

# Get a specific device
device = nb.dcim.devices.get(name="core-switch-01")
print(device.name, device.device_type, device.status)

# Create a new IP address
nb.ipam.ip_addresses.create({
    "address": "192.168.1.50/24",
    "status":  "active",
    "description": "monitoring server"
})

# Get all prefixes with utilization > 80%
for prefix in nb.ipam.prefixes.all():
    if prefix.utilization and prefix.utilization >= 80:
        print(f"{prefix.prefix}: {prefix.utilization}%")
```

---

## REST API Examples (curl)

```bash
BASE="http://localhost:8000/api"
TOKEN="YOUR_TOKEN"
HEADERS='-H "Authorization: Token $TOKEN" -H "Content-Type: application/json"'

# List all devices
curl -s $HEADERS $BASE/dcim/devices/ | python3 -m json.tool

# Filter devices by site
curl -s $HEADERS "$BASE/dcim/devices/?site=dc-mannheim"

# Create a rack
curl -s -X POST $HEADERS $BASE/dcim/racks/ \
  -d '{"name": "RACK-C01", "site": 1, "u_height": 42, "status": "active"}'

# Update device status
curl -s -X PATCH $HEADERS $BASE/dcim/devices/1/ \
  -d '{"status": "offline"}'
```

---

## Useful API Endpoints

| Resource         | Endpoint                         |
|------------------|----------------------------------|
| Sites            | `/api/dcim/sites/`               |
| Racks            | `/api/dcim/racks/`               |
| Devices          | `/api/dcim/devices/`             |
| Device Types     | `/api/dcim/device-types/`        |
| Interfaces       | `/api/dcim/interfaces/`          |
| IP Addresses     | `/api/ipam/ip-addresses/`        |
| Prefixes         | `/api/ipam/prefixes/`            |
| VLANs            | `/api/ipam/vlans/`               |
| VRFs             | `/api/ipam/vrfs/`                |
| Cables           | `/api/dcim/cables/`              |

---

## Scripts in this Repo

| Script              | What it does                                   |
|---------------------|------------------------------------------------|
| `inventory_import.py` | Bulk-imports devices from CSV into NetBox    |
| `ip_report.py`      | Shows IP prefix utilization (CRITICAL/WARN/OK) |
| `rack_audit.py`     | Shows rack U utilization across all racks      |
