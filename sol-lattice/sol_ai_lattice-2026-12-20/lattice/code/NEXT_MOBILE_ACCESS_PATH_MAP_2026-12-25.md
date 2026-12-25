# Next Networking Map: Phone-to-Lattice Read-Only Path

**Status: proposed mapping work only.** This is the next bounded mapping
to do after the mobile and network-family coverage inventories. It is
not an implementation plan, approved connection, or claim that a phone
can connect today.

## Why map this path next

The existing network documents describe a paper VLAN/VPN model and
explicitly deny default internet egress. They do not establish an
Android/iOS client, a mobile-access gateway, or a phone connection over
Wi-Fi or cellular.

Mapping one authorized phone's read-only status path is a concrete way
to resolve that gap before considering wider network integrations. It
avoids assuming that a general-purpose network plan automatically
supports mobile devices or every carrier.

## Proposed scope

Map one phone owned by an authorized user, connecting over either local
Wi-Fi or public cellular data, to a user-controlled gateway and a
read-only view of explicitly approved Lattice health and simulation
status.

The phone is not a control node. The proposed path does not include
commands, access to critical VLANs, remote actuation, carrier
infrastructure, SMS/voice control, SIM/eSIM changes, or access to
arbitrary internal systems.

## Path to map

| Hop | Intended role | Questions the mapping must answer |
| --- | --- | --- |
| Phone and client | Display consented status; enrollment and revocation are visible to the user. | Which operating systems and versions are in scope? Is the initial view a browser or a native app? What status fields are actually needed? |
| Access network | Wi-Fi or cellular provides transport only and is treated as untrusted. | Which user-owned Wi-Fi test network is available? Which carrier/data conditions can be tested? What happens with carrier NAT, blocked transport, roaming, captive portals, and IPv4/IPv6 changes? |
| User-controlled gateway | Terminates an approved encrypted client connection and enforces a separately reviewed boundary. | Who operates it? Where is it hosted? What routes and services are explicitly allowed? Can it expose a read-only service without forwarding into critical VLANs? |
| Read-only status service | Returns only the approved status view and refuses all control operations. | What is the authoritative status source? How are freshness, errors, revocation, and audit records represented without collecting unnecessary personal data? |
| Lattice network | Remains default-deny; no policy or equipment state depends on the phone. | Which paper/simulation service can be safely represented? How will denial of other subnets and services be demonstrated? |

This path is a conceptual target, not a selection of a VPN product,
address, port, subnet, or deployment location. Those choices require
separate owner approval and engineering review.

## Required mapping outputs

1. A one-page context and trust-boundary diagram labeling every hop as
   **existing**, **paper-only**, **proposed**, or **not available**.
2. A route/service table showing the single allowed read-only data path
   and explicitly denied destinations. Do not invent routes to fill gaps.
3. A user and data-flow table covering consent, minimal status fields,
   identity enrollment, revocation, logs, retention, and support owner.
4. A failure table for lost signal, blocked transport, gateway outage,
   expired/revoked access, roaming, and phone sleep/wake. Each failure
   must preserve default-deny behavior and leave system state unchanged.
   The [phone access-path failure and acceptance matrix](PHONE_ACCESS_PATH_FAILURE_TEST_MATRIX_2026-12-25.md)
   records proposed cases; none have been executed.
5. Test evidence that distinguishes simulation, authorized lab tests,
   and actual deployment observations. A planning matrix is not test
   evidence.

## Decisions and evidence needed

- Identify the first use case and the exact status information the user
  wants on a phone.
- Name the phone platforms and user-owned lab network for testing.
- Identify who owns and operates the gateway and the Lattice endpoint.
- Define the access policy, enrollment/revocation method, and permitted
  data before choosing a transport or implementation.
- Obtain qualified review of the trust boundary and verify that no
  route to command, intervention, or other protected functions exists.
- Test authorized phones on Wi-Fi first. Test cellular only after a
  user-controlled gateway and egress path have been explicitly approved.
- Record results as paper/simulation, lab-tested, or deployed; do not
  label a generated plan as operational support.

## Completion criteria for the mapping

The map is complete when each hop has a named owner and evidence status,
the allowed data path and denied paths are explicit, open decisions are
recorded rather than guessed, and a reviewer can determine what would
need approval before any implementation or live connection.

Until then, phone-to-Lattice connectivity remains **not implemented and
not verified**. No phone, carrier network, or live infrastructure is
to be accessed as part of this mapping work.
