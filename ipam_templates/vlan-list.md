# VLAN List - Network Documentation

## Data Center Frankfurt

| VLAN ID | Name | Network | Gateway | Description | Notes |
|---------|------|---------|---------|-------------|-------|
| 10 | DATA | 10.0.1.0/24 | 10.0.1.1 | Employee workstations | Default data vlan |
| 20 | VOICE | 10.0.2.0/24 | 10.0.2.1 | VoIP phones | QoS enabled |
| 30 | WIFI | 10.0.3.0/24 | 10.0.3.1 | Guest wireless | Isolated, no internal access |
| 40 | IOT | 10.0.4.0/24 | 10.0.4.1 | IoT devices | Isolated, limited to DMZ only |
| 50 | SERVER | 10.0.10.0/24 | 10.0.10.1 | Physical servers | Direct attached |
| 99 | MGMT | 10.0.99.0/24 | 10.0.99.1 | Network设备 management | OOB access |
| 100 | DMZ | 192.168.100.0/24 | 192.168.100.1 | Public services | Firewall protected |
| 200 | BACKUP | 192.168.200.0/24 | 192.168.200.1 | Backup network | Isolated |

## Voice VLAN Notes

- Layer 3 switch with QoS DSCP marking enabled
- PoE required for IP phones
- Auto-VLAN via CDP/LLDP

## Server VLAN Notes

- Hypervisor hosts (VMware/KVM)
- Direct L2 access to storage (iSCSI)
- Firewall policy restricts access

## Management VLAN Notes

- Out-of-band network (separate switch)
- Console access via SSH/serial
- Monitoring systems have read-only access

## IOT VLAN Notes

- Strict firewall rules (only 80/443 to DMZ)
- No access to internal networks
- DHCP reservations for known devices