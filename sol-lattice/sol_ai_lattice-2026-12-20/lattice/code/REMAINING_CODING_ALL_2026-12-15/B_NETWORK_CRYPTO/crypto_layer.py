import ctypes
import ctypes.util
import os
import sys
from dataclasses import dataclass

from sol_core import USER_SUPPLY, LatticeError

ML_DSA_87_PUBLIC_KEY_BYTES = 2592
ML_DSA_87_SECRET_KEY_BYTES = 4896
ML_DSA_87_SIGNATURE_BYTES = 4627
AES_256_KEY_BYTES = 32
AES_GCM_NONCE_BYTES = 12
AES_GCM_TAG_BYTES = 16
SEED_BYTES = 32
KAT_KEY = bytes(32)
KAT_NONCE = bytes(12)
KAT_PLAINTEXT = bytes(16)
KAT_CIPHERTEXT_HEX = "cea7403d4d606b6e074ec5d3baf39d18"
KAT_TAG_HEX = "d0d1c8a799996bf0265b98b5d48ab919"


class CryptoRefused(LatticeError):
    pass


@dataclass(frozen=True)
class BackendReport:
    openssl_version: str
    aes_256_gcm_available: bool
    ml_dsa_87_available: bool
    liboqs_available: bool
    detail: str


@dataclass(frozen=True)
class EnrolledKey:
    algorithm: str
    source: str = USER_SUPPLY
    public_key: bytes = b""
    hardware_attestation: str = ""

    def hardware_ready(self):
        if self.source != "HARDWARE":
            return False
        if not self.hardware_attestation:
            return False
        if self.algorithm == "ML-DSA-87":
            return len(self.public_key) == ML_DSA_87_PUBLIC_KEY_BYTES
        if self.algorithm == "AES-256-GCM":
            return len(self.public_key) == 0
        return False


def _load_libcrypto():
    for name in ("crypto", "ssl"):
        found = ctypes.util.find_library(name)
        if found:
            try:
                return ctypes.CDLL(found)
            except OSError:
                continue
    if os.name == "nt":
        dll_names = (
            "libcrypto-4-x64.dll",
            "libcrypto-4.dll",
            "libcrypto-3-x64.dll",
            "libcrypto-3.dll",
            "libcrypto.dll",
        )
        candidates = [os.path.join(sys.base_prefix, "DLLs", name) for name in dll_names]
        for directory in os.environ.get("PATH", "").split(os.pathsep):
            if directory:
                candidates.extend(os.path.join(directory, name) for name in dll_names)
        for candidate in candidates:
            try:
                return ctypes.CDLL(candidate)
            except OSError:
                continue
    for candidate in ("libcrypto.so.3", "libcrypto.so"):
        try:
            return ctypes.CDLL(candidate)
        except OSError:
            continue
    return None


def probe_backends():
    library = _load_libcrypto()
    liboqs = ctypes.util.find_library("oqs") is not None
    if library is None:
        return BackendReport("", False, False, liboqs, "libcrypto not found")
    library.OpenSSL_version.restype = ctypes.c_char_p
    library.OpenSSL_version.argtypes = [ctypes.c_int]
    version = library.OpenSSL_version(0).decode("utf-8", "replace")
    aes_available = False
    if hasattr(library, "EVP_aes_256_gcm"):
        library.EVP_aes_256_gcm.restype = ctypes.c_void_p
        aes_available = library.EVP_aes_256_gcm() is not None
    ml_dsa_available = False
    detail = "ML-DSA-87 provider not present in this OpenSSL"
    if hasattr(library, "EVP_PKEY_CTX_new_from_name"):
        library.EVP_PKEY_CTX_new_from_name.restype = ctypes.c_void_p
        library.EVP_PKEY_CTX_new_from_name.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p]
        context = library.EVP_PKEY_CTX_new_from_name(None, b"ML-DSA-87", None)
        if context:
            ml_dsa_available = True
            detail = "ML-DSA-87 provider present, hardware key still required"
            if hasattr(library, "EVP_PKEY_CTX_free"):
                library.EVP_PKEY_CTX_free.argtypes = [ctypes.c_void_p]
                library.EVP_PKEY_CTX_free(context)
    if liboqs and not ml_dsa_available:
        detail = "liboqs present, ML-DSA-87 hardware key still required"
    return BackendReport(version, aes_available, ml_dsa_available, liboqs, detail)


def aes_gcm_known_answer_test():
    library = _load_libcrypto()
    if library is None or not hasattr(library, "EVP_aes_256_gcm"):
        raise CryptoRefused("AES-256-GCM backend unavailable")
    library.EVP_aes_256_gcm.restype = ctypes.c_void_p
    library.EVP_CIPHER_CTX_new.restype = ctypes.c_void_p
    library.EVP_CIPHER_CTX_free.argtypes = [ctypes.c_void_p]
    library.EVP_EncryptInit_ex.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p]
    library.EVP_CIPHER_CTX_ctrl.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
    library.EVP_EncryptUpdate.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.POINTER(ctypes.c_int), ctypes.c_char_p, ctypes.c_int]
    library.EVP_EncryptFinal_ex.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.POINTER(ctypes.c_int)]
    context = library.EVP_CIPHER_CTX_new()
    if not context:
        raise CryptoRefused("cipher context allocation failed")
    try:
        if library.EVP_EncryptInit_ex(context, library.EVP_aes_256_gcm(), None, None, None) != 1:
            raise CryptoRefused("AES-GCM init failed")
        if library.EVP_CIPHER_CTX_ctrl(context, 9, AES_GCM_NONCE_BYTES, None) != 1:
            raise CryptoRefused("AES-GCM nonce length failed")
        if library.EVP_EncryptInit_ex(context, None, None, KAT_KEY, KAT_NONCE) != 1:
            raise CryptoRefused("AES-GCM key init failed")
        output = ctypes.create_string_buffer(64)
        output_len = ctypes.c_int(0)
        if library.EVP_EncryptUpdate(context, output, ctypes.byref(output_len), KAT_PLAINTEXT, len(KAT_PLAINTEXT)) != 1:
            raise CryptoRefused("AES-GCM update failed")
        ciphertext = output.raw[:output_len.value]
        final_len = ctypes.c_int(0)
        if library.EVP_EncryptFinal_ex(context, output, ctypes.byref(final_len)) != 1:
            raise CryptoRefused("AES-GCM final failed")
        tag = ctypes.create_string_buffer(AES_GCM_TAG_BYTES)
        if library.EVP_CIPHER_CTX_ctrl(context, 16, AES_GCM_TAG_BYTES, tag) != 1:
            raise CryptoRefused("AES-GCM tag read failed")
    finally:
        library.EVP_CIPHER_CTX_free(context)
    return {
        "ciphertext_hex": ciphertext.hex(),
        "tag_hex": tag.raw.hex(),
        "matches_published_vector": ciphertext.hex() == KAT_CIPHERTEXT_HEX and tag.raw.hex() == KAT_TAG_HEX,
        "scope": "published known-answer vector only, no user data sealed, no lattice key used",
    }


class SignatureService:
    def __init__(self, key=None):
        self.key = key or EnrolledKey("ML-DSA-87")

    def sign(self, message):
        if not self.key.hardware_ready():
            raise CryptoRefused("ML-DSA-87 signing refused, key is USER_SUPPLY and must be born on Brian hardware")
        raise CryptoRefused("hardware signer is not attached in this build")

    def verify(self, message, signature):
        if len(signature) != ML_DSA_87_SIGNATURE_BYTES:
            return False
        if not self.key.hardware_ready():
            raise CryptoRefused("ML-DSA-87 verification refused, enrolled public key is USER_SUPPLY")
        report = probe_backends()
        if not report.ml_dsa_87_available and not report.liboqs_available:
            raise CryptoRefused("no ML-DSA-87 backend present, verification cannot be claimed")
        raise CryptoRefused("ML-DSA-87 backend binding is not attached in this build")


class AeadService:
    def __init__(self, key=None):
        self.key = key or EnrolledKey("AES-256-GCM")

    def seal(self, plaintext, associated=b""):
        if not self.key.hardware_ready():
            raise CryptoRefused("AES-256-GCM sealing refused, key is USER_SUPPLY and must be born on Brian hardware")
        raise CryptoRefused("hardware AEAD token is not attached in this build")

    def open(self, ciphertext, associated=b""):
        if not self.key.hardware_ready():
            raise CryptoRefused("AES-256-GCM opening refused, key is USER_SUPPLY and must be born on Brian hardware")
        raise CryptoRefused("hardware AEAD token is not attached in this build")


def validate_seed_length(seed):
    if not isinstance(seed, (bytes, bytearray)) or len(seed) != SEED_BYTES:
        raise CryptoRefused("seed must be 32 bytes, 256 bits")
    return True
