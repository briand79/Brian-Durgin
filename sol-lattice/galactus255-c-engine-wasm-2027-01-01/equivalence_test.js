/*
 * equivalence_test.js - proves the WebAssembly C engine and the native C
 * engine return identical verdicts over one shared case list.
 *
 * Both sides run the SAME bridge (sol_engine_bridge.c) over the SAME
 * unmodified Plane Base Omega C package: natively through sol_engine_cli,
 * and in WebAssembly through the shipped sol_c_engine.js facade (the exact
 * file the simulator pages load). Cases with a deterministic verdict also
 * carry an expected value, so the check is native == wasm == expected,
 * not just native == wasm.
 *
 * Usage: node equivalence_test.js [path-to-sol_engine_cli]
 * Exit code 0 only if every case matches.
 */
"use strict";
const { execFileSync } = require("child_process");
const path = require("path");

const CLI = process.argv[2] || path.join(__dirname, "build", "sol_engine_cli");
const SolCEngine = require(path.join(__dirname, "sol_c_engine.js"));

/* [command, expected-line | {admit:[status,index]} | null(equality only)] */
const CASES = [
  ["init 8", "0"],
  ["addr 0", "2"], ["addr 256", "3"], ["addr 1", "0"], ["addr 255", "0"],
  ["addr 257", "4"], ["addr -5", "4"],
  ["law 0 0", "2"], ["law 0 100", "0"], ["law 8 255", "0"],
  ["law 8 256", "3"], ["law 9 100", "5"], ["law -1 100", "5"],
  ["band 1", "0 0 1 15"], ["band 15", "0 0 1 15"], ["band 16", "0 1 16 95"],
  ["band 96", "0 2 96 165"], ["band 166", "0 3 166 215"],
  ["band 216", "0 4 216 245"], ["band 246", "0 5 246 255"],
  ["band 0", "2 6 -1 -1"],
  ["quorum 63", "8 6"], ["quorum 127", "0 7"], ["quorum 2047", "0 11"],
  ["quorum 0", "8 0"], ["quorum 4095", "0 11"],
  ["qcheck 6 11", "8"], ["qcheck 7 11", "0"], ["qcheck 11 11", "0"],
  ["qcheck 7 10", "1"], ["qcheck 12 11", "1"],
  ["law7 0 11 11 1", "12"], ["law7 1 7 11 0", "12"],
  ["law7 1 7 11 1", "0"], ["law7 1 6 11 1", "8"],
  ["digest 0000000000000000 SOL", null],
  ["digest 0000000000000001 SOL", null],
  ["admit 100 0 1 1 1 HELLO", { admit: [0, 0] }],
  ["admit 100 0 1 1 1 HELLO", { admit: [7, 0] }],
  ["admit 100 0 2 0 1 HELLO", { admit: [1001, 0] }],
  ["admit 100 0 3 1 0 HELLO", { admit: [1002, 0] }],
  ["admit 100 0 4 0 0 HELLO", { admit: [1001, 0] }],
  ["admit 100 0 2 1 1 WORLD", { admit: [0, 1] }],
  ["admit 0 0 5 1 1 HELLO", { admit: [2, 1] }],
  ["admit 256 0 6 1 1 HELLO", { admit: [3, 1] }],
  ["admit 300 0 7 1 1 HELLO", { admit: [4, 1] }],
  ["admit 100 9 8 1 1 HELLO", { admit: [5, 1] }],
  ["admit 255 8 9 1 1 SCIENCE", { admit: [0, 2] }],
  ["count", "3"], ["verify", "1"], ["head", null],
  ["entry 0", null], ["entry 1", null], ["entry 2", null],
  ["entry 3", "-1 -1 -1 0000000000000000 0000000000000000"],
  ["tamper 1", "0"], ["verify", "0"], ["tamper 9", "-1"],
  ["init 8", "0"], ["verify", "1"], ["count", "0"]
];

function runNative() {
  const input = CASES.map(c => c[0]).join("\n") + "\n";
  const out = execFileSync(CLI, [], { input, encoding: "utf8" });
  return out.split("\n").filter((l, i, a) => !(i === a.length - 1 && l === ""));
}

function runWasm() {
  const E = SolCEngine;
  const lines = [];
  for (const [cmd] of CASES) {
    const p = cmd.split(/\s+/);
    const op = p[0];
    if (op === "init") lines.push(String(E.init(Number(p[1]))));
    else if (op === "addr") lines.push(String(E.requireAddressable(Number(p[1]))));
    else if (op === "law") lines.push(String(E.lawGate(Number(p[1]), Number(p[2]))));
    else if (op === "band") { const b = E.bandForAct(Number(p[1])); lines.push(`${b.status} ${b.band} ${b.first} ${b.last}`); }
    else if (op === "quorum") { const m = Number(p[1]); lines.push(`${E.quorumMask(m)} ${E.quorumCount(m)}`); }
    else if (op === "qcheck") lines.push(String(E.quorumCheck(Number(p[1]), Number(p[2]))));
    else if (op === "law7") lines.push(String(E.law7Succession(Number(p[1]), Number(p[2]), Number(p[3]), Number(p[4]))));
    else if (op === "digest") lines.push(E.digest64(p[2], p[1]));
    else if (op === "admit") {
      const r = E.envelopeAdmit(Number(p[1]), Number(p[2]), Number(p[3]), Number(p[4]) === 1, Number(p[5]) === 1, p[6]);
      lines.push(`${r.status} ${r.index} ${r.tag}`);
    }
    else if (op === "count") lines.push(String(E.ledgerCount()));
    else if (op === "verify") lines.push(String(E.ledgerVerify()));
    else if (op === "head") lines.push(E.ledgerHead());
    else if (op === "entry") { const e = E.ledgerEntry(Number(p[1])); lines.push(`${e.src} ${e.dst} ${e.law} ${e.prev} ${e.digest}`); }
    else if (op === "tamper") lines.push(String(E.ledgerTamper(Number(p[1]))));
    else lines.push("BADCMD");
  }
  return lines;
}

(async () => {
  const okLoad = await SolCEngine.load();
  if (!okLoad || !SolCEngine.available) { console.error("WASM engine failed to load"); process.exit(1); }
  const native = runNative();
  const wasm = runWasm();
  if (native.length !== CASES.length || wasm.length !== CASES.length) {
    console.error(`line count mismatch: cases=${CASES.length} native=${native.length} wasm=${wasm.length}`);
    process.exit(1);
  }
  let fails = 0;
  console.log("| # | case | native | wasm | expected | result |");
  console.log("|---|------|--------|------|----------|--------|");
  CASES.forEach(([cmd, expected], i) => {
    const n = native[i], w = wasm[i];
    let expOk = true, expText = "-";
    if (typeof expected === "string") { expOk = (n === expected && w === expected); expText = expected; }
    else if (expected && expected.admit) {
      const [s, idx] = expected.admit;
      const parse = l => l.split(" ").map((v, j) => j < 2 ? Number(v) : v);
      const pn = parse(n), pw = parse(w);
      expOk = pn[0] === s && pn[1] === idx && pw[0] === s && pw[1] === idx;
      expText = `status=${s} index=${idx} tag=*`;
    }
    const same = n === w;
    const pass = same && expOk;
    if (!pass) fails++;
    console.log(`| ${i + 1} | \`${cmd}\` | \`${n}\` | \`${w}\` | ${expText} | ${pass ? "MATCH" : "MISMATCH"} |`);
  });
  console.log(`\n${CASES.length - fails}/${CASES.length} cases identical (native == wasm${CASES.some(c => c[1]) ? " == expected where deterministic" : ""})`);
  process.exit(fails ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
