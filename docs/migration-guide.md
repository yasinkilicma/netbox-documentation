# NetBox Migration Guide

Guide for migrating network documentation from existing systems to NetBox.

## Migration Strategy

### Phase 1: Assessment

1. **Inventory existing data**:
   - Device list with IPs, types, locations
   - IP address allocation (spreadsheets)
   - Rack diagrams
   - Cable records
   - VLAN assignments

2. **Clean data**:
   - Remove duplicates
   - Standardize naming conventions
   - Verify IP allocations (no overlaps)

### Phase 2: NetBox Setup

1. Deploy NetBox (see netbox-setup.md)
2. Configure sites, manufacturers, device types, roles
3. Import static data (devices, prefixes, VLANs)

### Phase 3: Data Migration

Import data in order:

1. Sites and locations
2. Manufacturers and device types
3. Device roles
4. Racks
5. Devices
6. IP prefixes
7. VLANs
8. IP addresses
9. Cables and connections

## Migration Tools

### CSV Import

NetBox supports CSV import for most objects:

1. Navigate to object list
2. Click **Import**
3. Upload CSV with matching column headers

### API Import Script

Use provided import scripts:

```bash
# Import devices
python scripts/import_devices.py --file initial_data/devices.csv \
    --api-url http://localhost:8000 \
    --token YOUR_TOKEN

# Dry run first
python scripts/import_devices.py --file initial_data/devices.csv \
    --api-url http://localhost:8000 \
    --token YOUR_TOKEN \
    --dry-run
```

## Data Mapping

### From Spreadsheets

Map spreadsheet columns to NetBox fields:

| Spreadsheet Column | NetBox Field | Notes |
|-------------------|--------------|-------|
| Device Name | name | Required |
| IP Address | primary_ip4 | /32 |
| Device Type | device_type | Use slug |
| Location | location | Site + Rack |
| Serial | serial | Optional |
| Vendor | manufacturer | Create first |
| Model | device_type | Create first |

### From IPAM Spreadsheets

| Spreadsheet Column | NetBox Field |
|-------------------|--------------|
| Network | prefix |
| Mask/Bits | prefix (CIDR) |
| Gateway | .1 address (separate) |
| VLAN | VLAN assignment |
| Description | description |

## Naming Conventions

### Devices

```
{role}-{site}-{number}
Example: core-rtr-01, dist-sw-02, fw-edge-01
```

### Sites

```
{location}-{number}
Example: dc-frankfurt, dc-munich, br-office
```

### VLANs

```
{name}-{id}
Example: DATA-10, VOICE-20, MGMT-99
```

### IP Prefixes

Use descriptive comments in NetBox:
```
10.0.1.0/24 - DATA VLAN (VLAN 10) - User workstations
```

## Validation Checklist

Before going live:

- [ ] All devices imported with correct types
- [ ] All IP prefixes allocated with no overlaps
- [ ] Rack assignments correct
- [ ] Cables documented
- [ ] VLAN assignments verified
- [ ] DNS names match NetBox hostnames
- [ ] Routing paths verified (traceroute)

## Post-Migration Tasks

1. **Disable old documentation** - Mark old spreadsheets as deprecated
2. **Train team** - Ensure everyone can use NetBox
3. **Set up maintenance** - Regular sync with actual network
4. **API access** - Configure for automation tools
5. **Webhooks** - Set up notifications for changes

## Common Issues

### Duplicate IP Addresses

Before import, clean up overlaps:

```python
# Check for overlaps in IP data
import ipaddress

prefixes = ["10.0.1.0/24", "10.0.2.0/24", "10.0.1.0/24"]  # duplicate!
networks = [ipaddress.ip_network(p) for p in set(prefixes)]

for i, net1 in enumerate(networks):
    for net2 in networks[i+1:]:
        if net1.overlaps(net2):
            print(f"OVERLAP: {net1} overlaps with {net2}")
```

### Missing Device Types

Create device types first:

```bash
# Via API
curl -X POST \
  -H "Authorization: Token TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "manufacturer": 1,
    "model": "ISR 4331",
    "slug": "cisco-isr-4331",
    "part_number": "ISR4331/K9"
  }' \
  http://localhost:8000/api/dcim/device-types/
```

### Rack Position Conflicts

Check rack availability:

```bash
curl -H "Authorization: Token TOKEN" \
     "http://localhost:8000/api/dcim/racks/?site=dc-frankfurt&name=Rack+A-01"
```

## Automation Integration

### Ansible

```yaml
- name: Get NetBox device info
  hosts: localhost
  gather_facts: no
  vars:
    netbox_token: YOUR_TOKEN
  tasks:
    - uri:
        url: "http://localhost:8000/api/dcim/devices/"
        headers:
          Authorization: "Token {{ netbox_token }}"
        register: devices
```

### Terraform Provider

Use NetBox Terraform provider for IaC approach.

## Author

**Yasin Kilic** — Network Specialist & Data Center Engineer