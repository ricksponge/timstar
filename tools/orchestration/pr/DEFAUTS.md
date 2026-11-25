# DEFAUTS : deux defauts connus (docs/reprise.md, section 5)

Branche `claude/defauts-carte-karim` (issue de `claude/jalon-6`, e6d5028). Deux commits, dans cet ordre. Aucun drapeau, aucun objet,
aucun etat, aucune commande, aucune banque, aucun octet de sauvegarde, aucune ligne de `src/*.asm` : des donnees et des tests.

## 1. Karim : A devant le guichet ne disait rien

- **Mesure** : Karim (MOU-08) est en cases 6-7, lignes 4-5. Le comptoir (colonnes 4 a 10, lignes 6 et 7) est solide et epais de deux
  cases. A sonde un point a 6 pixels devant les pieds (`SCRIPT_PORTEE`) : de sous le comptoir, il tombe dans le comptoir. Sur toutes les
  positions libres de l'ecran, seuls la gauche et la droite de Karim (54 positions chacune) touchent sa boite ; le haut et le bas : aucune.
- **Correction** : `donnees/ecrans/mou-08.txt`, une ligne `declencheur 4 6 6 2 mode=a script=KarimAiguillage`. Meme script que Karim :
  les missions, les offres et le Karim ordinaire marchent donc des deux cotes. Centre en colonne 7 (celui de Karim : 56 pixels).
- **Test** : `test_defauts.test_karim_repond_devant_le_guichet` (a pied, sous le comptoir, A) : il echoue sans la ligne, il passe avec.
  `test_karim_repond_toujours_de_cote` : le contournement d'avant marche encore.
- **Effet de bord attendu** : la fleche d'aide du hall (T89) compte le guichet comme une chose a toucher. Quand le plan a servi, elle va
  maintenant au guichet (plus proche) et non a l'affiche. Une verification de `test_signal` a ete mise a jour (le reste est intact).
- Pas de `QUI_PARLEUR` : Karim ne se tourne pas vers le heros (il regarde deja vers le bas), aucun script de Karim ne s'en sert.

## 2. La page Carte disait « Aucun lieu connu »

- **Mesure** : Timothee ayant visite tous ses ecrans (MOU et INT, `SVC_LIEUX` bien rempli), `wCarteNb` = 0 et la page disait
  « Aucun lieu connu. ». Avec en plus tout le village : `wCarteNb` = 4 (le village seulement). Cause : `CarteTableLieux`
  (`src/carnet/page3_donnees.inc`) n'avait de ligne que pour les quatre ecrans du village ; aucun ecran de l'eleve n'y etait.
- **Correction** (donnees seulement, dans le fichier de donnees de la page, qui vit deja en banque `BANQUE_CARNET`) :
  trois lieux (le college MOU-05, chez papa MOU-01, chez maman MOU-02 : les memes points que le voyage rapide, `VOY_MAX` non touche),
  un masque `MASQUE_QUARTIER` (l'eleve seul), et 12 lignes `CARTE_DEDANS` (chez maman, chez papa, et les dix ecrans du college : dedans,
  le point qui clignote est celui du college). Textes : « College », « Papa », « Maman » (7 caracteres au plus).
- **Test** : `test_defauts.test_la_carte_de_l_eleve_liste_les_lieux_visites`, `..._un_lieu_pas_visite_n_est_pas_dessine`,
  `..._le_gendarme_ne_voit_pas_le_quartier_de_l_eleve` (vraies arrivees par transition, qui notent le lieu). Sans la correction : 0 lieu,
  le texte vide est la.
- Captures : `docs/archive/captures-defauts/` (carte fin d'aventure, carte au debut, Karim sous le comptoir, Karim qui repond).

## Non verifie / a savoir

- Je n'ai pas joue la partie entiere a pied : les arrivees sont de vraies transitions (`aller_dans`), pas une marche d'un bout a l'autre.
- **A decider** : au titre, avant tout choix, `SVC_LIEUX` a deja le bit 0 (la brigade : l'ecran du demarrage). Je n'ai pas verifie que
  « Nouveau » le remet a zero. Si non, Timothee voit « Brigade » sur sa carte sans y etre alle (c'etait deja vrai depuis que l'eleve
  voit le village, le 25 novembre).
- Les notes de mission (point 2 de #207) et le compteur des « cinq lieux » (point 3) ne sont pas traites : seule la page Carte l'est.
- Pas de traits (routes) entre les trois lieux du quartier : pas de geographie decidee entre eux et le village.
- `docs/reprise.md` (section 5) n'est pas modifie : retirer les deux lignes a la fusion.
