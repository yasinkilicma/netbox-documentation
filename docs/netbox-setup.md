# NetBox Setup Guide

NetBox installation and configuration guide for production deployments.

## Prerequisites

- Docker and Docker Compose
- 4GB RAM minimum (8GB recommended)
- 20GB storage
- PostgreSQL 15+ (via Docker)
- Redis 7+ (via Docker)

## Installation

### 1. Create Project Directory

```bash
mkdir netbox && cd netbox
```

### 2. Download Docker Compose

```bash
wget https://raw.githubusercontent.com/YOUR_USERNAME/netbox-documentation/main/docker-compose.yml
wget https://raw.githubusercontent.com/YOUR_USERNAME/netbox-documentation/main/.env.example -O .env
```

### 3. Configure Environment

```bash
# Edit .env file
vim .env

# Required settings:
# - POSTGRES_PASSWORD (strong unique password)
# - SECRET_KEY (generate with: python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
# - SUPERUSER_PASSWORD
# - ALLOWED_HOSTS (your domain)
```

### 4. Start NetBox

```bash
docker-compose up -d

# Watch logs
docker-compose logs -f
```

### 5. Create Admin User

```bash
docker-compose exec netbox python manage.py createsuperuser
```

### 6. Access Web UI

Open http://localhost:8000 (or your configured domain)

## Initial Configuration

### 1. Configure Sites

Navigate to **Organization → Sites → Add**

| Field | Value |
|-------|-------|
| Name | DataCenter Frankfurt |
| Slug | dc-frankfurt |
| Facility | Equinix FR5 |
| ASN | 65001 |

### 2. Configure Device Types

Navigate to **Devices → Device Types → Add**

| Field | Value |
|-------|-------|
| Manufacturer | Cisco |
| Model | ISR 4331 |
| Slug | cisco-isr-4331 |
| Part Number | ISR4331/K9 |
| U Height | 1 |

### 3. Configure Device Roles

Navigate to **Organization → Device Roles → Add**

| Name | Slug | Color |
|------|------|-------|
| Router | router | aa1404 |
| Switch | switch | 007bff |
| Firewall | firewall | d73a49 |
| Server | server | 28a745 |

### 4. Add Prefix

Navigate to **IPAM → Prefixes → Add**

| Field | Value |
|-------|-------|
| Prefix | 10.0.0.0/8 |
| Status | Active |
| Description | Corporate LAN (RFC 1918) |
| Site | DataCenter Frankfurt |

## Importing Data

### Import Devices

```bash
python scripts/import_devices.py --file initial_data/devices.csv --token YOUR_API_TOKEN --dry-run
```

Review the output, then run without `--dry-run`:

```bash
python scripts/import_devices.py --file initial_data/devices.csv --token YOUR_API_TOKEN
```

### Import via CSV

NetBox supports bulk CSV import via the web UI:

1. Navigate to the object list (e.g., Devices)
2. Click **Import**
3. Upload CSV file

## API Setup

### Generate API Token

1. Log in to NetBox web UI
2. Click your profile (top right)
3. Navigate to **API Tokens**
4. Click **Add**
5. Copy the token

### Test API Access

```bash
curl -H "Authorization: Token YOUR_TOKEN" \
     http://localhost:8000/api/dcim/devices/
```

### Enable Token Auth

```bash
# Generate token via API
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "your_password"}' \
  http://localhost:8000/api/api-token/
```

## Configuration Options

### Enable Metrics (Prometheus)

In `.env`:
```
METRICS_ENABLED=True
```

Access metrics at: `http://localhost:8000/api/metrics/`

### Custom Branding

Edit `/opt/netbox/netbox/media/branding/` directory in the container.

### LDAP/Active Directory

Add to `docker-compose.yml` under `netbox` environment:

```yaml
LDAP_SERVER: ldap://ldap.example.com
LDAP_BIND_DN: cn=admin,dc=example,dc=com
LDAP_BIND_PASSWORD: your_password
```

## Backup & Restore

### Backup Database

```bash
docker-compose exec postgres pg_dump -U netbox netbox > netbox_backup_$(date +%Y%m%d).sql
```

### Restore Database

```bash
docker-compose exec -T postgres psql -U netbox netbox < netbox_backup.sql
```

### Backup Media Files

```bash
docker-compose exec netbox tar czf /tmp/media_backup.tar.gz /opt/netbox/netbox/media
docker cp netbox:/tmp/media_backup.tar.gz ./media_backup.tar.gz
```

## Troubleshooting

### "Database is unavailable"

```bash
# Check postgres container
docker-compose logs postgres

# Restart postgres
docker-compose restart postgres
```

### "Connection refused to NetBox"

```bash
# Check netbox container
docker-compose logs netbox

# Restart netbox
docker-compose restart netbox
```

### "Superuser cannot login"

```bash
# Reset admin password
docker-compose exec netbox python manage.py changepassword admin
```

### "Slow performance"

```bash
# Increase worker count in docker-compose.yml
# worker-command: /opt/netbox/venv/bin/python /opt/netbox/netbox/manage.py rqworker
```

## Upgrading

```bash
# Pull latest image
docker-compose pull

# Restart services
docker-compose up -d
```

## Author

**Yasin Kilic** — Network Specialist & Data Center Engineer