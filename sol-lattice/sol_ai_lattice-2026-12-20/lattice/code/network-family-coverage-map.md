# Network Family Coverage Map

**Status: planning inventory.** This is a bounded map of network families
mentioned by or relevant to the Sol AI Lattice paper network plan. It is
not evidence of working connectivity, authorization, deployment, or
compatibility with arbitrary networks.

## Current coverage

The existing networking plan models six private IPv4/IPv6 VLANs, gateway
and firewall behavior, a signed UDP 50255 envelope, and WireGuard peer
configuration. It explicitly has no default route and denies internet
egress by default. The project records that live nodes, hardware-born
keys, network equipment configuration, deployment, and independent
review are still outstanding.

| Network family | Current state in project records | What is not established |
| --- | --- | --- |
| Wired Ethernet and VLAN LAN | Addressing, VLANs, routes, firewall behavior, and some redundancy are paper-modeled. | No live switch/router configuration, deployed nodes, or operational test. |
| Local Wi-Fi | Mentioned as a possible access medium; no configured access point or client path is established. | No phone onboarding, wireless security configuration, coverage test, or Wi-Fi-to-Lattice integration. |
| Public internet | The paper plan has no default route and denies egress by default. | No approved external gateway, public service, public address, or internet-facing deployment. Do not expose internal services. |
| User-operated VPN | WireGuard peer-generation and addressing are represented in paper/simulation material. Keys remain user-supplied. | No deployed hub, enrolled real peers, verified phone client, or tested mobile path. Generated configuration is not a running VPN. |
| Public cellular: 4G/LTE/5G | No working phone or cellular route is documented. | No carrier path, mobile client, NAT/traversal test, roaming test, or approved internet egress. |
| Private LTE/5G | No private radio access network, core, or SIM/eSIM process is documented. | Requires a separately authorized owner, equipment, spectrum/regulatory review, security boundary, and end-to-end testing. |
| Cloud-hosted services | No service-specific cloud connector or deployed cloud endpoint is established by the network plan. | Each service needs an owner-approved data scope, identity model, outbound path, and revocation and outage handling. |
| IoT and industrial networks | No verified protocol adapters or production integrations are established. | Any later integration needs the system owner's approval and a separately tested, default-deny boundary. No control of equipment is implied. |
| Satellite, radio, or other constrained backhaul | No link budget, device, service, or transport is specified. | Availability, latency, throughput, cost, privacy, and regulatory constraints are unknown; evaluate only for a named use case. |
| Bluetooth, NFC, and USB peripherals | No role as a Lattice network transport is established. | Treat these as separate local-device integrations, not as evidence of internet or carrier connectivity. |
| Offline / disconnected operation | Simulators and paper procedures exist. | No complete, field-validated offline service or synchronization guarantee is established. |

## Adapter boundary for future work

Treat each external network as a named adapter with an explicit owner and
purpose. Before implementing one, document:

- The system owner, use case, data allowed across the boundary, and
  whether the connection is read-only.
- The access path and required routes/services; default deny remains in
  place until these are approved.
- How a user or device is enrolled and revoked, how access is logged, and
  how outages fail safely.
- Privacy limits, retention, support responsibilities, and any legal or
  operational approvals that apply.
- Tests and evidence, labeled clearly as paper/simulation, lab-tested,
  or deployed. A design sketch or generated configuration is not a test.

The adapter must not silently add an internet default route, bridge
security zones, bypass an owner's network controls, or turn monitoring
data into remote commands. Never assume a phone, cloud service, carrier,
or device is authorized just because it is reachable.

## Suggested order of assessment

1. Define one user-owned lab network and a read-only status use case.
2. Resolve a user-controlled gateway and the isolated access boundary
   without reusing a critical VLAN by assumption.
3. Validate Wi-Fi and wired LAN access in that lab before assessing
   cellular or cloud paths.
4. Test failure and revocation behavior; confirm that disconnecting an
   adapter does not change policy or actuate equipment.
5. Assess private cellular, cloud, IoT/industrial, or constrained
   backhaul only when a specific owner and use case are identified.
6. Record independent review and deployment evidence before claiming
   support.

This sequence is a planning recommendation, not authorization to connect
to a network or modify infrastructure. All network families other than
the paper model remain **not implemented or not verified** unless
separate evidence says otherwise.
