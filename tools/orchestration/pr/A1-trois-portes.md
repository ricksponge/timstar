# A1 « Les trois portes » (mission 12, paquet A)
Fichiers : donnees/missions/trois_portes.txt, donnees/textes/trois_portes.txt, donnees/scripts/trois_portes.asm, donnees/drapeaux.txt (5 drapeaux propres a l'eleve, a la fin), donnees/ecrans/mou-09.txt (Hugo : script=PortesHugo ; 3 declencheurs pour les plaques), tools/tests/test_paquet_a.py (nouveau).
Joue : Hugo (MOU-09) -> plaques A11/A12/A13 (A) -> Hugo. 4 points donnes en avancant, seuils 1 1. Hugo redit d'abord l'ancien texte (test_college inchange).
On ne reste pas bloque : 2e demande a Hugo = il montre la porte avec nous.
Verifie : tests de test_paquet_a (parcours, ordre libre, aide, textes/plage), test mute (script de Hugo remis a l'ancien -> le test echoue).
Non verifie : mGBA. Non ajoute sans demande : rien en dehors de la mission (le test et ce fichier sont demandes).
A savoir : « Cheffe Marchand » et les 3 etoiles de l'ecran de fin sont le defaut T94 (moteur).
