# Mobile and Network Coverage Map

**Status: planning map only.** This document describes what is in the
networking paper model, what is not built, and a safe proposed scope. It
does not claim that Sol AI Lattice currently connects to cell phones,
carrier networks, or deployed infrastructure.

## What exists today

The December 19 networking material is a paper/simulation design. It
describes six VLANs, private IPv4 and IPv6 addressing, signed envelopes
on UDP 50255, and a WireGuard peer model on UDP 51820. The plan explicitly
has no default route and denies internet egress by default. Its notes say
that real nodes, hardware-born keys, live router/switch configuration,
deployment, and independent review remain undone.

The searched networking documentation and code do not establish an
Android or iOS client, a phone enrollment flow, a mobile-access gateway,
or a working cellular path. A listed protocol or generated peer
configuration is not evidence that a phone can connect.

## Coverage matrix

| Network or device | Current evidence | Gap / boundary |
| --- | --- | --- |
| Android phone | No mobile app or phone enrollment found in the reviewed networking materials. | No supported Android version, client, identity lifecycle, or compatibility test. |
| iPhone / iPad | No mobile app or phone enrollment found in the reviewed networking materials. | No supported iOS version, client, identity lifecycle, or compatibility test. |
| Wi-Fi | VLANs and private addressing are described in the paper network plan. | No live access point, phone onboarding, or end-to-end phone test is established. |
| Public cellular data (4G/LTE/5G) | No cellular route or phone path is established. The current plan denies default internet egress. | A permitted route to a user-controlled gateway, carrier NAT behavior, UDP availability, roaming, captive portals, and reconnect behavior are untested. |
| Private LTE / 5G | No private radio network, SIM/eSIM provisioning, or mobile core integration is documented. | Treat as a separate, owner-operated integration; do not imply carrier access or compatibility. |
| Ethernet / enterprise LAN | VLAN, routing, firewall, and WireGuard behavior are modeled on paper. | No live network deployment or phone-to-gateway operation is established. |
| IoT, industrial, cloud, and other networks | The design discusses network-wide abstractions, not verified adapters for every system. | Each system needs its own owner-approved, bounded adapter and compatibility review. No blanket interoperability claim. |
| Carrier voice, SMS, USSD, and carrier control plane | No integration is documented. | Out of scope for the initial phone-access design; never treat SMS or voice as an authenticated command channel. |

## Proposed first phone use

Start with an optional, read-only status view for a phone owned by an
authorized user. It may show only explicitly approved Lattice health and
simulation status. It must not issue commands, change phone or carrier
settings, enroll a phone silently, or make the phone a critical control
node.

If cellular access is later approved, the phone should initiate an
authenticated encrypted connection to a designated, user-controlled
gateway. The gateway must expose only a separately reviewed read-only
interface. The path must be blocked by default until the gateway,
identity, firewall rules, and mobile-network behavior have been tested.
The existing network plan does not currently define this phone-access
path or its network segment.

Phone connectivity should be optional: loss of signal, roaming,
background-app suspension, battery saving, carrier address changes, or
an unavailable VPN must not alter Lattice policy or create a fallback
control path. Never silently fall back to SMS, open inbound access, or
public exposure of internal services.

## Privacy and account boundaries

- Require clear user consent, visible connection state, and a way to
  revoke the phone's enrollment.
- Collect only the minimum status data needed for the chosen view.
  Do not collect location, contacts, call history, message contents,
  advertising identifiers, or SIM/device identifiers such as IMSI,
  ICCID, or IMEI by default.
- Do not put credentials, private keys, recovery material, or personal
  phone data in this repository or its shareable files. Keep secrets
  user-supplied and outside source control.
- Do not request carrier-account access or change SIM/eSIM, forwarding,
  APN, or other phone settings as part of this design.

## Other network families

“Everything else” should mean a reviewed adapter for a named system,
not automatic access to all networks. Before adding an adapter, document:

1. The network owner, intended use, and data permitted to cross the boundary.
2. The supported link type, addressing, identity, and encrypted transport.
3. The exact routes and services allowed, with default-deny behavior.
4. How enrollment, revocation, logging, outage behavior, and testing work.
5. Whether the adapter is simulation-only, lab-tested, or actually deployed.

Candidate families for later assessment are local Wi-Fi, wired LANs,
user-operated VPNs, private cellular networks, approved cloud services,
and read-only gateways for IoT or industrial systems. Listing a family
here does not indicate implementation, authorization, or support.

## Work remaining before calling phones supported

- Choose the intended phone role and supported platforms.
- Define the user-controlled gateway and the isolated read-only access
  boundary; do not reuse a critical VLAN by assumption.
- Specify enrollment, revocation, consent, privacy, and recovery without
  placing keys in the repository.
- Test authorized phones over Wi-Fi and cellular on a lab network:
  connection, carrier NAT, blocked UDP, roaming, IPv4/IPv6, sleep/wake,
  reconnect, revocation, and denied access.
- Verify that the phone cannot reach control or intervention functions
  and that loss of phone connectivity changes no system state.
- Obtain qualified review and explicitly label results as simulation,
  lab testing, or deployment evidence.

Until those items are complete, phone, cellular, and broad
interoperability support remain **not implemented and not verified**.
