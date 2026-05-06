# NetBox Documentation

Network Infrastructure Documentation project using NetBox, an open-source IP address management (IPAM) and data center infrastructure management (DCIM) tool. Provides templates, import scripts, and documentation for setting up and migrating to NetBox.

## Overview

This project provides:
- **NetBox Docker Setup**: Production-ready docker-compose configuration
- **CSV Templates**: Device, prefix, VLAN, and rack import templates
- **Import Scripts**: Automate data migration from spreadsheets
- **IP Addressing Plans**: Documented subnetting and VLAN schemes
- **Setup Guides**: Step-by-step NetBox configuration

## Project Structure

```
netbox-documentation/
├── README.md
├── docker-compose.yml          # NetBox + PostgreSQL + Redis
├── .env.example                # Environment variables template
├── initial_data/
│   ├── devices.csv            # Device inventory template
│   ├── prefixes.csv           # IP subnets/VLANs
│   ├── racks.csv              # Rack layout
│   └── cables.csv             # Cable plant
├── scripts/
│   └── import_devices.py       # CSV import script
├── ipam_templates/
│   ├── vlan-list.md           # VLAN documentation
│   └── ip-addressing.md       # IP scheme documentation
└── docs/
    ├── netbox-setup.md        # Installation guide
    └── migration-guide.md     # Data migration guide
```

## Quick Start

### Deploy NetBox with Docker

```bash
# Clone repository
git clone https://github.com/yourusername/netbox-documentation.git
cd netbox-documentation

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Start containers
docker-compose up -d

# Access NetBox
# http://localhost:8000
```

### Initial Setup

1. Create admin user:
   ```bash
   docker-compose exec netbox python manage.py createsuperuser
   ```

2. Import initial data:
   ```bash
   python scripts/import_devices.py --file initial_data/devices.csv
   ```

## Features

| Feature | Description |
|---------|-------------|
| **IPAM** | IP address tracking, subnet allocation, VRF management |
| **DCIM** | Rack elevation, device tracking, power monitoring |
| **VLANs** | VLAN management per site/domain |
| **Circuits** | Carrier circuit tracking |
| **Connections** | Cable, patch panel, console connections |
| **Secrets** | Encrypted credential storage |
| **Webhooks** | Integration with external systems |
| **GraphQL/REST API** | Programmatic access |

## Templates

### devices.csv

```csv
name,device_type,role,site,location,serial,status
core-rtr-01,Cisco ISR 4331,Router,DC-Frankfurt,Rack A-01,JHG12345,Active
dist-sw-01,Cisco Catalyst 9300,Switch,DC-Frankfurt,Rack A-02,JHG12346,Active
fw-edge-01,Juniper SRX340,Firewall,DC-Frankfurt,Rack B-01,JHG12347,Active
```

### prefixes.csv

```csv
prefix,vlan,description,site,status
10.0.0.0/8,Corporate LAN,Internal network,DC-Frankfurt,Active
10.0.0.0/24,,Core infrastructure,DC-Frankfurt,Active
10.0.1.0/24,,User VLAN (DATA),DC-Frankfurt,Active
10.0.2.0/24,,User VLAN (VOICE),DC-Frankfurt,Active
172.16.0.0/12,VPN,VPN Pool,DC-Frankfurt,Active
192.168.100.0/24,Management,Management VLAN,DC-Frankfurt,Active
```

## Import Scripts

### Import Devices

```bash
python scripts/import_devices.py --file initial_data/devices.csv --dry-run
python scripts/import_devices.py --file initial_data/devices.csv
```

### Import Prefixes

```bash
python scripts/import_prefixes.py --file initial_data/prefixes.csv
```

## IP Addressing Plan

| Network | Purpose | Gateway |
|---------|---------|---------|
| 10.0.0.0/8 | Corporate LAN | N/A |
| 10.0.0.0/24 | Core infrastructure | 10.0.0.1 |
| 10.0.1.0/24 | DATA (VLAN 10) | 10.0.1.1 |
| 10.0.2.0/24 | VOICE (VLAN 20) | 10.0.2.1 |
| 10.0.3.0/24 | WIFI (VLAN 30) | 10.0.3.1 |
| 10.0.99.0/24 | MGMT (VLAN 99) | 10.0.99.1 |
| 172.16.0.0/12 | VPN clients | 172.16.0.1 |
| 192.168.100.0/24 | Server infrastructure | 192.168.100.1 |

## VLAN Plan

| VLAN ID | Name | Network | Description |
|---------|------|---------|-------------|
| 10 | DATA | 10.0.1.0/24 | Employee workstations |
| 20 | VOICE | 10.0.2.0/24 | VoIP phones |
| 30 | WIFI | 10.0.3.0/24 | Guest wireless |
| 40 | IOT | 10.0.4.0/24 | IoT devices |
| 99 | MGMT | 10.0.99.0/24 | Network设备 management |
| 100 | DMZ | 192.168.100.0/24 | Public-facing services |

## NetBox API Usage

### Get Devices

```bash
curl -H "Authorization: Token YOUR_TOKEN" \
     http://localhost:8000/api/dcim/devices/
```

### Create Device

```bash
curl -X POST \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "test-rtr", "device_type": 1, "role": 1, "site": 1}' \
  http://localhost:8000/api/dcim/devices/
```

## Integration

### Prometheus Metrics

Enable Prometheus exporter in NetBox settings:
```python
METRICS_ENABLED = True
```

### Grafana Dashboard

Import `grafana/netbox-dashboard.json` for visualization.

## Backup & Restore

### Backup Database

```bash
docker-compose exec postgres pg_dump -U netbox netbox > netbox_backup.sql
```

### Restore Database

```bash
docker-compose exec -T postgres psql -U netbox netbox < netbox_backup.sql
```

## Technologies Used

| Technology | Purpose |
|------------|---------|
| NetBox | IPAM/DCIM |
| PostgreSQL | Database |
| Redis | Cache/Queue |
| Docker | Containerization |
| Python | Import scripts |
| Gunicorn | WSGI server |

## Author

**Yasin Kilic** — Network Specialist & Data Center Engineer

[LinkedIn](https://www.linkedin.com/in/yasin-kilic-cyber-security/?locale=en)