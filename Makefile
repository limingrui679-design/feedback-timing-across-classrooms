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
	$(PYTHON) -m study.triples
	$(PYTHON) -m study.triples_reference

reproduce:
	$(PYTHON) -m study.scaled_bands
	$(PYTHON) -m study.bands --write
	$(PYTHON) -m study.evaluate --write
	$(PYTHON) -m study.reference
	$(PYTHON) -m study.forward
	$(PYTHON) -m study.triples --write

source:
	$(PYTHON) -m study.prepare --fetch
	$(PYTHON) -m study.rosters
