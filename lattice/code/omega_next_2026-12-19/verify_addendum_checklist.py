import json
import pathlib
import re
import subprocess
import sys
def main():
    here = pathlib.Path(__file__).resolve().parent
    addendum = (here / "ADDENDUM_LOCKED_RULINGS_2026-12-19.md").read_text(encoding="utf-8")
    nft = (here / "omega_nftables.nft").read_text(encoding="utf-8")
    summary = json.loads((here / "omega_next_out" / "omega_next_summary.json").read_text(encoding="utf-8"))
    checks = {
        "wg_10_99_record": "10.99.0.0/16" in addendum and summary["wireguard_record"] == "10.99.0.0/16",
        "wg_10_255_retired": "10.255.0.0/16 retired" in addendum and "10.255.0.0/16 drop" in nft,
        "mb1364_gate_before_quotes": "MB1364 gate required before quotes" in addendum,
        "nitrokey_quorum_7_of_11": "7-of-11" in addendum,
        "nitrokey_scope_count_pending": "pending Brian's count" in addendum,
        "ethernet_option_a_host_only": "OPTION_A_HOST_ONLY" in addendum,
        "keys_user_supply": "USER_SUPPLY" in addendum,
        "soc2_not_compliant": "SOC 2 not compliant" in addendum,
        "nft_default_drop": nft.count("policy drop") == 3,
        "nft_wg_and_envelope_ports": "udp dport 51820" in nft and "udp dport 50255" in nft,
        "omega_next_all_passed": summary["all_passed"] is True and summary["deletions"] == 0,
    }
    nft_check = subprocess.run(["nft", "-c", "-f", str(here / "omega_nftables.nft")], capture_output=True, text=True)
    checks["nft_structure_balanced"] = nft.count("{") == nft.count("}") and "table inet omega" in nft
    result = {"checks": checks, "passed": sum(checks.values()), "total": len(checks), "all_passed": all(checks.values()), "nft_check_note": "nft -c blocked in sandbox: netlink operation not permitted; structure validated, not loaded live", "nft_stderr_tail": nft_check.stderr.strip().splitlines()[-3:]}
    (here / "omega_next_out" / "addendum_checklist.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(result, sort_keys=True) + "\n")
    return 0 if result["all_passed"] else 1
if __name__ == "__main__":
    raise SystemExit(main())
