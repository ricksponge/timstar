# QUATRE : les quatre dernieres missions de Timothee (episode 9 « Un coup de main »)

Branche `claude/quatre-missions` (depuis `claude/jalon-6`, b9f9b97). Contenu seulement (donnees/, docs/), + une ligne par mission dans `src/script_eleve.inc` (`autres_missions`), + tests adaptes, + PLANS du livre solution.

## Les quatre missions
| N | Mission | Qui / ou | Objet (existant, donne par aucun script avant) | Lieu |
|---|---|---|---|---|
| 6 | Le plan du hall (A13) | Karim, hall MOU-08 ; 3 endroits : tableau A12 (MOU-10), comptoir du self (MOU-11), bureau de Lise (MOU-12) | Le plan du hall (autocollant) | college |
| 7 | A son rythme (A17) | Louane, parvis MOU-05 ; 1 conversation, 3 gestes | Le pigeon (carte) | college |
| 8 | Le jeu de roles (A16) | Agathe, cour MOU-07 ; 1 conversation, 3 questions | Le preau (autocollant) | college |
| 9 | Un pain merci | Sophie Garnier (BOURG-04) -> Rene Girard (BOURG-02, 3 facons de demander) -> Sophie | La boulangerie (autocollant) | village voisin, a pied par BOURG-16 |

Episode 9 de l'eleve : `[eleve_09_un_coup_de_main]`, titre « Un coup de main » (15 car.), saison novembre, 4 missions. Numeros libres 6 a 9 (0 et 1 reserves ; 20 a 23 restent libres).
Drapeaux (fin de `drapeaux.txt`, `@propre eleve`, zone haute DR 64 a 79) : 16 au total (plan x6, rythme x3, roles x3, pain x4), moins de 24.
Aucun objet, tuile, ecran, commande, etat ni banque de plus. Banque 0 : 4 780 octets libres, inchange. Banque 9 : 14 781 libres. Banque 33 : 2 403 libres (apres).

## Fichiers
- donnees/missions/{le_plan_du_hall,a_son_rythme,le_jeu_de_roles,un_pain_merci}.txt ; donnees/textes/ (memes noms) ; donnees/scripts/ (memes noms) + `perso_sophie.asm`, `perso_girard.asm` (nouveaux aiguillages) ; `perso_karim.asm`, `perso_louane.asm`, `perso_agathe.asm` (une offre de plus, en dernier) ; ecrans mou-10/11/12 (une zone A chacun), bourg-02 (Girard), bourg-04 (Garnier) ; episodes/aventures.txt ; drapeaux.txt.
- src/script_eleve.inc : 4 lignes `aiguiller` dans `autres_missions` (seule modification de src/).
- Tests : tools/tests/test_episode9.py (22 tests, parcours a pied depuis le parvis) ; adaptes : test_college (zone haute des drapeaux propres + etat_visite_finie), test_missions (Sophie de l'essai), test_carnet et test_sauvegarde (une « case vide » LUE, plus « la 6 »), test_episodes (9 episodes / 17), test_aiguillage, test_b3, test_karate, test_ordre_libre, test_paquet_a, test_paquet_a3_a9, test_quatre_coin_recre, test_lea, test_visite (offres suivantes posees finies).
- Livre : docs/solution/{4 pages}.md, README, objets, lieux ; tools/solution/captures.py (PLANS) ; captures refaites dans docs/archive/captures-solution/.

## Les textes (tous)

### le_plan_du_hall
```
[plan_offre] Karim
Tu as un moment ?
Je t'apprends à
lire le plan.
{choix}
> Oui, merci
> Plus tard

[plan_offre_non] Karim
Pas de souci. Le
plan est là, au
mur. Reviens !

[plan_debut] Karim
Sur le plan : la
salle A12, le self
et chez Lise.
---
En A12, regarde
le tableau. Au
self, le comptoir.
---
Chez Lise, c'est
son bureau. Puis
reviens me voir.

[plan_rappel] Karim
Il te reste des
endroits : A12, le
self, chez Lise.

[plan_fin] Karim
Tu as tout vu !
Un plan, ça aide à
se repérer.
---
Tiens, le plan du
hall, en souvenir.
Bonne journée !

[plan_salle]
Le tableau de la
salle A12. Tu sais
où c'est !

[plan_self]
Le comptoir du
self : on y prend
son plateau.

[plan_bureau]
Le bureau de Lise.
Elle est là si
on a besoin.

[plan_deja]
Tu l'as déjà vu.
Va voir un autre
endroit, ou Karim.

[plan_salle_simple]
Le tableau de la
salle A12.

[plan_self_simple]
Le comptoir du
self.

[plan_bureau_simple]
Le bureau de Lise.
Il est bien rangé.
```

### a_son_rythme
```
[rythme_offre] Louane
Ma trousse ne se
ferme pas. Tu veux
m'aider ?
{choix}
> Oui, je veux
> Plus tard

[rythme_offre_non] Louane
Pas grave, je vais
essayer. Reviens
me voir !

[rythme_debut]
Louane tire sur la
fermeture. Ça ne
veut pas fermer.
---
Elle te regarde.
Que fais-tu ?
{choix}
> J'attends
> Je dis : vas-y !
> Je te montre

[rythme_attendre]
Tu attends, sans
rien dire. Louane
essaie encore.
---
@ Louane
Clic ! Je l'ai
fermée moi-même !

[rythme_encourager]
Tu dis : Vas-y !
Louane sourit et
essaie encore.
---
@ Louane
Clic ! Tes mots
m'ont aidée !

[rythme_montrer]
Tu montres comment
on fait. Louane
regarde et essaie.
---
@ Louane
Clic ! J'ai vu
comment faire !

[rythme_merci] Louane
Merci ! J'aime
finir seule, avec
toi à côté.
---
Tiens, la carte du
pigeon. Il me suit
partout !
```

### le_jeu_de_roles
```
[roles_offre] Agathe
On joue à un jeu ?
Je suis perdue et
toi, tu m'aides.
{choix}
> Oui, d'accord
> Plus tard

[roles_offre_non] Agathe
D'accord. Reviens
quand tu veux.
Je serai là.

[roles_debut] Agathe
Snif... Je suis
perdue. Je ne sais
plus où aller.

[roles_question]
Agathe attend. Tu
es l'adulte qui
aide. Que dis-tu ?
{choix}
> Ton prénom ?
> On s'assoit ?
> Je suis là.

[roles_prenom] Agathe
Moi, c'est Agathe.
Merci de me parler
si doucement.

[roles_assoir] Agathe
Oui, on s'assoit.
Ça va déjà mieux.

[roles_present] Agathe
Tu es là. Merci !
Je me sens mieux.

[roles_fin] Agathe
Si je suis perdue,
je reste là et je
cherche un adulte.
---
Merci du jeu !
Voici le préau, en
souvenir du jeu.
```

### un_pain_merci
```
[pain_offre] Sophie Garnier
Tu as un moment ?
J'aimerais un pain
de chez René.
{choix}
> Oui, bien sûr
> Plus tard

[pain_offre_non] Sophie Garnier
Pas de souci. Je
peux attendre.

[pain_debut] Sophie Garnier
Merci ! René est
dans la rue, vers
le sud.
---
Dis bonjour, et
demande un pain.
Je t'attends ici.

[pain_rappel] Sophie Garnier
René est dans la
rue, vers le sud.
Demande un pain.

[pain_question] René Girard
Je t'écoute !
Tu commences ta
phrase comment ?
{choix}
> Bonjour !
> Excusez-moi
> S'il vous plaît

[pain_bonjour] René Girard
Bonjour ! Voilà,
un pain tout chaud
pour Sophie.
---
Porte-le à Sophie,
sur la place.

[pain_excusez] René Girard
Oui, bien sûr !
Voilà un pain tout
chaud pour Sophie.
---
Porte-le à Sophie,
sur la place.

[pain_svp] René Girard
Avec plaisir ! Un
pain tout chaud,
pour Sophie.
---
Porte-le à Sophie,
sur la place.

[pain_deja] René Girard
Sophie t'attend
sur la place. Va !

[pain_fin] Sophie Garnier
Il sent si bon !
Merci beaucoup,
Timothée !
---
Pour toi, un
souvenir : la
boulangerie.
```

## Mesure / Suppose / Ajoute sans demande
**Mesure**
- `make clean && make` : cartouche faite ; `verifier.py` : NUMEROS COHERENTS.
- test_episode9 : 22 / 22 ; la suite entiere, par tranches (voir le rapport) ; `make test-wram WRAM=FF` sur mes modules (voir le rapport).
- Controle « on retire le changement, le test echoue » : sans la ligne `proposer_offre` de Louane, sans le `donner_objet` du jeu de roles, sans la ligne `aiguiller DR_PAIN` de `autres_missions` : 12 tests de test_episode9 echouent (objet absent, offre absente, liste incomplete). Remis, 22 / 22.
- `lint_gbc_dialogue` : OK sur les 12 textes a plusieurs boites ou a choix ; les autres textes (1 boite) passent le test de longueur (18) et la fabrication des textes.
- Nombre de missions de l'eleve dans les episodes : 27 avant, 31 apres (pas 26 / 30 comme dans la consigne) ; seuil 70 % = 22 (lu, jamais ecrit en dur ; le site le dit : « 31 comptees, seuil 22 »).
- Le drapeau « propre » de la zone haute (DR 64 a 127) n'etait pas gere par l'aide de test `test_college._octet_propre` : corrige (constantes lues dans src/materiel.inc).
**Suppose**
- Le titre « Un pain merci » est sans virgule : le site du livre decoupe les listes de missions sur « , » (tools/solution/site.py) ; une virgule casserait la carte.
- Louane / Karim / Agathe / Sophie proposent la nouvelle offre EN DERNIER : un joueur qui n'a rien fini voit d'abord les autres offres (« Plus tard » passe a la suivante).
**Ajoute sans demande**
- Agathe a maintenant un aiguillage (`perso_agathe.asm` reecrit) : elle porte aussi « La recreation » en cours comme avant.
- Sophie Garnier et Rene Girard ont des aiguillages (`perso_sophie.asm`, `perso_girard.asm`) : sans mission du pain, ils disent leurs textes d'avant (doudou perdu inclus).
- Sophie Garnier : sa premiere phrase dans un jeu neuf est desormais l'offre du pain ; les tests qui l'attendaient ordinaire posent `pain_fini`.
- La mission du village (Un pain merci) est hors du paquet A du reservoir (idee B7, docs/v2/25) : a valider par l'auteur.

## Points de realisme (a verifier)
- (à vérifier) Un commerçant tend un pain à un enfant seul pour un voisin, sans parler d'argent : volontairement flou.
- (à vérifier) Plan du hall : un tableau, un comptoir et un bureau « lisibles » dans les salles A12, self et bureau de Lise (emplacement des zones choisi sur les captures).
- (à vérifier) Jeu de roles dans la cour : une enfant joue la « perdue » ; la regle dite est « on reste et on cherche un adulte ».
- (à vérifier) Le panneau « ROMAN ROLLAND » visible sur le parvis (dessin deja dans le jeu, pas touche) : nom d'etablissement reel apparent dans les captures du livre.
