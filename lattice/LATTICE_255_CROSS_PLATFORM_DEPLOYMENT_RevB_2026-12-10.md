# LATTICE-AI-255 — Cross-Platform Deployment Notes, Rev B
## Standing a Lattice Node Up on Linux, Windows and macOS

**Rev B, 2026-12-10, rewritten under Brian's order** (*"If there's gaps
that need to be rewritten, go ahead and rewrite them to figure out the
rest of my paperwork"*; and on the transport itself, 2026-12-10:
*"Let's go ahead and fix those"*). The original
`LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md` is untouched and stands
beside this revision. **Adopted as the record by Brian's ruling,
2026-12-10** (all ten rulings adopted), including: *"Transport is
UDP, port 50255."* The original notes remain beside this revision
as the pre-ruling original. Adopting the deployment formats by
ruling is not the same as adopting their code into the software of
record; that code adoption, with its full regression re-run, is
still to follow and is stated as such below.

**Honest status:** the transport below is fixed in text and its
envelope semantics are prototyped and tested 7/7 — over an in-memory
datagram bus with UDP semantics, because this machine's sandbox
refuses UDP socket sends; the real-socket path is written and is the
same code with delivery swapped, but no datagram has yet crossed a
real network, and nothing here proves anything about the built
board's network stack (that is bench protocol T-02). The prototype's
signature field is a SHA-256 stand-in for flow testing, being
hardened separately; production envelopes carry ML-DSA-87. The
gateway board and the 255 droids remain design-only, and no bench run
of these notes has been made on real Windows or macOS hardware.

## Change log — Rev B against the original

1. **Transport and port fixed in text** (Section 1.6, rewritten):
   UDP, port 50255, datagrams carrying the lattice's own signed
   envelopes; confidentiality by AES-256-GCM under link keys
   (QKD-refreshed when quantum hardware exists, council-provisioned
   until then); replay defence by per-sender sequence number inside
   the signed envelope; fragmentation at the envelope layer; one
   port for orders, receipts, heartbeat proofs, enrolment and ledger
   anchors, distinguished by envelope kind, not by port. Prototype
   status stated honestly, as above.
2. **Firewall posture updated on all three platforms** (Sections 2.3,
   3.4, 4.4): exactly one inbound opening — UDP 50255, restricted to
   lattice hosts — replacing the original's "no port opened, because
   none exists yet".
3. **Python version stated** (Section 1.1): Python 3.12 or later,
   3.12.3 being the verified environment.
4. **Ledger persistence format specified** (Sections 1.4, 7):
   append-only JSON Lines, fsync per append, hash chain verified on
   load, rotation by size with the chain continuing across files,
   quorum anchors persisted as entries in the same file. Prototyped
   and tested; format adopted by Brian's ruling, 2026-12-10, code
   adoption into the software of record still to follow.
5. **Key persistence format specified** (Sections 5.2, 7): a record
   carrying principal, address, public key and where the seed lives,
   refusing to write a plaintext seed unless a development flag is
   set explicitly, files mode 0600. Production custody stays the
   secure element, as designed.
6. **Cross-host enrolment procedure written** (Sections 1.3, 7): the
   operational packet — principal, address, host name, public key
   validated at 2,592 bytes, 16-hex-digit fingerprint for
   out-of-band human comparison — and the five-step procedure around
   the 7-of-11 council act of record.
7. **Time-source budget stated** (Section 7): host clock offset
   against the site's named NTP source held within 90 s, 10% of the
   Verifier's 900 s freshness window, checked at node start and
   ledgered.
8. **Production entry point prototyped** (Sections 2.2, 7): config
   file, start-up checks, node start/stop ledgered, clean exit;
   opens no port of itself. The service examples still show
   `battery.py` as the worked example until the entry point,
   adopted by Brian's ruling of 2026-12-10, is adopted in code into
   the software of record.
9. **Open-items list updated** (Section 7): transport closed by
   ruling; items 2 to 7 adopted by ruling and carried at their true
   state — prototyped and
   tested 11/11 in a separate folder
   (`~/workspace/lattice_open_items_prototype_2026-12-10/`), the
   software of record in `~/workspace/lattice_ai/` untouched;
   Windows/macOS bench runs still open, not closable on paper.
10. **Honest-limits section updated** (Section 6) to match. No
    figure, law, address range or test result of record is altered;
    nothing else in the original is changed.

---

## The notes as revised


**Brian Joseph Durgin**
**Open source — MIT licence** (code: MIT · documents: CC BY 4.0 · designs: CERN-OHL-S v2)

**Governs under:** 8LAWS-255 Rev B · LATTICE-255 Rev A · OVERSIGHT-255 · PQC-GATEWAY-256PARAM
**Companion to:** `lattice_ai_infrastructure.md` (the LATTICE-AI-255 reference implementation, Rev A)
**Code:** `~/workspace/lattice_ai/`

---

## 0. What these notes are — and are not

These notes cover the **software layer only**: the LATTICE-AI-255 reference
stack (`identity.py`, `law_engine.py`, `routing.py`, `gateway.py`,
`ledger.py`, `oversight.py`, `advisor.py`, `updates.py`, `rewiring.py`,
`verifier.py`). That is the layer whose Network Battery passed **8/8** —
the layer that can run on real networks today.

They do **not** cover the physical layer. The PQC Gateway board and the
255 droids remain **design-only**: no gateway board has been fabricated,
and the gateway's twelve hardware bench tests are written but none has
been run. Nothing in these notes changes that.

One limit stated plainly at the outset: **no bench test of these
deployment notes has been run on real Windows or macOS hardware.** The
stack itself is developed and battery-verified on Linux. The Windows and
macOS sections below use each system's real, standard service and
security machinery, but they are written procedures, not tested ones.
The first deployer on each platform should treat their first node as a
test node and run the full battery on it before trusting it.

---

## 1. What is identical on every platform

Everything that makes a node *a lattice node* is platform-neutral. The
operating system is interchangeable plumbing; the lattice behaviour is
not.

### 1.1 Runtime

- The stack is **Python 3**, invoked exactly as the README states:
  `python3 battery.py` runs the Cage Tests (exit 0 if and only if 16/16).
- **Python 3.12 or later is the stated requirement** (Brian's
  ruling, 2026-12-10). The
  stack is developed and battery-verified under **Python 3.12.3** on
  Linux, the only version with a battery record behind it; stating
  the floor costs nothing. A deployer choosing another version
  should re-run every battery on that version before trusting the
  node.
- There are **no third-party package dependencies to install** beyond
  the vendored cryptography: ML-DSA-87 (FIPS 204) comes from the vendored
  `dilithium-py` in `~/workspace/lattice_pqc/vendor` (ACVP known-answer
  verified 150/150 in that repository). `identity.py` adds that vendor
  directory to `sys.path` itself. **The `lattice_pqc/vendor` tree must
  therefore be deployed alongside `lattice_ai/`, in the same relative
  position** — the code resolves it as `../lattice_pqc/vendor` from its
  own file location.
- Cryptography is real throughout: no mock signatures anywhere in the
  stack.

### 1.2 Addressing — IP-LATTICE

The 256-parameter space runs in two planes, and this is the same on
every host:

- **Unit plane:** Param 0 is the zero baseline / gateway machine, the
  trust anchor — the network address, never a routable host. Params
  1–255 are the 255 units, in six subnet layers: **Command 1–15 ·
  Monitoring 16–95 · Intervention 96–165 · Restoration 166–215 ·
  Protection 216–245 · Science 246–255**.
- **Authority plane:** 6 Field Stewards, 24 Regional Coordinators, and
  the 11-member Global Quorum. Humans are not units.
- Address **255 is the broadcast address**, and Param 255 is also the
  hardwired non-maskable zeroize line under human control.
- Each subnet's **first address is its gateway** (1, 16, 96, 166, 216,
  246). The Command subnet is the **backbone**: cross-subnet traffic
  routes source → own gateway → backbone gateway → destination gateway →
  destination, as OSPF areas route through area 0. Gateways sign **hop
  receipts**; the destination verifies the sender's end-to-end signature
  and every receipt. Routing-table overrides are accepted only under the
  backbone gateway's signature. Packets carry a **TTL**; a looping packet
  dies at TTL 0, ledgered and undelivered.
- **Broadcast discipline:** address 255 may be originated only by the
  authority plane or the backbone gateway — it is the failsafe all-stop
  (the freight profile's 0xFF maps onto this line) — and reaches all 255
  addresses. A unit originating a broadcast is refused.
- **Withdrawal:** when the immune system severs a unit, its route is
  withdrawn and the network stops delivering to it; reintegration
  restores the route.

### 1.3 Identity and keys

- Every principal holds a real **ML-DSA-87** keypair: the 255 units, the
  Param 0 baseline, and the 41 authority-plane principals. Generating the
  full roster takes about 7 seconds.
- **The registry is the council.** The Global Quorum, sitting as the
  enrolment council, signs the genesis roster hash (all 11 members sign;
  the registry is valid only while at least 7 signatures verify against
  an untampered roster). A principal enters the registry only under
  7-of-11 quorum signatures over its name, key and address. Keys are
  generated mathematically, but *whose* keys count is decided by the
  council, and the decision is on the ledger.
- **Cross-host enrolment procedure** (Brian's ruling, 2026-12-10;
  the cryptographic act
  above is of record, this is the operational packet around it,
  prototyped and tested): the new host presents principal, address,
  host name, public key (validated at 2,592 bytes) and a
  16-hex-digit fingerprint of the key for out-of-band human
  comparison; validation catches wrong address, wrong key length
  and fingerprint mismatch. Procedure: host generates its keypair
  in its secure element → presents the packet → a steward compares
  the fingerprint by a second channel → council signs 7-of-11 →
  roster and directory update ledgered.
- **In this reference build, secret keys live in memory only** — they
  are generated at start-up and never written to disk. The production
  design keeps them in unit secure elements and the gateway's locked
  supervisory memory. Where a file-based deployment is used, the
  key record format adopted by Brian's ruling of 2026-12-10 carries
  principal, address, public key and where the seed lives, and
  refuses to write a plaintext seed unless a development flag is
  set explicitly; files are written mode 0600 (Section 5.2).
  Section 5 covers what this means for deployment.

### 1.4 The ledger

- The Law 6 transparency ledger is **append-only and hash-chained**
  (SHA-256). Every verdict, severance, update step, override, zeroize
  and execution is an entry; altering any recorded entry breaks the
  chain and is detectable.
- The ledger is further anchored by **quorum-signed checkpoints**:
  7-of-11 quorum members sign {sequence, tip}, so a wholesale ledger
  rewrite with recomputed hashes is still rejected (Red Team Act 30).
- In the reference build the ledger lives in memory for the life of the
  process. **The persistence format is adopted** (Brian's ruling,
  2026-12-10; prototyped and tested, code adoption into the
  software of record still to follow): append-only **JSON Lines**, one entry per line, fsync per
  append, hash chain verified on load with tampering detected,
  rotation by file size with archive files named by sequence range
  and the chain continuing across files. Quorum anchors persist as
  entries in the same file, so a ledger file carries its own
  checkpoints — a ledger file without its quorum checkpoints is not
  self-authenticating.

### 1.5 The law engine and the advisor

- Every action is a **Proposal**, evaluated by the deterministic law
  engine against the Eight Laws in precedence order, returning ALLOW /
  DENY / ESCALATE with a full per-law trace, ledgered on every call.
  Law 0, Law 1 and Binding Precedent 1 denials are **final**.
- The AI advisor is **advisor-only** on every platform: it holds no keys
  that actuate anything, and the Executor refuses advisor-originated
  effectful actions structurally. No operating system setting can widen
  that; it is a property of the code, not of the host.
- The software **Gateway** model enforces the PQC Gateway REV 3.0
  semantics the battery can attack: the Param-255 zeroize executes even
  under a software lock request (non-maskable, and the attempt is
  ledgered), law-store writes are refused, and a heartbeat watchdog
  proves supervisor integrity every cycle. The 500 µs control cycle, SSR
  interlocks and thermal trips remain hardware, in PQC-GATEWAY-256PARAM.

### 1.6 Transport — UDP, port 50255 (Brian's ruling, 2026-12-10)

**The lattice data link is UDP, port 50255, carrying the lattice's
own signed envelopes** (Brian's ruling, 2026-12-10). Port 50255
sits in the dynamic/private range (49152–65535), which IANA does not
assign to any service, so it cannot collide with a registered
protocol on a shared network; it ends in 255, the lattice's own
broadcast number — anyone seeing traffic on 50255 knows whose it is.
**One port for the whole lattice**, as these notes have always
required ("exactly one documented port gets opened, on the record"):
orders, receipts, heartbeat proofs, enrolment and ledger anchors all
ride it, distinguished by envelope kind, not by port.

- **Envelopes.** Each datagram carries a lattice signed envelope:
  ML-DSA-87 end-to-end signature, hop receipts signed per gateway
  exactly as `routing.py` models, TTL, route withdrawal and
  restricted broadcast as envelope semantics. Replay defence is a
  per-sender sequence number inside the signed envelope.
  Fragmentation is at the envelope layer — an ML-DSA-87 signature is
  4,627 bytes, so a cross-subnet packet with an end-to-end signature
  plus four hop receipts carries 18,508 bytes of signatures alone;
  signing and verification stay asynchronous, as designed.
- **Confidentiality.** AES-256-GCM under link keys —
  QKD-refreshed when the quantum amendment's hardware exists,
  council-provisioned until then. Authentication does not depend on
  the link keys: it is the signed envelope's, end to end.
- **Heartbeat.** The 500 µs integrity-proof stream rides the same
  port: 2,000 proofs per second is about 1.3 Mbit/s on the wire
  with minimum-size frames, about 1.3% of the board's 100 Mbit/s
  link. Batching proofs would change the T-11 arithmetic and is not
  proposed.
- **Why UDP.** Datagrams map directly onto the lattice semantics —
  broadcast, withdrawal, per-hop receipts — with no connection state
  for 255 peers, and the board's STM32H753 + LAN8720A runs UDP
  natively. TCP/TLS would add head-of-line blocking (a stop queued
  behind a bulk transfer), per-peer connection state, and an
  identity system duplicating council enrolment; DTLS and QUIC add
  machinery the lattice does not need on a stack class where they
  are immature; a WireGuard-style tunnel's key exchange is not
  post-quantum and would hide the hop receipts the design wants
  visible.
- **What transport must never carry alone: the all-stop.** The
  hardware STOP pair remains the binding path; the data-link
  broadcast is the second implementation, as designed, and no
  datagram queue can delay the hardware pair.
- **Prototype status, honestly.** The envelope flow — order, hop
  receipt, replay refusal, TTL expiry, tamper refusal,
  withdrawn-route refusal, broadcast restriction — is implemented
  and **7/7 tests pass**. This machine's sandbox refuses UDP socket
  sends, so the tests ran over an in-memory datagram bus with UDP
  semantics through the identical node code path; the real-socket
  path is written and is the same code with delivery swapped. The
  prototype's signature field is a SHA-256 stand-in for flow
  testing, being hardened separately; production envelopes carry
  ML-DSA-87. What the prototype proves is that the semantics flow
  over datagrams unchanged — which was the open question. What it
  does not prove is anything about the built board's network stack;
  that is bench protocol T-02.
- **Firewall posture follows:** inbound UDP 50255 opened only to
  lattice hosts, on each platform as Sections 2.3, 3.4 and 4.4 now
  state. Nothing else is opened.

---

## 2. Linux

The reference platform: the stack is developed and battery-verified here.

### 2.1 Layout

A conventional, defensible layout:

| What | Where | Owner / mode |
|---|---|---|
| Code (`lattice_ai/` + `lattice_pqc/`) | `/opt/lattice-ai/` | root-owned, read-only to the service account (`0755` dirs, `0644` files) |
| Configuration | `/etc/lattice-ai/` | root-owned, `0750` |
| Ledger data and logs (if persisted) | `/var/lib/lattice-ai/` | service account only, `0700` |
| Service account | `lattice` (system user, no login shell) | — |

Keeping code root-owned and read-only matters to the design, not just to
hygiene: the law store's integrity model assumes the running code is not
writable by the identity that runs it.

### 2.2 Running as a service — systemd

A unit file at `/etc/systemd/system/lattice-node.service`:

```ini
[Unit]
Description=LATTICE-AI-255 node
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=lattice
Group=lattice
WorkingDirectory=/opt/lattice-ai/lattice_ai
ExecStart=/usr/bin/python3 /opt/lattice-ai/lattice_ai/battery.py
Restart=on-failure
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ReadWritePaths=/var/lib/lattice-ai
ProtectHome=true

[Install]
WantedBy=multi-user.target
```

(The `ExecStart` above runs the Cage Tests as the worked example — it is
the entry point the README documents. A production node entry point is
prototyped and tested and adopted by Brian's ruling of 2026-12-10
(§7 item 2): config file, start-up checks — Python version, ledger
load and chain verification — node start/stop ledgered, clean exit,
opening no port of itself. When its code is adopted into the software
of record it takes this line's place, unchanged in every other
respect; until then this example stands.)

Manage it with the standard tools:

```
sudo systemctl daemon-reload
sudo systemctl enable --now lattice-node.service
sudo systemctl status lattice-node.service
sudo journalctl -u lattice-node.service
```

### 2.3 Firewall

The transport is fixed by ruling (§1.6: UDP 50255), so the posture is
default-deny inbound with exactly one lattice opening, restricted to
the lattice's own hosts. On a host using `ufw`:

```
sudo ufw default deny incoming
sudo ufw allow from <lattice-host> to any port 50255 proto udp
sudo ufw status verbose
```

One `allow` line per lattice host; no other lattice rule is created.
On a host using `nftables` directly, the equivalent is a drop policy on
the input chain of the `inet filter` table plus a single accept rule
for UDP destination port 50255 from the lattice hosts' addresses.

---

## 3. Windows

### 3.1 Runtime

Install Python 3 from python.org (the `py` launcher comes with it) and
place the code under a root-equivalent, non-user-writable tree, keeping
`lattice_ai/` and `lattice_pqc/` side by side so the vendor path
resolves:

```
C:\Program Files\LatticeAI\lattice_ai\
C:\Program Files\LatticeAI\lattice_pqc\vendor\
```

Verify the stack before anything else, from an elevated prompt in the
`lattice_ai` directory:

```
py battery.py
```

Exit 0 (16/16) is the gate: a Windows node that has not passed its own
battery on that machine is not yet a node. Note §0: this has not yet
been done on real Windows hardware; the first Windows deployment is a
test deployment.

### 3.2 Running as a service

Python programs are not native Windows services. The standard routes:

- **A service wrapper** — NSSM (the Non-Sucking Service Manager) or
  WinSW — pointed at `py.exe` with the node entry point as its argument,
  running under a dedicated low-privilege service account (or a group
  Managed Service Account where the domain provides one), with automatic
  start and restart-on-failure set in the wrapper's configuration.
- Whichever wrapper is chosen, set the service's working directory to
  the `lattice_ai` folder: the code resolves the vendored cryptography
  relative to its own file location, and imports its sibling modules
  (`law_engine`, `ledger`, …) from its own directory.

Service control is then the ordinary `services.msc` / `sc.exe` /
PowerShell `Get-Service` machinery.

### 3.3 Key and data storage

Configuration and any persisted ledger data belong under
`C:\ProgramData\LatticeAI\`, **not** under a user profile: ProgramData
survives user logoff and is the standard location for machine-wide
service data. Lock it to the service account and Administrators with
`icacls`, removing inheritance from ordinary users:

```
icacls "C:\ProgramData\LatticeAI\keys" /inheritance:r /grant:r "SYSTEM:(OI)(CI)F" "Administrators:(OI)(CI)F" "LatticeSvc:(OI)(CI)F"
```

(See §5 for what does and does not belong in that `keys` folder at all.)

### 3.4 Firewall

Windows Defender Firewall: leave the inbound default (block) as it is,
and create exactly one lattice rule (Rev B, §1.6): inbound UDP 50255,
scoped to the lattice hosts' addresses — for example with
`New-NetFirewallRule` in an elevated PowerShell, `-Protocol UDP
-LocalPort 50255 -RemoteAddress <lattice hosts>`. No other lattice
rule is created.

---

## 4. macOS (Apple)

### 4.1 Runtime

Install Python 3 (from python.org, or via Homebrew's `python@3.12`
formula — 3.12 is the version with the battery record behind it) and
place the code, again with `lattice_pqc/` beside `lattice_ai/`, under a
root-owned tree:

```
/Library/LatticeAI/lattice_ai/
/Library/LatticeAI/lattice_pqc/vendor/
```

Verify before service setup, from Terminal in the `lattice_ai`
directory: `python3 battery.py` — exit 0, 16/16, is the gate. As with
Windows: no bench run on real Apple hardware has been made yet; the
first macOS node is a test node.

### 4.2 Running as a service — launchd

System services on macOS are launchd daemons. A property list at
`/Library/LaunchDaemons/com.briandurgin.lattice-node.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.briandurgin.lattice-node</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/local/bin/python3</string>
        <string>/Library/LatticeAI/lattice_ai/battery.py</string>
    </array>
    <key>WorkingDirectory</key>
    <string>/Library/LatticeAI/lattice_ai</string>
    <key>UserName</key>
    <string>_lattice</string>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/var/log/lattice-node.log</string>
    <key>StandardErrorPath</key>
    <string>/var/log/lattice-node.log</string>
</dict>
</plist>
```

(The interpreter path follows the install route chosen — Homebrew on
Apple silicon uses `/opt/homebrew/bin/python3`; the python.org installer
uses `/usr/local/bin/python3`. The `battery.py` argument is the
documented worked example, as in §2.2.)

Load and manage it with the standard tools:

```
sudo launchctl bootstrap system /Library/LaunchDaemons/com.briandurgin.lattice-node.plist
sudo launchctl kickstart -k system/com.briandurgin.lattice-node
sudo launchctl print system/com.briandurgin.lattice-node
```

The plist itself must be root-owned and not group- or world-writable
(`0644`, owner `root:wheel`), or launchd will refuse it — which is the
desired behaviour.

### 4.3 Key and data storage

Configuration and any persisted ledger data belong under
`/Library/LatticeAI/` (machine-wide, root-administered), with the key
directory at `/Library/LatticeAI/keys` owned by `root:_lattice` or the
service user alone, mode `0700`. Do not place node material under a
user's home directory: a lattice node is a machine function, not a
user's.

### 4.4 Firewall

macOS ships two relevant layers: the Application Firewall
(`/usr/libexec/ApplicationFirewall/socketfilterfw`) and the `pf` packet
filter. The transport is fixed in Rev B (§1.6: UDP 50255), and the one
opening is made in `pf`, the layer that can scope by source address: a
single anchored pass rule for UDP destination port 50255 from the
lattice hosts' addresses, and nothing else. The Application Firewall
stays in its default posture for unsigned inbound services.

---

## 5. Key handling on all three platforms

This section matters more than the three above it, because the design's
position is strict:

### 5.1 What the reference build does

**Secret keys are never written to disk.** They are generated in memory
at start-up (`ML_DSA_87.keygen()`), held in memory for the life of the
process, and gone when it stops. A deployment of the reference build
therefore has **no key files to protect, back up, or leak** — the `keys`
directories named in §§2–4 exist in these notes because a production
deployment will need the discipline ready, not because the reference
build puts anything in them.

Consequences a deployer must accept with open eyes:

- **Restart means re-generation.** A restarted reference node generates
  fresh keypairs. Fresh keys are *not* the same identity: enrolment is
  the council's act (§1.3), so a restarted node whose keys changed is,
  in the design's own terms, a principal awaiting enrolment or
  re-enrolment under 7-of-11 — exactly the reintegration path
  (wipe → recertify → Command verify → quorum readmit → **fresh
  identity**) that the immune system already defines. Do not paper over
  this by copying keys between machines.
- **Whose keys count is a council decision, not a file copy.** Restoring
  a backed-up key does not restore standing; the registry check is
  signatures over an untampered roster, and a tampered roster fails
  verification outright.

### 5.2 The production position (design, not yet built)

Production keeps secret keys where files cannot reach them: **unit
secure elements and the gateway's locked supervisory memory**
(PQC-GATEWAY-256PARAM). Until that hardware exists, any deployment that
persists keys in files is a *deviation from the production design*,
taken knowingly, and should be recorded as one. For such a deployment
the format is adopted by Brian's ruling of 2026-12-10 (prototyped
and tested; code adoption to follow): a record
carrying principal, address, public key and *where the seed lives* —
and refusing to write a plaintext seed unless a development flag is
set explicitly; files written mode 0600. Production custody stays the
secure element, as designed. If keys are persisted
anyway, the minimum discipline on every platform is:

| Platform | Location | Protection |
|---|---|---|
| Linux | `/etc/lattice-ai/keys/` | directory `0700`, files `0600`, owned by the service account; full-disk encryption (LUKS) on the host |
| Windows | `C:\ProgramData\LatticeAI\keys\` | inheritance removed; ACL limited to SYSTEM, Administrators and the service account (§3.3); BitLocker on the volume; EFS optional per-file |
| macOS | `/Library/LatticeAI/keys/` | `0700`, service-user-owned; FileVault on the volume |

On all three: keys are **never** placed in the code tree, never in a
user's home or profile, never in source control, and never transmitted
off the host that generated them.

### 5.3 Backup

- **The ledger is the thing to back up**, not the keys. Back up the
  persisted ledger **together with its quorum-signed checkpoints**
  (§1.4); the checkpoints are what make a restored ledger verifiable
  rather than merely present. A restored ledger whose chain verifies and
  whose checkpoints verify is the true ledger; anything else is refused,
  by design.
- **Key backup, if keys are persisted at all,** is encrypted, offline,
  and under authority-plane control (a quorum matter, not an operator
  convenience) — and a restored key still faces §5.1: standing comes
  from the council's registry, not from the file.

### 5.4 Zeroize

The gateway design's zeroize is a **hardware** act: Param 255 is a
non-maskable line, under human control, and it executes even under a
software lock request; the attempt itself is ledgered. The software
Gateway model reproduces the *semantics* (zeroize cannot be masked; the
law store cannot be written), but an operating system cannot reproduce
the hardware guarantee:

- On a software node, the zeroize procedure is: stop the service,
  destroy any persisted key material (delete the key files; on
  solid-state storage, note honestly that overwriting is not guaranteed
  by the medium, which is one reason the production design puts keys in
  secure elements with a real zeroize line), destroy persisted session
  state, and record the event.
- Because the reference build keeps keys in memory only, stopping the
  process *is* its zeroize for key material: nothing on disk survives to
  destroy.
- Every zeroize — drill or real — is a ledger event in the design.
  A deployment should ledger it before the node's own ledger becomes
  unavailable, or report it upward for ledgering by the backbone, in
  the same spirit as the pathway's halt-and-report rule.

---

## 6. Honest limits

1. **Software layer only.** These notes deploy the layer that passed
   its batteries — Cage 16/16, Freight Cage 10/10, Verifier 8/8,
   Network 8/8, Council 5/5, Red Team Campaign 19/19, and the
   2,850-proposal oracle fuzz with 0 disagreements. The physical
   gateway board and the droids remain design-only (§0).
2. **One-machine reference, transport fixed by ruling.** The verified
   stack runs the 255 nodes in one process. The transport is fixed
   by Brian's ruling of 2026-12-10 (UDP 50255) and its envelope
   semantics prototyped 7/7 over an
   in-memory datagram bus (§1.6) — but the sandbox here refuses UDP
   socket sends, the prototype's signature field is a stand-in being
   hardened separately, and no datagram has crossed a real network
   or the built board's stack. These notes prepare the hosts; they
   do not claim the split is proven on hardware.
3. **Declared effects.** The law engine judges a proposal's declared
   effects. In production those effects must come from the Command
   layer's independent simulation over signed sensor data (the Verifier
   is the reference form of that answer) — never from the proposer.
   Deploying the engine without the Verifier's discipline deploys half
   the cage.
4. **No Windows or macOS bench run.** Stated in §0 and repeated here so
   it cannot be missed: the Windows and macOS procedures are written
   against each platform's real machinery but are untested on real
   hardware as of this writing.
5. **No monetary figures** appear in these notes, per standing rule.

---

## 7. Open items — their state after Brian's rulings, 2026-12-10

Found while writing the original notes; worked as far as paper and
prototype allow on 2026-12-10, then settled by Brian's rulings of
2026-12-10. Items 2 to 7 are adopted by ruling, prototyped and tested
**11/11** in a separate folder
(`~/workspace/lattice_open_items_prototype_2026-12-10/`); the software
of record in `~/workspace/lattice_ai/` is untouched, and adopting the
code there — with every existing battery re-run in full — is still to
follow. Until that is done these notes say "adopted by ruling, code
adoption to follow", not "implemented". The prototype is evidence the
shapes work, not a silent upgrade.

1. **Transport and port — FIXED 2026-12-10 (§1.6).** UDP, port
   50255, signed envelopes, AES-256-GCM under link keys; envelope
   semantics prototyped 7/7 over an in-memory datagram bus (sandbox
   UDP limit and signature stand-in stated in §1.6). What remains
   open is the build: the multi-host split and its bench proof; the
   built board's stack is bench protocol T-02.
2. **A production node entry point — ADOPTED 2026-12-10.** `main()`
   with config file, start-up checks (Python version, ledger load
   and chain verification), node start/stop ledgered, clean exit;
   opens no port of itself. The service examples in §§2–4 still show
   `battery.py` as the worked example until code adoption.
3. **A stated Python version requirement — ADOPTED 2026-12-10
   (§1.1).** Python 3.12 or later; 3.12.3 is the verified
   environment.
4. **Ledger persistence format — ADOPTED 2026-12-10 (§1.4).**
   Append-only JSON Lines, fsync per append, chain verified on
   load, rotation by size with the chain continuing across files,
   quorum anchors as entries in the same file.
5. **Key persistence format — ADOPTED 2026-12-10 (§§1.3, 5.2).**
   Principal, address, public key and seed location; no plaintext
   seed without an explicit development flag; mode 0600. Production
   custody remains secure elements, by design intent.
6. **Cross-host enrolment procedure — ADOPTED 2026-12-10 (§1.3).**
   The packet, the fingerprint comparison, and the five-step
   procedure around the 7-of-11 council act.
7. **Time source — ADOPTED 2026-12-10.** Host clock offset against
   the site's named NTP source held within **90 s** (10% of the
   Verifier's 900 s freshness window), checked at node start and
   ledgered; beyond that, sensor intake refuses rather than
   misjudging freshness. Ordinary NTP holds offsets orders of
   magnitude inside this; the budget exists so a broken clock fails
   loudly.
8. **Windows/macOS bench runs — still open.** Cannot close on paper
   from this machine. The procedures are written; the first node on
   each platform is a test node and runs the full battery, as §0
   states. Named here so it is not mistaken for closed.

---

*End of deployment notes, Rev B, 2026-12-10, rewritten under Brian's
order; the original stands untouched beside this revision, and this
revision is adopted as the record by Brian's ruling, 2026-12-10.
Companion
files: `lattice_ai_infrastructure.md`, `lattice_255_white_sheet.png`,
and the code at `~/workspace/lattice_ai/`. No monetary figures appear
in these notes.*
