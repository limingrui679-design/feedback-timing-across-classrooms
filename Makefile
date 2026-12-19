PYTHON ?= python3
.PHONY: verify reproduce source
verify:
	$(PYTHON) -m study.prepare
	$(PYTHON) -m unittest discover -s tests -v
	$(PYTHON) -m study.evaluate
	$(PYTHON) -m study.reference
	$(PYTHON) -m study.scaled_bands --check
	$(PYTHON) -m study.bands
	$(PYTHON) -m study.forward --check

reproduce:
	$(PYTHON) -m study.scaled_bands
	$(PYTHON) -m study.bands --write
	$(PYTHON) -m study.evaluate --write
	$(PYTHON) -m study.reference
	$(PYTHON) -m study.forward

source:
	$(PYTHON) -m study.prepare --fetch
