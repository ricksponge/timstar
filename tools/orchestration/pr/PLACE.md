# PLACE : liberer la place des drapeaux de l'eleve (25 novembre 2026)

Branche `claude/place-drapeaux`, issue de `claude/jalon-6` (1adb0bf). Aucun script de mission, aucun texte touche.

## Probleme (mesure)
Drapeaux de l'eleve : 124 sur 124 (zone principale 95 + zone BIS 29). Les 4 dernieres missions (30 prevues, 26 jouables)
n'ont aucune place.

## Mesure
- Un script nomme un drapeau par UN octet : 0 a 127 = commun, 128 a 254 = propre. Soit 128 communs et 127 propres.
- Communs declares : 44 (rangs 0 a 43), plus 1 evenement d'essai (octets 48 a 55). Les octets 56 a 127 (72) ne servent a
  rien : ils sont gardes a des evenements qui n'existent pas (le plan en prevoyait 10, il y en a 1, pour les tests).
- Sauvegarde : le bloc de chaque personnage garde 256 bits de drapeaux propres (`SVP_DRAPEAUX`, 32 octets) ; seuls les
  decalages 0 a 126 etaient nommables. Les decalages 127 a 255 existent donc deja, en memoire vive et en sauvegarde.
- Aucun des 124 drapeaux de l'eleve n'est inutilise (chacun est lu par un script, un ecran ou un test) : rien a recuperer
  sans toucher aux scripts, ce qui est interdit ici.
- Banque 0 : 4 788 octets libres avant (seuil 2 048).

## Options
1. **Zone haute (choisie)** : les octets 64 a 127 deviennent des propres (decalages 127 a 190). +64 places. Cout : +8 octets
   de banque 0 (`AdresseOctet`), 3 constantes, la 3e zone dans l'outil. Risque : faible (aucun numero ne bouge, le format de
   sauvegarde ne change pas). Prix : 2 evenements nommables au lieu de 10.
2. Mettre les drapeaux de l'eleve en COMMUN (octets 56 a 127) : 0 octet de code, +72 places, mais « effacer » (carnet, page 6) ne
   touche jamais la moitie commune : un eleve efface garderait ses drapeaux ; et les quatre personnages les partageraient.
   Rejetee : risque de comportement faux, pas seulement de place.
3. Recycler des drapeaux d'une mission a l'autre (remise a zero a la fin) : oblige a modifier les scripts des missions
   (interdit ici) et chaque mission devrait etre sure de ne pas etre rejouee a moitie. Gain : une quinzaine (les `*_plus_tard`).
   Rejetee : trop risquee pour trop peu.

## Ce qui est fait
- `src/materiel.inc` : `ZONE_HAUTE_OCTET` 64, `ZONE_HAUTE_DECALAGE` 127, `ZONE_HAUTE_NB` 64.
- `src/drapeaux.asm` : `AdresseOctet` renvoie le propre de decalage `octet + 63` pour les octets 64 a 127.
- `tools/drapeaux.py` : 3e zone (`zone` 2), `NB_MAX` lu dans `materiel.inc`, `places_aventure()`, messages.
- `tools/episodes.py` : message de mission a cheval sur deux zones.
- Tests : `test_place_drapeaux.py` (nouveau, dont le garde-fou « au moins 40 libres ») ; `test_drapeaux`,
  `test_drapeaux_moities`, `test_drapeaux_recuperes` mis a jour (plus de commun d'octet >= 64, une zone de plus).
- Docs : `ressources-partagees.md` (plages, journal du ticket).

## Verifie
Voir le rapport de l'agent (resultats de `make clean && make`, `verifier.py`, tranches de tests, `make test-wram`).

## Effet sur les anciennes sauvegardes
Aucun : les 124 drapeaux deja declares gardent le meme numero et le meme octet (compare avant/apres sur `drapeaux.inc`,
et test). `SAUVE_VERSION` et la taille des blocs ne changent pas. Les bits de la zone haute valent 0 dans une vieille
sauvegarde. (Rappel : la fusion Lea du jalon 6 avait deja change les numeros de la zone BIS ; une sauvegarde d'AVANT cette
fusion se lit toujours de travers, ce n'est pas du a ce ticket.)

## Ajoute sans que ce soit demande
- `drapeaux.places_aventure()` (outil) pour que les tests ne recopient pas les tailles de zone.
- Le message d'erreur de l'outil nomme maintenant les trois zones.

## Pour le ticket suivant
- Les 4 missions : declarer leurs drapeaux a la fin de `donnees/drapeaux.txt` sous `@propre eleve`. L'outil les range en zone haute.
- Une mission tient dans une seule zone : la premiere declaree apres le remplissage de la zone BIS ouvre la zone haute.
- Si un evenement commun de plus est necessaire (> 2), il faut redonner de la place aux communs : ce n'est pas gratuit.
