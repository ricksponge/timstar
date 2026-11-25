RGBDS ?=
ROM = gendarme.gbc

# T26 : le titre de l'en-tete ($0134). Avec -C (couleur seulement), l'en-tete garde 15 caracteres au plus ;
# rgbfix coupe au-dela (avertissement) et le test_cartouche le refuse. TIMSTAR = 7 caracteres.
TITRE = TIMSTAR

# Les donnees fabriquees (tuiles, blocs, personnages, ecrans) vont dans
# build/donnees/ : jamais suivies par git. Le tampon .fabrique dit « c'est a jour ».
DONNEES = $(shell find donnees -type f)
TAMPON = build/donnees/.fabrique

SOURCES = $(sort $(wildcard src/*.asm src/*.inc)) $(TAMPON)

$(ROM): $(SOURCES)
	mkdir -p build
	$(RGBDS)rgbasm -I src -I build/donnees -o build/main.o src/main.asm 2> build/erreur.txt || { cat build/erreur.txt >&2; 	  if grep -q "grew too big" build/erreur.txt; then echo "T84 : une section de script depasse 16 Ko. Coupe ton fichier de donnees/scripts/ en deux fichiers, chacun avec sa SECTION. Voir donnees/scripts/LISEZMOI.md" >&2; fi; exit 1; }
	@cat build/erreur.txt >&2
	$(RGBDS)rgblink -m build/gendarme.map -n build/gendarme.sym -o $(ROM) build/main.o 2> build/erreur.txt || { cat build/erreur.txt >&2; 	  if grep -q "Unable to place" build/erreur.txt; then echo "T84 : une banque est pleine. Si c'est la banque 9 des scripts : dans ton fichier de donnees/scripts/, ecris BANK[BANQUE_SCRIPTS_SUITE] au lieu de BANK[BANQUE_SCRIPTS] (banque 33). Voir donnees/scripts/LISEZMOI.md" >&2; fi; exit 1; }
	@cat build/erreur.txt >&2
	$(RGBDS)rgbfix -v -p 0xFF -C -m MBC5+RAM+BATTERY -r 2 -t $(TITRE) $(ROM)

$(TAMPON): $(DONNEES) tools/dessins.py tools/cartes.py tools/textes.py
	mkdir -p build/donnees
	python3 tools/drapeaux.py donnees build/donnees src
	python3 tools/dessins.py donnees build/donnees
	python3 tools/cartes.py donnees build/donnees
	python3 tools/textes.py donnees build/donnees
	python3 tools/missions.py donnees build/donnees src
	touch $@

test: $(ROM)
	python3 -I tools/tests/lancer.py

# T97 : la suite avec la memoire de travail pre-remplie (WRAM, et HRAM avec HRAM=...). Une vraie console et mGBA
# ne la mettent pas a zero, PyBoy si. Un echec = une variable lue avant d'etre ecrite, ou un etat qui compte sur le zero.
#   make test-wram WRAM=FF      ou  WRAM=A5  ou  WRAM=alea:3     (HRAM=FF en plus : memoire rapide)
#   make test-wram WRAM=FF TESTS="carnet dialogue"               (seulement les modules dont le nom contient un mot)
WRAM ?= FF
test-wram: $(ROM)
	TIMSTAR_WRAM=$(WRAM) TIMSTAR_HRAM=$(HRAM) python3 -I tools/tests/lancer.py $(TESTS)

clean:
	rm -rf build/* $(ROM)

.PHONY: test test-wram clean

# T14 : le module police est aussi une dependance des donnees fabriquees
$(TAMPON): tools/police.py

# T17 : la liste des drapeaux (donnees/drapeaux.txt) et les DR_xxx cites dans src/ sont verifies a chaque changement
$(TAMPON): tools/drapeaux.py $(wildcard src/*.asm src/*.inc)

# T19 : les missions (donnees/missions/*.txt) sont controlees par tools/missions.py ; les scripts de src/ aussi
$(TAMPON): tools/missions.py

# T25 : les fichiers des sous-dossiers de src/ (les pages du carnet : src/carnet/page1.asm a page6.asm) comptent aussi
$(ROM): $(wildcard src/*/*.asm src/*/*.inc)
$(TAMPON): $(wildcard src/*/*.asm src/*/*.inc)

# T47 : les objets a collectionner (donnees/collection/objets.txt) sont controles et transformes par tools/collection.py
# en build/donnees/collection.inc et collection_donnees.inc, inclus par src/collection.asm
COLLECTION_INC = build/donnees/collection.inc
$(COLLECTION_INC): $(shell find donnees/collection -type f) tools/collection.py tools/police.py tools/dessins.py
	mkdir -p build/donnees
	python3 tools/collection.py donnees build/donnees
$(ROM): $(COLLECTION_INC)

# T84 : un fichier de script par mission. Chaque donnees/scripts/*.asm est controle par tools/scripts_missions.py, qui fabrique
# build/donnees/scripts_missions.inc (un INCLUDE par fichier, ordre alphabetique) ; src/main.asm inclut ce seul fichier.
# Aucune liste a tenir : ajouter ou retirer un fichier change le .inc, donc refait l'assemblage. FORCE : l'outil tourne a chaque
# `make` (il ne reecrit le .inc que si son contenu change), pour voir aussi un fichier retire.
SCRIPTS_INC = build/donnees/scripts_missions.inc
$(SCRIPTS_INC): FORCE tools/scripts_missions.py tools/dessins.py $(wildcard donnees/scripts/*.asm)
	mkdir -p build/donnees
	python3 tools/scripts_missions.py donnees build/donnees src
$(ROM): $(SCRIPTS_INC) $(wildcard donnees/scripts/*.asm)
$(TAMPON): $(SCRIPTS_INC)
FORCE:
.PHONY: FORCE

# T35 : les episodes (donnees/episodes/*.txt) sont controles et transformes par tools/episodes.py en
# build/donnees/episodes.inc et episodes_donnees.inc, inclus par src/episode.asm. Il lit les numeros partages
# dans src/ (les HEROS_ de heros.asm, les limites d'episode.asm) et les missions de donnees/missions/.
EPISODES_INC = build/donnees/episodes.inc
$(EPISODES_INC): $(shell find donnees/episodes donnees/missions -type f) tools/episodes.py tools/missions.py \
                 tools/police.py tools/dessins.py src/heros.asm src/episode.asm tools/saisons.py src/saisons.inc
	mkdir -p build/donnees
	python3 tools/episodes.py donnees build/donnees src
$(ROM): $(EPISODES_INC)

# T57 : la musique (donnees/musiques/*.txt) est controlee et fabriquee par tools/musiques.py en
# build/donnees/musique_numeros.inc et musique_donnees.inc, inclus par src/musique.asm
MUSIQUE_INC = build/donnees/musique_donnees.inc
$(MUSIQUE_INC): $(shell find donnees/musiques -type f) tools/musiques.py
	mkdir -p build/donnees
	python3 tools/musiques.py donnees build/donnees
$(ROM): $(MUSIQUE_INC)

# T52 : les saisons et les moments (donnees/saisons/*.txt) sont controles par tools/saisons.py, qui fabrique
# build/donnees/saisons_donnees.inc (inclus par src/saisons.asm) ; les numeros viennent de src/saisons.inc
SAISONS_INC = build/donnees/saisons_donnees.inc
$(SAISONS_INC): $(shell find donnees/saisons -type f) tools/saisons.py src/saisons.inc
	mkdir -p build/donnees
	python3 tools/saisons.py donnees build/donnees src
$(ROM): $(SAISONS_INC)

# T37 : rejouer. tools/episodes.py lit aussi les drapeaux (donnees/drapeaux.txt), les ecrans (departs des missions) et RJ_TAILLE
# (src/rejouer.asm) : la table de rejeu se refabrique quand l'un d'eux change.
$(EPISODES_INC): donnees/drapeaux.txt $(wildcard donnees/ecrans/*.txt) tools/drapeaux.py tools/cartes.py src/rejouer.asm

# C1 : l'emploi du temps (donnees/emploi-du-temps.txt) devient la liste des affaires de chaque jour : tools/sac.py ecrit
# build/donnees/sac.inc, inclus par src/mon_sac.asm (le mini-jeu « Mon sac »)
SAC_INC = build/donnees/sac.inc
$(SAC_INC): donnees/emploi-du-temps.txt tools/sac.py
	mkdir -p build/donnees
	python3 tools/sac.py donnees build/donnees
$(ROM): $(SAC_INC)
