import json
import re
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
COPIES = [
    HERE / "android/app/src/main/assets/www/index.html",
    HERE / "android/app/src/main/assets/www/phone_simulator_omega_prime.html",
    HERE / "ios/SolLatticeOmegaPrime/www/index.html",
    HERE / "ios/SolLatticeOmegaPrime/www/phone_simulator_omega_prime.html",
]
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
  out.lawBeforeLoad = B.lawGate(0, 100);
  out.loadOk = await B.load();
  out.status = B.status();
  if (out.loadOk) {
    out.lawPass = B.lawGate(0, 100);
    out.addr0 = B.address(0);
    out.quorum6 = B.quorum(6, 11);
    out.quorum7 = B.quorum(7, 11);
    out.admitOk = B.admit(100, 0, 1, true, true, "HELLO");
    out.admitAead = B.admit(100, 0, 2, false, true, "HELLO");
    out.ledger = B.ledger();
  }
  process.stdout.write(JSON.stringify(out));
})().catch((e) => { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
"""


def scripts_of(path):
    return re.findall(r"<script>(.*?)</script>", path.read_text(encoding="utf-8"), re.S)


def test_every_copy_embeds_engine_verbatim_and_panel():
    engine = ENGINE_FILE.read_text(encoding="utf-8")
    for copy in COPIES:
        text = copy.read_text(encoding="utf-8")
        bodies = scripts_of(copy)
        embedded = [b for b in bodies if "SOL_ENGINE_WASM_B64" in b]
        assert len(embedded) == 1, copy
        assert embedded[0].strip() == engine.strip(), copy
        assert 'id="c-engine-panel"' in text, copy
        assert 'id="c-engine-status"' in text, copy
        assert "CEngineBridge" in text, copy


def test_bridge_verdicts_from_a_mobile_copy(tmp_path):
    bodies = scripts_of(COPIES[1])
    engine = [b for b in bodies if "SOL_ENGINE_WASM_B64" in b][0]
    core = [b for b in bodies if "SolLatticePhoneSim" in b and "FACILITY_PROFILES" in b][0]
    files = []
    for i, body in enumerate([engine, core]):
        p = tmp_path / ("s" + str(i) + ".js")
        p.write_text(body, encoding="utf-8")
        files.append(str(p))
    driver = tmp_path / "driver.js"
    driver.write_text(DRIVER, encoding="utf-8")
    lst = tmp_path / "list.json"
    lst.write_text(json.dumps(files), encoding="utf-8")
    proc = subprocess.run([NODE, str(driver), str(lst)], capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, proc.stderr
    out = json.loads(proc.stdout)
    assert out["hasBridge"] is True
    assert out["lawBeforeLoad"]["available"] is False
    assert out["loadOk"] is True
    assert out["status"]["live"] is True and out["status"]["message"] == "C engine: live"
    assert out["lawPass"]["status"] == 0
    assert out["addr0"]["status"] == 2
    assert out["quorum6"]["pass"] is False and out["quorum7"]["pass"] is True
    assert out["admitOk"]["status"] == 0
    assert out["admitAead"]["status"] == 1001 and out["admitAead"]["modeled"] is True
    assert out["ledger"]["count"] == 1 and out["ledger"]["chainValid"] is True
