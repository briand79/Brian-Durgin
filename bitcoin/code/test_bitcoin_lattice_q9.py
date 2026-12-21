from bitcoin_lattice_q9 import band, decide, issued_btc, subsidy_btc, wrap

assert wrap(256) == 0
assert band(1) == "Command"
assert band(255) == "Science"
assert subsidy_btc(0) == 50.0
assert subsidy_btc(840000) == 3.125
assert issued_btc(840000) == 19687500.0
assert decide({"act": 255, "signed": True}, 7)["decision"] == "ACT"
assert decide({"act": 255, "signed": True}, 6)["decision"] == "HOLD"
assert decide({"act": 255, "signed": False}, 11)["decision"] == "HOLD"
assert decide({"act": 255, "signed": True, "mainnet_funds": True}, 11)["decision"] == "HOLD"
print("10/10 PASS")
