RGBDS ?=
ROM = gendarme.gbc

# Les donnees fabriquees (tuiles, blocs, personnages, ecrans) vont dans
# build/donnees/ : jamais suivies par git. Le tampon .fabrique dit « c'est a jour ».
DONNEES = $(shell find donnees -type f)
TAMPON = build/donnees/.fabrique

SOURCES = $(sort $(wildcard src/*.asm src/*.inc)) $(TAMPON)

$(ROM): $(SOURCES)
	mkdir -p build
	$(RGBDS)rgbasm -I src -I build/donnees -o build/main.o src/main.asm
	$(RGBDS)rgblink -m build/gendarme.map -n build/gendarme.sym -o $(ROM) build/main.o
	$(RGBDS)rgbfix -v -p 0xFF -C -m MBC5+RAM+BATTERY -r 2 -t BRIGADE $(ROM)

$(TAMPON): $(DONNEES) tools/dessins.py tools/cartes.py tools/textes.py
	mkdir -p build/donnees
	python3 tools/dessins.py donnees build/donnees
	python3 tools/cartes.py donnees build/donnees
	python3 tools/textes.py donnees build/donnees
	touch $@

test: $(ROM)
	python3 -I tools/tests/lancer.py

clean:
	rm -rf build/* $(ROM)

.PHONY: test clean

# T14 : le module police est aussi une dependance des donnees fabriquees
$(TAMPON): tools/police.py
