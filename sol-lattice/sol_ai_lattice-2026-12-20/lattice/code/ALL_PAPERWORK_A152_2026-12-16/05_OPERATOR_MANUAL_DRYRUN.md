# Operator manual (dry-run edition)

Daily: check node health, ledger head, replay store, time sync.
Orders: signed envelope only, UDP 50255, Acts 1-255, Sol 0 refused,
Act 256 loopback only. Critical actions need 7-of-11 quorum and
operator physical-chip permission; AI adapters advise, never act.
Zero barrier: observation/records only; never utility control/SCADA.
Incidents: all-stop first, preserve ledger/logs, zeroize only on
Brian order or confirmed compromise, revoke enrolment, re-key on
Brian hardware only. Updates: signed, A/B slots, rollback tested in
simulation; never update all nodes at once. Keys, endpoints and
certificates are USER_SUPPLY; Muse never generates real keys.
