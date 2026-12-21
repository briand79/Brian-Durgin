import ipaddress
import re
from pathlib import Path

DOMAINS = frozenset(["SYS", "NET", "CRY", "Q9", "LAW", "OS", "BRD", "ENG"])
STRIDE_CATEGORIES = frozenset([
    "Spoofing",
    "Tampering",
    "Repudiation",
    "Information disclosure",
    "Denial of service",
    "Elevation of privilege",
])
EXPECTED_INTERFACES = frozenset("IF-%02d" % number for number in range(1, 11))
EXPECTED_LAWS = frozenset("Law %d" % number for number in range(0, 9))
EXPECTED_REFUSED = frozenset("RA-%02d" % number for number in range(1, 17))
WIREGUARD_SUPERNET = ipaddress.ip_network("10.255.0.0/16")
REQUIREMENT_PATTERN = re.compile(r"REQ-(?:SYS|NET|CRY|Q9|LAW|OS|BRD|ENG)-\d{3}")
REQUIREMENT_ID_PATTERN = re.compile(r"^REQ-(SYS|NET|CRY|Q9|LAW|OS|BRD|ENG)-(\d{3})$")


def read_tables(path):
    tables = []
    headers = None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            headers = None
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if all(set(cell) <= set("-: ") and cell for cell in cells):
            continue
        if headers is None:
            headers = cells
            tables.append((headers, []))
            continue
        if len(cells) != len(headers):
            raise ValueError("Malformed table row in %s: %s" % (path, stripped))
        tables[-1][1].append(dict(zip(headers, cells)))
    return tables


def find_table(tables, required_headers, label, errors):
    for headers, rows in tables:
        if all(header in headers for header in required_headers):
            return rows
    errors.append("Missing table: %s" % label)
    return []


def requirement_refs(text):
    return set(REQUIREMENT_PATTERN.findall(text or ""))


def parse_int(value, label, errors):
    try:
        return int(value)
    except (TypeError, ValueError):
        errors.append("Not an integer for %s: %r" % (label, value))
        return None


def check_score(row, factors, product_field, low, high, label, errors):
    values = [parse_int(row.get(field), label + " " + field, errors) for field in factors]
    product = parse_int(row.get(product_field), label + " " + product_field, errors)
    if None in values or product is None:
        return None
    for field, value in zip(factors, values):
        if value < low or value > high:
            errors.append("%s %s out of range %d to %d: %d" % (label, field, low, high, value))
    expected = 1
    for value in values:
        expected *= value
    if product != expected:
        errors.append("%s %s is %d, expected %d" % (label, product_field, product, expected))
    return product


def validate(assurance_dir):
    base = Path(assurance_dir)
    errors = []
    threat_tables = read_tables(base / "01_THREAT_MODEL.md")
    fmea_tables = read_tables(base / "02_FMEA.md")
    trace_tables = read_tables(base / "03_TRACEABILITY_MATRIX.md")
    risk_tables = read_tables(base / "04_RISK_REGISTER.md")
    stride_rows = find_table(threat_tables, ["Interface ID", "STRIDE", "Requirement IDs"], "STRIDE", errors)
    law_rows = find_table(threat_tables, ["Law", "Abuse case", "Requirement IDs"], "Eight Laws abuse cases", errors)
    refused_rows = find_table(threat_tables, ["Refused ID", "Decision", "Requirement IDs"], "refused actions", errors)
    wireguard_rows = find_table(threat_tables, ["Allocation ID", "CIDR", "State"], "WireGuard allocation", errors)
    fmea_rows = find_table(fmea_tables, ["FMEA ID", "S", "O", "D", "RPN", "Residual RPN"], "FMEA", errors)
    trace_rows = find_table(trace_tables, ["Requirement ID", "Design element", "Test", "Status"], "traceability", errors)
    risk_rows = find_table(risk_tables, ["Risk ID", "Likelihood", "Impact", "Score", "Residual score"], "risk register", errors)
    requirement_ids = []
    domains_seen = set()
    for row in trace_rows:
        requirement_id = row.get("Requirement ID", "")
        match = REQUIREMENT_ID_PATTERN.match(requirement_id)
        if not match:
            errors.append("Bad requirement id: %r" % requirement_id)
            continue
        domain, number = match.groups()
        requirement_ids.append(requirement_id)
        domains_seen.add(domain)
        if not row.get("Requirement"):
            errors.append("Empty requirement text: %s" % requirement_id)
        if not row.get("Design element", "").startswith("DES-%s-%s" % (domain, number)):
            errors.append("Design element does not match requirement: %s" % requirement_id)
        if not row.get("Test", "").startswith("TST-%s-%s" % (domain, number)):
            errors.append("Test does not match requirement: %s" % requirement_id)
        if not row.get("Verification"):
            errors.append("Empty verification method: %s" % requirement_id)
        status = row.get("Status", "")
        if "Paper" not in status and "Simulation" not in status:
            errors.append("Status is not honest paper or simulation: %s" % requirement_id)
    if len(requirement_ids) != len(set(requirement_ids)):
        errors.append("Duplicate requirement ids in traceability matrix")
    if domains_seen != set(DOMAINS):
        errors.append("Requirement domains %s do not equal %s" % (sorted(domains_seen), sorted(DOMAINS)))
    known = set(requirement_ids)
    referenced = set()
    for rows in (stride_rows, law_rows, refused_rows, wireguard_rows, fmea_rows, risk_rows):
        for row in rows:
            referenced |= requirement_refs(row.get("Requirement IDs", ""))
    unknown = referenced - known
    if unknown:
        errors.append("Unknown requirement references: %s" % sorted(unknown))
    orphans = known - referenced
    if orphans:
        errors.append("Orphan requirements with no threat, FMEA or risk reference: %s" % sorted(orphans))
    interfaces = {}
    for row in stride_rows:
        interfaces.setdefault(row.get("Interface ID", ""), []).append(row.get("STRIDE", ""))
        if not row.get("Threat") or not row.get("Mitigation"):
            errors.append("Empty STRIDE threat or mitigation: %s" % row.get("Interface ID"))
    if set(interfaces) != set(EXPECTED_INTERFACES):
        errors.append("Interfaces %s do not equal %s" % (sorted(interfaces), sorted(EXPECTED_INTERFACES)))
    for interface_id, categories in interfaces.items():
        if set(categories) != set(STRIDE_CATEGORIES) or len(categories) != len(STRIDE_CATEGORIES):
            errors.append("STRIDE incomplete for %s: %s" % (interface_id, sorted(categories)))
    laws = [row.get("Law", "") for row in law_rows]
    if set(laws) != set(EXPECTED_LAWS) or len(laws) != len(EXPECTED_LAWS):
        errors.append("Eight Laws abuse cases incomplete: %s" % sorted(laws))
    for row in law_rows:
        if not row.get("Abuse case") or not row.get("Safeguard"):
            errors.append("Empty abuse case or safeguard: %s" % row.get("Law"))
    refused_ids = [row.get("Refused ID", "") for row in refused_rows]
    if set(refused_ids) != set(EXPECTED_REFUSED) or len(refused_ids) != len(EXPECTED_REFUSED):
        errors.append("Refused actions incomplete: %s" % sorted(refused_ids))
    for row in refused_rows:
        if row.get("Decision") != "REFUSED":
            errors.append("Refused action is not refused: %s" % row.get("Refused ID"))
        if not row.get("Action") or not row.get("Reason"):
            errors.append("Empty refused action or reason: %s" % row.get("Refused ID"))
    networks = []
    for row in wireguard_rows:
        try:
            network = ipaddress.ip_network(row.get("CIDR", ""), strict=True)
        except ValueError:
            errors.append("Bad WireGuard CIDR: %r" % row.get("CIDR"))
            continue
        if not network.subnet_of(WIREGUARD_SUPERNET):
            errors.append("WireGuard allocation outside 10.255.0.0/16: %s" % network)
        if row.get("State") not in ("ALLOCATED", "RESERVED"):
            errors.append("Bad WireGuard allocation state: %s" % row.get("Allocation ID"))
        networks.append((row.get("Allocation ID", ""), network))
    for index, (first_id, first) in enumerate(networks):
        for second_id, second in networks[index + 1:]:
            if first.overlaps(second):
                errors.append("WireGuard overlap: %s %s overlaps %s %s" % (first_id, first, second_id, second))
    fmea_ids = [row.get("FMEA ID", "") for row in fmea_rows]
    if len(fmea_ids) != len(set(fmea_ids)):
        errors.append("Duplicate FMEA ids")
    rpn_values = []
    residual_rpn_values = []
    for row in fmea_rows:
        label = row.get("FMEA ID", "FMEA")
        if not row.get("Failure mode") or not row.get("Effect") or not row.get("Mitigation"):
            errors.append("Empty FMEA failure, effect or mitigation: %s" % label)
        rpn = check_score(row, ["S", "O", "D"], "RPN", 1, 10, label, errors)
        residual = check_score(
            row,
            ["Residual S", "Residual O", "Residual D"],
            "Residual RPN",
            1,
            10,
            label + " residual",
            errors,
        )
        if rpn is not None:
            rpn_values.append(rpn)
        if residual is not None:
            residual_rpn_values.append(residual)
        if rpn is not None and residual is not None and residual > rpn:
            errors.append("Residual RPN exceeds RPN: %s" % label)
    risk_ids = [row.get("Risk ID", "") for row in risk_rows]
    if len(risk_ids) != len(set(risk_ids)):
        errors.append("Duplicate risk ids")
    risk_scores = []
    for row in risk_rows:
        label = row.get("Risk ID", "RISK")
        if not row.get("Risk") or not row.get("Mitigation") or not row.get("Owner"):
            errors.append("Empty risk, mitigation or owner: %s" % label)
        score = check_score(row, ["Likelihood", "Impact"], "Score", 1, 5, label, errors)
        residual = check_score(
            row,
            ["Residual likelihood", "Residual impact"],
            "Residual score",
            1,
            5,
            label + " residual",
            errors,
        )
        if score is not None:
            risk_scores.append(score)
        if score is not None and residual is not None and residual > score:
            errors.append("Residual risk score exceeds score: %s" % label)
    if errors:
        raise ValueError("\n".join(errors))
    return {
        "requirements": len(requirement_ids),
        "domains": len(domains_seen),
        "interfaces": len(interfaces),
        "stride_rows": len(stride_rows),
        "law_abuse_cases": len(law_rows),
        "refused_actions": len(refused_rows),
        "wireguard_allocations": len(wireguard_rows),
        "fmea_rows": len(fmea_rows),
        "max_rpn": max(rpn_values) if rpn_values else 0,
        "max_residual_rpn": max(residual_rpn_values) if residual_rpn_values else 0,
        "risks": len(risk_rows),
        "max_risk_score": max(risk_scores) if risk_scores else 0,
        "orphan_requirements": len(orphans),
    }


if __name__ == "__main__":
    validate(Path(__file__).resolve().parents[2] / "cheat-sheets" / "deep-paper-layer-2026-12-19" / "assurance")
