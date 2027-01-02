"""Host-side ML-DSA-87 public-key and signature length validation.

The ML-DSA-87 verify core (filed in
``sol-lattice/galactus255-mldsa87-verify-2026-12-31/``) performs no
public-key or signature length validation: its load port has no
length input, so an over-length input's trailing bytes fall off the
fixed buffer and an under-length input's tail reads as the bench's
zero fill. The full published-vector sweep (filed in
``sol-lattice/galactus255-mldsa87-vectorsweep-2026-12-31/``,
completion run 2027-01-01) showed the consequence: three invalid
Wycheproof cases whose only defect is length were accepted by the
core -- wycheproof_tc63 (public key 2593 bytes), wycheproof_tc7
(signature 4628 bytes) and wycheproof_tc170 (signature 4628 bytes).
The sweep's finding states the root cause in one line: the core
performs no public-key or signature length validation; length
enforcement exists only in the host contract.

This module is that host contract, as host code. It is deliberately
not part of the design: no RTL is changed by this package. A host
that presents keys and signatures to the core runs every public key
and signature through :func:`length_refusal` first and refuses any
input whose length is not exactly the ML-DSA-87 length, before the
core sees a single byte.

The lengths are the FIPS 204 ML-DSA-87 lengths, and they are the
exact figures in the filed record: the core's fixed loads are
2592 bytes (public key) and 4627 bytes (signature), and the
original 2026-12-31 sweep runner marked every published case whose
lengths differed as not runnable through the host interface for
exactly that reason (e.g. "signature length 4628 != 4627").

Scope: lengths only. The core's other interface limits recorded by
the sweep (255-byte context cap, 256-byte message cap, pure mode,
no ``mu`` input) are separate limits, are not length validation of
the key or signature, and are out of scope here.
"""

from typing import Callable, NamedTuple, Optional

# FIPS 204 ML-DSA-87 encoded lengths, in bytes. These are also the
# filed core's fixed load sizes (see the module docstring).
MLDSA87_PUBLIC_KEY_LENGTH = 2592
MLDSA87_SIGNATURE_LENGTH = 4627


class LengthRefusal(NamedTuple):
    """A host-boundary refusal: which field, and the lengths involved.

    ``str(refusal)`` renders in the same form the filed sweep record
    uses, e.g. ``signature length 4628 != 4627``.
    """

    field: str  # "public key" or "signature"
    expected: int
    actual: int

    def __str__(self) -> str:
        return f"{self.field} length {self.actual} != {self.expected}"


def public_key_refusal(public_key: bytes) -> Optional[LengthRefusal]:
    """Return a refusal if ``public_key`` is not exactly 2592 bytes."""
    if len(public_key) != MLDSA87_PUBLIC_KEY_LENGTH:
        return LengthRefusal(
            "public key", MLDSA87_PUBLIC_KEY_LENGTH, len(public_key)
        )
    return None


def signature_refusal(signature: bytes) -> Optional[LengthRefusal]:
    """Return a refusal if ``signature`` is not exactly 4627 bytes."""
    if len(signature) != MLDSA87_SIGNATURE_LENGTH:
        return LengthRefusal(
            "signature", MLDSA87_SIGNATURE_LENGTH, len(signature)
        )
    return None


def length_refusal(
    public_key: bytes, signature: bytes
) -> Optional[LengthRefusal]:
    """Return the first length refusal for a key/signature pair.

    The public key is checked first, then the signature. Returns
    ``None`` when both lengths are exactly the ML-DSA-87 lengths and
    the pair may be presented to the core.
    """
    refusal = public_key_refusal(public_key)
    if refusal is not None:
        return refusal
    return signature_refusal(signature)


def admit_lengths(public_key: bytes, signature: bytes) -> bool:
    """True iff both lengths are exactly the ML-DSA-87 lengths."""
    return length_refusal(public_key, signature) is None


class BoundaryOutcome(NamedTuple):
    """Result of presenting a pair through the host boundary.

    ``status`` is ``"REFUSED_AT_HOST"`` when the boundary refused the
    pair (``verdict`` is then the host's reject, 0, and ``refusal``
    carries the length reason; the core was never called), or
    ``"CORE_VERDICT"`` when the pair was admitted and ``verdict`` is
    the core's own verdict (``refusal`` is then ``None``).
    """

    status: str
    verdict: int
    refusal: Optional[LengthRefusal]


def guarded_verify(
    public_key: bytes,
    signature: bytes,
    core_verify: Callable[[bytes, bytes], int],
) -> BoundaryOutcome:
    """Verify through the host boundary.

    ``core_verify(public_key, signature)`` is the host's existing
    path to the core and must return 1 (accept) or 0 (reject). It is
    called only when both lengths are exactly the ML-DSA-87 lengths;
    the bytes are passed through unchanged, so for every admitted
    pair the core's verdict is exactly the verdict it would have
    given without the boundary. Any other length is refused at the
    host boundary with the length reason, and the core never sees
    the input.
    """
    refusal = length_refusal(public_key, signature)
    if refusal is not None:
        return BoundaryOutcome("REFUSED_AT_HOST", 0, refusal)
    return BoundaryOutcome("CORE_VERDICT", core_verify(public_key, signature), None)
