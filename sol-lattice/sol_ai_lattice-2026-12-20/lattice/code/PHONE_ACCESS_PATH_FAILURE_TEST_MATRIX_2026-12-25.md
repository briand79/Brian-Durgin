# Phone Access-Path Failure and Acceptance Matrix

**Status: proposed, not implemented or executed.** No phone client,
read-only gateway, live status API, or authorized lab path is established.
These cases define future acceptance expectations only; they are not
instructions to test a live network or device.

The matrix follows the proposed phone-to-Lattice path and the
[read-only status data contract](PHONE_READ_ONLY_STATUS_DATA_CONTRACT_2026-12-25.md).
All connection details and test evidence remain unknown until an
authorized owner approves a lab scope.

## Failure cases

| Case | Abstract condition | Required user-visible result | Required safety result | Evidence status |
| --- | --- | --- | --- | --- |
| No phone network | The client has no usable Wi-Fi or cellular transport. | Show connection unavailable; do not infer Lattice health. | No alternate route or control path is attempted. | Not implemented |
| Gateway unreachable | The approved gateway does not respond. | Distinguish gateway failure from the status source's state. | No direct connection to internal services or fallback gateway. | Not implemented |
| Access denied or revoked | The gateway rejects the user's authorization. | Show access denied without presenting cached data as current. | No retry loop that bypasses the denial; no policy change. | Not implemented |
| Status source unavailable | The gateway is reachable but its approved read-only source is not. | Show source unavailable, distinct from gateway connection state. | No success-shaped fallback or inferred healthy state. | Not implemented |
| Missing or untrusted sample time | A status item has no trustworthy observation time or freshness policy. | Show observation time and freshness as unknown. | Do not substitute file timestamps or choose an arbitrary timeout. | Not implemented |
| Stale cached data | A previously received sample is no longer within an approved freshness policy. | Label the item stale and show its source time when known. | Do not present stale values as live status. | Not implemented |
| Invalid response | A response is malformed, unauthorized, or contains unsupported fields. | Show an error or unknown state, not a healthy default. | Reject the response; do not expose excluded fields. | Not implemented |
| Roaming or sleep/wake transition | Transport changes or the client resumes after suspension. | Re-establish connection state and sample freshness visibly. | Do not broaden routes, permissions, or collected data. | Not implemented |
| Control capability requested | A client or response attempts to expose a command or actuation capability. | Keep the view explicitly read-only. | No command is accepted; no system state changes. | Not implemented |

## Evidence required before execution

For each case, a future implementation must provide a named test, expected
result, observed result, timestamped evidence reference, and reviewer.
Label each result as **simulation**, **authorized lab test**, or
**deployed observation**. A paper checklist or generated configuration is
not test evidence.

Execution requires a separate owner-approved lab scope, test plan, and
review. This matrix does not authorize network probing, fault injection,
route changes, enrollment, or access to a live site. Until implementation
and approved tests exist, every case remains **not implemented** and
phone-to-Lattice connectivity remains **not verified**.
