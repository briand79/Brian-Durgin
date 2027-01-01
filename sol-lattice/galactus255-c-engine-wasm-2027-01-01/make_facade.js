/* make_facade.js - splice sol_engine.wasm (base64) into the facade template.
 * Usage: node make_facade.js [wasm-path] [out-path] */
"use strict";
const fs = require("fs");
const wasmPath = process.argv[2] || "build/sol_engine.wasm";
const outPath = process.argv[3] || "sol_c_engine.js";
const facadePath = "sol_c_engine_facade.js";
const b64 = fs.readFileSync(wasmPath).toString("base64");
const chunked = b64.match(/.{1,76}/g).join("\n");
let src = fs.readFileSync(facadePath, "utf8");
if (!src.includes("__SOL_ENGINE_WASM_B64__")) { console.error("placeholder missing in facade"); process.exit(1); }
src = src.split("__SOL_ENGINE_WASM_B64__").join(chunked);
fs.writeFileSync(outPath, src);
console.log("wrote " + outPath + " (" + src.length + " bytes, wasm " + fs.statSync(wasmPath).size + " bytes)");
