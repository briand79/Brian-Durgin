/*
 * sol_c_engine.js - the Plane Base Omega C core, compiled to WebAssembly
 * and embedded as base64, with a small JavaScript facade.
 *
 * GENERATED FILE - do not edit by hand. Source of truth:
 *   sol_c_engine_facade.js (this facade) + the unmodified C package
 *   PLANE_BASE_OMEGA_C_REST_2026-12-15, joined by make_facade.js
 *   (run build_engine.sh to regenerate).
 *
 * Every verdict method below calls the real C code running in the page:
 *   sol_law_gate                    (Eight Laws gate)
 *   sol_hw_quorum_check             (7-of-11 quorum)
 *   sol_os_make_envelope_simulation (envelope, law gate, replay protection)
 *   sol_os_dispatch_simulation      (envelope dispatch + ledger append)
 *   sol_ledger_verify               (ledger hash-chain verification)
 *   sol_sim_digest64                (ledger digest)
 *
 * Envelope admission is BOTH-REQUIRED: the AEAD verdict AND the ML-DSA-87
 * verdict must both pass. Those two crypto verdicts are MODELED inputs
 * (simulation): the C core's real sign/seal entry points refuse by design
 * because keys are USER_SUPPLY and no hardware is present. Modeled refusal
 * codes: 1001 = AEAD modeled FAIL, 1002 = ML-DSA-87 modeled FAIL. All other
 * codes are the C package's own sol_status_t values.
 *
 * If the module cannot load, SolCEngine.available is false and every
 * verdict method throws. Callers must check .available and disable the
 * affected verdicts - never present a page-side verdict as a C verdict.
 */
"use strict";

var SOL_ENGINE_WASM_B64 = `AGFzbQEAAAABXA1gAX8Bf2ACf38Bf2ADf39+AX5gBX9/f39/AX9gBH9/f38Bf2AHf39/f39/fwF/
YAR+f39/AX5gA39/fwF/YAABf2AGf39/f39/AX9gAAF+YAF/AX5gA39/fwF+AywrAAEBAgMEAQUG
AAQFBwEEAAgICAABAAgICAAAAQQJCAoICggAAAALCwAMAQQFAXABAQEFAwEAAgYIAX8BQYCABAsH
sAQcBm1lbW9yeQIAC3NvbGVuZ19pbml0AA8Pc29sZW5nX25vZGVfYWN0ABAOc29sZW5nX3NjcmF0
Y2gAERJzb2xlbmdfc2NyYXRjaF9jYXAAEhpzb2xlbmdfcmVxdWlyZV9hZGRyZXNzYWJsZQATD3Nv
bGVuZ19sYXdfZ2F0ZQAUE3NvbGVuZ19iYW5kX2Zvcl9hY3QAFQtzb2xlbmdfYmFuZAAWEXNvbGVu
Z19iYW5kX2ZpcnN0ABcQc29sZW5nX2JhbmRfbGFzdAAYE3NvbGVuZ19xdW9ydW1fY291bnQAGRJz
b2xlbmdfcXVvcnVtX21hc2sAGhNzb2xlbmdfcXVvcnVtX2NoZWNrABsWc29sZW5nX2xhdzdfc3Vj
Y2Vzc2lvbgAcFXNvbGVuZ19lbnZlbG9wZV9hZG1pdAAdEXNvbGVuZ19sYXN0X2luZGV4AB4Pc29s
ZW5nX2xhc3RfdGFnAB8Tc29sZW5nX2xlZGdlcl9jb3VudAAgEnNvbGVuZ19sZWRnZXJfaGVhZAAh
FHNvbGVuZ19sZWRnZXJfdmVyaWZ5ACIQc29sZW5nX2VudHJ5X3NyYwAjEHNvbGVuZ19lbnRyeV9k
c3QAJBBzb2xlbmdfZW50cnlfbGF3ACURc29sZW5nX2VudHJ5X3ByZXYAJhNzb2xlbmdfZW50cnlf
ZGlnZXN0ACcUc29sZW5nX2xlZGdlcl90YW1wZXIAKA9zb2xlbmdfZGlnZXN0NjQAKQrTHCspAAJA
IAANAEECDwsCQCAAQYACRw0AQQMPC0EEQQAgAEGAfmpBgX5JGwvBAQACQCAADQBBAg8LAkAgAEGA
AkcNAEEDDwsCQCAAQYB+akGBfk8NAEEEDwsCQCABDQBBAQ8LAkACQCAAQQ9LDQBBgICEgAAhAAwB
CwJAIABB4ABPDQBBlICEgAAhAAwBCwJAIABBpgFPDQBBqICEgAAhAAwBCwJAIABB2AFPDQBBvICE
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
b24AcmVzdG9yYXRpb24AbW9uaXRvcmluZwBzY2llbmNlAGNvbW1hbmQAMTkyLjE2OC44LjAvMjQA
MTkyLjE2OC45Ni4wLzI0ADE5Mi4xNjguMTYuMC8yNAAxMC4xNjguMC4wLzI0ADEwLjI0Ni4wLjAv
MjQAMTAuMjE2LjAuMC8yNAAAjgcEbmFtZQAQD3NvbF9lbmdpbmUud2FzbQHUBisAF3NvbF9yZXF1
aXJlX2FkZHJlc3NhYmxlARBzb2xfYmFuZF9mb3JfYWN0Agxzb2xfbGF3X2dhdGUDEHNvbF9zaW1f
ZGlnZXN0NjQEF3NvbF9kcml2ZXJfcmVnaXN0cnlfYWRkBRtzb2xfbmV0d29ya19zZW5kX3NpbXVs
YXRpb24GD3NvbF9sZWRnZXJfaW5pdAcRc29sX2xlZGdlcl9hcHBlbmQIDWxlZGdlcl9kaWdlc3QJ
EXNvbF9sZWRnZXJfdmVyaWZ5Cgtzb2xfb3NfaW5pdAsfc29sX29zX21ha2VfZW52ZWxvcGVfc2lt
dWxhdGlvbgwac29sX29zX2Rpc3BhdGNoX3NpbXVsYXRpb24NE3NvbF9od19xdW9ydW1fY2hlY2sO
GHNvbF9sYXc3X3N1Y2Nlc3Npb25fZ2F0ZQ8Lc29sZW5nX2luaXQQD3NvbGVuZ19ub2RlX2FjdBEO
c29sZW5nX3NjcmF0Y2gSEnNvbGVuZ19zY3JhdGNoX2NhcBMac29sZW5nX3JlcXVpcmVfYWRkcmVz
c2FibGUUD3NvbGVuZ19sYXdfZ2F0ZRUTc29sZW5nX2JhbmRfZm9yX2FjdBYLc29sZW5nX2JhbmQX
EXNvbGVuZ19iYW5kX2ZpcnN0GBBzb2xlbmdfYmFuZF9sYXN0GRNzb2xlbmdfcXVvcnVtX2NvdW50
GhJzb2xlbmdfcXVvcnVtX21hc2sbE3NvbGVuZ19xdW9ydW1fY2hlY2scFnNvbGVuZ19sYXc3X3N1
Y2Nlc3Npb24dFXNvbGVuZ19lbnZlbG9wZV9hZG1pdB4Rc29sZW5nX2xhc3RfaW5kZXgfD3NvbGVu
Z19sYXN0X3RhZyATc29sZW5nX2xlZGdlcl9jb3VudCESc29sZW5nX2xlZGdlcl9oZWFkIhRzb2xl
bmdfbGVkZ2VyX3ZlcmlmeSMQc29sZW5nX2VudHJ5X3NyYyQQc29sZW5nX2VudHJ5X2RzdCUQc29s
ZW5nX2VudHJ5X2xhdyYRc29sZW5nX2VudHJ5X3ByZXYnE3NvbGVuZ19lbnRyeV9kaWdlc3QoFHNv
bGVuZ19sZWRnZXJfdGFtcGVyKQ9zb2xlbmdfZGlnZXN0NjQqBnN0cmNtcAcSAQAPX19zdGFja19w
b2ludGVyCQoBAAcucm9kYXRhAGcJcHJvZHVjZXJzAQxwcm9jZXNzZWQtYnkBDFVidW50dSBjbGFu
Z0AyMy4xLjggKCsrMjAyNjEyMDEwNzQwMjUrMDdkMWVlZDc4M2YzLTF+ZXhwMX4yMDI2MTIwMTE5
NDAzNi4xMDQpAJQBD3RhcmdldF9mZWF0dXJlcwgrC2J1bGstbWVtb3J5Kw9idWxrLW1lbW9yeS1v
cHQrFmNhbGwtaW5kaXJlY3Qtb3ZlcmxvbmcrCm11bHRpdmFsdWUrD211dGFibGUtZ2xvYmFscysT
bm9udHJhcHBpbmctZnB0b2ludCsPcmVmZXJlbmNlLXR5cGVzKwhzaWduLWV4dA==`;

var SolCEngine = (function () {
  var exports = null;
  var memory = null;

  function u64hex(v) {
    var u = BigInt.asUintN(64, v);
    return ("0000000000000000" + u.toString(16)).slice(-16);
  }
  function need() {
    if (!exports) throw new Error("SOL C engine unavailable");
  }
  function writePayload(str) {
    var bytes = new TextEncoder().encode(str);
    var cap = exports.soleng_scratch_cap();
    if (bytes.length > cap) throw new Error("payload too long for C engine scratch buffer");
    new Uint8Array(memory.buffer).set(bytes, exports.soleng_scratch());
    return bytes.length;
  }

  var api = {
    available: false,
    ERR_AEAD_MODEL: 1001,
    ERR_MLDSA_MODEL: 1002,
    STATUS_NAMES: {
      0: "SOL_OK", 1: "SOL_ERR_ARG", 2: "SOL_ERR_SOL", 3: "SOL_ERR_LOOPBACK",
      4: "SOL_ERR_ACT", 5: "SOL_ERR_LAW", 6: "SOL_ERR_CONTROL",
      7: "SOL_ERR_REPLAY", 8: "SOL_ERR_STATE", 9: "SOL_ERR_CAPACITY",
      10: "SOL_ERR_DIGEST", 11: "SOL_ERR_ROLLBACK",
      12: "SOL_ERR_USER_SUPPLY", 13: "SOL_ERR_HARDWARE",
      1001: "AEAD_MODELED_FAIL", 1002: "MLDSA_MODELED_FAIL"
    },
    statusName: function (code) {
      return api.STATUS_NAMES[code] || ("STATUS_" + code);
    },
    load: function () {
      if (exports) return Promise.resolve(true);
      try {
        var b64 = SOL_ENGINE_WASM_B64.replace(/\s+/g, "");
        var bin;
        if (typeof atob === "function") {
          var s = atob(b64);
          bin = new Uint8Array(s.length);
          for (var i = 0; i < s.length; i++) bin[i] = s.charCodeAt(i);
        } else {
          bin = new Uint8Array(Buffer.from(b64, "base64"));
        }
        return WebAssembly.instantiate(bin, {}).then(function (res) {
          exports = res.instance.exports;
          memory = exports.memory;
          api.available = true;
          api._exports = exports;
          return true;
        }).catch(function () {
          api.available = false;
          return false;
        });
      } catch (e) {
        api.available = false;
        return Promise.resolve(false);
      }
    },
    init: function (nodeAct) { need(); return exports.soleng_init(nodeAct | 0); },
    nodeAct: function () { need(); return exports.soleng_node_act(); },
    requireAddressable: function (act) { need(); return exports.soleng_require_addressable(act | 0); },
    lawGate: function (law, act) { need(); return exports.soleng_law_gate(law | 0, act | 0); },
    bandForAct: function (act) {
      need();
      var st = exports.soleng_band_for_act(act | 0);
      return { status: st, band: exports.soleng_band(), first: exports.soleng_band_first(), last: exports.soleng_band_last() };
    },
    quorumCount: function (mask) { need(); return exports.soleng_quorum_count(mask >>> 0); },
    quorumMask: function (mask) { need(); return exports.soleng_quorum_mask(mask >>> 0); },
    quorumCheck: function (approvals, total) { need(); return exports.soleng_quorum_check(approvals | 0, total | 0); },
    law7Succession: function (congress, approvals, total, usb) {
      need();
      return exports.soleng_law7_succession(congress | 0, approvals | 0, total | 0, usb | 0);
    },
    envelopeAdmit: function (dstAct, law, nonce, aeadOk, mldsaOk, payload) {
      need();
      var len = writePayload(String(payload));
      var st = exports.soleng_envelope_admit(dstAct | 0, law | 0, nonce >>> 0, aeadOk ? 1 : 0, mldsaOk ? 1 : 0, len);
      return { status: st, index: Number(exports.soleng_last_index()), tag: u64hex(exports.soleng_last_tag()) };
    },
    ledgerCount: function () { need(); return exports.soleng_ledger_count(); },
    ledgerHead: function () { need(); return u64hex(exports.soleng_ledger_head()); },
    ledgerVerify: function () { need(); return exports.soleng_ledger_verify(); },
    ledgerEntry: function (i) {
      need();
      return {
        src: exports.soleng_entry_src(i | 0), dst: exports.soleng_entry_dst(i | 0),
        law: exports.soleng_entry_law(i | 0),
        prev: u64hex(exports.soleng_entry_prev(i | 0)), digest: u64hex(exports.soleng_entry_digest(i | 0))
      };
    },
    ledgerTamper: function (i) { need(); return exports.soleng_ledger_tamper(i | 0); },
    digest64: function (payload, seedHex) {
      need();
      var len = writePayload(String(payload));
      var seed = BigInt("0x" + String(seedHex));
      var lo = Number(seed & 0xffffffffn), hi = Number((seed >> 32n) & 0xffffffffn);
      return u64hex(exports.soleng_digest64(len, lo, hi));
    }
  };
  return api;
})();

if (typeof module !== "undefined" && module.exports) { module.exports = SolCEngine; }
