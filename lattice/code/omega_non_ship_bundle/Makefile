.PHONY: check-rulings distclean realclean clean-all
PYTHON ?= python3
check-rulings:
	$(PYTHON) omega_non_ship_bundle.py --out-dir ./omega_stage --archive-dir ./omega_reports --run-tests
	$(PYTHON) test_omega_non_ship_bundle.py
distclean:
	rm -rf ./omega_stage ./omega_reports
realclean: distclean
	rm -rf ./__pycache__
clean-all: realclean
