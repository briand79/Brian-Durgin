import ctypes
import os
from dataclasses import dataclass

USER_SUPPLY = "USER_SUPPLY"
ALGORITHM = "ML-DSA-87"
PUBLIC_KEY_BYTES = 2592
SECRET_KEY_BYTES = 4896
SIGNATURE_BYTES = 4627
SEED_BYTES = 32
DEFAULT_LIBOQS_PATHS = tuple(
    path for path in (
        os.environ.get("LIBOQS_SO"),
        "liboqs.so",
    ) if path
)


class ProviderRefused(Exception):
    pass


@dataclass(frozen=True)
class ProviderReport:
    available: bool
    algorithm: str
    public_key_bytes: int
    secret_key_bytes: int
    signature_bytes: int
    library_path: str
    detail: str


class _OqsSig(ctypes.Structure):
    _fields_ = [
        ("method_name", ctypes.c_char_p),
        ("alg_version", ctypes.c_char_p),
        ("claimed_nist_level", ctypes.c_uint8),
        ("euf_cma", ctypes.c_bool),
        ("suf_cma", ctypes.c_bool),
        ("sig_with_ctx_support", ctypes.c_bool),
        ("length_public_key", ctypes.c_size_t),
        ("length_secret_key", ctypes.c_size_t),
        ("length_signature", ctypes.c_size_t),
    ]


def _load_liboqs(path=None):
    candidates = (path,) if path else DEFAULT_LIBOQS_PATHS
    errors = []
    for candidate in candidates:
        if not candidate:
            continue
        try:
            return ctypes.CDLL(candidate), candidate
        except OSError as exc:
            errors.append(str(exc))
    raise ProviderRefused("liboqs not loadable: " + "; ".join(errors))


class MlDsa87Provider:
    def __init__(self, library_path=None):
        self._lib, self.library_path = _load_liboqs(library_path)
        self._lib.OQS_init()
        self._lib.OQS_SIG_new.restype = ctypes.POINTER(_OqsSig)
        self._lib.OQS_SIG_new.argtypes = [ctypes.c_char_p]
        self._lib.OQS_SIG_free.argtypes = [ctypes.POINTER(_OqsSig)]
        self._lib.OQS_SIG_keypair.argtypes = [
            ctypes.POINTER(_OqsSig), ctypes.c_char_p, ctypes.c_char_p]
        self._lib.OQS_SIG_sign.argtypes = [
            ctypes.POINTER(_OqsSig), ctypes.c_char_p,
            ctypes.POINTER(ctypes.c_size_t), ctypes.c_char_p,
            ctypes.c_size_t, ctypes.c_char_p]
        self._lib.OQS_SIG_verify.argtypes = [
            ctypes.POINTER(_OqsSig), ctypes.c_char_p, ctypes.c_size_t,
            ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p]
        self._sig = self._lib.OQS_SIG_new(ALGORITHM.encode())
        if not self._sig:
            raise ProviderRefused("ML-DSA-87 not enabled in liboqs build")
        sizes = (
            self._sig.contents.length_public_key,
            self._sig.contents.length_secret_key,
            self._sig.contents.length_signature,
        )
        if sizes != (PUBLIC_KEY_BYTES, SECRET_KEY_BYTES, SIGNATURE_BYTES):
            raise ProviderRefused("ML-DSA-87 size mismatch: %r" % (sizes,))

    def report(self):
        return ProviderReport(
            True, ALGORITHM, PUBLIC_KEY_BYTES, SECRET_KEY_BYTES,
            SIGNATURE_BYTES, self.library_path,
            "liboqs ML-DSA-87 provider present; enrolled keys remain "
            + USER_SUPPLY + " hardware-born")

    def verify(self, public_key, message, signature):
        if len(public_key) != PUBLIC_KEY_BYTES:
            raise ProviderRefused("public key must be 2592 bytes")
        if len(signature) != SIGNATURE_BYTES:
            raise ProviderRefused("signature must be 4627 bytes")
        status = self._lib.OQS_SIG_verify(
            self._sig, bytes(message), len(message),
            bytes(signature), len(signature), bytes(public_key))
        return status == 0

    def sign_enrolled(self, secret_key_source, message):
        raise ProviderRefused(
            "signing refused: secret key must be born and held on "
            "Brian hardware, source " + str(secret_key_source))

    def ephemeral_self_test(self):
        public_key = ctypes.create_string_buffer(PUBLIC_KEY_BYTES)
        secret_key = ctypes.create_string_buffer(SECRET_KEY_BYTES)
        signature = ctypes.create_string_buffer(SIGNATURE_BYTES)
        signature_len = ctypes.c_size_t(SIGNATURE_BYTES)
        message = b"Plane Omega Prime A150 ML-DSA-87 provider self-test"
        try:
            if self._lib.OQS_SIG_keypair(
                    self._sig, public_key, secret_key) != 0:
                raise ProviderRefused("ephemeral keypair failed")
            if self._lib.OQS_SIG_sign(
                    self._sig, signature, ctypes.byref(signature_len),
                    message, len(message), secret_key) != 0:
                raise ProviderRefused("ephemeral sign failed")
            if signature_len.value != SIGNATURE_BYTES:
                raise ProviderRefused("signature length mismatch")
            ok = self.verify(public_key.raw, message, signature.raw)
            tampered = bytearray(message)
            tampered[0] ^= 1
            bad = self.verify(public_key.raw, bytes(tampered),
                              signature.raw)
            return {
                "algorithm": ALGORITHM,
                "public_key_bytes": PUBLIC_KEY_BYTES,
                "secret_key_bytes": SECRET_KEY_BYTES,
                "signature_bytes": signature_len.value,
                "verify_ok": ok,
                "tamper_rejected": not bad,
                "ephemeral_test_key_only": True,
                "enrolled_key_source": USER_SUPPLY,
                "secret_key_saved": False,
            }
        finally:
            ctypes.memset(secret_key, 0, SECRET_KEY_BYTES)
            ctypes.memset(signature, 0, SIGNATURE_BYTES)

    def close(self):
        if getattr(self, "_sig", None):
            self._lib.OQS_SIG_free(self._sig)
            self._sig = None
