"""Offline structural validator for a ground-site inventory."""

import argparse
import json
import pathlib
import sys


HERE = pathlib.Path(__file__).resolve().parent
TEMPLATE = HERE / "site_inventory.template.json"
TOP_LEVEL_FIELDS = {
    "schema_version",
    "site_alias",
    "authorization",
    "live_configuration_applied",
    "domains",
}
DOMAIN_NAMES = (
    "internet_backhaul",
    "edge_gateway_firewall",
    "wifi",
    "wired_lan",
    "vlan_boundaries",
    "lattice_devices",
    "power",
    "backup_power",
    "physical_access",
    "failure_response",
)
DOMAIN_STATUSES = {"unknown", "planned", "observed"}


def _check_exact_fields(value, expected, label, errors):
    if not isinstance(value, dict):
        errors.append(label + " must be an object")
        return False
    missing = expected - value.keys()
    extra = value.keys() - expected
    for field in sorted(missing):
        errors.append(label + " is missing field " + field)
    for field in sorted(extra):
        errors.append(label + " contains unsupported field " + field)
    return not missing and not extra


def audit_inventory(data):
    """Return structural errors and a conservative completeness summary."""
    errors = []
    if not _check_exact_fields(data, TOP_LEVEL_FIELDS, "inventory", errors):
        return {
            "errors": errors,
            "mapping_status": "invalid",
            "complete_for_review": False,
            "deployment_ready": False,
            "live_configuration_applied": False,
            "domain_counts": {},
        }

    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        errors.append("schema_version must be integer 1")
    alias = data["site_alias"]
    if alias is not None and (
        not isinstance(alias, str) or not alias.strip() or len(alias) > 64
    ):
        errors.append("site_alias must be null or a nonempty label of at most 64 characters")

    authorization_ok = _check_exact_fields(
        data["authorization"],
        {"confirmed", "evidence_ref"},
        "authorization",
        errors,
    )
    authorized = False
    if authorization_ok:
        confirmed = data["authorization"]["confirmed"]
        evidence_ref = data["authorization"]["evidence_ref"]
        if type(confirmed) is not bool:
            errors.append("authorization.confirmed must be boolean")
        elif confirmed:
            if not isinstance(evidence_ref, str) or not evidence_ref.strip():
                errors.append("confirmed authorization requires an evidence_ref")
            else:
                authorized = True
        elif evidence_ref is not None and (
            not isinstance(evidence_ref, str) or not evidence_ref.strip()
        ):
            errors.append("authorization.evidence_ref must be null or a nonempty string")

    if type(data["live_configuration_applied"]) is not bool:
        errors.append("live_configuration_applied must be boolean")
    elif data["live_configuration_applied"]:
        errors.append("this offline inventory validator cannot record or approve live changes")

    domains_ok = _check_exact_fields(
        data["domains"], set(DOMAIN_NAMES), "domains", errors
    )
    counts = {"unknown": 0, "planned": 0, "observed": 0}
    if domains_ok:
        for name in DOMAIN_NAMES:
            label = "domains." + name
            domain = data["domains"][name]
            if not _check_exact_fields(
                domain, {"status", "evidence_refs"}, label, errors
            ):
                continue
            status = domain["status"]
            refs = domain["evidence_refs"]
            if not isinstance(status, str) or status not in DOMAIN_STATUSES:
                errors.append(label + ".status must be unknown, planned, or observed")
                continue
            counts[status] += 1
            if not isinstance(refs, list) or any(
                not isinstance(ref, str) or not ref.strip() for ref in refs
            ):
                errors.append(label + ".evidence_refs must be a list of nonempty strings")
            elif status != "unknown" and not refs:
                errors.append(label + " needs evidence_refs when status is not unknown")
            elif len(refs) != len(set(refs)):
                errors.append(label + ".evidence_refs must not contain duplicates")

    complete = (
        not errors
        and domains_ok
        and sum(counts.values()) == len(DOMAIN_NAMES)
        and counts["unknown"] == 0
        and alias is not None
        and bool(str(alias).strip())
        and authorized
    )
    return {
        "errors": errors,
        "mapping_status": "invalid" if errors else (
            "complete_for_review" if complete else "incomplete"
        ),
        "complete_for_review": complete,
        "deployment_ready": False,
        "live_configuration_applied": False,
        "domain_counts": counts,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate a ground-site inventory offline; no network actions are performed."
    )
    parser.add_argument(
        "--input",
        default=str(TEMPLATE),
        help="JSON inventory path (defaults to the blank template)",
    )
    args = parser.parse_args(argv)
    try:
        with pathlib.Path(args.input).open(encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, json.JSONDecodeError) as error:
        print("Could not read inventory: " + str(error), file=sys.stderr)
        return 2

    report = audit_inventory(data)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
