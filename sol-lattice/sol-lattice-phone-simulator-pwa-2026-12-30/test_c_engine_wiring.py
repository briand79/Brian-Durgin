"""C engine wiring tests for the phone simulator PWA page.

The page embeds sol_c_engine.js (Plane Base Omega C core as WebAssembly,
package sol-lattice/galactus255-c-engine-wasm-2027-01-01) verbatim, plus a
CEngineBridge in the core script and a C engine panel. Contract (from the
C engine package README): show "C engine: live" only when
SolCEngine.available is true; if the module cannot load, the C verdicts are
disabled and the page says so plainly; a page-side verdict is never
presented as a C verdict.
"""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PAGE = HERE / "phone_simulator_omega_prime.html"
ENGINE_FILE = HERE / ".." / "galactus255-c-engine-wasm-2027-01-01" / "sol_c_engine.js"
NODE = shutil.which("node")

DRIVER = r"""
const fs = require("fs");
const vm = require("vm");
const files = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const sandbox = {console, TextEncoder, TextDecoder, atob, Buffer, setTimeout, Promise};
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
for (const f of files) vm.runInContext(fs.readFileSync(f, "utf8"), sandbox, {filename: f});
const S = sandbox.SolLatticePhoneSim;
const B = S && S.CEngineBridge;
(async () => {
  const out = {hasBridge: !!B};
  if (!B) { process.stdout.write(JSON.stringify(out)); return; }
  out.statusBefore = B.status();
  out.lawBeforeLoad = B.lawGate(0, 100);
  out.loadOk = await B.load();
  out.status = B.status();
  if (out.loadOk) {
    out.lawPass = B.lawGate(0, 100);
    out.lawSol = B.lawGate(0, 0);
    out.lawBad = B.lawGate(9, 100);
    out.addr0 = B.address(0);
    out.addr1 = B.address(1);
    out.addr256 = B.address(256);
    out.quorum6 = B.quorum(6, 11);
    out.quorum7 = B.quorum(7, 11);
    out.quorumMask127 = B.quorumMask(127);
    out.admitOk = B.admit(100, 0, 1, true, true, "HELLO");
    out.admitReplay = B.admit(100, 0, 1, true, true, "HELLO");
    out.admitAead = B.admit(100, 0, 2, false, true, "HELLO");
    out.admitMldsa = B.admit(100, 0, 3, true, false, "HELLO");
    out.admitSecond = B.admit(100, 0, 2, true, true, "WORLD");
    out.ledger = B.ledger();
  }
  process.stdout.write(JSON.stringify(out));
})().catch((e) => { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
"""


def page_text():
    return PAGE.read_text(encoding="utf-8")


def scripts():
    return re.findall(r"<script>(.*?)</script>", page_text(), re.S)


def core_script():
    for body in scripts():
        if "SolLatticePhoneSim" in body and "FACILITY_PROFILES" in body:
            return body
    raise AssertionError("core script not found")


def engine_script():
    for body in scripts():
        if "SOL_ENGINE_WASM_B64" in body:
            return body
    raise AssertionError("embedded C engine script not found")


def run_driver(tmp_path, bodies):
    files = []
    for i, body in enumerate(bodies):
        p = tmp_path / f"s{i}.js"
        p.write_text(body, encoding="utf-8")
        files.append(str(p))
    driver = tmp_path / "driver.js"
    driver.write_text(DRIVER, encoding="utf-8")
    lst = tmp_path / "list.json"
    lst.write_text(json.dumps(files), encoding="utf-8")
    proc = subprocess.run([NODE, str(driver), str(lst)], capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def test_engine_embedded_verbatim():
    engine = ENGINE_FILE.read_text(encoding="utf-8")
    assert engine_script().strip() == engine.strip()


def test_panel_present_and_starts_disabled():
    text = page_text()
    assert 'id="c-engine-panel"' in text
    assert 'id="c-engine-status"' in text
    assert "C engine: live" in text  # bridge status string, shown only when live
    assert "C-engine verdicts are disabled" in text  # plain unavailable wording
    panel = text[text.index('id="c-engine-panel"'):text.index("</main>")]
    for cid in ["c-law", "c-law-act", "c-law-run", "c-act", "c-act-run",
                "c-q-approvals", "c-q-total", "c-q-run", "c-ad-dst", "c-ad-law",
                "c-ad-nonce", "c-ad-aead", "c-ad-mldsa", "c-ad-payload", "c-ad-run",
                "c-led-run"]:
        assert f'id="{cid}"' in panel, cid
    # every panel control starts disabled; only a live engine enables them
    for tag in re.findall(r"<(?:input|select|button)[^>]*>", panel):
        if "c-engine-status" not in tag:
            assert "disabled" in tag, tag


def test_bridge_verdicts_come_from_c_engine(tmp_path):
    out = run_driver(tmp_path, [engine_script(), core_script()])
    assert out["hasBridge"] is True
    assert out["statusBefore"]["live"] is False  # not live before load
    assert out["lawBeforeLoad"]["available"] is False  # disabled, no page-side verdict
    assert out["loadOk"] is True
    assert out["status"] == {"state": "live", "live": True, "message": "C engine: live"}
    # Eight Laws gate (C sol_law_gate)
    assert out["lawPass"]["status"] == 0
    assert out["lawSol"]["status"] == 2
    assert out["lawBad"]["status"] == 5
    # Addressability + band (C sol_require_addressable / sol_band_for_act)
    assert out["addr0"]["status"] == 2 and out["addr0"]["band"] == "none"
    assert out["addr1"]["status"] == 0 and out["addr1"]["band"] == "command"
    assert out["addr1"]["bandFirst"] == 1 and out["addr1"]["bandLast"] == 15
    assert out["addr256"]["status"] == 3
    # Quorum (C sol_hw_quorum_check)
    assert out["quorum6"]["status"] == 8 and out["quorum6"]["pass"] is False
    assert out["quorum7"]["status"] == 0 and out["quorum7"]["pass"] is True
    assert out["quorumMask127"]["count"] == 7 and out["quorumMask127"]["pass"] is True
    # Envelope admission, both-required (C envelope path; modeled crypto verdicts)
    assert out["admitOk"]["status"] == 0 and out["admitOk"]["index"] == 0
    assert out["admitReplay"]["status"] == 7
    assert out["admitAead"]["status"] == 1001 and out["admitAead"]["modeled"] is True
    assert out["admitAead"]["label"] == "modeled verdict (simulation)"
    assert out["admitMldsa"]["status"] == 1002 and out["admitMldsa"]["modeled"] is True
    # a modeled refusal does not consume the nonce: nonce 2 still admits
    assert out["admitSecond"]["status"] == 0 and out["admitSecond"]["index"] == 1
    # Ledger (C sol_ledger_verify)
    assert out["ledger"]["count"] == 2 and out["ledger"]["chainValid"] is True


def test_bridge_unavailable_without_engine(tmp_path):
    out = run_driver(tmp_path, [core_script()])
    assert out["hasBridge"] is True
    assert out["loadOk"] is False
    assert out["status"]["live"] is False
    assert "disabled" in out["status"]["message"]
    assert out["lawBeforeLoad"]["available"] is False
