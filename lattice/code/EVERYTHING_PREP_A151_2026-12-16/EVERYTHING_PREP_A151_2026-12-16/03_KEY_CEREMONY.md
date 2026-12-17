# Key Ceremony — Brian Hardware Only, No Real Key Exists Yet

Private keys are born only on Brian's own hardware, never supplied by
Muse, never in the master file or Drive. All key material: USER_SUPPLY.
No real private key has been generated, enrolled or stored.

## Parameters of record
- ML-DSA-87 primary (FIPS 204 family): public 2,592 B, secret 4,896 B,
  signature 4,627 B. AES-256-GCM. Seed 32 bytes = 256 bits.
- Verify path live (A150 provider); enrolled signing refused in code
  until a hardware-born key exists.
- Human quorum exact-integer 7-of-11 for critical orders.
- Operator/anchor/zero-base administrator keys: Brian's Nitrokey-class
  hardware; SE050 classical identity on gateway until Q9 hardware.
- Law 7 succession: Congress authorisation required for USB steward
  handoff; none obtained, no contact sent.

## Ceremony steps (when Brian orders it)
1. Offline, air-gapped Brian hardware; witnesses Brian chooses.
2. Generate seed/keypair on-device only; secret never leaves device,
   never typed into chat, never uploaded.
3. Record public key fingerprint + enrolment certificate request;
   only public material leaves the room.
4. Split recovery under Brian's chosen quorum custody; seal, label,
   store separately. Recovery shares are Brian's to hold.
5. Enrol public key into node registry (see deployment plan);
   test sign/verify, tamper rejection, replay refusal.
6. Revocation drill: revoke a test enrolment, confirm refusal.
7. Zeroize drill on a spare/test device, confirm wipe survives reset.
8. Ceremony log: date, participants, device serials, public
   fingerprints, outcomes. No secret material in the log. File to Drive.

## Standing refusals
- No key generation by Muse, no keys in Drive/chat/master file.
- No enrolment of ephemeral test keys (A150 self-test key was
  in-memory only, zeroized, never enrolled).
