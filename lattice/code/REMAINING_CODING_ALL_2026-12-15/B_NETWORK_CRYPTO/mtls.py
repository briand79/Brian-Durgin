import os
import re
import ssl
import time

from persist import atomic_write_json, read_json_with_recovery
from sol_core import USER_SUPPLY, LatticeError, require_addressable

FINGERPRINT = re.compile(r"^[0-9a-f]{64}$")
SERIAL = re.compile(r"^[0-9A-Fa-f]{8,40}$")


class MtlsError(LatticeError):
    pass


def require_fingerprint(value, label):
    if not isinstance(value, str) or FINGERPRINT.fullmatch(value.lower()) is None:
        raise MtlsError(label + " must be a SHA-256 fingerprint in hex")
    return value.lower()


class EnrolmentRegistry:
    def __init__(self, path):
        self.path = path
        value, recovered = read_json_with_recovery(path, {"requests": {}, "certificates": {}, "revoked": {}})
        self.state = value if isinstance(value, dict) else {"requests": {}, "certificates": {}, "revoked": {}}
        for key in ("requests", "certificates", "revoked"):
            if not isinstance(self.state.get(key), dict):
                self.state[key] = {}
        self.recovered_from_backup = recovered

    def _persist(self):
        atomic_write_json(self.path, self.state)

    def enrol_request(self, act, csr_fingerprint, public_key_fingerprint):
        require_addressable(act)
        record = {
            "act": act,
            "csr_fingerprint": require_fingerprint(csr_fingerprint, "CSR fingerprint"),
            "public_key_fingerprint": require_fingerprint(public_key_fingerprint, "public key fingerprint"),
            "status": "pending",
            "key_source": USER_SUPPLY,
            "requested_ms": int(time.time() * 1000),
        }
        self.state["requests"][str(act)] = record
        self._persist()
        return dict(record)

    def approve_request(self, act, approvals):
        require_addressable(act)
        record = self.state["requests"].get(str(act))
        if record is None:
            raise MtlsError("no enrolment request for act")
        distinct = set(approvals)
        for approver in distinct:
            require_addressable(approver)
        if len(distinct) < 3:
            raise MtlsError("enrolment approval needs at least 3 distinct approvers")
        record["status"] = "approved"
        record["approvals"] = sorted(distinct)
        self._persist()
        return dict(record)

    def issue_certificate(self, act):
        require_addressable(act)
        raise MtlsError("certificate issuing refused, CA key and certificate are USER_SUPPLY on Brian hardware")

    def record_issued_certificate(self, act, serial, certificate_fingerprint, not_after_ms):
        require_addressable(act)
        record = self.state["requests"].get(str(act))
        if record is None or record.get("status") != "approved":
            raise MtlsError("certificate can only be recorded after approved enrolment")
        if not isinstance(serial, str) or SERIAL.fullmatch(serial) is None:
            raise MtlsError("serial must be hex")
        if isinstance(not_after_ms, bool) or not isinstance(not_after_ms, int) or not_after_ms <= 0:
            raise MtlsError("expiry must be whole milliseconds")
        certificate = {
            "act": act,
            "serial": serial.upper(),
            "certificate_fingerprint": require_fingerprint(certificate_fingerprint, "certificate fingerprint"),
            "not_after_ms": not_after_ms,
            "source": USER_SUPPLY,
        }
        self.state["certificates"][serial.upper()] = certificate
        record["status"] = "enrolled"
        self._persist()
        return dict(certificate)

    def revoke(self, serial, reason, approvals):
        if not isinstance(serial, str) or serial.upper() not in self.state["certificates"]:
            raise MtlsError("unknown certificate serial")
        if not isinstance(reason, str) or not reason.strip():
            raise MtlsError("revocation reason required")
        distinct = set(approvals)
        for approver in distinct:
            require_addressable(approver)
        if len(distinct) < 3:
            raise MtlsError("revocation needs at least 3 distinct approvers")
        entry = {"serial": serial.upper(), "reason": reason.strip(), "revoked_ms": int(time.time() * 1000), "approvals": sorted(distinct)}
        self.state["revoked"][serial.upper()] = entry
        self._persist()
        return dict(entry)

    def is_revoked(self, serial):
        return isinstance(serial, str) and serial.upper() in self.state["revoked"]

    def verify_peer(self, serial, act, now_ms=None):
        require_addressable(act)
        now = int(time.time() * 1000) if now_ms is None else now_ms
        if not isinstance(serial, str):
            raise MtlsError("peer serial required")
        certificate = self.state["certificates"].get(serial.upper())
        if certificate is None:
            raise MtlsError("peer certificate is not enrolled")
        if certificate["act"] != act:
            raise MtlsError("peer certificate act mismatch")
        if self.is_revoked(serial):
            raise MtlsError("peer certificate is revoked")
        if now > certificate["not_after_ms"]:
            raise MtlsError("peer certificate is expired")
        return True

    def revocation_list_text(self):
        lines = ["SOL Lattice revocation list, configuration record only, CA signature USER_SUPPLY"]
        for serial in sorted(self.state["revoked"]):
            entry = self.state["revoked"][serial]
            lines.append(serial + " " + str(entry["revoked_ms"]) + " " + entry["reason"])
        return "\n".join(lines) + "\n"


def openssl_config_text(act):
    require_addressable(act)
    lines = [
        "distinguished_name = dn",
        "req_extensions = ext",
        "prompt = no",
        "[dn]",
        "CN = sol-act-" + str(act),
        "O = Plane Omega Prime",
        "[ext]",
        "subjectAltName = URI:urn:sol-lattice:act:" + str(act),
        "keyUsage = digitalSignature",
        "extendedKeyUsage = clientAuth,serverAuth",
    ]
    return "\n".join(lines) + "\n"


def build_mtls_context(certificate_path=USER_SUPPLY, key_path=USER_SUPPLY, ca_path=USER_SUPPLY, server_side=False):
    for label, path in (("certificate", certificate_path), ("key", key_path), ("CA", ca_path)):
        if path == USER_SUPPLY or not isinstance(path, str) or not os.path.isfile(path):
            raise MtlsError(label + " is USER_SUPPLY and not present, mTLS context refused")
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER if server_side else ssl.PROTOCOL_TLS_CLIENT)
    context.minimum_version = ssl.TLSVersion.TLSv1_3
    context.load_cert_chain(certificate_path, key_path)
    context.load_verify_locations(cafile=ca_path)
    context.verify_mode = ssl.CERT_REQUIRED
    if server_side:
        context.verify_flags = ssl.VERIFY_X509_STRICT
    return context
