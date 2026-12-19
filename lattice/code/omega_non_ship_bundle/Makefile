.PHONY: check-rulings distclean
PYTHON ?= python3
check-rulings:
	$(PYTHON) omega_non_ship_bundle.py --out-dir ./omega_stage --archive-dir ./omega_reports --run-tests
	$(PYTHON) test_omega_non_ship_bundle.py
distclean:
	rm -rf ./omega_stage ./omega_reports
