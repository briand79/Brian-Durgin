# LATTICE-AI-255 — Cross-Platform Deployment Notes
## Standing a Lattice Node Up on Linux, Windows and macOS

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
- The code names **no explicit Python version requirement**. It is
  developed and battery-verified under **Python 3.12.3** on Linux. It
  uses `dataclasses` and f-strings, so any Python 3.7 or later satisfies
  the language features it uses — but 3.12.3 is the only version with a
  battery record behind it, and a deployer choosing another version
  should re-run every battery on that version before trusting the node.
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
- **In this reference build, secret keys live in memory only** — they
  are generated at start-up and never written to disk. The production
  design keeps them in unit secure elements and the gateway's locked
  supervisory memory. Section 5 covers what this means for deployment.

### 1.4 The ledger

- The Law 6 transparency ledger is **append-only and hash-chained**
  (SHA-256). Every verdict, severance, update step, override, zeroize
  and execution is an entry; altering any recorded entry breaks the
  chain and is detectable.
- The ledger is further anchored by **quorum-signed checkpoints**:
  7-of-11 quorum members sign {sequence, tip}, so a wholesale ledger
  rewrite with recomputed hashes is still rejected (Red Team Act 30).
- In the reference build the ledger lives in memory for the life of the
  process. A production deployment that persists it should persist the
  checkpoint signatures with it — a ledger file without its quorum
  checkpoints is not self-authenticating. (See Open Items.)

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

### 1.6 Transport — the honest gap

**The design fixes no transport and no port.** The reference build runs
the whole lattice in one process; per the spec, "the protocols
(attestation, severance, pathway) are written as message flows so they
can be lifted onto real transports unchanged" — but no socket, protocol
or port number is named anywhere in the code or the spec, and the
routing module states it directly: "the semantics are real, the
transport is modelled in-process."

Therefore:

- **Choosing the wire transport** (for example TCP or UDP sockets, or a
  message bus) **and its port is a deployment decision that has not yet
  been made.** These notes do not invent one.
- Until that decision is made and recorded, every platform's firewall
  posture below is the same: **no inbound lattice port is opened**,
  because none exists yet. When the transport is chosen, exactly one
  documented port gets opened, on the record, and these notes should be
  revised in the same act.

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
one of the Open Items in §7; whatever entry point is chosen takes this
line's place, unchanged in every other respect.)

Manage it with the standard tools:

```
sudo systemctl daemon-reload
sudo systemctl enable --now lattice-node.service
sudo systemctl status lattice-node.service
sudo journalctl -u lattice-node.service
```

### 2.3 Firewall

With no transport port fixed (§1.6), the correct posture is default-deny
inbound with nothing lattice-specific opened. On a host using `ufw`:

```
sudo ufw default deny incoming
sudo ufw status verbose
```

On a host using `nftables` directly, the equivalent is a drop policy on
the input chain of the `inet filter` table. When the transport decision
is made, one rule is added for the one chosen port, restricted to the
lattice's own hosts where the deployment allows it.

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

Windows Defender Firewall: leave the inbound default (block) as it is.
No lattice rule is created until the transport decision (§1.6) names a
port; at that point a single inbound rule, scoped to that port and to
the lattice hosts' addresses, is created — for example with
`New-NetFirewallRule` in an elevated PowerShell — and recorded in these
notes' revision.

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
filter. With no transport port fixed (§1.6), neither gets a
lattice-specific opening: the Application Firewall stays in its default
posture for unsigned inbound services, and no `pf` rule is added. When
the transport is chosen, the opening is made in `pf` (a single pass rule
for the one port, anchored and recorded), which is the layer that can
scope by source address.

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
taken knowingly, and should be recorded as one. If keys are persisted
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
2. **One-machine reference.** The verified stack runs the 255 nodes in
   one process. Splitting nodes across real hosts is precisely the
   transport step that has not been taken (§1.6); these notes prepare
   the hosts, they do not claim the split is proven.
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

## 7. Open items — what a deployer still needs that the code and spec do not yet give

Found while writing these notes; listed, not invented:

1. **Transport and port.** No wire transport or port is fixed anywhere
   in the code or spec (§1.6). This is the single largest deployment
   decision outstanding; the network semantics are ready for it.
2. **A production node entry point.** The README documents `battery.py`
   as the runnable entry. There is no `main` / daemon entry point that
   stands a single node up and serves; the service examples in §§2–4
   therefore use `battery.py` as the worked example.
3. **A stated Python version requirement.** None exists in the code,
   README or spec; 3.12.3 is the verified environment, not a stated
   requirement (§1.1).
4. **Ledger persistence format.** The ledger is in-memory in the
   reference build; no on-disk format, file location or rotation rule
   is specified for a persisted ledger (§§1.4, 5.3 assume one will be
   chosen).
5. **Key persistence format.** Likewise unspecified — by design intent
   (secure elements / locked memory in production), but a file-based
   deployment has no specified format to follow (§5.2).
6. **Cross-host enrolment procedure.** The council enrolment act is
   specified cryptographically; the operational procedure for enrolling
   a node on a second physical host (who carries what, where) is not
   written anywhere yet.
7. **Time source.** Verifier sensor readings carry a 900-second
   freshness window, which silently assumes hosts' clocks agree. No
   time-synchronisation requirement (for example NTP) is stated in the
   code or spec; a multi-host deployment needs one named.

---

*End of deployment notes. Companion files: `lattice_ai_infrastructure.md`,
`lattice_255_white_sheet.png`, and the code at `~/workspace/lattice_ai/`.*
