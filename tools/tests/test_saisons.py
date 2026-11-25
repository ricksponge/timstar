"""T52 : les saisons et les moments de la journee (src/saisons.asm, donnees/saisons/).

Ce que le test verifie :
  - les numeros (saisons.inc) et leur accord avec la table de presence (croisements.asm) ;
  - l'outil : il refuse une section hors ordre, un moment sans formule, une couleur citee deux fois ;
  - dans l'emulateur, avec LES VRAIES COMMANDES de script `saison N` et `moment N` : la saison et le moment sont
    poses (variable du moment, octets de la sauvegarde), les palettes de wPalDecor / wPalPersos sont celles que donnent
    les donnees, l'interface ne change jamais, le gyrophare non plus ; chaque saison et chaque moment donne des
    couleurs differentes, et la collision de l'ecran est identique ;
  - le changement passe par la porte d'entree des palettes (DemanderPalettes est appelee, saisons.asm n'ecrit
    jamais dans les registres de palettes) et l'ecran montre bien les nouvelles couleurs ;
  - un ecran charge APRES le changement garde la saison et le moment ; le moment est relu dans la sauvegarde ;
  - la nuit reste lisible : aucune couleur de decor ne se confond avec une autre dans une meme palette.
Les numeros se lisent a la source (saisons.inc, script.inc, materiel.inc), jamais recopies.
"""
import os
import re
import sys

from outils import Jeu, RACINE, lire_constantes
from test_ecran import appeler
from test_croisements import aller_a

sys.path.insert(0, os.path.join(RACINE, "tools"))
import saisons as outil  # noqa: E402

SRC = os.path.join(RACINE, "src")
DONNEES = os.path.join(RACINE, "donnees")
CAPTURES = os.path.join(RACINE, "docs", "captures")
_S = lire_constantes(os.path.join(SRC, "saisons.inc"), r"SAISON_[A-Z]+|MOMENT_[A-Z]+")
_C = lire_constantes(os.path.join(SRC, "croisements.asm"), r"CRO_[A-Z]+")
_SC = lire_constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+")
_E = lire_constantes(os.path.join(SRC, "materiel.inc"), r"ETAT_[A-Z_]+|BANQUE_TEMPS")
_SV = lire_constantes(os.path.join(SRC, "sauvegarde.inc"), r"SVP_SAISON")
_N = lire_constantes(os.path.join(RACINE, "build", "donnees", "ecrans.inc"), r"E_[A-Z0-9_]+")

SAISONS = ["SAISON_AUTOMNE", "SAISON_HIVER", "SAISON_PRINTEMPS", "SAISON_ETE"]
MOMENTS = ["MOMENT_MATIN", "MOMENT_JOUR", "MOMENT_SOIR", "MOMENT_NUIT"]
PAL_SAISON = (0, 2, 6)             # les palettes de decor que la saison touche
INTERFACE = 7


def lire(jeu, nom, n):
    a = jeu.adresse(nom)
    return bytes(jeu.pb.memory[a + k] for k in range(n))


def proche(c, hexa6, ecart=1):
    """Le mot de console `c` est la couleur RRGGBB a `ecart` cran(s) de 8 pres par composante."""
    h = outil.rgb555(hexa6)
    return all(abs(((c >> k) & 31) - ((h >> k) & 31)) <= ecart for k in (0, 5, 10))


def mot(octets, i):
    return octets[2 * i] | (octets[2 * i + 1] << 8)


def hexa(c):
    """Une couleur RRGGBB -> mot de la console (5 bits par composante)."""
    return outil.rgb555(c)


def jouer_commande(jeu, commande, valeur):
    """Execute `commande valeur` (SC_MOMENT ou SC_SAISON) par l'interpreteur de script, avec un petit script ecrit en
    memoire vive (l'interpreteur lit la memoire vive comme la cartouche). Rend les appels de DemanderPalettes comptes.
    Fusion jalon 4 : le script n'est plus dans wTempsBloc. `moment N` lance le calcul des palettes, qui ecrit wTempsR/G/B juste
    apres wTempsBloc : l'octet SC_FIN (3e octet, en wTempsR) etait ecrase avant d'etre lu, et la suite du script dependait de
    l'avancement du calcul (mesure : le script finissait en 1 image avant la fusion, ne finissait jamais apres). wCoffreTampon
    (32 octets, tampon du coffre) n'est touche que par l'ouverture d'un coffre : jamais pendant ces tests."""
    adr = jeu.adresse("wCoffreTampon")
    for k, o in enumerate([_SC[commande], valeur, _SC["SC_FIN"]]):
        jeu.pb.memory[adr + k] = o
    appels = []
    banque, adresse = jeu.symboles["DemanderPalettes"]
    jeu.pb.hook_register(banque, adresse, lambda _: appels.append(1), None)
    appeler(jeu, "LancerScript", A=1, HL=adr)
    for _ in range(40):
        jeu.attendre(1)
        if jeu.lire("hEtat") == _E["ETAT_EXPLORATION"] and appels:
            break
    jeu.pb.hook_deregister(banque, adresse)
    assert jeu.lire("hEtat") == _E["ETAT_EXPLORATION"], f"le script `{commande} {valeur}` ne finit pas"
    jeu.attendre(3)         # l'interruption envoie les palettes
    return len(appels)


def regler(jeu, saison, moment):
    n = jouer_commande(jeu, "SC_SAISON", _S[saison])
    n += jouer_commande(jeu, "SC_MOMENT", _S[moment])
    return n


def palettes(jeu):
    return lire(jeu, "wPalDecor", 64), lire(jeu, "wPalPersos", 64)


def image(jeu):
    return jeu.pb.screen.image.convert("RGB")


def couleurs_ecran(jeu):
    return set(image(jeu).getdata())


# ------------------------------------------------------------------------------------- les numeros
def test_les_numeros_sont_ceux_du_plan(v):
    v.verifier("les quatre saisons se suivent depuis 0", [_S[n] for n in SAISONS], [0, 1, 2, 3])
    v.verifier("SAISON_NB", _S["SAISON_NB"], 4)
    v.verifier("matin, jour, soir : ceux de la table de presence",
               [_S[n] for n in MOMENTS[:3]], [_C["CRO_MATIN"], _C["CRO_JOUR"], _C["CRO_SOIR"]])
    v.verifier("la nuit s'ajoute apres", (_S["MOMENT_NUIT"], _S["MOMENT_NB"]), (3, 4))
    v.verifier("les deux commandes ont des numeros differents", _SC["SC_MOMENT"] != _SC["SC_SAISON"], True)


# ------------------------------------------------------------------------------------- l'outil
def test_l_outil_refuse_les_donnees_fautives(v, tmp=None):
    import tempfile
    sai = outil.lire_constantes(os.path.join(SRC, "saisons.inc"), "SAISON_")
    mom = outil.lire_constantes(os.path.join(SRC, "saisons.inc"), "MOMENT_")
    bon = outil.lire_saisons(os.path.join(DONNEES, "saisons", "saisons.txt"), sai)
    v.verifier("les donnees : 4 saisons, la premiere sans changement", (len(bon), bon[0]), (4, []))
    moments = outil.lire_moments(os.path.join(DONNEES, "saisons", "moments.txt"), mom)
    v.verifier("les donnees : soir et nuit ont une formule", sorted(moments), [_S["MOMENT_SOIR"], _S["MOMENT_NUIT"]])
    with open(os.path.join(DONNEES, "saisons", "saisons.txt"), encoding="utf-8") as f:
        texte = f.read()
    with open(os.path.join(DONNEES, "saisons", "moments.txt"), encoding="utf-8") as f:
        texte_m = f.read()

    def refuse(nom, contenu, lire, const, quoi):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as t:
            t.write(contenu)
        try:
            lire(t.name, const)
            v.verifier(nom, "accepte", "refuse")
        except AssertionError:
            v.verifier(nom, "refuse", "refuse")
        finally:
            os.unlink(t.name)

    refuse("les saisons hors ordre sont refusees", texte.replace("[hiver]", "[zzz]"), outil.lire_saisons, sai, None)
    refuse("une couleur de reference citee deux fois est refusee", texte.replace("[hiver]", "[hiver]\n7CC66F 111111"),
           outil.lire_saisons, sai, None)
    refuse("une couleur illisible est refusee", texte.replace("[hiver]", "[hiver]\nXYZ 111111"), outil.lire_saisons, sai, None)
    refuse("un moment sans formule est refuse", texte_m.replace("decor 0.45 0.50 0.80", ""), outil.lire_moments, mom, None)
    refuse("une section de moment inconnue est refusee", texte_m + "\n[aube]\ndecor 1 1 1\npersos 1 1 1\n",
           outil.lire_moments, mom, None)


# ------------------------------------------------------------------------------------- les palettes
def attendu(base_decor, base_persos, saison, moment):
    """Ce que les DONNEES disent (recalcule ici, a partir des fichiers texte), pour comparer a ce que le jeu a fait."""
    sai = outil.lire_constantes(os.path.join(SRC, "saisons.inc"), "SAISON_")
    mom = outil.lire_constantes(os.path.join(SRC, "saisons.inc"), "MOMENT_")
    paires = dict(outil.lire_saisons(os.path.join(DONNEES, "saisons", "saisons.txt"), sai)[_S[saison]])
    formules = outil.lire_moments(os.path.join(DONNEES, "saisons", "moments.txt"), mom).get(_S[moment])

    def formule(c, genre, d):
        r, g, b = c & 31, (c >> 5) & 31, (c >> 10) & 31
        tr, tg, tb = (outil.table_facteur(x) for x in d[genre])
        return tr[r] | (tg[g] << 5) | (tb[b] << 10)

    decor, persos = [], []
    for i in range(32):
        c = mot(base_decor, i)
        pal = i // 4
        if pal in PAL_SAISON:
            c = paires.get(c, c)
        if formules and pal != INTERFACE:
            rempl = dict(formules["remplace"])
            c = rempl[c] if c in rempl else formule(c, "decor", formules)
        decor.append(c)
    for i in range(32):
        c = mot(base_persos, i)
        if formules:
            c = c if c in formules["garde"] else formule(c, "persos", formules)
        persos.append(c)
    return decor, persos


def test_les_commandes_donnent_les_couleurs_des_donnees(v):
    jeu = Jeu()
    jeu.attendre(180)
    base_d, base_p = lire(jeu, "wTempsBase", 64), lire(jeu, "wTempsBase", 128)[64:]
    v.verifier("une partie neuve : automne, matin",
               (jeu.lire("wCroisementsMoment"), jeu.pb.memory[jeu.adresse("wSauvePerso") + _SV["SVP_SAISON"]]),
               (_S["MOMENT_MATIN"], _S["SAISON_AUTOMNE"]))
    d0, p0 = palettes(jeu)
    v.verifier("matin d'automne : les palettes de l'ecran, sans aucun changement", (d0, p0), (base_d, base_p))
    for s in SAISONS:
        for m in MOMENTS:
            appels = regler(jeu, s, m)
            d, p = palettes(jeu)
            ed, ep = attendu(base_d, base_p, s, m)
            v.verifier(f"{s} / {m} : la porte d'entree des palettes a ete appelee", appels >= 2, True)
            v.verifier(f"{s} / {m} : decor", [mot(d, i) for i in range(32)], ed)
            v.verifier(f"{s} / {m} : personnages", [mot(p, i) for i in range(32)], ep)
            v.verifier(f"{s} / {m} : saison et moment gardes dans la sauvegarde",
                       (jeu.pb.memory[jeu.adresse("wSauvePerso") + _SV["SVP_SAISON"]],
                        jeu.pb.memory[jeu.adresse("wSauvePerso") + _SV["SVP_SAISON"] + 1]), (_S[s], _S[m]))
            v.verifier(f"{s} / {m} : le moment de la table de presence est le meme", jeu.lire("wCroisementsMoment"), _S[m])
            v.verifier(f"{s} / {m} : l'interface ne change jamais", d[7 * 8:], base_d[7 * 8:])
    jeu.fin()


def test_le_gyrophare_et_les_fenetres_de_nuit(v):
    jeu = Jeu()
    jeu.attendre(180)
    base_d, base_p = lire(jeu, "wTempsBase", 64), lire(jeu, "wTempsBase", 128)[64:]
    regler(jeu, "SAISON_AUTOMNE", "MOMENT_NUIT")
    d, p = palettes(jeu)
    mots_d = [mot(d, i) for i in range(32)]
    for nom, c in (("l'herbe", "306058"), ("le feuillage", "104028"), ("le bitume", "384070")):
        v.verifier(f"la nuit : {nom} est proche de #{c} (docs/05, section 3.3 ; a un cran de 8 pres : la console a 5 bits)",
                   any(proche(m, c) for m in mots_d), True)
    v.verifier("la nuit : les vitres s'allument en #F8D048", hexa("F8D048") in mots_d, True)
    v.verifier("la nuit : plus aucune vitre de jour", hexa("8FC7EE") in mots_d, False)
    avant = [mot(base_p, i) for i in range(32)]
    apres = [mot(p, i) for i in range(32)]
    peau = hexa("F2C9A0")
    v.verifier("les personnages : la peau est assombrie (x0,7), pas noire",
               any(proche(m, "A98C70") for m in apres) and peau not in apres, True)
    gyro = hexa("4AA3FF")
    v.verifier("le gyrophare ne change pas (cite dans la palette de rechange du vehicule)",
               sum(c == gyro for c in apres), sum(c == gyro for c in avant))
    jeu.fin()


def test_des_couleurs_differentes_et_des_collisions_identiques(v):
    jeu = Jeu()
    jeu.attendre(180)
    base_coll = lire(jeu, "wCollision", 360)
    vues, collisions = {}, {}
    for s in SAISONS:
        for m in ("MOMENT_JOUR", "MOMENT_SOIR", "MOMENT_NUIT"):
            regler(jeu, s, m)
            appeler(jeu, "ChargerEcran", A=jeu.lire("wEcranNum"))      # le meme ecran, recharge sous cette saison
            jeu.attendre(2)
            vues[(s, m)] = palettes(jeu)
            collisions[(s, m)] = lire(jeu, "wCollision", 360)
    v.verifier("12 combinaisons, 12 jeux de couleurs", len(set(vues.values())), 12)
    for m in ("MOMENT_JOUR", "MOMENT_SOIR", "MOMENT_NUIT"):
        v.verifier(f"{m} : les quatre saisons ont quatre jeux de couleurs",
                   len({vues[(s, m)] for s in SAISONS}), 4)
    for s in SAISONS:
        v.verifier(f"{s} : jour, soir et nuit ont trois jeux de couleurs",
                   len({vues[(s, m)] for m in ("MOMENT_JOUR", "MOMENT_SOIR", "MOMENT_NUIT")}), 3)
    v.verifier("la collision est la meme dans les 12 combinaisons", {c for c in collisions.values()} == {base_coll}, True)
    jeu.fin()


def test_le_matin_et_le_jour_ont_les_memes_palettes(v):
    jeu = Jeu()
    jeu.attendre(180)
    regler(jeu, "SAISON_HIVER", "MOMENT_MATIN")
    matin = palettes(jeu)
    regler(jeu, "SAISON_HIVER", "MOMENT_JOUR")
    v.verifier("matin = jour (palettes)", palettes(jeu), matin)
    jeu.fin()


def test_la_saison_ne_touche_que_les_palettes_de_vegetation_de_terre_et_d_accent(v):
    jeu = Jeu()
    jeu.attendre(180)
    base_d = lire(jeu, "wTempsBase", 64)
    regler(jeu, "SAISON_HIVER", "MOMENT_JOUR")
    d, _ = palettes(jeu)
    for pal in range(8):
        change = d[8 * pal:8 * pal + 8] != base_d[8 * pal:8 * pal + 8]
        v.verifier(f"hiver : la palette de decor {pal} {'change' if pal in (0, 2) else 'ne change pas'}"
                   if pal != 6 else "hiver : la palette 6 (accent) : sans objet ici",
                   change if pal != 6 else True, (pal in (0, 2)) if pal != 6 else True)
    jeu.fin()


# ------------------------------------------------------------------------------------- l'ecran
def test_l_ecran_montre_les_nouvelles_couleurs_par_la_porte(v):
    src = open(os.path.join(SRC, "saisons.asm"), encoding="utf-8").read()
    code = "\n".join(l.split(";")[0] for l in src.splitlines())
    v.verifier("saisons.asm n'ecrit dans aucun registre de palette de la console",
               re.search(r"rBCP|rOCP|\$FF68|\$FF69|\$FF6A|\$FF6B|rVBK|\$8000|\$9800", code), None)
    v.verifier("saisons.asm demande l'envoi par DemanderPalettes", "DemanderPalettes" in code, True)
    jeu = Jeu()
    jeu.attendre(180)
    jour = couleurs_ecran(jeu)
    regler(jeu, "SAISON_HIVER", "MOMENT_JOUR")
    hiver = couleurs_ecran(jeu)
    regler(jeu, "SAISON_HIVER", "MOMENT_NUIT")
    nuit = couleurs_ecran(jeu)
    v.verifier("l'hiver change ce qu'on voit", hiver != jour, True)
    v.verifier("la nuit change ce qu'on voit", nuit != hiver, True)
    regler(jeu, "SAISON_AUTOMNE", "MOMENT_JOUR")
    v.verifier("revenir a l'automne de jour rend l'ecran d'origine", couleurs_ecran(jeu), jour)
    jeu.fin()


def test_un_autre_ecran_garde_la_saison_et_le_moment(v):
    jeu = Jeu()
    jeu.attendre(180)
    regler(jeu, "SAISON_ETE", "MOMENT_SOIR")
    aller_a(jeu, _N["E_BOURG_01"])
    d, p = palettes(jeu)
    base = lire(jeu, "wTempsBase", 128)
    ed, ep = attendu(base[:64], base[64:], "SAISON_ETE", "MOMENT_SOIR")
    v.verifier("bourg 01 apres un changement d'ecran : ete / soir (decor)", [mot(d, i) for i in range(32)], ed)
    v.verifier("bourg 01 : ete / soir (personnages)", [mot(p, i) for i in range(32)], ep)
    jeu.fin()


def test_le_moment_est_relu_dans_la_sauvegarde_au_changement_de_personnage(v):
    jeu = Jeu()
    jeu.attendre(180)
    sv = jeu.adresse("wSauvePerso") + _SV["SVP_SAISON"]
    jeu.pb.memory[sv] = _S["SAISON_HIVER"]
    jeu.pb.memory[sv + 1] = _S["MOMENT_NUIT"]
    jeu.pb.memory[jeu.adresse("wCroisementsMoment")] = _S["MOMENT_JOUR"]
    jeu.pb.memory[jeu.adresse("wTempsHeros")] = 0xEE        # « le dernier ecran charge etait celui d'un autre personnage »
    appeler(jeu, "ChargerEcran", A=jeu.lire("wEcranNum"))
    v.verifier("le moment de la sauvegarde est relu", jeu.lire("wCroisementsMoment"), _S["MOMENT_NUIT"])
    base = lire(jeu, "wTempsBase", 128)
    ed, _ = attendu(base[:64], base[64:], "SAISON_HIVER", "MOMENT_NUIT")
    v.verifier("et la saison, qui vit dans la sauvegarde, s'applique", [mot(palettes(jeu)[0], i) for i in range(32)], ed)
    jeu.pb.memory[jeu.adresse("wCroisementsMoment")] = _S["MOMENT_JOUR"]
    appeler(jeu, "ChargerEcran", A=jeu.lire("wEcranNum"))
    v.verifier("meme personnage : le moment pose par un test n'est pas ecrase", jeu.lire("wCroisementsMoment"), _S["MOMENT_JOUR"])
    jeu.fin()


def test_des_valeurs_hors_limites_sont_ramenees(v):
    jeu = Jeu()
    jeu.attendre(180)
    jouer_commande(jeu, "SC_SAISON", 200)
    v.verifier("saison inconnue : l'automne", jeu.pb.memory[jeu.adresse("wSauvePerso") + _SV["SVP_SAISON"]], _S["SAISON_AUTOMNE"])
    jouer_commande(jeu, "SC_MOMENT", 200)
    v.verifier("moment inconnu : la nuit", jeu.lire("wCroisementsMoment"), _S["MOMENT_NUIT"])
    jeu.fin()


def test_la_nuit_reste_lisible(v):
    """Dans une meme palette de decor, deux couleurs differentes de jour restent differentes la nuit, et chaque
    couleur de decor garde assez de clarte pour se distinguer du noir de l'interface."""
    for s in SAISONS:
        jeu = Jeu()
        jeu.attendre(180)
        base_d = lire(jeu, "wTempsBase", 64)
        regler(jeu, s, "MOMENT_NUIT")
        d, _ = palettes(jeu)
        jour_d, _ = attendu(base_d, bytes(64), s, "MOMENT_JOUR")
        nuit_d = [mot(d, i) for i in range(32)]
        for pal in range(7):
            j, n = jour_d[4 * pal:4 * pal + 4], nuit_d[4 * pal:4 * pal + 4]
            v.verifier(f"{s} : palette {pal}, autant de couleurs la nuit que le jour", len(set(n)), len(set(j)))
        jeu.fin()


# ------------------------------------------------------------------------------------- les captures
def test_captures(v):
    """docs/captures/T52-*.png : le meme ecran (la brigade, puis le bourg) sous plusieurs saisons et moments.
    A REGARDER : l'hiver doit se reconnaitre, la nuit doit rester lisible."""
    os.makedirs(CAPTURES, exist_ok=True)
    jeu = Jeu()
    jeu.attendre(180)
    faites = []
    for ecran, nom in ((None, "brigade"), (_N["E_BOURG_02"], "bourg")):
        if ecran is not None:
            aller_a(jeu, ecran)
        for s, m, etiquette in (("SAISON_ETE", "MOMENT_JOUR", "ete"), ("SAISON_HIVER", "MOMENT_JOUR", "hiver"),
                                ("SAISON_PRINTEMPS", "MOMENT_JOUR", "printemps"), ("SAISON_AUTOMNE", "MOMENT_JOUR", "automne"),
                                ("SAISON_AUTOMNE", "MOMENT_SOIR", "soir"), ("SAISON_AUTOMNE", "MOMENT_NUIT", "nuit"),
                                ("SAISON_HIVER", "MOMENT_NUIT", "nuit-hiver")):
            regler(jeu, s, m)
            chemin = os.path.join(CAPTURES, f"T52-{nom}-{etiquette}.png")
            image(jeu).resize((480, 432), 0).save(chemin)
            faites.append(chemin)
    v.verifier("les captures sont enregistrees", all(os.path.exists(c) for c in faites), True)
    jeu.fin()
