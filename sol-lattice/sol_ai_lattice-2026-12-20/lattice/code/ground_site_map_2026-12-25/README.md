# Ground-Site Mapping Scaffold

This folder contains an **offline inventory template and validator** for
one ground-based lab site. No verified physical site inventory was
available when this scaffold was created, so the template deliberately
contains no guessed network, equipment, address, or location details.

The validator reads JSON and prints inventory counts. It does not open
sockets, scan devices, generate network configuration, or contact or
modify infrastructure.

## Use

From this directory:

```powershell
python .\validate_site_inventory.py
```

The default template is structurally valid but incomplete: every site
domain is `unknown`. A structurally valid incomplete inventory exits
successfully while reporting `incomplete`; this is not a readiness or
deployment approval. Invalid fields or unsupported claims return a
nonzero exit code.

To check a separately prepared inventory:

```powershell
python .\validate_site_inventory.py --input .\my-site-inventory.json
```

Do not put real addresses, personal names, credentials, private keys,
SIM/device identifiers, or other sensitive site details in this
repository or its shareable files. Use non-sensitive evidence references
and an approved local process for any real site records.

## Domains inventoried

The template asks for evidence status for backhaul, edge gateway and
firewall, Wi-Fi, wired LAN, VLAN boundaries, Lattice devices, power,
backup power, physical access, and failure response.

Each domain is `unknown`, `planned`, or `observed`. `planned` and
`observed` require a nonempty evidence reference. Even a fully populated
map is only `complete_for_review`; it never means the site is approved,
deployed, safe, or ready to connect.

For non-site-specific outage and recovery evidence questions, see the
[ground-site failure evidence matrix](GROUND_SITE_FAILURE_EVIDENCE_MATRIX_2026-12-25.md).
It is an unpopulated worksheet; the `failure_response` inventory status
remains `unknown` until approved, site-specific evidence is reviewed.

## Test

```powershell
python -m unittest test_validate_site_inventory -v
```

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 5 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [GROUND_SITE_FAILURE_EVIDENCE_MATRIX_2026-12-25.md](GROUND_SITE_FAILURE_EVIDENCE_MATRIX_2026-12-25.md)
- [README.md](README.md)
- [site_inventory.template.json](site_inventory.template.json)
- [test_validate_site_inventory.py](test_validate_site_inventory.py)
- [validate_site_inventory.py](validate_site_inventory.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
