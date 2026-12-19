bit:
	sh scripts/build_bitstream.sh
verify:
	python3 verify_lpf_pins.py constraints/ulx3s_v20.lpf
	python3 verify_flash_package.py
	python3 -m unittest test_flash_fix -v
flash:
	sh scripts/flash_ulx3s.sh
flash-dry-run:
	MB1364_VERIFIED=1 BRIAN_FLASH_ORDER=1 FLASH_DRY_RUN=1 sh scripts/flash_ulx3s.sh
