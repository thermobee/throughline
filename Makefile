PY := PYTHONPATH=src python3
TEST := PYTHONPATH=src:tests python3

.PHONY: help validate test build fresh urls serve clean

help:
	@echo "validate  check the content layer (exit 1 on error)"
	@echo "test      run the test suite"
	@echo "build     validate, then render the static site into site/"
	@echo "fresh     run the freshness pipeline (network; never publishes)"
	@echo "urls      confirm every source URL still resolves"
	@echo "serve     preview the built site on :8000"

validate:
	$(PY) -m throughline validate

test:
	$(TEST) -m unittest discover -s tests

build: validate test
	$(PY) -m throughline build

fresh:
	$(PY) -m throughline fresh --out pipeline/state/report.txt

urls:
	$(PY) -m throughline urls

serve: build
	python3 -m http.server 8000 --directory site

clean:
	rm -rf site __pycache__ src/throughline/__pycache__ tests/__pycache__
