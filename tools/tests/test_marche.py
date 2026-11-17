"""Test de marche : deplacements et collisions sur l'ecran de la brigade."""
from outils import Jeu, Verificateur


def test_marche(v):
    jeu = Jeu()
    jeu.attendre(180)
    # T09 : les bords nord et est de la brigade mènent maintenant à d'autres écrans. Ce test ne vérifie que
    # les collisions de la brigade : on ferme ces deux voisins (en mémoire) pour que le héros reste dans
    # l'écran. Les changements d'écran ont leur propre test (test_transition.py).
    jeu.pb.memory[jeu.adresse("wVoisinNord")] = 0xFF
    jeu.pb.memory[jeu.adresse("wVoisinEst")] = 0xFF
    # T10 : la porte de la brigade s'ouvre maintenant sur l'accueil ; ici on s'en sert comme d'un mur
    # (l'entree dans la brigade a son propre test : test_portes.py)
    jeu.fermer_les_portes()
    jeu.photo("marche_1_depart")
    v.verifier("position de depart", jeu.position(), (72, 78))

    jeu.tenir("up", 60)
    v.verifier("bloque par la porte de la brigade", jeu.position(), (72, 64))
    jeu.photo("marche_2_devant_porte")

    jeu.tenir("down", 10)
    v.verifier("descend de 10 pixels", jeu.position(), (72, 74))

    jeu.tenir("left", 200)
    v.verifier("bloque par l'habitant", jeu.position(), (36, 74))
    jeu.photo("marche_3_contre_habitant")

    # --- Ce qui suit a ete refait pour T08 (brigade retouchee : haies sur les bords, sentier au nord,
    # voiture sur son emplacement dalle devant la brigade, banc au bas). Chaque valeur est justifiee
    # par le plan de collision de BOURG-01 (colonne = x / 8, ligne = y / 8 ; les pieds du heros sont le
    # carre de 8x8 en bas du dessin : colonnes (x+4)/8 a (x+11)/8, lignes (y+8)/8 a (y+15)/8).
    jeu.tenir("down", 200)
    # a x = 36 les pieds sont dans la colonne 5 ; la route occupe les lignes 12 a 15 ; le banc est colonne 5, ligne 16
    v.verifier("bloque par le banc, au bas de la route", jeu.position(), (36, 112))
    jeu.photo("marche_4_contre_banc")
    jeu.tenir("right", 300)
    # la route (lignes 12 a 15) est ouverte jusqu'au bord : le voisin BOURG-02 n'est pas encore gere par le moteur
    v.verifier("bord droit de l'ecran, par la route", jeu.position(), (144, 112))
    jeu.tenir("up", 200)
    # colonnes 18-19 : la haie ferme les lignes 0 a 11 ; il ne reste que la route (ligne 12 : pieds a y = 96, donc y = 88)
    v.verifier("bloque par la haie de l'est", jeu.position(), (144, 88))
    jeu.tenir("left", 36)
    jeu.tenir("up", 200)
    # x = 108 : les pieds sont dans la colonne 13, sous la voiture (colonnes 12 a 15, lignes 9 a 11)
    v.verifier("bloque sous la voiture", jeu.position(), (108, 88))
    jeu.photo("marche_5_sous_voiture")
    jeu.tenir("right", 28)
    jeu.tenir("up", 300)
    # x = 136 : les pieds couvrent les colonnes 17 et 18 = le sentier (libre de la ligne 0 a la route)
    v.verifier("monte le sentier jusqu'au bord haut", jeu.position(), (136, 0))
    jeu.photo("marche_6_haut_du_sentier")
    jeu.tenir("left", 400)
    # T24 : la bande d'une case de la ligne 1 (au-dessus du toit) est fermee par une haie, colonnes 5 a 14 ;
    # la colonne 15 reste libre : pieds a gauche = colonne 15 = x + 4 >= 120 donc x = 116
    v.verifier("bloque par la haie au-dessus du toit", jeu.position(), (116, 0))
    jeu.tenir("down", 100)
    # x = 116 : pieds dans la colonne 15 ; ligne 2 libre, ligne 3 = le mat de drapeau ; pieds en bas = y + 15 <= 23
    v.verifier("bloque par le mat du drapeau", jeu.position(), (116, 8))
    jeu.tenir("right", 300)
    # pieds en ligne 2 : colonnes 15 a 18 libres (16 = herbe, 17-18 = sentier), colonne 19 = haie ;
    # pieds a droite = x + 11 <= 151 donc x = 140
    v.verifier("bloque par la haie de l'est, en haut", jeu.position(), (140, 8))
    jeu.photo("marche_7_contre_la_haie")
    jeu.fin()
