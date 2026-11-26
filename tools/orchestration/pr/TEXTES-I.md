# TEXTES-I : huit conversations calmes (26 novembre 2026)

Branche `claude/textes-I-calme`. Pas de commit, pas de fusion. Trois voix : un personnage (« tu »), Timothée (« je », ses choix, son « À RETENIR »), narration sans nom (jamais « tu »). Plus de vocabulaire de réussite.

## Fait
- Textes réécrits : `respire`, `le_cdi`, `un_coin_calme`, `le_vestiaire` (réécriture validée de l'audit 4.1), `foot`, `le_jeu_de_roles`, `aider_louane`, `a_son_rythme`. Toutes les étiquettes `[id]` gardées.
- Après chaque choix : une boîte de Timothée qui redit le choix (première boîte du texte de la branche, `@ Timothée`), puis le personnage répond.
- Scripts : seul `donnees/scripts/le_cdi.asm` change (`selon .album, .roman, .grand`, trois `dire` puis `aller .ok` : même logique, même suite). `le_vestiaire`, `foot`, `aider_louane`, `a_son_rythme`, `le_jeu_de_roles`, `un_coin_calme`, `je_respire` : aucune ligne changée.
- Tests : `tools/tests/test_textes_i.py` (3 tests : narration sans « tu » ; une boîte Timothée et une boîte « À RETENIR » par conversation ; aucun mot mission/bravo/réussi/prouvé). `test_lieux1.py` : 2 lignes (CDI : 12 textes au lieu de 9 ; le choix passe par `cdi_etagere_c`).

## Mesuré
- `make clean && make` : ok. `NB_TEXTES` 487 -> 490 (3 textes ajoutés : `cdi_etagere_a/b/c`). Banques de textes : banque 11 libre 172 -> 0 octet, banque 12 25 -> 3, banque 13 11 139 -> 9 489 (les textes débordent un peu sur la 13 ; ~1 650 octets de plus au total). Rien d'autre n'est plein.
- `verifier.py` : NUMEROS COHERENTS.
- Modules joués, 0 échec : textes_i, textes, table_textes, budget, respire, vestiaire, foot, lieux1, quatre_coin_recre, episode9, b3, simpl_a, paquet_a, paquet_a3_a9, finitions, college, scripts, scripts_missions, banques_suite, evenements, ordre_libre, tresor, fin_jeu, simpl_melange, karate, mon_sac, missions_libres. Suite complète non lancée (consigne).
- Captures lues (`lieux1-cdi-etagere`, `rythme-2-les-trois-gestes`) : lisibles. Restaurées ensuite (docs/captures, gendarme.gbc).

## Supposé / non vérifié
- Pas vu à l'écran : les boîtes « À RETENIR » en fin de conversation et les boîtes d'allusion (le texte est contrôlé par l'outil, 18 caractères, 4 boîtes). Pas de console.
- Faits d'école (à vérifier) : prénom écrit sur le sac, « Dis-le au prof de sport avant le cours », on peut aller au CDI à la récré, « on se change vite, chacun regarde son sac ».
- `rythme_debut` : la boîte « Oui, je veux bien » est dans le texte de la question, donc elle se redit si la partie est reprise en route (inoffensif).

## Ajouté sans demande
- 3 textes `cdi_etagere_a/b/c` (le « je » de chaque livre). `cdi_etagere_ok` et `cdi_etagere_deja` passent en étiquette Timothée (ils étaient sans nom, en « je »).
- Au CDI, Lise dit « Tu peux venir à la récré » (message du CDI). Dans « Aider Louane », Timothée dit « Je t'écoute » avant la question (l'écoute d'abord).
- Dans le texte de `foot`, « Beau tir ! » retiré (jugement) ; Malo raconte « J'ai demandé : je joue aussi ? ».

## « À retenir » de chaque conversation (dit par Timothée)
- Je respire : « je respire avant de parler. »
- Le CDI : « je peux venir au CDI à la récré. »
- Un coin calme : « Trop de bruit ? Je vais chez Lise. » (Lise dit aussi : on peut venir avec un ami.)
- Le vestiaire : « je me change vite. J'oublie ? Je dis. »
- Foot : « je peux demander : je joue aussi ? »
- Le jeu de rôles : « je reste là et je cherche un adulte. »
- Aider Louane : « j'écoute d'abord, puis j'explique. »
- À son rythme : « je demande d'abord ce qu'elle veut. »

## Allusion à l'étoile (une par conversation)
- Je respire (ép. 2, rumeur) : Lise, « Une étoile ne se presse pas. Elle brille doucement. »
- Le CDI (ép. 7, piste) : Lise, « Un livre, au fond, parle d'une étoile dans un jardin. »
- Un coin calme (ép. 6, détail) : l'étoile en papier au mur de Lise, « Un élève dit qu'une vraie est tombée du ciel. »
- Le vestiaire (ép. 7) : Malo, « on dit qu'une étoile est tombée du ciel » (texte validé, resté une rumeur : un cran en dessous de l'échelle ; à décider).
- Foot (hors épisode) : Malo, « Ça file vite, comme une étoile filante ! »
- Le jeu de rôles (ép. 9) : Agathe, « Et si c'était l'étoile qui était perdue ? »
- Aider Louane (ép. 6, détail) : Louane, « Hier soir, j'ai vu une étoile filer. J'ai fait un vœu. »
- À son rythme (ép. 9, piste) : Louane, son pigeon « dort dans un arbre. Il voit les étoiles, la nuit. » (l'arbre, pas la pierre).

## Non touché, à faire par l'autre chantier
- `perso_malo.asm` et `perso_louane.asm` : aucune boîte nouvelle n'y est nécessaire. Les offres de Louane (« Tu as un moment ? ») et de Malo ne sont pas dans mes fichiers.

## Une conversation à revoir avec l'auteur
- Le vestiaire : la phrase « On se change vite. Chacun regarde son sac. » (le fichier disait « jamais de tenue ni de corps ») et l'allusion à l'étoile, restée au niveau « rumeur » à l'épisode 7.
