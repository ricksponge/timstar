# CARNET3 : le carnet passe de 6 pages à 3

## Ce qui change
- Pages : Découvertes (nouvelle), Carte (inchangée, téléportation gardée), Réglages (ex page 6).
- Découvertes : « n sur 31 choses apprises », la barre, le repère « ▲ l'étoile » à FIN_POURCENT (lu à sa source),
  liste défilante de 6 lignes (curseur ▶ sur les lignes faites, « ??? » sinon). A ouvre le détail (titre, « À retenir : », phrase), B revient.
- Retirées : Collection, En cours, Mes repères, Épisodes. Fichiers supprimés : page1, page2, page5, pages12.inc.
- Phrases : nouveau `donnees/textes/decouvertes.txt` (31 textes) + `TableDecouvertes`. Raison : seules 9 missions sur 31 ont un texte « retenir » seul ;
  les autres sont dans des conversations de formes variées. Coût : phrases en double.
- Nouveau : tuile ▲ ($25) dans la police ; `BarreAfficher`, `DecInit`, `DecTitreMission`.
- Aucun nouvel état, octet de sauvegarde ni banque.

## Tests retirés ou adaptés (aucun affaibli en silence)
- Supprimés (testaient des pages retirées) : test_carnet_pages12, test_carnet_collection, test_carnet_episodes (fichiers entiers).
- test_carnet : retirés `test_le_texte_suit_la_mission`, `test_quatre_notes_remplissent_la_page`, `test_la_coupure_des_textes` (page En cours) ; « six pages » devient « trois pages ».
- test_accessoire : l'interface passait par la page Collection ; retirés `test_accessoire_a_ferme_toujours_le_detail_des_autres_objets` ; le reste écrit l'octet de sauvegarde à la main.
- test_banques_suite : `test_le_carnet_montre_les_memes_textes_depuis_la_banque_32` remplacé par `test_la_page_decouvertes_lit_le_titre_en_banque_32`.
- test_missions : les deux vérifications du texte du carnet (mission en cours, « Aucune mission ») retirées ; le cadre reste vérifié.
- test_socle : liste des points d'accroche (CarnetPage1, 2, 5 n'existent plus).
- test_barre, test_carnet_personnages, test_changement, test_ecran, test_lieux1, test_lea, test_parc, test_fin_a_pied : noms/constantes renommés.
- Ajoutés : test_carnet_decouvertes (11 tests), test de 3 pages qui tournent, Réglages sans « Changer de personnage », barre seulement sur Découvertes.

## Place en ROM
- Banque 0 libre : 4675 -> 5058 octets. Banque 21 : 6879 -> 4618 utilisés. Total utilisé : 152491 -> 151226.

## Mesuré / supposé / non vérifié
- Mesuré : suite complète en 3 tranches (170 s, 359 s, 195 s), puis les 2 échecs corrigés (test_missions, test_socle) relancés verts ; verifier : NUMEROS COHERENTS.
- Supposé : un seul `make test` d'un bloc tient dans 300 s sur machine au repos (non mesuré ici, machine chargée).
- Non vérifié : console réelle.

## À savoir
- Porter / enlever un accessoire n'est plus atteignable par le joueur (c'était dans le détail de Collection). `AccBasculer` existe, personne ne l'appelle.
- Pas de réglage « Texte » : il n'existe pas dans le jeu (vitesse non câblée), donc non ajouté.
- Code mort : `src/carnet/page4.asm` (données de collection, encore appelées), `rejouer.asm`. Un ticket de ménage est à prévoir.
- À mettre à jour : docs/reprise.md et ressources-partagees.md (mentions des six pages).
