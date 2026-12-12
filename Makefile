PYTHON ?= python3
.PHONY: verify reproduce source
verify:
	$(PYTHON) -m study.prepare
	$(PYTHON) -m unittest discover -s tests -v
	$(PYTHON) -m study.evaluate
	$(PYTHON) -m study.reference
	$(PYTHON) -m study.scaled_bands --check
	$(PYTHON) -m study.bands

reproduce:
	$(PYTHON) -m study.scaled_bands
	$(PYTHON) -m study.bands --write
	$(PYTHON) -m study.evaluate --write
	$(PYTHON) -m study.reference

source:
	$(PYTHON) -m study.prepare --fetch
