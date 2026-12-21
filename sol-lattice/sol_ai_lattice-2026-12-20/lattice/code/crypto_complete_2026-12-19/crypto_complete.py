
import hashlib
import hmac
import secrets
import struct
import time

USER_SUPPLY = "USER_SUPPLY"
ML_DSA_87_PUBLIC_KEY_BYTES = 2592
ML_DSA_87_SIGNATURE_BYTES = 4627
ML_KEM_1024_PUBLIC_KEY_BYTES = 1568
ML_KEM_1024_CIPHERTEXT_BYTES = 1568
ML_KEM_1024_SHARED_SECRET_BYTES = 32
AES_256_KEY_BYTES = 32
AES_GCM_NONCE_BYTES = 12
AES_GCM_TAG_BYTES = 16
SEED_BYTES = 32

def shake256(data, length):
    return hashlib.shake_256(data).digest(length)

def sha3_512(data):
    return hashlib.sha3_512(data).digest()

def kmac256(key, data, length, customization):
    encoded = struct.pack(">I", len(customization)) + customization + struct.pack(">I", len(key)) + key + data + struct.pack(">I", length * 8)
    return shake256(b"KMAC256" + encoded, length)

def hkdf_sha384(ikm, salt, info, length):
    if not salt:
        salt = bytes(48)
    prk = hmac.new(salt, ikm, hashlib.sha384).digest()
    output = b""
    block = b""
    counter = 1
    while len(output) < length:
        block = hmac.new(prk, block + info + bytes([counter]), hashlib.sha384).digest()
        output += block
        counter += 1
    return output[:length]

class HashDrbg:
    def __init__(self, entropy, nonce, personalization):
        if len(entropy) < 32:
            raise ValueError("entropy")
        seed_material = entropy + nonce + personalization
        self.v = int.from_bytes(sha3_512(b"\x01" + seed_material), "big")
        self.c = int.from_bytes(sha3_512(b"\x00" + self.v.to_bytes(64, "big")), "big")
        self.reseed_counter = 1
    def generate(self, length, additional=b""):
        if self.reseed_counter > 1000000:
            raise ValueError("reseed")
        if additional:
            self.v = (self.v + int.from_bytes(sha3_512(b"\x02" + self.v.to_bytes(64, "big") + additional), "big")) % (1 << 512)
        output = b""
        value = self.v
        while len(output) < length:
            output += sha3_512(value.to_bytes(64, "big"))
            value = (value + 1) % (1 << 512)
        self.v = (self.v + self.c + self.reseed_counter) % (1 << 512)
        self.reseed_counter += 1
        return output[:length]

def constant_time_equal(left, right):
    return hmac.compare_digest(left, right)

class SimulationKem:
    def __init__(self, seed):
        if len(seed) != SEED_BYTES:
            raise ValueError("seed")
        self.public_key = shake256(b"Q9-SIM-KEM-PUBLIC" + seed, ML_KEM_1024_PUBLIC_KEY_BYTES)
        self._seed = bytearray(seed)
    def encapsulate(self, randomness):
        if len(randomness) != 32:
            raise ValueError("randomness")
        shared = shake256(b"Q9-SIM-KEM-SHARED" + self.public_key + randomness, 32)
        ciphertext = shake256(b"Q9-SIM-KEM-CIPHER" + shared + randomness, ML_KEM_1024_CIPHERTEXT_BYTES)
        return ciphertext, shared
    def decapsulate(self, ciphertext, randomness):
        expected, shared = self.encapsulate(randomness)
        if constant_time_equal(ciphertext, expected):
            return shared
        return shake256(b"Q9-SIM-KEM-REJECT" + bytes(self._seed) + ciphertext, 32)
    def zeroize(self):
        for index in range(len(self._seed)):
            self._seed[index] = 0

def certificate_body(act, public_key, issuer, not_before, not_after, serial):
    if not 1 <= act <= 255:
        raise ValueError("act")
    if len(public_key) != ML_DSA_87_PUBLIC_KEY_BYTES:
        raise ValueError("public_key")
    if not_before >= not_after:
        raise ValueError("validity")
    return struct.pack(">BQQQ", act, serial, not_before, not_after) + issuer.encode() + b"\x00" + hashlib.sha3_256(public_key).digest()

def verify_certificate(body, signature, verifier):
    if len(signature) != ML_DSA_87_SIGNATURE_BYTES:
        return False
    return bool(verifier(body, signature))

class RevocationList:
    def __init__(self):
        self.revoked = set()
        self.epoch = 0
    def revoke(self, serial, quorum, test_passed):
        if quorum < 7 or not test_passed:
            return False
        self.revoked.add(serial)
        self.epoch += 1
        return True
    def is_revoked(self, serial):
        return serial in self.revoked

class KeyRotation:
    def __init__(self, current_serial, created_at, lifetime_seconds):
        self.current_serial = current_serial
        self.created_at = created_at
        self.lifetime_seconds = lifetime_seconds
        self.pending_serial = None
    def due(self, now):
        return now >= self.created_at + self.lifetime_seconds
    def propose(self, new_serial, quorum, test_passed):
        if quorum < 7 or not test_passed or new_serial == self.current_serial:
            return False
        self.pending_serial = new_serial
        return True
    def activate(self, now):
        if self.pending_serial is None:
            return False
        self.current_serial = self.pending_serial
        self.pending_serial = None
        self.created_at = now
        return True

def secure_boot_measure(firmware, expected_digest):
    return constant_time_equal(sha3_512(firmware), expected_digest)

def zeroize(buffer):
    for index in range(len(buffer)):
        buffer[index] = 0
    return all(value == 0 for value in buffer)

def session_keys(shared_secret, transcript):
    return hkdf_sha384(shared_secret, sha3_512(transcript)[:48], b"SOL-LATTICE-AES-256-GCM", 64)

def replay_window_accept(seen, sequence, window=1024):
    if sequence in seen:
        return False
    if seen and sequence < max(seen) - window:
        return False
    seen.add(sequence)
    return True
