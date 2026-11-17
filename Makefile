RGBDS ?=
ROM = gendarme.gbc

SOURCES = $(sort $(wildcard src/*.asm src/*.inc) src/gfx.inc)

$(ROM): $(SOURCES)
	mkdir -p build
	$(RGBDS)rgbasm -I src -o build/main.o src/main.asm
	$(RGBDS)rgblink -m build/gendarme.map -n build/gendarme.sym -o $(ROM) build/main.o
	$(RGBDS)rgbfix -v -p 0xFF -C -m MBC5+RAM+BATTERY -r 2 -t BRIGADE $(ROM)

src/gfx.inc: tools/dessins.py
	python3 tools/dessins.py src/gfx.inc

test: $(ROM)
	python3 -I tools/tests/lancer.py

clean:
	rm -rf build/* $(ROM) src/gfx.inc

.PHONY: test clean
