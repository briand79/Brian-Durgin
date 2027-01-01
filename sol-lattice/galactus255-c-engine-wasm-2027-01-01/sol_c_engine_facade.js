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

var SOL_ENGINE_WASM_B64 = `__SOL_ENGINE_WASM_B64__`;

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
