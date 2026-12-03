PYTHON ?= python3
.PHONY: verify reproduce source
verify:
	$(PYTHON) -m study.prepare
	$(PYTHON) -m unittest discover -s tests -v
	$(PYTHON) -m study.evaluate
	$(PYTHON) -m study.reference

reproduce:
	$(PYTHON) -m study.evaluate --write
	$(PYTHON) -m study.reference

source:
	$(PYTHON) -m study.prepare --fetch
