# IP Addressing Scheme

## Overview

IP address allocation follows RFC 1918 for internal networks, with public address space assigned to DMZ services.

## Address Space Allocation

### RFC 1918 Private Space (10.0.0.0/8)

```
10.0.0.0/8  - Corporate LAN
├── 10.0.0.0/24   - Infrastructure (gateways, DNS, etc)
├── 10.0.1.0/24   - DATA VLAN 10
├── 10.0.2.0/24   - VOICE VLAN 20
├── 10.0.3.0/24   - WIFI VLAN 30
├── 10.0.4.0/24   - IOT VLAN 40
├── 10.0.5.0/24   - Reserved
├── 10.0.10.0/24  - SERVER VLAN 50
├── 10.0.50.0/24  - Reserved for future use
├── 10.0.99.0/24  - MANAGEMENT VLAN 99
├── 10.0.100.0/24 - DMZ (public services)
├── 10.0.200.0/24 - Reserved for future use
└── 10.255.255.0/24 - Loopback/Point-to-point links
```

### VPN Pool (172.16.0.0/12)

```
172.16.0.0/12 - VPN Client Pool
├── 172.16.0.0/24 - WireGuard (10.0.0.x/24 clients)
└── 172.17.0.0/24 - OpenVPN (10.8.0.x/24 clients)
```

### Point-to-Point Links (192.168.100.0/24)

```
192.168.100.0/24 - Point-to-Point Links
├── 192.168.100.0/30 - Core-Dist-1 uplink
├── 192.168.100.4/30 - Core-Dist-2 uplink
├── 192.168.100.8/30 - Core-FW-1 uplink
└── 192.168.100.12/30 - Core-FW-2 uplink
```

### DMZ (192.168.100.0/24 - Public Services)

```
192.168.100.0/24 - DMZ Public Services
├── 192.168.100.1/24 - Firewall interface (gateway)
├── 192.168.100.10/24 - Web Server 1 (NAT from 203.0.113.10)
├── 192.168.100.11/24 - Web Server 2 (NAT from 203.0.113.11)
├── 192.168.100.20/24 - Mail Gateway (NAT from 203.0.113.20)
└── 192.168.100.30/24 - Reverse Proxy (NAT from 203.0.113.30)
```

## Static Allocation Table

### Infrastructure Services

| IP | Hostname | Description | Notes |
|----|----------|-------------|-------|
| 10.0.0.1 | gw-core | Core Router | Default gateway |
| 10.0.0.2 | dns-primary | Primary DNS | Internal |
| 10.0.0.3 | dns-secondary | Secondary DNS | Internal |
| 10.0.0.10 | ntp-server | NTP Server | Internal |
| 10.0.0.11 | syslog-server | Syslog Server | Internal |
| 10.0.0.12 | netbox | NetBox | DCIM/IPAM |
| 10.0.0.13 | prometheus | Prometheus | Monitoring |
| 10.0.0.14 | grafana | Grafana | Dashboards |
| 10.0.0.15 | zabbix | Zabbix | Monitoring |

### Management Network (10.0.99.0/24)

| IP | Hostname | Description |
|----|----------|-------------|
| 10.0.99.1 | mgmt-sw-01 | Management Switch |
| 10.0.99.10 | core-rtr-01-mgmt | Core Router 1 |
| 10.0.99.11 | core-rtr-02-mgmt | Core Router 2 |
| 10.0.99.20 | dist-sw-01-mgmt | Distribution Switch 1 |
| 10.0.99.21 | dist-sw-02-mgmt | Distribution Switch 2 |
| 10.0.99.30 | fw-edge-01-mgmt | Firewall 1 |
| 10.0.99.31 | fw-edge-02-mgmt | Firewall 2 |

### Loopback Addresses

| IP | Hostname | Description |
|----|----------|-------------|
| 10.255.255.1 | core-rtr-01-lo | Core Router 1 Loopback |
| 10.255.255.2 | core-rtr-02-lo | Core Router 2 Loopback |
| 10.255.255.3 | fw-edge-01-lo | Firewall 1 Loopback |
| 10.255.255.4 | fw-edge-02-lo | Firewall 2 Loopback |

## DHCP Scopes

| Scope | Network | Range | Gateway | DNS |
|-------|---------|-------|---------|-----|
| DATA | 10.0.1.0/24 | .100-.250 | 10.0.1.1 | 10.0.0.2, 10.0.0.3 |
| VOICE | 10.0.2.0/24 | .100-.200 | 10.0.2.1 | 10.0.0.2, 10.0.0.3 |
| WIFI | 10.0.3.0/24 | .100-.250 | 10.0.3.1 | 10.0.0.2, 10.0.0.3 |

## Reserved/Unavailable

- `.0` - Network address
- `.1` - Gateway (reserved in each subnet)
- `.2-.9` - Infrastructure services
- `.10-.99` - Static assignments
- `.100-.250` - DHCP pool
- `.251-.254` - DHCP reservations
- `.255` - Broadcast address