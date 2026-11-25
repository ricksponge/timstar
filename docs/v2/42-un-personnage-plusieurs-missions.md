# V2 - 42 - Un personnage, plusieurs missions (et une seule mission à la fois)

**Écrit le 25 novembre 2026 (ticket T98, issue #223).** Deux règles pour qui écrit une mission : la première dit comment partager un
personnage, la seconde dit qu'on ne fait jamais deux missions en même temps.

---

## 1. Un personnage, plusieurs missions : l'aiguillage

**Le problème.** Dans un fichier d'écran, un personnage n'a qu'un seul script (`script=Nom`). Karim sert « Oser demander » et « Cinq lieux »,
bientôt d'autres. Avant T98, chaque mission passait la main à la suivante par un `aller` écrit à la main : les missions se connaissaient
entre elles, et renommer un drapeau en cassait une autre.

**La règle.** Un personnage qui sert **deux missions ou plus** a **un aiguillage** : un petit script, dans son propre fichier
`donnees/scripts/perso_<nom>.asm`, que le fichier d'écran nomme à la place du script d'une mission. L'aiguillage regarde où en sont les
missions et passe la main au script de la bonne. **Les scripts des missions ne se connaissent pas.**

    Script_KarimAiguillage:
        aiguiller DR_VISITE_LIEUX_PRIS, DR_VISITE_LIEUX_FINI, Script_VisiteKarim   ; « Cinq lieux » est en cours : c'est elle
        aiguiller DR_OSER_PRIS, DR_OSER_FINI, Script_OserKarim                     ; « Oser demander » est en cours : c'est elle
        proposer DR_OSER_PRIS, DR_OSER_FINI, Script_OserKarim                      ; « Oser demander » n'est pas commencée : elle commence ici
        aller Script_CollegeKarim                                                  ; sinon : le Karim ordinaire

- `aiguiller PRIS, FINI, Script_X` : la mission est **en cours** (son drapeau « pris » est levé, son drapeau « fini » ne l'est pas) : on va à son script.
- `proposer PRIS, FINI, Script_X` : la mission **n'est ni commencée ni finie** : on va à son script, qui la commence.
- Le dernier mot est toujours le personnage **ordinaire** (celui d'avant les missions, dans `scripts_college.asm` ou `scripts_visite.asm`).
- **L'ordre compte** : d'abord tous les `aiguiller`, puis les `proposer`, puis le script ordinaire. Un script de mission n'a **plus** à tester
  « suis-je finie ? » : quand elle est finie, l'aiguillage ne l'appelle plus.
- Une mission de plus pour le même personnage = **deux lignes** dans son aiguillage (un `aiguiller`, un `proposer`). On ne touche à aucune autre mission.
- Les scripts cibles sont dans **la même banque** que l'aiguillage (un `aller` ne change pas de banque : `make` refuse sinon, avec un message clair).
  Si une mission est en banque 9 et l'autre en banque 33, on déplace l'une des deux (`donnees/scripts/LISEZMOI.md`).
- Un personnage qui ne sert **qu'une** mission n'a pas besoin d'aiguillage : son script est celui de sa mission, comme avant.

**Ce que ça coûte.** Aucune commande de script de plus, aucun octet de plus en banque 0 (les deux macros, dans `src/script.inc`, n'écrivent que
des `si`, `sinon` et `aller` qui existent). Dans la banque des scripts : environ 11 octets par `aiguiller`, 8 par `proposer`.

**Modèles** : `donnees/scripts/perso_karim.asm` (trois cas), `donnees/scripts/perso_lila.asm` (deux cas). Test joué aux vraies touches :
`tools/tests/test_aiguillage.py`.

---

## 2. Les missions en parallèle ne sont PAS voulues

**Décision de l'auteur (« ce que tu recommandes »), 25 novembre 2026.** À un moment donné, **une seule mission est en cours**. On finit une
mission avant d'en commencer une autre.

**Pourquoi.** Le jeu ne retient qu'**une mission « en cours »** (`wMissionEnCours`). Les commandes `etape`, `note` et `points` agissent sur elle.
Deux missions commencées en même temps se mélangent : les points de l'une arrivent dans l'autre, et l'agenda montre la mauvaise étape.

**Ce que ça demande à qui écrit une mission.**
1. Une mission ne **se commence** (`mission M_xxx`) que par son propre script, jamais depuis le script d'une autre mission.
2. Sur un même personnage, c'est l'aiguillage qui garde l'ordre : la mission en cours passe d'abord (les `aiguiller`), une nouvelle ne commence
   qu'ensuite (les `proposer`).
3. Une mission qu'on peut commencer à plusieurs endroits (comme la visite : Louane, Samia, Malo) pose son drapeau « pris » **juste après
   la commande** `mission`, dans le même script, pour que l'aiguillage la reconnaisse tout de suite.
4. Une mission ne doit pas pouvoir commencer tant qu'une autre est en cours : si le décor le permet (deux personnages qui la proposent
   en même temps), c'est le **contenu** qui l'empêche : le personnage dit « Reviens après » et ne commence rien. Un exemple reste à écrire
   avec la première mission qui en aura besoin.

**Ce que le jeu ne contrôle PAS (noté, pas fait).** Aucun outil ne vérifie aujourd'hui qu'une mission n'en commence pas une autre : il faudrait
suivre tous les chemins d'un script, ce qui n'est pas simple, et le moteur (banque 0) n'a pas la place d'un contrôle à l'exécution sans
toucher au seuil de 2 048 octets. **Le seul filet est le test joué aux vraies touches** : chaque mission est jouée seule, puis enchaînée à
une autre sur le même personnage (`test_aiguillage.py`). Si un jour deux missions en parallèle deviennent voulues, il faudra une **liste** de
missions en cours dans la sauvegarde : ce serait un ticket de moteur à lui seul (`SAUVE_VERSION` monte).

---

## 3. Les missions sont libres (M2, 25 novembre 2026)

**Décision de l'auteur.** Aucune mission de l'élève n'est obligatoire ni cachée derrière une autre. La visite (« Derrière la grille », puis
« Cinq lieux ») est une mission comme les autres ; seul son ordre interne reste (la grille, puis les cinq lieux). La fin du jeu vient à 70 %
des missions de l'élève finies (`FIN_POURCENT`, 19 missions donc un seuil de 14), pas à la dernière mission.

**Ce que ça change pour qui écrit une mission.**
1. **La garde « une seule mission à la fois » s'écrit à UN seul endroit** : `MACRO autres_missions` (`src/script_eleve.inc`), une ligne
   `aiguiller DR_X_PRIS, DR_X_FINI, \1` par mission de l'élève. Le script qui peut COMMENCER une mission écrit `autres_missions <script ordinaire>`
   avant son `mission M_xxx` (ou son `proposer`). Mission de plus = **une ligne** dans cette macro. `test_ordre_libre.py` compare cette liste aux
   missions rangées dans les épisodes de l'élève : une mission oubliée fait échouer le test.
2. **Plus aucun « visite finie » en barrière** dans `donnees/scripts/` ni dans les écrans (`presence=visite_lieux_fini` retiré de MOU-07).
3. **Un personnage qui a plusieurs missions propose la première qui n'est pas finie, dans l'ordre de ses lignes `proposer_offre`.**
   Il demande d'abord « Tu as un moment ? » (texte dans `donnees/textes/propositions.txt`) : « Oui » commence la mission ; « Plus tard » lève
   un drapeau `*_plus_tard` et finit la conversation, et la mission suivante est proposée à la conversation d'après. Quand la liste est
   faite et qu'il reste une mission pas finie, le tour recommence (`.nouveau_tour` : on baisse les `*_plus_tard`, `aller` à son propre aiguillage).
   **Aucune mission n'est donc inatteignable**, et une mission abandonnée (« Plus tard », ou reprise plus tard) laisse la suivante venir.
   Une mission déjà EN COURS passe toujours en premier (`aiguiller`) : le personnage n'en propose pas une autre.
4. **Macros** (`src/script.inc`) : `proposer_offre PRIS,FINI,PLUS_TARD,Script,TEXTE_OFFRE,TEXTE_NON` (question, oui, plus tard) et
   `proposer_reporte PRIS,FINI,PLUS_TARD,Script` (la même chose sans question, pour la DERNIÈRE mission du personnage : « Plus tard » n'a
   alors rien à reporter). Les `*_plus_tard` sont dans la plage de drapeaux de leur mission (`donnees/drapeaux.txt`) : « Rejouer » les baisse.
5. **Modèles** : `perso_karim.asm` (deux offres + une mission sans question), `perso_samia.asm`, `perso_louane.asm`.

**Mesuré** : `tools/tests/test_ordre_libre.py` (9 tests aux vraies touches : une mission du collège se joue sans la visite, « Le mot de retard » sans
« Quatre adultes », Karim propose Karaté sans « Oser demander », la première mission de chaque personnage à plusieurs missions peut commencer,
tout reporté puis le tour recommence, une mission en cours : personne n'en propose ni n'en commence une autre, y compris l'affiche du hall).
**Non fait** : les épisodes ne sont pas renommés (décision de l'auteur) ; les textes des offres n'ont pas été relus par l'auteur.
