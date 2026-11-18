# 41. Montrer ce qui est jouable : ce que le matériel permet

Étude de faisabilité (18 novembre 2026). Rien n'est codé dans le dépôt. Le texte dit **mesuré** (lu dans le jeu ou dans la ROM) et **supposé** (calculé ou estimé, à vérifier par le ticket).
Contexte : le joueur ne voit pas que le plan du hall (`donnees/ecrans/mou-08.txt`, `declencheur 12 8 2 2 mode=a`) se touche avec A. Cette étude répond seulement à « que peut afficher le moteur ». La question d'ensemble (« ne jamais rester bloqué ») est dans `40-...`.

## 1. L'état des lieux

**Sprites (objets, 8x8 chacun, 40 en tout).**
- Un personnage 16x16 = 4 objets. Le héros prend les places 0 à 3 ; les autres personnages à partir de la place 4, jusqu'à `PRESENTS_MAX` = 9 personnages (36 places).
- Mesuré, hall MOU-08 : **8 objets utilisés sur 40** (héros + Karim), **32 libres**. Au plus **2 objets par ligne** à cet instant (la limite matérielle est 10).
- Mesuré sur les 29 écrans qui se chargent, état de départ : le plus chargé est BOURG-01 avec 16 objets hors héros et 6 sur une même ligne. Avec le héros sur cette ligne : 8 sur 10. **Il reste donc 2 places sur la ligne la plus chargée du jeu** : un seul signal y tient sans risque.
- Supposé : des personnages sous drapeau (`presence=`) apparaissent plus tard et chargent un peu plus certains écrans ; le plafond reste 9 personnages.
- Le matériel retire les objets au-delà de 10 sur une ligne, en gardant ceux de petit numéro. Un signal posé sur la **dernière place libre** est donc sacrifié avant le héros. C'est le bon sens.
- Prévu ailleurs : l'icône d'action de Rouxy (4 objets) et sa bulle (4), `23`, partie 2.4 et fin. Le signal de cette étude peut partager l'emplacement de cette icône.

**Tuiles (mémoire vidéo, banque 0, numéros 0 à 255 pour les objets).**
- Zone 0 à 178 au plus (bourg 179, intérieur 169, coffre 47) ; personnages de base 192 à 207 ; héros 208 à 226 (19 au plus) ; jeu de personnages de l'écran à partir de 227 (collège 24, place 25 au plus).
- Libres **partout** (calcul sur les constantes) : 179 à 191 et 252 à 255 = **17 tuiles**. Dans le collège et les intérieurs : 169 à 191 et 251 à 255 = **28 tuiles**.
- Mesuré dans le hall : 18 tuiles vides (179 à 191 et 251 à 255). Les tuiles 169 à 178 y contiennent des restes d'un écran précédent, pas des dessins du hall (supposé : libres).
- Banque vidéo 1 : la police (160 tuiles) est **entièrement utilisée** (mesuré : aucune tuile libre) ; 196 à 255 = collection du carnet. Les tuiles 160 à 195 (titre) étaient vides dans mon essai, mais je n'y toucherais pas.

**Palettes d'objets** : 8. Mesuré dans le hall : 4 utilisées (0 à 3). Mais l'accessoire du héros (`accessoire.asm`, T68) prend 1 ou 2 palettes libres : un signal qui veut sa palette doit passer par `AccChoisir`.

**Banque 0** : mesuré, **4 977 octets libres** (seuil : 2 048).

## 2. Ce qui existe déjà et qu'on n'utilise pas

1. **La police contient des signes dessinables en objet, sans une tuile de plus.** Une tuile de la banque vidéo 1 se prend pour un objet avec le bit 3 de l'attribut. Disponibles : `!` ($21), `?` ($3F), triangle vers le bas `SYMBOLE_SUITE` ($98), flèche `SYMBOLE_PICT_FLECHE` ($3C, vers la droite), loupe ($60), bouton A ($9A), cœur ($9F), étoile ($5F). Ils n'utilisent que l'indice de couleur 2, le fond est transparent : **une seule couleur**, donnée par la palette d'objet choisie.
   **Essayé** : un objet posé au-dessus du plan avec la tuile $98 et la palette 4 donne un petit triangle rouge visible et qui rebondit (capture : `/tmp/mes/signal.png`, non gardée dans le dépôt). Il est petit (5x3 pixels) : un vrai dessin de flèche 8x8 coûte 1 tuile (16 octets), il y en a 17 à 28 de libres.
2. **L'horloge** : `wTempsImages` (0 à 59, une seconde) tourne dans tous les états. Elle suffit à faire clignoter ou rebondir sans variable de plus.
3. **La détection de « ce qu'il y a devant le héros »** : `HerosCible` et `HerosChoisirAction` (heros.asm) tournent à chaque image, mais pour Rouxy seulement. Pour un humain, `HerosChoisirAction` met `ACTION_AUCUNE` sans rien calculer. Le commentaire de heros.asm dit déjà : « l'icône d'action n'a qu'à lire `wHerosAction` ». Les personnages avec script sont déjà dans `wPresents` (en mémoire vive, position et script).
4. **Les déclencheurs** : 7 dans tout le jeu, tous `mode=a`, 1 par écran au plus. Mais leur liste est dans la banque de l'écran et n'est copiée en mémoire vive **qu'au moment où A est tapé** (`EssayerLire`, 4 au plus). `EN_MARCHANT` existe et n'est lu nulle part. Et `lecture.asm` **ignore** les déclencheurs qui portent un drapeau (ligne `PROVISOIRE`) : on ne peut donc pas encore dire « celui-ci a déjà été lu ».
5. **Les personnages se tournent vers le héros** (`RegardVersJoueur`, `FixerRegard`, script.asm) : aujourd'hui seulement quand on leur parle.
6. **Le son** : 3 bruitages (`son.inc`, `bruitages.asm`), une table de `dw` et une petite partition par bruitage.

## 3. Les pistes, de la moins chère à la plus chère

Coût en banque 0 : « mesuré » = ROM construite avec l'essai ; sinon « supposé ».

| # | Piste | Objets | Tuiles | Octets | Travail |
|---|---|---|---|---|---|
| A | **Dessiner l'objet pour qu'il appelle** : cadre clair, coin jaune, « ? » dessiné dans la tuile du plan. | 0 | 0 à 4 (zone) | 0 en banque 0 | Contenu seulement (`donnees/tuiles/interieur`). Aucun code. |
| B | **Signe fixe** au-dessus de la chose (`!`, `?`, ▼), toujours là. | 1 par chose | 0 (police) ou 1 | **mesuré : 33 octets en banque 0** pour 1 signe codé en dur et qui rebondit | Facile. Mais permanent : voir partie 4. |
| C | **Signe quand le héros est près** (3 cases). Liste = `wPresents` (personnages avec script) + déclencheurs copiés **une fois au chargement de l'écran**. | 1 à 2 | 0 | supposé : ~9 octets en banque 0 (entrée 6 + appel 3), ~120 à 180 en banque, 33 en mémoire vive | 1 ticket moteur. |
| D | **Signe après un moment d'immobilité** (C + compteur d'inaction, par exemple 6 s), seulement sur la chose la plus proche, pas encore faite. | 1 | 0 | C + 1 octet de variable + ~20 octets | C + un « déjà fait » (le drapeau des déclencheurs n'est pas lu : à ajouter dans `lecture.asm`). |
| E | **Icône « A » sur le héros** quand il fait face à une chose jouable (même tuile `$9A`). | 1 | 0 | supposé : étendre `HerosChoisirAction` aux humains | Moyen. Ne montre rien **de loin** : le héros est déjà collé à la chose. |
| F | **Le personnage se tourne vers le héros** quand il approche. | 0 | 0 | supposé : ~40 octets | Moyen. Marche pour les personnes, pas pour un plan ou un panneau. |
| G | **Bruit discret** à l'entrée dans la zone (1 fois par écran). | 0 | 0 | 1 ligne de table + ~8 octets en banque 27 ; 1 numéro `BRUIT_` à réserver (T25) | Facile. La voie 2 est prêtée à la musique entre deux bruitages : à écouter. |
| H | **Pulsation de couleur** d'un bloc du décor. | 0 | 0 | supposé : élevé | Cher : elle croise le calcul jour/nuit (`saisons.asm`, `wTempsBase`) et demande une palette de décor à part pour ce bloc. Non essayé. |

## 4. Le risque, et le réglage

- **Trop de signes = écran pénible, découverte gâchée.** Limite proposée : **un seul signe à l'écran à la fois**, sur la chose la plus proche. Le matériel l'impose aussi : sur la ligne la plus chargée du jeu (8 sur 10), un second signe pourrait être retiré par la console.
- **Jamais sur ce qui a déjà servi** (demande le drapeau « fait », voir piste D) ; jamais pendant une boîte de dialogue (`CacherSousBoite` cache déjà les objets sous la boîte).
- **Le réglage** : une constante `DELAI_SIGNAL` en images (60 = 1 s) dans le fichier du signal. `0` = dès qu'on est près ; 360 = après 6 s sans toucher une touche ni changer d'écran. Tout inaction se remet à zéro à une touche, une porte, un dialogue.
- Supposé, à tester avec l'enfant : 6 s d'immobilité (ou 3 cases) comme point de départ ; plus court et il ne cherche plus lui-même.
- **Règle banque 0 (CLAUDE.md, point 6)** : un appel lointain à chaque image « défait » des tests qui écrivent le registre de banque à la main. Le test par image (état = exploration ? compteur ?) doit rester court en banque 0 ; l'appel lointain ne se fait qu'au chargement de l'écran et quand le compteur atteint le délai. Non mesuré.
- Avec le signe sur la **dernière place libre** (cherchée à la place 4 + 4 x personnages), il saute en premier si la ligne est pleine.

## 5. Recommandation

**Piste D, avec le triangle ▼ de la police : un seul signe qui rebondit au-dessus de la chose jouable la plus proche, après environ 6 secondes sans rien faire, et qui s'éteint dès qu'elle a servi.** Coût : 1 objet, 0 tuile (1 si on dessine une vraie flèche), environ 10 octets en banque 0 et 150 à 200 en banque (supposé), 1 palette d'objet à réserver, 1 ticket moteur, plus le drapeau « fait » pour les déclencheurs. Elle ne gâche pas la découverte (rien tant que le joueur avance) et aide exactement celui qui reste bloqué. À côté, la piste A (dessiner le plan pour qu'il appelle) ne coûte rien en code et se fait tout de suite.

## Ce qui n'est pas vérifié
Aucune version jouable n'a été faite : seul l'essai de 33 octets (copie hors dépôt) a été construit et regardé. Les octets des pistes C à H sont des estimations. Aucun joueur de 10 ans n'a vu de signe. Le `make test` complet n'a pas été lancé.

## Questions ouvertes pour l'auteur
1. Préfères-tu un ▼, un « ! » ou une main ? (le ▼ et le « ! » existent déjà dans la police ; une main coûte 1 tuile)
2. Faut-il que Timothée entende un petit son quand le signe apparaît ?
3. Après combien de secondes sans rien faire le signe doit-il apparaître ?
