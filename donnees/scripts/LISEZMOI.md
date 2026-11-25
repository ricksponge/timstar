# Un fichier de script par mission

Un script est la suite de ce que dit et fait un personnage (`dire`, `choix`, `si`, `poser`, `etape`, `fin`...).
Chaque mission a son fichier ici : `donnees/scripts/<mission>.asm`. **Rien d'autre à faire** : la fabrication
(`make`) trouve le fichier toute seule. Il n'y a aucune liste à mettre à jour, ni dans `src/main.asm` ni dans le `Makefile`.
Modèle complet : `mission_essai.asm`.

## Ce qu'un fichier contient

1. **Une ligne `SECTION` tout en haut**, avec un nom à toi (deux fichiers ne peuvent pas avoir le même nom) :

       SECTION "ScriptsMaMission", ROMX, BANK[BANQUE_SCRIPTS]

   - Toujours `ROMX` et une banque de scripts. **Jamais** de banque 0 (`ROM0`) : elle est pleine et réservée au moteur.
   - `BANQUE_SCRIPTS` (banque 9) est la banque normale. Si `make` dit `Unable to place ... in bank $09`, elle est
     pleine : écris `BANK[BANQUE_SCRIPTS_SUITE]` (banque 33) à la place. Rien d'autre à changer : la table des missions
     et les écrans retrouvent le script tout seuls.
   - Un seul fichier ne peut pas dépasser une banque (16 Ko).
2. **Des étiquettes qui commencent par `Script_`**, puis le nom de la mission, puis le personnage :
   `Script_DoudouNadia`, `Script_DoudouSophie`. Ce nom est celui que les missions (`script NomDuScript`) et les
   écrans (`script=NomDuScript`) citent, sans le `Script_`. Les étiquettes locales (`.rappel`, `.fini`) commencent par un point.
   Si deux fichiers écrivent la même étiquette, `make` refuse et dit les deux fichiers et la ligne.
3. **Seulement les macros de `src/script.inc`** (`dire`, `choix`, `selon`, `si`, `sinon`, `poser`, `oter`, `etape`,
   `note`, `points`, `mission`, `fin_mission`, `aller`, `fin`...). **Pas de code machine** (`ld`, `call`, `jp`...) :
   `make` le refuse. Si une macro te manque, c'est un ticket de moteur : arrête-toi et demande-le.
4. **Les drapeaux** (`DR_...`) viennent de `donnees/drapeaux.txt`, les textes (`TEXTE_...`) de `donnees/textes/`, les
   missions (`M_...`) de `donnees/missions/`. Un drapeau ou un texte qui n'existe pas fait refuser `make`, avec le fichier et la ligne.
5. Un script peut commencer par une ligne `; AVENTURE: <personnage>` (règle des drapeaux propres, voir `donnees/drapeaux.txt`).
6. **Un script d'un personnage de ton fichier** n'est lu par le jeu que si une mission (`script ...`) ou un écran
   (`script=...`) le nomme : écris-le aussi là.

## Les erreurs que tu peux voir

| Message | Ce qu'il veut dire |
|---|---|
| `... est du code machine` | une ligne `ld`, `call`, `jp`... : n'utilise que les macros |
| `un script va en banque, jamais en banque 0` | la ligne `SECTION` est fausse : recopie celle du modèle |
| `l'étiquette « Script_X » existe déjà (fichier ligne N)` | un autre fichier a pris ce nom : change-le |
| `Unable to place ... in bank $09` (rgblink) | la banque 9 est pleine : `BANK[BANQUE_SCRIPTS_SUITE]` |
| `grew too big` (rgbasm) | un seul fichier dépasse 16 Ko : le couper en deux fichiers, chacun avec sa `SECTION` |
| `le script « Script_X » n'existe dans aucun fichier` | la mission ou l'écran cite un script que personne n'écrit |

## Un personnage qui sert plusieurs missions (T98)
Le fichier d'ecran ne donne qu'UN script a un personnage. S'il sert deux missions ou plus, on lui ecrit un **aiguillage** dans
`donnees/scripts/perso_<nom>.asm` (modeles : `perso_karim.asm`, `perso_lila.asm`) et le fichier d'ecran nomme l'aiguillage. Les scripts des
missions ne se connaissent pas. Regle complete, et regle « une seule mission a la fois » : `docs/v2/42-un-personnage-plusieurs-missions.md`.
