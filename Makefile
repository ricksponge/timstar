RGBDS ?=
ROM = gendarme.gbc

$(ROM): src/main.asm src/gfx.inc
	mkdir -p build
	$(RGBDS)rgbasm -I src -o build/main.o src/main.asm
	$(RGBDS)rgblink -m build/gendarme.map -n build/gendarme.sym -o $(ROM) build/main.o
	$(RGBDS)rgbfix -v -p 0xFF -C -t GENDARME $(ROM)

src/gfx.inc: tools/dessins.py
	python3 tools/dessins.py src/gfx.inc

clean:
	rm -f build/* $(ROM) src/gfx.inc
