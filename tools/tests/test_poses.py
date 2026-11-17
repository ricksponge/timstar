"""T11 : l'outil de dessin refuse les poses mal decrites (sans emulateur)."""
from test_dessins import Copie, refus


def test_refuse_les_poses_mal_decrites(v):
    with Copie() as c:
        c.remplacer("pose haut   2 2 4\n", "", "persos", "gendarme.txt")
        refus(v, "pose manquante", c, ["pose haut 2", "il manque"])
    with Copie() as c:
        c.remplacer("pose haut   2 2 4", "pose haut   2 8 4", "persos", "gendarme.txt")
        refus(v, "bloc hors de l'image", c, ["sort de l'image"])
    with Copie() as c:
        c.remplacer("pose haut   2 2 4", "pose nord   2 2 4", "persos", "gendarme.txt")
        refus(v, "direction inconnue", c, ["direction", "nord"])
    with Copie() as c:
        c.remplacer("miroir droite 2", "miroir droite 3", "persos", "gendarme.txt")
        refus(v, "miroir d'une pose absente", c, ["miroir", "n'existe pas"])
    with Copie() as c:
        c.remplacer("\npose gauche 0 miroir droite 0", "\npose bas 0 miroir droite 0", "persos", "gendarme.txt")
        refus(v, "pose en double", c, ["déjà décrite"])
