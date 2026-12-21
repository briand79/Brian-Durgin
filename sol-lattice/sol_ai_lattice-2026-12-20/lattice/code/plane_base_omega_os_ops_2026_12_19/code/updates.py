from dataclasses import dataclass, field
import hashlib
import json

@dataclass(frozen=True)
class Manifest:
    version: int
    image_sha256: str
    signer_id: str
    law_version: int
    min_bootloader: int

def manifest_digest(manifest):
    payload = json.dumps(manifest.__dict__, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()

@dataclass
class UpdateManager:
    active_slot: str = "A"
    active_version: int = 1
    anti_rollback_counter: int = 1
    bootloader_version: int = 1
    law_version: int = 1
    revoked_signers: set = field(default_factory=set)
    enrolled_signers: set = field(default_factory=set)
    failed_boots: int = 0
    pending: object = None
    ledger: list = field(default_factory=list)
    def enroll_signer(self, signer_id, quorum_votes):
        if quorum_votes < 7:
            return "held_quorum"
        self.enrolled_signers.add(signer_id)
        return "enrolled"
    def revoke_signer(self, signer_id, quorum_votes):
        if quorum_votes < 7:
            return "held_quorum"
        self.revoked_signers.add(signer_id)
        self.enrolled_signers.discard(signer_id)
        return "revoked"
    def stage(self, manifest, image_bytes, signature_verified, quorum_votes, tests_passed):
        if not signature_verified:
            return "held_signature_not_verified"
        if manifest.signer_id in self.revoked_signers or manifest.signer_id not in self.enrolled_signers:
            return "held_signer_not_enrolled"
        if hashlib.sha256(image_bytes).hexdigest() != manifest.image_sha256:
            return "held_image_hash_mismatch"
        if manifest.version <= self.active_version or manifest.version < self.anti_rollback_counter:
            return "held_anti_rollback"
        if manifest.min_bootloader > self.bootloader_version:
            return "held_bootloader_too_old"
        if manifest.law_version < self.law_version:
            return "held_law_downgrade"
        if quorum_votes < 7 or not tests_passed:
            return "held_quorum_or_tests"
        slot = "B" if self.active_slot == "A" else "A"
        self.pending = (slot, manifest, manifest_digest(manifest))
        self.ledger.append(("staged", slot, manifest.version, manifest_digest(manifest)))
        return "staged_to_" + slot
    def boot_pending(self, health_ok):
        if self.pending is None:
            return "no_pending_update"
        slot, manifest, digest = self.pending
        if not health_ok:
            self.failed_boots += 1
            self.ledger.append(("rollback", self.active_slot, self.active_version, digest))
            self.pending = None
            return "rolled_back_to_" + self.active_slot
        self.active_slot = slot
        self.active_version = manifest.version
        self.anti_rollback_counter = manifest.version
        self.law_version = manifest.law_version
        self.failed_boots = 0
        self.ledger.append(("committed", slot, manifest.version, digest))
        self.pending = None
        return "committed_" + slot

def rollout_ring(node_id, percent):
    if not 0 <= percent <= 100:
        raise ValueError("percent out of range")
    bucket = int(hashlib.sha256(node_id.encode()).hexdigest()[:8], 16) % 100
    return bucket < percent

def promotion_gate(canary_total, canary_failures, health_score):
    if canary_total <= 0:
        return "hold_no_canary"
    if canary_failures / canary_total > 0.01:
        return "halt_failure_rate"
    if health_score < 0.99:
        return "hold_health"
    return "promote_next_ring"
