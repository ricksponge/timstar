# CINQLIEUX : « Les cinq lieux » facile, et plus aucun blocage (25 novembre 2026)

Branche `claude/lieux-debloquer` (depuis `claude/jalon-6` 011d0f8). Message de l'auteur : la mission est trop dure, et sans elle on ne pouvait pas faire les autres.

## Cause (MESURE dans PyBoy, `/tmp/mes/mesure.py`)
- Malo donnait « Les cinq lieux » **sans rien demander** (`.debut2` de `VisiteMalo`).
- Une mission commencee et pas finie fermait **toutes** les autres : la garde `autres_missions` (« une seule mission a la fois ») renvoyait au personnage ordinaire, et le jeu ne savait pas laisser une mission.
- Mesure : « Les cinq lieux » commencee, puis parler a Hugo, Mme Chartier, Samia, Louane, Karim, Lila : 0 offre, 0 mission commencee. Sans elle, Hugo lance « Les trois portes ».
- Ce n'est PAS l'ordre des episodes, ni un drapeau `visite_...`, ni la scene du bus.
- Pourquoi les tests ne l'ont pas vu : `test_missions_libres` et `test_fin_a_pied` jouent chaque mission jusqu'au bout avant la suivante (jamais « commencee puis laissee ») ; `test_ordre_libre` verifiait meme que le blocage existait (« une mission en cours : aucune offre »), comme voulu a l'epoque.
- Le defaut est GENERAL : n'importe quelle mission commencee bloquait les autres.

## Ce qui change
1. **Moteur (petit)** : `AbandonnerMission` (rejouer.asm, banque des episodes, 6 octets en banque 0 + ~20 pour l'appel dans `CmdMission`). `mission N` laisse la mission en cours : sa plage de drapeaux est baissee (TableRejouer), `wMissionEtapes` revient a 0. Aucun numero de plus : ni etat, ni commande, ni drapeau, ni octet de sauvegarde.
2. **Garde** `autres_missions` (script_eleve.inc) : elle DEMANDE « On change de mission ? Oui / Non » (propositions.txt). Non = comme avant. Oui = le personnage propose sa mission.
   Les gardes en double (Malo : `VisiteMalo` ; Samia : `QuatreSamia`) sont retirees : la question serait posee deux fois. La garde de Malo vise maintenant `Script_CollegeMalo`.
3. **Les cinq lieux** : Malo demande « Je te montre cinq lieux utiles ? / Oui, allons-y / Plus tard ». Le plan du hall se lit sans question (9 textes de questions retires) ; trois etapes (« Karim, au hall », « Le plan, au hall », « Lila, au self ») ; la mission finit sur place au dernier lieu (plus de retour chez Malo). Memes 5 points, memes seuils, meme coffre, meme scene du bus et fin d'episode.
4. Le plan du hall de l'episode 9 (`PlanKarim`, « Le plan du hall ») est un autre script : non touche (verifie par les tests).

## Verifie / non verifie
Voir le compte rendu de la session. Textes : lignes de 18 caracteres au plus (test), aucun mot medical (test existant).

## Ajoute sans demande
- Texte `offre_malo` / `offre_malo_non` / `changer_mission` ; `test_cinq_lieux.py` ; ligne dans ressources-partagees.md ; retrait des deux gardes en double.
- Flags : aucun ajoute. Les trois drapeaux `visite_infirmerie/cdi/toilettes` restent (ils sont poses ensemble par le plan) ; aucun numero libere.

## PROVISOIRE
Aucune ligne `PROVISOIRE` ajoutee. Limite connue : laisser une mission la remet a zero (ses points et ses lieux deja trouves sont perdus).
