# Equivalence results — native C engine vs WebAssembly C engine

Run: 2027-01-01, via `build_engine.sh` + `node equivalence_test.js`.
Toolchain: Ubuntu clang 23.1.8 `--target=wasm32` (freestanding, `-nostdlib`),
gcc (native CLI), Node v24.22.1 (harness).

Native baselines of the unmodified C package, run unchanged in the same
pipeline: `PASS test_sol_runner checks=315`, `PASS test_plane_base_omega
checks=38` — identical before and after this package was built, and the C
package's sha256 set is byte-identical before/after (see build_engine.sh).

Both sides execute the same bridge (`sol_engine_bridge.c`) over the same
unmodified C sources. Status codes are the C package's `sol_status_t`
(0=SOL_OK, 1=ERR_ARG, 2=ERR_SOL, 3=ERR_LOOPBACK, 4=ERR_ACT, 5=ERR_LAW,
6=ERR_CONTROL, 7=ERR_REPLAY, 8=ERR_STATE, 9=ERR_CAPACITY, 10=ERR_DIGEST,
11=ERR_ROLLBACK, 12=ERR_USER_SUPPLY, 13=ERR_HARDWARE) plus the bridge's two
modeled-crypto refusal codes (1001=AEAD modeled FAIL, 1002=ML-DSA-87
modeled FAIL — simulation inputs, labeled as such wherever shown).

| # | case | native | wasm | expected | result |
|---|------|--------|------|----------|--------|
| 1 | `init 8` | `0` | `0` | 0 | MATCH |
| 2 | `addr 0` | `2` | `2` | 2 | MATCH |
| 3 | `addr 256` | `3` | `3` | 3 | MATCH |
| 4 | `addr 1` | `0` | `0` | 0 | MATCH |
| 5 | `addr 255` | `0` | `0` | 0 | MATCH |
| 6 | `addr 257` | `4` | `4` | 4 | MATCH |
| 7 | `addr -5` | `4` | `4` | 4 | MATCH |
| 8 | `law 0 0` | `2` | `2` | 2 | MATCH |
| 9 | `law 0 100` | `0` | `0` | 0 | MATCH |
| 10 | `law 8 255` | `0` | `0` | 0 | MATCH |
| 11 | `law 8 256` | `3` | `3` | 3 | MATCH |
| 12 | `law 9 100` | `5` | `5` | 5 | MATCH |
| 13 | `law -1 100` | `5` | `5` | 5 | MATCH |
| 14 | `band 1` | `0 0 1 15` | `0 0 1 15` | 0 0 1 15 | MATCH |
| 15 | `band 15` | `0 0 1 15` | `0 0 1 15` | 0 0 1 15 | MATCH |
| 16 | `band 16` | `0 1 16 95` | `0 1 16 95` | 0 1 16 95 | MATCH |
| 17 | `band 96` | `0 2 96 165` | `0 2 96 165` | 0 2 96 165 | MATCH |
| 18 | `band 166` | `0 3 166 215` | `0 3 166 215` | 0 3 166 215 | MATCH |
| 19 | `band 216` | `0 4 216 245` | `0 4 216 245` | 0 4 216 245 | MATCH |
| 20 | `band 246` | `0 5 246 255` | `0 5 246 255` | 0 5 246 255 | MATCH |
| 21 | `band 0` | `2 6 -1 -1` | `2 6 -1 -1` | 2 6 -1 -1 | MATCH |
| 22 | `quorum 63` | `8 6` | `8 6` | 8 6 | MATCH |
| 23 | `quorum 127` | `0 7` | `0 7` | 0 7 | MATCH |
| 24 | `quorum 2047` | `0 11` | `0 11` | 0 11 | MATCH |
| 25 | `quorum 0` | `8 0` | `8 0` | 8 0 | MATCH |
| 26 | `quorum 4095` | `0 11` | `0 11` | 0 11 | MATCH |
| 27 | `qcheck 6 11` | `8` | `8` | 8 | MATCH |
| 28 | `qcheck 7 11` | `0` | `0` | 0 | MATCH |
| 29 | `qcheck 11 11` | `0` | `0` | 0 | MATCH |
| 30 | `qcheck 7 10` | `1` | `1` | 1 | MATCH |
| 31 | `qcheck 12 11` | `1` | `1` | 1 | MATCH |
| 32 | `law7 0 11 11 1` | `12` | `12` | 12 | MATCH |
| 33 | `law7 1 7 11 0` | `12` | `12` | 12 | MATCH |
| 34 | `law7 1 7 11 1` | `0` | `0` | 0 | MATCH |
| 35 | `law7 1 6 11 1` | `8` | `8` | 8 | MATCH |
| 36 | `digest 0000000000000000 SOL` | `4397f250b3ccc973` | `4397f250b3ccc973` | - | MATCH |
| 37 | `digest 0000000000000001 SOL` | `4de01950ba1524d8` | `4de01950ba1524d8` | - | MATCH |
| 38 | `admit 100 0 1 1 1 HELLO` | `0 0 eede891289bae856` | `0 0 eede891289bae856` | status=0 index=0 tag=* | MATCH |
| 39 | `admit 100 0 1 1 1 HELLO` | `7 0 eede891289bae856` | `7 0 eede891289bae856` | status=7 index=0 tag=* | MATCH |
| 40 | `admit 100 0 2 0 1 HELLO` | `1001 0 eede891289bae856` | `1001 0 eede891289bae856` | status=1001 index=0 tag=* | MATCH |
| 41 | `admit 100 0 3 1 0 HELLO` | `1002 0 eede891289bae856` | `1002 0 eede891289bae856` | status=1002 index=0 tag=* | MATCH |
| 42 | `admit 100 0 4 0 0 HELLO` | `1001 0 eede891289bae856` | `1001 0 eede891289bae856` | status=1001 index=0 tag=* | MATCH |
| 43 | `admit 100 0 2 1 1 WORLD` | `0 1 59ae7e7e249eee13` | `0 1 59ae7e7e249eee13` | status=0 index=1 tag=* | MATCH |
| 44 | `admit 0 0 5 1 1 HELLO` | `2 1 59ae7e7e249eee13` | `2 1 59ae7e7e249eee13` | status=2 index=1 tag=* | MATCH |
| 45 | `admit 256 0 6 1 1 HELLO` | `3 1 59ae7e7e249eee13` | `3 1 59ae7e7e249eee13` | status=3 index=1 tag=* | MATCH |
| 46 | `admit 300 0 7 1 1 HELLO` | `4 1 59ae7e7e249eee13` | `4 1 59ae7e7e249eee13` | status=4 index=1 tag=* | MATCH |
| 47 | `admit 100 9 8 1 1 HELLO` | `5 1 59ae7e7e249eee13` | `5 1 59ae7e7e249eee13` | status=5 index=1 tag=* | MATCH |
| 48 | `admit 255 8 9 1 1 SCIENCE` | `0 2 4445b68c4a8fa84d` | `0 2 4445b68c4a8fa84d` | status=0 index=2 tag=* | MATCH |
| 49 | `count` | `3` | `3` | 3 | MATCH |
| 50 | `verify` | `1` | `1` | 1 | MATCH |
| 51 | `head` | `62e3fe32c972eb7a` | `62e3fe32c972eb7a` | - | MATCH |
| 52 | `entry 0` | `8 100 0 0000000000000000 173f55907420fed2` | `8 100 0 0000000000000000 173f55907420fed2` | - | MATCH |
| 53 | `entry 1` | `8 100 0 173f55907420fed2 a9db178d493f453d` | `8 100 0 173f55907420fed2 a9db178d493f453d` | - | MATCH |
| 54 | `entry 2` | `8 255 8 a9db178d493f453d 62e3fe32c972eb7a` | `8 255 8 a9db178d493f453d 62e3fe32c972eb7a` | - | MATCH |
| 55 | `entry 3` | `-1 -1 -1 0000000000000000 0000000000000000` | `-1 -1 -1 0000000000000000 0000000000000000` | -1 -1 -1 0000000000000000 0000000000000000 | MATCH |
| 56 | `tamper 1` | `0` | `0` | 0 | MATCH |
| 57 | `verify` | `0` | `0` | 0 | MATCH |
| 58 | `tamper 9` | `-1` | `-1` | -1 | MATCH |
| 59 | `init 8` | `0` | `0` | 0 | MATCH |
| 60 | `verify` | `1` | `1` | 1 | MATCH |
| 61 | `count` | `0` | `0` | 0 | MATCH |

61/61 cases identical (native == wasm == expected where deterministic)
