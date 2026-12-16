.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara954 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara954 demo

grafico:
	./bin/ara954 grafico assets/grafico.svg

serve:
	./bin/ara954 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara954 grafico /tmp/ara954-grafico-check.svg
	diff assets/grafico.svg /tmp/ara954-grafico-check.svg
	./bin/ara954 demo > /dev/null
	./bin/ara954 comparar exemplo/cenario.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
