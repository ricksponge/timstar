# 06 - Document audio

Jeu Game Boy Color « Brigade » (titre de travail). Document de pré-production.
Aucun son n'existe encore dans le code. Tout ce qui suit est une proposition.
« (à vérifier) » signale un point que nous n'avons pas pu confirmer. « (estimation) » signale un chiffre à mesurer plus tard.

---

## 1. L'intention sonore

- **Calme et proche.** Le son raconte un village tranquille, pas un film policier.
- **Peu de notes, bien choisies.** Des mélodies courtes, que l'on retient, qui ne fatiguent pas en boucle.
- **Le silence compte.** Les moments graves (cambriolage constaté, accident, dernier dialogue avec Royer) se jouent presque sans musique.
- **Des bruitages utiles.** Chaque son dit quelque chose au joueur : « c'est noté », « indice trouvé », « la radio appelle ».
- **Aucune agressivité.** Pas de son strident, pas d'alarme longue, pas de son d'arme. Le jeu est tout public.
- **Tout est original.** Aucune mélodie existante n'est reprise, même en clin d'œil.

---

## 2. Le son sur Game Boy, en simple

La console a une petite puce sonore avec **4 voies**. Une voie joue **un seul son à la fois**. Le jeu entier (musique et bruitages) doit tenir sur ces 4 voies.

| Voie | Type | Ce qu'elle sait faire | Son typique |
|---|---|---|---|
| 1 | Onde carrée | Une note, 4 timbres (du plus fin au plus plein), volume qui monte ou descend tout seul, **glissement de hauteur** automatique | Mélodie, « bip », « piou » qui monte |
| 2 | Onde carrée | Comme la voie 1, **sans** le glissement | Deuxième voix, accords joués note par note |
| 3 | Onde programmable | On dessine soi-même une petite forme d'onde (32 pas). Seulement 4 niveaux de volume | Basse ronde, flûte douce, cloche |
| 4 | Bruit | Un souffle, du grave au sifflant. Pas de note précise | Percussions, pas, vent, pluie, radio |

À retenir :
- **Pas d'enregistrement.** On ne joue pas un fichier son. On envoie à la puce des ordres : « voie 2, telle note, tel volume ». Le programme renvoie des ordres environ 60 fois par seconde, à chaque image.
- **Un « instrument » est une recette** : un timbre, un volume de départ, une façon de s'éteindre. Les instruments cités plus bas (flûte, guitare, caisse) sont donc des imitations.
- **Pourquoi un bruitage « vole » une voie.** La musique occupe déjà les 4 voies. Pour jouer un bruitage, il faut en emprunter une. Pendant ce temps, la musique se tait sur cette voie, puis elle la reprend. Si l'on emprunte la voie de la mélodie, le joueur entend un trou. On emprunte donc une voie d'accompagnement.
- **Haut-parleur.** Le haut-parleur de la console est petit et rend mal les graves. Au casque, le son est stéréo : chaque voie peut aller à gauche, à droite ou des deux côtés.

---

## 3. Les musiques (10)

Toutes en boucle, sauf le jingle. Tonalités et tempos indicatifs.

| N° | Nom | Où on l'entend | Ambiance et instruments simulés | Tempo | Boucle visée | Priorité |
|---|---|---|---|---|---|---|
| 1 | Saint-Aubin | Écran titre | Thème du jeu. Majeur, chaleureux, un peu nostalgique. Mélodie « flûte » sur accords égrenés, basse ronde | 90 | 45 s | Indispensable |
| 2 | Le bourg | Exploration de jour : place, commerces, lotissement | Marche tranquille, souriante. Majeur. Mélodie carrée claire, petite caisse légère | 105 | 60 s | Indispensable |
| 3 | La brigade | Intérieur de la brigade, accueil | Posé, sérieux mais accueillant. Majeur, basse régulière, peu de percussions | 95 | 40 s | Indispensable |
| 4 | Bilan | Fin de mission et fin de chapitre, avec l'appréciation du chef | Jingle de 4 s, puis boucle douce et satisfaite. Reprend 4 notes du thème 1 | 85 | 4 s + 25 s | Indispensable |
| 5 | Sur la D12 | Route départementale, trajets, contrôles | Roulant, régulier. Basse en croches, mélodie simple, rythme de bruit comme un moteur lointain | 120 | 45 s | Plus tard |
| 6 | Hameaux | Les Ormes, le Moulin-Neuf | Campagne. Plus lent que le bourg, air de « guitare » en notes détachées | 85 | 50 s | Plus tard |
| 7 | Forêt et lac | Forêt de la Grande Vère, lac de Vère | Ouvert, aérien. Longues notes sur la voie 3, presque pas de percussions | 75 | 60 s | Plus tard |
| 8 | La nuit | Toutes les zones, missions de nuit | Très dépouillé : basse seule et quelques notes isolées. Mineur doux. Beaucoup de silences | 65 | 40 s | Plus tard |
| 9 | L'enquête | Constatations, tableau d'enquête, recherche de M. Faure, surveillance | Attentif, pas inquiétant. Mineur, motif court répété, tic-tac léger sur le bruit | 100 | 40 s | Plus tard |
| 10 | Un an déjà | Épilogue (fête du village) et générique | Le thème 1 en version pleine et joyeuse, avec percussions | 110 | 75 s | Plus tard |

Règles d'écriture :
- **Un fil commun.** Les musiques 4 et 10 reprennent le motif du thème 1. Le joueur le reconnaît à la fin.
- **Les saisons sans nouvelle musique.** L'hiver, la musique 2 peut jouer un peu plus lentement et sans percussions. Cela coûte peu de mémoire.
- **Moins, c'est mieux.** Le jeu peut sortir avec les 4 musiques indispensables. Les autres zones jouent alors la musique 2.

---

## 4. Les bruitages (20)

Voie 2 = son avec une note. Voie 4 = bruit. Les raisons de ce choix sont en section 5.

| N° | Nom | Quand | Voie | Description | Priorité |
|---|---|---|---|---|---|
| 1 | Curseur | On déplace la sélection dans un menu | 2 | Bip très court, aigu, discret | Indispensable |
| 2 | Valider | Touche A sur un choix | 2 | Deux notes montantes rapides | Indispensable |
| 3 | Annuler | Touche B, retour | 2 | Deux notes descendantes | Indispensable |
| 4 | Texte | Chaque lettre (ou une lettre sur deux) dans une boîte de dialogue | 2 | Clic minuscule, très faible | Indispensable |
| 5 | Suite du dialogue | Passage à la boîte suivante | 2 | Petit « toc » grave | Plus tard |
| 6 | Carnet ouvert | Touche Start | 4 | Froissement de page, court | Indispensable |
| 7 | Carnet fermé | Sortie du carnet | 4 | Même froissement, plus sec | Plus tard |
| 8 | Note prise | Une information s'ajoute au carnet | 4 puis 2 | Grattement de crayon, puis une note claire | Indispensable |
| 9 | Indice trouvé | Un des 8 indices de l'enquête | 2 | Trois notes montantes, lumineuses. Le son le plus « récompense » du jeu | Indispensable |
| 10 | Mission reçue | Nouvelle mission donnée | 2 | Deux notes posées, comme un rappel | Plus tard |
| 11 | Erreur douce | Mauvais choix, action impossible | 2 | Une note grave et courte. Jamais un buzzer | Plus tard |
| 12 | Porte | Entrée ou sortie d'un bâtiment | 4 | Clac sourd | Indispensable |
| 13 | Pas | Marche du héros (option, voir section 8) | 4 | Tic très léger, un pas sur deux | Plus tard |
| 14 | Radio | Appel de la brigade en patrouille | 4 puis 2 | Souffle bref, puis deux bips | Plus tard |
| 15 | Téléphone | Appel à l'accueil | 2 | Deux sonneries courtes et douces | Plus tard |
| 16 | Moteur | Départ en véhicule vers une autre zone | 4 | Grondement qui monte puis se stabilise, 1 s | Plus tard |
| 17 | Sifflet | Arrêt d'un véhicule au contrôle routier | 2 | Un coup aigu et bref, avec un léger tremblement | Plus tard |
| 18 | Avertisseur | Départ vers l'accident (chapitre 4), 2 s maximum | 2 | Deux tons qui alternent, volume moyen. Signal générique, pas une mélodie | Plus tard |
| 19 | Alarme lointaine | Arrivée devant la pharmacie (chapitre 4) | 2 | Bips réguliers, faibles, qui s'arrêtent vite | Plus tard |
| 20 | Sauvegarde | La partie est enregistrée | 2 | Quatre notes rassurantes | Plus tard |

Aucune voix, aucun cri, aucun son de choc violent. L'accident n'a pas de bruitage : le joueur arrive après.

---

## 5. Les règles de mixage

**Quelle voie pour quoi.**

| Voie | Musique | Bruitages |
|---|---|---|
| 1 | Mélodie | Jamais. La mélodie n'est jamais coupée |
| 2 | Accompagnement | Tous les bruitages à note |
| 3 | Basse | Jamais |
| 4 | Percussions | Tous les bruitages de bruit |

Conséquence pour le compositeur : la voie 2 ne doit jamais porter une note indispensable. Si elle se tait une demi-seconde, la musique doit rester belle.

**Priorités entre bruitages.** Un seul bruitage par voie à la fois.

| Niveau | Bruitages | Règle |
|---|---|---|
| 3 (haut) | Indice trouvé, mission reçue, sauvegarde, radio | Coupent tout, ne sont jamais coupés |
| 2 | Valider, annuler, carnet, note prise, porte, sifflet, avertisseur, alarme, téléphone, moteur | Coupent le niveau 1 et le niveau 2 |
| 1 (bas) | Curseur, texte, suite du dialogue, pas, erreur douce | Sont ignorés si un son de niveau supérieur joue |

**Les silences voulus.**
- Constatations chez une victime, dernier dialogue avec Royer, moment où M. Faure est retrouvé : la musique s'arrête. Il reste le bruitage de texte.
- Écran de bilan : une demi-seconde de silence avant le jingle.
- Pas de bruitage de pas pendant un dialogue.
- Console en pause ou carnet ouvert : la musique continue, moins fort.

**Les transitions.**
- Changement de zone avec fondu d'écran : le volume général baisse en même temps que l'image (environ un tiers de seconde), puis la nouvelle musique démarre au début.
- Même musique dans la zone suivante : elle continue sans coupure.
- Entrée en dialogue : la musique reste. Elle ne change que si la scène le demande.
- Jour et nuit : la musique de nuit remplace celle de la zone. Pas de mélange entre les deux.

**Volume.** Les bruitages de niveau 1 sont nettement plus faibles que la musique. Tester sur le haut-parleur d'une vraie console ou avec un émulateur précis, pas seulement au casque.

---

## 6. Le choix technique : moteur maison ou moteur existant

Un « moteur sonore » est le petit programme qui, 60 fois par seconde, lit la partition et envoie les ordres à la puce.

### Ce qui existe aujourd'hui (recherche de novembre 2026)

| Moteur | Outil pour composer | Bruitages | Licence | Remarques |
|---|---|---|---|---|
| hUGEDriver | hUGETracker (logiciel gratuit, Windows, macOS, Linux) | Non inclus, mais prévu : une fonction libère une voie puis la rend | Domaine public | Fourni en assembleur pour RGBDS. Demande le fichier hardware.inc en version 4.2 ou plus. La version du moteur doit correspondre à celle du logiciel |
| fortISSimO | hUGETracker | Non inclus | Domaine public (d'après son auteur ; à vérifier sur le dépôt) | Réécriture plus rapide et plus petite de hUGEDriver, selon son propre auteur. Le projet a déménagé de GitHub vers Codeberg |
| GBT Player | Tout logiciel au format MOD | Non inclus | MIT (citer l'auteur) | Version RGBDS fournie, mais figée en version 3 : les nouveautés vont à la version Game Boy Advance |
| GBSoundSystem | Game Boy Tracker | Inclus | MIT | Non examiné en détail (à vérifier) |
| DevSound X, DevSoundLite | Texte (pas de logiciel graphique) | Non inclus | MIT | Non examiné en détail (à vérifier) |
| Carillon | Éditeur d'époque | Inclus (FX Hammer) | Aucune licence déclarée | À éviter : droit d'usage incertain |

Pour les bruitages seuls :
- **CBT-FX** : lit les sons créés avec FX Hammer, utilise les voies 2 et 4, s'entend avec hUGEDriver. Mais il est écrit pour GBDK (langage C), pas pour RGBDS, et la page consultée ne cite pas de licence (à vérifier).
- **VGM2GBSFX** et **le moteur de bruitages de Libbet** : cités par la documentation de hUGEDriver. Le second est présenté comme simple et fait pour l'assembleur. Licence et état non vérifiés (à vérifier).

### Les deux options

| | A. Tout écrire soi-même | B. Moteur existant (hUGEDriver) + bruitages maison |
|---|---|---|
| Avantages | On comprend chaque ligne. Fidèle à l'esprit « assembleur comme à l'époque ». Aucune dépendance. Taille minimale | La musique marche en quelques heures. On compose à la souris et on entend le résultat tout de suite. Domaine public : aucune contrainte. Très utilisé, donc documenté |
| Inconvénients | Plusieurs semaines avant la première musique correcte. Il faut aussi inventer un format de partition et taper les notes à la main. Beaucoup de pannes possibles (notes fausses, voies bloquées) | Un morceau de code que l'on n'a pas écrit. Il prend plus de place et de temps de calcul qu'un moteur sur mesure. Il faut suivre les versions du logiciel |

### Recommandation

**Option B, en deux moitiés.**
1. **Musique : hUGEDriver et hUGETracker.** Licence la plus libre, version RGBDS officielle, intégration courte : un appel pour lancer un morceau, un appel à chaque image pour le jouer.
2. **Bruitages : un petit moteur maison en assembleur.** Un bruitage est une courte liste d'ordres pour la voie 2 ou la voie 4. Le moteur demande la voie à hUGEDriver, joue la liste, puis rend la voie. C'est un bon exercice : petit, utile, et il fait comprendre la puce sonore.

Si la place ou la vitesse manquent plus tard, fortISSimO peut remplacer hUGEDriver sans refaire les musiques, puisqu'il lit les mêmes morceaux (à vérifier au moment du changement).

Précaution relevée dans la documentation : le moteur ne doit pas jouer pendant qu'un morceau se charge. Il faut un drapeau « musique prête » ou couper les interruptions pendant le chargement.

---

## 7. Place en mémoire et ordre de réalisation

### Place (estimations, à mesurer)

| Élément | Taille estimée |
|---|---|
| Code de hUGEDriver | 2 à 3 Ko |
| Moteur de bruitages maison | moins de 0,5 Ko |
| 20 bruitages (10 à 40 octets chacun) | environ 0,5 Ko |
| Une musique de 40 à 60 s | 1,5 à 4 Ko |
| 4 musiques indispensables | 8 à 12 Ko |
| 10 musiques | 20 à 35 Ko |
| Mémoire vive utilisée | quelques centaines d'octets |

Total visé : **une à deux banques de 16 Ko** pour tout l'audio. La cartouche actuelle de 32 Ko ne suffit pas pour le jeu complet ; le document technique doit réserver une banque « audio ». Le moteur et le morceau en cours doivent être visibles en même temps : c'est une contrainte de rangement à voir avec le document technique.

Pour gagner de la place : réutiliser des passages entre morceaux, faire des boucles courtes, garder la variante « hiver » comme simple changement de tempo.

### Ordre conseillé

1. **Allumer le son.** Faire sortir un seul bip au démarrage. Cela prouve que la puce est bien réglée.
2. **Trois bruitages** : curseur, valider, texte. Ils servent tout de suite dans les menus et les dialogues.
3. **Intégrer hUGEDriver** avec un morceau de test fourni par l'outil.
4. **Une musique** : « Le bourg », même en version courte de 20 s.
5. **Faire cohabiter** : un bruitage emprunte la voie 2 pendant la musique, puis la rend.
6. Les priorités entre bruitages, puis le fondu de volume entre zones.
7. Les trois autres musiques indispensables, puis les autres bruitages indispensables.
8. Tout ce qui est marqué « plus tard ».

---

## 8. Questions ouvertes pour l'auteur

1. **Qui compose ?** L'auteur, un proche, un musicien bénévole ? Si c'est quelqu'un d'autre, sous quelle licence donne-t-il ses musiques ?
2. **Moteur :** d'accord pour hUGEDriver en musique et un moteur maison pour les bruitages, ou préférence pour tout écrire soi-même ?
3. **Bruitage de texte :** un clic à chaque lettre, ou aucun son pendant les dialogues ? Certains joueurs le trouvent fatigant.
4. **Bruitage de pas :** on le garde, ou le héros marche en silence ?
5. **Avertisseur deux tons :** on le garde (2 secondes, une seule fois dans le jeu), ou on l'enlève pour rester sobre ?
6. **Jour et nuit :** une seule musique de nuit pour toutes les zones, cela suffit-il ?
7. **Réglage du son :** faut-il une option « musique coupée » dans le carnet ?
8. **Vraie console :** le jeu doit-il être testé sur une vraie Game Boy Color ? Le rendu du haut-parleur change les choix de volume.
9. **Budget mémoire :** combien de banques le document technique peut-il donner à l'audio ?
10. **Nombre de musiques à la sortie :** 4, ou les 10 ?

---

## Sources consultées

Lues en novembre 2026, tout est reformulé.

- « hUGETracker » (dépôt du logiciel) - https://github.com/superdisk/hugetracker
- « hUGEDriver : integration » (documentation) - https://superdisk.github.io/hUGETracker/hUGEDriver/integration.html
- « hUGEDriver : sound effects » (documentation) - https://superdisk.github.io/hUGETracker/hUGEDriver/sfx.html
- « Drivers comparison » (tableau comparatif écrit par l'auteur de fortISSimO, donc à lire avec recul) - https://github.com/ISSOtm/fortISSimO/wiki/Drivers-comparison
- « fortISSimO » (dépôt archivé, renvoie vers Codeberg) - https://github.com/ISSOtm/fortISSimO
- « GBT Player » - https://www.github.com/AntonioND/gbt-player
- « CBT-FX » (version dérivée) - https://github.com/bbbbbr/CBT-FX

Non lue, à consulter par l'auteur :
- Nouveau dépôt de fortISSimO - https://codeberg.org/ISSOtm/fortISSimO
