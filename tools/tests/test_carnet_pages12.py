"""T43 : les pages 1 et 2 du carnet, propres a chaque personnage (src/carnet/page1.asm, page2.asm).

Les quatre personnages ouvrent chacun SES deux pages :
  gendarme    page 1 « En cours » (mission, etape, notes : celle de T20, inchangee) ; page 2 « Indices »
  eleve       page 1 « Agenda » (maintenant, ensuite ; ni note, ni chiffre) ; page 2 « Mes reperes » (aucun chiffre dans les reperes ; la barre « VERS LE TRESOR » du bas est testee dans test_barre.py)
  educatrice  page 1 « Cahier » (mission, etape n/N, notes cochees) ; page 2 « Fiches »
  Rouxy       pages 1 et 2 sans AUCUN texte : que des pictogrammes (le cadre commun mis a part : « B Fermer », « n/6 »)
La page 1 repond toujours a « que dois-je faire maintenant ? » : avec une mission comme sans.
Les numeros (heros, drapeaux, plage des coffres, pictogrammes) viennent des sources, jamais d'ici. Les textes attendus
sont lus dans donnees/missions/doudou.txt (la mission « Le doudou perdu ») : le test ne recopie aucun texte de mission.
Captures x3 des huit pages : docs/captures/T43-<personnage>-p<page>.png.
"""
import os
import re
import sys

import numpy as np

from outils import RACINE, lire_constantes
import test_carnet as tc

sys.path.insert(0, os.path.join(RACINE, "tools"))
import police  # noqa: E402

SRC = os.path.join(RACINE, "src")
HEROS = lire_constantes(os.path.join(SRC, "heros.asm"), r"HEROS_[A-Z]+")
NOMS = {"gendarme": HEROS["HEROS_GENDARME"], "eleve": HEROS["HEROS_ELEVE"],
        "educatrice": HEROS["HEROS_EDUCATRICE"], "rouxy": HEROS["HEROS_ROUXY"]}
DR = lire_constantes(os.path.join(RACINE, "build", "donnees", "drapeaux.inc"), r"DR_[A-Z0-9_]+")
COFFRES_DEBUT = lire_constantes(os.path.join(SRC, "materiel.inc"), r"PLAGE_COFFRES_DEBUT")["PLAGE_COFFRES_DEBUT"]
MISSION = lire_constantes(os.path.join(RACINE, "build", "donnees", "missions.inc"), r"M_[A-Z_]+")["M_DOUDOU_PERDU"]
PICT = {n[5:]: c for n, c in police.charger_police(os.path.join(RACINE, "donnees")).symboles.items() if n.startswith("pict_")}
ESPACE = tc.CODES[" "]
COCHE = police.charger_police(os.path.join(RACINE, "donnees")).symboles["coche"]
CADRE = set(range(0x10, 0x1D))              # les tuiles du cadre et de l'etoile (rangee 0 et colonnes 0 et 19)
INDICES = ("DR_DOUDOU_SOPHIE", "DR_DOUDOU_GIRARD", "DR_DOUDOU_NADIA", "DR_DOUDOU_AU_SOL")


def textes_mission():
    """{ 'etape': {n: texte}, 'note': {n: texte} } lus dans donnees/missions/doudou.txt."""
    out = {"etape": {}, "note": {}}
    with open(os.path.join(RACINE, "donnees", "missions", "doudou.txt"), encoding="utf-8") as f:
        for ligne in f:
            m = re.match(r"(etape|note) (\d+) (.+)", ligne.strip())
            if m:
                out[m.group(1)][int(m.group(2))] = m.group(3)
    return out


TEXTES = textes_mission()


def tuile(jeu, r, c):
    return jeu.pb.memory[tc.FENETRE + r * 32 + c]


def ligne(jeu, r):
    """La rangee r, de la colonne 1 a 18, en texte (les pictogrammes comptent « # »)."""
    return tc.rangee(jeu, r)[1:19]


def tout_le_texte(jeu):
    return " ".join(tc.rangee(jeu, r) for r in range(1, 17))


def lire_drapeaux(jeu, drapeaux):
    """Leve (dans la memoire du jeu) les drapeaux donnes : nombres de 0 a 255. Les autres sont remis a zero."""
    a = jeu.adresse("wDrapeaux")
    for i in range(32):
        jeu.pb.memory[a + i] = 0
    for n in drapeaux:
        jeu.pb.memory[a + n // 8] |= 1 << (n % 8)


def ouvrir_page(jeu, heros, page, mission=tc.AUCUNE, etape=0, notes=0, drapeaux=()):
    """Le personnage `heros` ouvre son carnet a la page `page` (0 ou 1). Le carnet est ferme a la fin de l'appel suivant."""
    jeu.pb.memory[jeu.adresse("wHerosJoue")] = NOMS[heros]
    tc.poser_mission(jeu, mission, etape, notes)
    lire_drapeaux(jeu, drapeaux)
    tc.ouvrir(jeu)
    if page:
        tc.tourner(jeu, "right")


def fermer(jeu):
    jeu.tenir("b", 3)
    jeu.attendre(5)


def demarrer():
    return tc.demarrer()


def test_gendarme_garde_sa_page(v):
    jeu = demarrer()
    ouvrir_page(jeu, "gendarme", 0, MISSION, 2, 0b11)
    v.verifier("gendarme : titre de la page", tc.onglet(jeu).strip(), tc.titre_page(1).strip())
    v.verifier("gendarme : rubrique de la mission", tc.texte(jeu, 2, 2), "Mission en cours")
    v.verifier("gendarme : rubrique de l etape", tc.texte(jeu, 5, 2), "Étape")
    v.verifier("gendarme : rubrique des notes", tc.texte(jeu, 8, 2), "Notes")
    v.verifier("gendarme : la premiere note a sa puce", tc.texte(jeu, 9, 2)[:1], "-")
    fermer(jeu)
    ouvrir_page(jeu, "gendarme", 0)
    v.verifier("gendarme sans mission : il sait quoi faire", (tc.texte(jeu, 4), tc.texte(jeu, 8)), ("Aucune mission", "Parle aux"))
    fermer(jeu)
    ouvrir_page(jeu, "gendarme", 1, drapeaux=[DR[INDICES[0]], DR[INDICES[2]]])
    v.verifier("gendarme page 2 : titre", tc.onglet(jeu).strip(), tc.titre_page(2).strip())
    v.verifier("gendarme page 2 : indice 1 repere", (tuile(jeu, 3, 2), tc.texte(jeu, 3, 4)), (PICT["loupe"], "L'heure : 8 h"))
    v.verifier("gendarme page 2 : indice 2 a trouver", (tuile(jeu, 5, 2), tc.texte(jeu, 5, 4)), (PICT["case"], "?????"))
    v.verifier("gendarme page 2 : indice 3 repere", (tuile(jeu, 7, 2), tc.texte(jeu, 7, 4)), (PICT["loupe"], "Sans doudou"))
    v.verifier("gendarme page 2 : indice 4 a trouver", (tuile(jeu, 9, 2), tc.texte(jeu, 9, 4)), (PICT["case"], "?????"))
    v.verifier("gendarme page 2 : le compte", tc.texte(jeu, 15, 2), "Trouvés : 2/4")
    jeu.fin()


def test_eleve_agenda(v):
    jeu = demarrer()
    ouvrir_page(jeu, "eleve", 0, MISSION, 2, 0b11)
    v.verifier("eleve : titre", tc.onglet(jeu).strip(), "Agenda")
    v.verifier("eleve : « Maintenant » avec sa fleche", (tuile(jeu, 2, 2), tc.texte(jeu, 2, 4)), (PICT["fleche"], "Maintenant"))
    v.verifier("eleve : « Ensuite » avec sa double fleche", (tuile(jeu, 7, 2), tc.texte(jeu, 7, 4)), (PICT["suite2"], "Ensuite"))
    maintenant = (tc.texte(jeu, 4) + " " + tc.texte(jeu, 5)).strip()
    ensuite = (tc.texte(jeu, 9) + " " + tc.texte(jeu, 10)).strip()
    v.verifier("eleve : maintenant = l'etape en cours", maintenant, TEXTES["etape"][2])
    v.verifier("eleve : ensuite = l'etape d'apres", ensuite, TEXTES["etape"][3])
    v.verifier("eleve : la mission en petit, avec son dossier", (tuile(jeu, 12, 2), tc.texte(jeu, 12, 4)), (PICT["dossier"], "Ma mission"))
    tout = tout_le_texte(jeu)
    v.verifier("eleve : aucune note", ("Notes" in tout) or (TEXTES["note"][1] in tout), False)
    v.verifier("eleve : aucun « n/N » ni score (les chiffres des textes de la mission sont ceux de la mission)", "/" in tout, False)
    fermer(jeu)
    ouvrir_page(jeu, "eleve", 0, MISSION, 3, 0)       # SIMPL-D (26 nov. 2026) : le doudou de Timothee a 3 etapes (4 avant, 5 pour le gendarme)
    v.verifier("eleve : derniere etape, maintenant", (tc.texte(jeu, 4) + " " + tc.texte(jeu, 5)).strip(), TEXTES["etape"][3])
    v.verifier("eleve : derniere etape, rien apres", tc.texte(jeu, 9), "C'est presque")
    fermer(jeu)
    ouvrir_page(jeu, "eleve", 0)
    v.verifier("eleve sans mission : maintenant", (tc.texte(jeu, 4), tc.texte(jeu, 5)), ("Parle aux gens", "autour de toi."))
    v.verifier("eleve sans mission : ensuite", tc.texte(jeu, 9), "Une mission")
    fermer(jeu)
    ouvrir_page(jeu, "eleve", 1)
    v.verifier("eleve page 2 : titre", tc.onglet(jeu).strip(), "Mes repères")
    v.verifier("eleve page 2 : l'adulte, avec son etoile", (tuile(jeu, 2, 2), tc.texte(jeu, 2, 4)[:10]), (PICT["etoile"], "Mon adulte"))
    v.verifier("eleve page 2 : le coin calme", (tuile(jeu, 4, 2), tc.texte(jeu, 4, 4)[:10]), (PICT["calme"], "Coin calme"))
    v.verifier("eleve page 2 : le plan", (tuile(jeu, 6, 2), tc.texte(jeu, 6, 4)[:8]), (PICT["plan"], "Mon plan"))
    v.verifier("eleve page 2 : trois coches", [tuile(jeu, r, 18) for r in (2, 4, 6)], [COCHE] * 3)
    v.verifier("eleve page 2 : « Je sais : »", tc.texte(jeu, 9, 2), "Je sais :")
    v.verifier("eleve page 2 : six cases a venir", [tuile(jeu, 11, 3 + 2 * i) for i in range(6)], [PICT["case"]] * 6)
    tout = tout_le_texte(jeu)
    v.verifier("eleve page 2 : aucun chiffre ni score", bool(re.search(r"[0-9/]", tout)), False)
    jeu.fin()


def test_educatrice_cahier(v):
    jeu = demarrer()
    ouvrir_page(jeu, "educatrice", 0, MISSION, 2, 0b11)
    v.verifier("educatrice : titre", tc.onglet(jeu).strip(), "Cahier")
    v.verifier("educatrice : la mission", (tuile(jeu, 2, 2), tc.texte(jeu, 2, 4)), (PICT["dossier"], "Mission"))
    v.verifier("educatrice : l'etape et son rang", (tuile(jeu, 5, 2), tc.texte(jeu, 5, 4)), (PICT["case"], "Étape 2/3"))
    v.verifier("educatrice : l'etape en cours", (tc.texte(jeu, 6) + " " + tc.texte(jeu, 7)).strip(), TEXTES["etape"][2])
    v.verifier("educatrice : « Notes »", tc.texte(jeu, 8, 2), "Notes")
    v.verifier("educatrice : une coche devant chaque note", (tuile(jeu, 9, 2), tuile(jeu, 11, 2)), (COCHE, COCHE))
    v.verifier("educatrice : la premiere note", (tc.texte(jeu, 9) + " " + tc.texte(jeu, 10)).strip(), TEXTES["note"][1])
    fermer(jeu)
    ouvrir_page(jeu, "educatrice", 0)
    v.verifier("educatrice sans mission : elle sait quoi faire", (tc.texte(jeu, 4), tc.texte(jeu, 8)), ("Aucune mission", "Parle à l'équipe"))
    fermer(jeu)
    ouvrir_page(jeu, "educatrice", 1)
    v.verifier("educatrice page 2 : titre", tc.onglet(jeu).strip(), "Fiches")
    portraits = [(tuile(jeu, 3 if i < 4 else 9, 3 + 4 * (i % 4))) for i in range(8)]
    v.verifier("educatrice page 2 : huit portraits", portraits, [PICT["personne"]] * 8)
    cases = [tuile(jeu, (3 if i < 4 else 9) + 2, 2 + 4 * (i % 4) + k) for i in range(8) for k in range(3)]
    v.verifier("educatrice page 2 : 24 cases de chemin, vides au depart", cases, [PICT["case"]] * 24)
    tout = tout_le_texte(jeu)
    v.verifier("educatrice page 2 : aucun texte autre que le titre", tout.replace(" ", "").replace("#", ""), "")
    jeu.fin()


def pictogrammes_seulement(jeu, rangees=range(0, 17)):
    """Rien d'autre que des pictogrammes et des espaces dans les cases de contenu (colonnes 1 a 18)."""
    permis = set(PICT.values()) | {ESPACE}
    intrus = []
    for r in rangees:
        for c in range(1, 19):
            t = tuile(jeu, r, c)
            if r == 0 and t in CADRE:
                continue
            if t not in permis:
                intrus.append((r, c, hex(t)))
    return intrus


def test_rouxy_sans_aucun_texte(v):
    jeu = demarrer()
    ouvrir_page(jeu, "rouxy", 0, MISSION, 2, 0b01)
    v.verifier("rouxy page 1 : rien que des pictogrammes (titre compris)", pictogrammes_seulement(jeu), [])
    v.verifier("rouxy page 1 : la truffe, puis une case par etape (faite, ici, 1 a venir)",
               [tuile(jeu, 3, 2)] + [tuile(jeu, 3, 4 + 2 * i) for i in range(4)],
               [PICT["truffe"], PICT["case_cochee"], PICT["fleche"], PICT["case"], ESPACE])      # SIMPL-D : 3 etapes (la 4e case n'existe plus)
    v.verifier("rouxy page 1 : une case par note (trouvee, a trouver)",
               [tuile(jeu, 6, 2)] + [tuile(jeu, 6, 4 + 2 * i) for i in range(4)],
               [PICT["patte"], PICT["patte"], PICT["case"], PICT["case"], PICT["case"]])
    v.verifier("rouxy page 1 : la fin des cases de notes", tuile(jeu, 6, 12), ESPACE)
    fermer(jeu)
    ouvrir_page(jeu, "rouxy", 0)
    v.verifier("rouxy sans mission : rien que des pictogrammes", pictogrammes_seulement(jeu), [])
    v.verifier("rouxy sans mission : truffe, fleche, personne", [tuile(jeu, 6, c) for c in (6, 9, 12)],
               [PICT["truffe"], PICT["fleche"], PICT["personne"]])
    fermer(jeu)
    ouvrir_page(jeu, "rouxy", 1)
    v.verifier("rouxy page 2 : rien que des pictogrammes (titre compris)", pictogrammes_seulement(jeu), [])
    v.verifier("rouxy page 2 : huit odeurs inconnues (cases vides)",
               [tuile(jeu, r, 4 + 3 * i) for r in (3, 5) for i in range(4)], [PICT["case"]] * 8)
    v.verifier("rouxy page 2 : aucune cachette, huit cases", [tuile(jeu, 9, 4 + 2 * i) for i in range(8)], [PICT["case"]] * 8)
    v.verifier("rouxy page 2 : la maison est toujours marquee", (tuile(jeu, 12, 2), tuile(jeu, 12, 4)), (PICT["maison"], PICT["case_cochee"]))
    fermer(jeu)
    ouvrir_page(jeu, "rouxy", 1, drapeaux=[COFFRES_DEBUT, COFFRES_DEBUT + 7, COFFRES_DEBUT + 40])
    os_ = [tuile(jeu, 9, 4 + 2 * i) for i in range(8)]
    v.verifier("rouxy page 2 : trois cachettes trouvees, trois os", os_, [PICT["os"]] * 3 + [PICT["case"]] * 5)
    fermer(jeu)
    ouvrir_page(jeu, "rouxy", 1, drapeaux=[COFFRES_DEBUT + i for i in range(12)])
    os_ = [tuile(jeu, 9, 4 + 2 * i) for i in range(8)]
    v.verifier("rouxy page 2 : douze cachettes, la barre s'arrete a huit os", os_, [PICT["os"]] * 8)
    jeu.fin()


def test_chacun_a_ses_deux_pages_et_les_captures(v):
    jeu = demarrer()
    images = {}
    for nom in NOMS:
        for page in (0, 1):
            ouvrir_page(jeu, nom, page, MISSION, 2, 0b11, drapeaux=[DR[INDICES[0]], DR[INDICES[1]], COFFRES_DEBUT, COFFRES_DEBUT + 1, COFFRES_DEBUT + 2])
            contenu = [tc.rangee(jeu, r) for r in range(1, 17)]
            v.verifier("%s page %d : la page n'est pas vide" % (nom, page + 1),
                       any(t not in (ESPACE, 0x10, 0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17) and t != 0
                           for t in [tuile(jeu, r, c) for r in range(1, 17) for c in range(1, 19)]), True)
            v.verifier("%s page %d : bas de page commun (n/6)" % (nom, page + 1), tc.bas(jeu)[2], str(page + 1)[0])
            tc.copier_capture(jeu, "T43-%s-p%d" % (nom, page + 1))
            images[(nom, page)] = tc.image(jeu).tobytes()
            fermer(jeu)
    v.verifier("les huit pages sont toutes differentes", len(set(images.values())), 8)
    # sans mission, chaque personnage a quand meme quelque chose a lire sur sa page 1
    for nom in NOMS:
        ouvrir_page(jeu, nom, 0)
        v.verifier("%s sans mission : la page 1 dit quoi faire" % nom,
                   any(tuile(jeu, r, c) != ESPACE for r in range(1, 17) for c in range(1, 19)), True)
        fermer(jeu)
    jeu.fin()
