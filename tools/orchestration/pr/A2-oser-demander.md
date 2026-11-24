# A2 « Oser demander » (mission 13, paquet A)
Fichiers : donnees/missions/oser_demander.txt, donnees/textes/oser_demander.txt, donnees/scripts/oser_demander.asm, donnees/drapeaux.txt (2 drapeaux propres), donnees/ecrans/mou-08.txt (Karim : script=OserKarim), tests dans tools/tests/test_paquet_a.py.
Joue : Karim (MOU-08) deux fois ; trois facons de commencer sa phrase, les trois marchent ; 4 points, niveau 3.
COUPLAGE A SAVOIR : Karim n'a qu'un script. OserKarim passe la main a Script_VisiteKarim pendant « Cinq lieux » (lit DR_VISITE_LIEUX_PRIS / DR_VISITE_LIEUX_FINI) et apres sa mission. Si T95 renomme ces deux drapeaux, make refuse : corriger ces deux lignes. Il pose DR_COLLEGE_KARIM_VU (comme l'accueil d'avant).
Non verifie : mGBA.
