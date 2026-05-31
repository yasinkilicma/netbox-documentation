# Rack Layout — DC-Mannheim

This document describes the physical device placement across all racks in DC-Mannheim.
Keep this up to date after every IMAC activity.

> **Source of truth:** NetBox DCIM at http://localhost:8000/dcim/racks/

---

## RACK-A01 — Serverroom EG, Row A, Position 1

| U  | Device          | Type              | Role         | Serial       |
|----|-----------------|-------------------|--------------|--------------|
| 42 | core-router-01  | Cisco ISR 4451    | Router       | FTX1234AAAA  |
| 40 | —               | 2U patch panel    | Cabling      | —            |
| 38 | —               | 2U patch panel    | Cabling      | —            |
| 20 | core-switch-01  | Cisco Cat. 3750   | Core Switch  | FCW1234ABCD  |
| 19 | core-switch-02  | Cisco Cat. 3750   | Core Switch  | FCW1234ABCE  |
| 5  | server-01       | Dell R740 (2U)    | Server       | DLXXXXXX01   |
| 3  | server-02       | Dell R740 (2U)    | Server       | DLXXXXXX02   |
| 1  | —               | 1U blanking panel | —            | —            |

**Rack stats:** 42U total · 12U used · 30U free

---

## RACK-B01 — Serverroom EG, Row B, Position 1

| U  | Device          | Type              | Role         | Serial       |
|----|-----------------|-------------------|--------------|--------------|
| 20 | access-switch-01| HP ProCurve 2510G | Access Switch| SG12345678   |
| 3  | server-03       | HPE DL380 (2U)    | Server       | HPXXXXXX01   |
| 1  | UPS             | APC Smart-UPS 3000| Power        | —            |

**Rack stats:** 42U total · 6U used · 36U free

---

## Cable Management

- **Blue cables** — Production network (VLAN 10/20/30)
- **Red cables** — Management OOB (VLAN 100)
- **Yellow cables** — Server uplinks
- **Green cables** — Inter-switch uplinks (trunk)
- **Grey cables** — Console / serial connections

All patch panel ports labelled with: `<rack>-<panel-row><port>` (e.g. `A01-P1-01`)

---

## IMAC Log

| Date       | Engineer | Action         | Device          | Notes                        |
|------------|----------|----------------|-----------------|------------------------------|
| 2026-05-06 | Y. Kilic | Install        | server-03       | HPE DL380, RACK-B01 U3       |
| 2026-05-06 | Y. Kilic | Cable run      | core-switch-02  | Uplink to router Gi0/1       |
| 2026-05-06 | Y. Kilic | Add            | access-switch-01| HP ProCurve, RACK-B01 U20    |
