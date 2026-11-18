"""T68 : le heros joue a une palette A LUI (suite de T49 : src/accessoire.asm, DessinerJoueur de src/perso.asm).

Le defaut : une palette de personnage est partagee par tout ce qui l'utilise a l'ecran. Le tablier d'Emilie teintait aussi
la bande des voitures, le gilet de l'eleve les habitants au pull rouge, la casquette du gendarme le kepi de Jean-Claude.

Ce que le test verifie
  - la table TableSlotsPerso de la cartouche (les emplacements de palette de chaque personnage) est celle des donnees ;
  - pour les QUATRE heros et pour CHAQUE ecran du jeu : l'emplacement que le heros prend n'est utilise par aucun personnage
    de l'ecran (habitant, voiture, doudou, presents ou non) ; il n'est pas non plus utilise par les autres heros
    « croises » des qu'il y a la place ; sans accessoire il porte exactement les couleurs d'origine de sa palette ; avec ses
    accessoires, une seule palette change (la sienne) et tout le reste de wPalPersos est a l'identique ;
  - les quatre morceaux du heros, dans la table fantome, ont bien ces emplacements (tete en haut, corps en bas) ;
  - A L'IMAGE, sur quatre ecrans qui melangent habitants, voiture et colleges : porter un accessoire ne change aucun pixel
    en dehors du carre du heros ;
  - la palette a soi survit au jour / nuit et au changement de heros, et un heros pose sans ecran charge garde ses
    emplacements d'origine (wAccHeros) ;
  - captures agrandies x3 dans docs/captures/T68-apres-*.png (les T68-avant-* sont celles d'avant le ticket).
Les numeros (heros, objets, ecrans, commandes) se lisent a la source, jamais recopies.
"""
import os
import shutil
import sys
import tempfile

from outils import Jeu, RACINE, lire_constantes, lire_symboles
from test_ecran import appeler
from test_croisements import aller_a, cartouche_d_essai, ligne as ligne_croise, presents
import test_carnet as tc
import test_saisons as tsa
from test_accessoire import (attendu, lire, obtenir, palettes_d_origine, RES, GILET, CASQUETTE,
                             TABLIER, GEND, ELEVE, EDUC, ROUXY, SVA, N, S, E, OBJ)

sys.path.insert(0, os.path.join(RACINE, "tools"))
import cartes  # noqa: E402

DONNEES = os.path.join(RACINE, "donnees")
ECRANS, PALETTES, ZONES, PERSOS = cartes.charger_ecrans(DONNEES)
PAR_NOM = {p.nom: p for p in PERSOS.liste}
NOMS_HEROS = ["gendarme", "eleve", "educatrice", "rouxy"]
VRAIS_ECRANS = sorted(ECRANS)                       # BOURG-01, BOURG-02... INT-02 : ceux qui existent


def masque(nom):
    m = 0
    for (_, slot) in PAR_NOM[nom].morceaux.values():
        m |= 1 << slot
    return m


def slots_de(m):
    return {s for s in range(8) if m >> s & 1}


def pris_par_l_ecran(ident):
    """Les emplacements pris par TOUS les personnages du fichier d'ecran (presents ou non)."""
    m = 0
    for x in ECRANS[ident].persos:
        m |= masque(x["nom"])
    return slots_de(m)


def pris_par_les_autres_heros(h):
    m = 0
    for k, nom in enumerate(NOMS_HEROS):
        if k != h:
            m |= masque("croise_" + nom)
    return slots_de(m)


def numero(ident):
    return N["E_" + ident.replace("-", "_")]


def basculer(jeu, objet, images=120):
    """AccBasculer (la vraie routine du carnet), appelee comme `appeler` de test_ecran, mais en laissant plus d'images :
    elle garde la partie (SauverPartie), ce qui prend quelques images. Rend la retenue (1 = l'objet ne se porte pas)."""
    pb, m, r = jeu.pb, jeu.pb.memory, jeu.pb.register_file
    point = jeu.adresse("EtatCourant")
    etat = {"phase": 0}

    def au_point(_):
        if etat["phase"] == 0:
            etat["sauve"] = (r.A, r.F, r.B, r.C, r.D, r.E, r.HL)
            r.A = objet
            sp = r.SP - 2
            r.SP = sp
            m[sp], m[sp + 1] = point & 0xFF, point >> 8
            m[0x2000] = E["BANQUE_COLLECTION"]
            m[jeu.adresse("hBanque")] = E["BANQUE_COLLECTION"]     # (AppelLointain la tient : SauverPartie la rend)
            r.PC = jeu.adresse("AccBasculer")
            etat["phase"] = 1
        elif etat["phase"] == 1:
            etat["carry"] = bool(r.F & 0x10)
            m[jeu.adresse("hBanque")] = avant
            m[0x2000] = avant
            r.A, r.F, r.B, r.C, r.D, r.E, r.HL = etat["sauve"]
            etat["phase"] = 2

    avant = jeu.lire("hBanque")
    pb.hook_register(0, point, au_point, None)
    for _ in range(images):
        pb.tick(1)
        if etat["phase"] == 2:
            break
    pb.hook_deregister(0, point)
    m[0x2000] = avant
    assert etat["phase"] == 2, "AccBasculer n'est pas revenue"
    return etat["carry"]


def porter(jeu, heros, *objets):
    """Fait porter ces objets au heros joue (obtenus + octets de sauvegarde), sans passer par le carnet."""
    obtenir(jeu, *objets)
    for o in objets:
        jeu.pb.memory[jeu.adresse("wSauvePerso") + SVA + RES.objets[o].teinte[0]] = o + 1


def jeu_heros(heros):
    jeu = Jeu()
    jeu.attendre(200)
    appeler(jeu, "HerosPoser", A=heros)
    return jeu


def charger(jeu, ident):
    """Charge l'ecran par ChargerEcran, puis laisse une image dessiner le heros."""
    r = appeler(jeu, "ChargerEcran", A=numero(ident))
    assert not r["carry"], f"{ident} n'existe pas"
    jeu.attendre(2)


def emplacements(jeu):
    return jeu.lire("wAccSlotTete"), jeu.lire("wAccSlotCorps")


def attributs_du_heros(jeu):
    """Les 3 bits de palette des 4 morceaux du heros (places 0 a 3 de la table fantome)."""
    a = jeu.adresse("wOAM")
    return [jeu.pb.memory[a + 4 * k + 3] & 7 for k in range(4)]


# ------------------------------------------------------------------------------------------ la table
def test_palette_heros_la_table_des_emplacements_est_celle_des_donnees(v):
    sym = lire_symboles()
    banque, adresse = sym["TableSlotsPerso"]
    v.verifier("TableSlotsPerso est en banque BANQUE_COLLECTION", banque, E["BANQUE_COLLECTION"])
    with open(os.path.join(RACINE, "gendarme.gbc"), "rb") as f:
        rom = f.read()
    debut = banque * 0x4000 + adresse - 0x4000
    v.verifier("un octet par personnage, dans l'ordre des P_",
               list(rom[debut:debut + len(PERSOS.liste)]), [masque(p.nom) for p in PERSOS.liste])
    v.verifier("la voiture prend les emplacements 5, 6 et 7", slots_de(masque("voiture")), {5, 6, 7})
    v.verifier("le gendarme prend 0 et 1, Rouxy le 4", (slots_de(masque("gendarme")), slots_de(masque("rouxy"))), ({0, 1}, {4}))


# ----------------------------------------------------------------- les palettes, chaque ecran, chaque heros
def test_palette_heros_aucun_autre_personnage_ne_partage_la_palette_du_heros(v):
    for h, nom in enumerate(NOMS_HEROS):
        jeu = jeu_heros(h)
        origine = palettes_d_origine()
        natur = RES.tenues[h]
        besoin = 1 if natur[0] == natur[1] else 2
        for ident in VRAIS_ECRANS:
            charger(jeu, ident)
            st, sc = emplacements(jeu)
            propres = {st, sc}
            pris = pris_par_l_ecran(ident)
            autres = pris_par_les_autres_heros(h)
            v.verifier(f"{nom} / {ident} : les emplacements sont ceux de ce heros", jeu.lire("wAccHeros"), h + 1)
            v.verifier(f"{nom} / {ident} : ses emplacements {sorted(propres)} ne sont a aucun personnage de l'ecran",
                       propres & pris, set())
            v.verifier(f"{nom} / {ident} : {besoin} emplacement(s) a lui", len(propres), besoin)
            if len(set(range(8)) - pris - autres) >= besoin:
                v.verifier(f"{nom} / {ident} : ... ni aux autres heros, croises ici (il y a la place)", propres & autres, set())
            sans = lire(jeu, "wPalPersos", 64)
            v.verifier(f"{nom} / {ident} : sans accessoire, ses couleurs d'origine, le reste inchange",
                       sans, attendu(h, jeu=jeu))
            v.verifier(f"{nom} / {ident} : ses 4 morceaux portent ses emplacements (tete en haut, corps en bas)",
                       attributs_du_heros(jeu), [st, st, sc, sc])
            # avec les deux accessoires, des le chargement de l'ecran
            porter(jeu, h, GILET, CASQUETTE)
            charger(jeu, ident)
            avec = lire(jeu, "wPalPersos", 64)
            v.verifier(f"{nom} / {ident} : avec gilet et casquette, les palettes sont celles attendues",
                       avec, attendu(h, GILET, CASQUETTE, jeu=jeu))
            diff = {i // 8 for i in range(64) if avec[i] != sans[i]}
            v.verifier(f"{nom} / {ident} : seule(s) la ou les palettes du heros changent", diff <= propres and len(diff) >= 1, True)
            v.verifier(f"{nom} / {ident} : aucune couleur des autres personnages ne change",
                       [avec[s * 8:s * 8 + 8] for s in range(8) if s not in propres],
                       [sans[s * 8:s * 8 + 8] for s in range(8) if s not in propres])
            # on les enleve pour l'ecran suivant
            jeu.pb.memory[jeu.adresse("wSauvePerso") + SVA] = 0
            jeu.pb.memory[jeu.adresse("wSauvePerso") + SVA + 1] = 0
        jeu.fin()


def test_palette_heros_un_heros_pose_sans_charger_l_ecran_garde_les_emplacements_d_origine(v):
    jeu = jeu_heros(GEND)
    charger(jeu, "BOURG-01")
    appeler(jeu, "HerosPoser", A=EDUC)
    jeu.attendre(2)
    v.verifier("les emplacements restent ceux du gendarme (wAccHeros)", jeu.lire("wAccHeros"), GEND + 1)
    v.verifier("le heros se dessine alors avec ses emplacements d'origine (tete_brune, vehicule)",
               attributs_du_heros(jeu), [RES.tenues[EDUC][0]] * 2 + [RES.tenues[EDUC][1]] * 2)
    charger(jeu, "BOURG-01")
    v.verifier("charger l'ecran refait le choix", jeu.lire("wAccHeros"), EDUC + 1)
    jeu.fin()


# ----------------------------------------------------------------------------------- l'image
IMAGES = (("BOURG-01", 10, 10), ("BOURG-04", 10, 10), ("BOURG-12", 10, 13), ("INT-02", 10, 9))


def test_palette_heros_porter_un_accessoire_ne_change_que_le_carre_du_heros(v):
    for h, nom in enumerate(NOMS_HEROS):
        jeu = jeu_heros(h)
        obtenir(jeu, GILET, CASQUETTE)
        for ident, col, lig in IMAGES:
            aller_a(jeu, numero(ident), col, lig)
            jeu.attendre(6)
            avant = jeu.pb.screen.ndarray.copy()
            x, y = jeu.position()
            for o in (GILET, CASQUETTE):
                assert not basculer(jeu, o), "l'objet ne se porte pas"
            jeu.attendre(6)
            apres = jeu.pb.screen.ndarray.copy()
            hors = (avant != apres).any(axis=2)
            dedans = hors[y:y + 16, x:x + 16].copy()
            hors[y:y + 16, x:x + 16] = False
            v.verifier(f"{nom} / {ident} : hors du heros, aucun pixel ne change ({int(hors.sum())} differents)", int(hors.sum()), 0)
            v.verifier(f"{nom} / {ident} : le heros, lui, change ({int(dedans.sum())} pixels)", bool(dedans.any()), True)
            for o in (GILET, CASQUETTE):                    # on les enleve pour l'ecran suivant
                basculer(jeu, o)
        jeu.fin()


# ------------------------------------------------------------ les autres heros, croises sur le meme ecran
A_LIBRE = (2, 1)            # une place libre de 2 x 2 cases de BOURG-01 (voir test_croisements.py)
CRO = lire_constantes(os.path.join(RACINE, "src", "croisements.asm"), r"CRO_[A-Z]+")
CONST_HEROS = ["HEROS_GENDARME", "HEROS_ELEVE", "HEROS_EDUCATRICE", "HEROS_ROUXY"]


def test_palette_heros_un_heros_croise_garde_ses_couleurs_pour_les_quatre_heros(v):
    """Cartouche d'essai (table de presence avec des lignes, comme test_croisements.py) : pour chacun des quatre heros joues,
    chacun des trois autres est croise sur BOURG-01 (un par moment de la journee). Porter gilet et casquette ne change
    ni une couleur de palette ni un pixel du heros croise, de l'habitant, de la voiture ni du doudou."""
    lignes = []
    prevus = {}
    for h in range(4):
        autres = [k for k in range(4) if k != h]
        for m, k in zip(("CRO_MATIN", "CRO_JOUR", "CRO_SOIR"), autres):
            lignes.append(ligne_croise("E_BOURG_01", CONST_HEROS[h], m, "P_CROISE_" + NOMS_HEROS[k].upper(), *A_LIBRE))
            prevus[(h, m)] = k
    rom, sym = cartouche_d_essai(lignes)
    for (h, m), k in prevus.items():
        croise = "croise_" + NOMS_HEROS[k]
        etiquette = f"{NOMS_HEROS[h]} joue, {NOMS_HEROS[k]} croise"
        images, palettes = [], []
        for porte in (False, True):
            jeu = Jeu(rom=rom, sym=sym)
            jeu.attendre(180)
            appeler(jeu, "HerosPoser", A=h)
            jeu.pb.memory[jeu.adresse("wCroisementsMoment")] = CRO[m]
            obtenir(jeu, GILET, CASQUETTE)
            if porte:
                porter(jeu, h, GILET, CASQUETTE)
            aller_a(jeu, N["E_BOURG_01"])
            jeu.attendre(6)
            pal = lire(jeu, "wPalPersos", 64)
            palettes.append(pal)
            if porte:
                v.verifier(f"{etiquette} : il est bien a l'ecran", len([p for p in presents(jeu) if p[0] == N["P_CROISE_" + NOMS_HEROS[k].upper()]]), 1)
                propres = set(emplacements(jeu))
                v.verifier(f"{etiquette} : les emplacements du heros joue {sorted(propres)} sont a lui seul",
                           propres & (slots_de(masque(croise)) | pris_par_l_ecran("BOURG-01")), set())
            x, y = jeu.position()
            images.append((jeu.pb.screen.ndarray.copy(), x, y))
            jeu.fin()
        (sans, x, y), (avec, _, _) = images
        autres = [i for i in range(64) if i // 8 not in propres]
        v.verifier(f"{etiquette} : aucune couleur de palette ne change, sauf celles du heros joue",
                   bytes(palettes[0][i] for i in autres), bytes(palettes[1][i] for i in autres))
        hors = (sans != avec).any(axis=2)
        dedans = bool(hors[y:y + 16, x:x + 16].any())
        hors[y:y + 16, x:x + 16] = False
        v.verifier(f"{etiquette} : hors du carre du heros, aucun pixel ne change ({int(hors.sum())})", int(hors.sum()), 0)
        v.verifier(f"{etiquette} : le heros, lui, porte bien ses accessoires", dedans, True)


# ------------------------------------------ la voiture : un accessoire qui touche SES couleurs
def rom_avec_le_tablier_sur_la_couleur(numero_couleur, rom_source=None, sym_source=None):
    """Une COPIE de la cartouche ou le tablier change la couleur `numero_couleur` de la palette du corps d'Emilie (la palette
    « vehicule », celle de la voiture) au lieu de la couleur 2 (le blanc de sa blouse, que la voiture n'utilise pas).
    Rien n'est change dans le depot : un octet de TableAccessoires, dans la copie. Rend (rom, sym)."""
    rom_source = rom_source or os.path.join(RACINE, "gendarme.gbc")
    sym_source = sym_source or os.path.join(RACINE, "build", "gendarme.sym")
    banque, adresse = lire_symboles(sym_source)["TableAccessoires"]
    with open(rom_source, "rb") as f:
        rom = bytearray(f.read())
    debut = banque * 0x4000 + adresse - 0x4000
    taille = OBJ["ACC_REC_TAILLE"]
    for k in range(OBJ["ACC_NB"]):
        rec = debut + k * taille
        if rom[rec] == TABLIER:
            rom[rec + OBJ["ACC_REC_INDICE"]] = numero_couleur
            break
    else:
        raise AssertionError("le tablier n'est pas dans TableAccessoires")
    tmp = tempfile.mkdtemp(prefix="t68-")
    chemin = os.path.join(tmp, "essai.gbc")
    with open(chemin, "wb") as f:
        f.write(rom)
    return chemin, sym_source


def test_palette_heros_un_accessoire_qui_touche_les_couleurs_de_la_voiture_ne_la_teinte_plus(v):
    """La voiture utilise les couleurs 1 (bleu) et 3 (noir) de la palette « vehicule », pas la 2. Un tablier qui change la
    couleur 1 (cartouche d'essai) teinterait donc la caisse de la voiture si Emilie partageait cette palette."""
    rom, sym = rom_avec_le_tablier_sur_la_couleur(1)
    try:
        images = []
        for porte in (False, True):
            jeu = Jeu(rom=rom, sym=sym)
            jeu.attendre(200)
            appeler(jeu, "HerosPoser", A=EDUC)
            obtenir(jeu, TABLIER)
            if porte:
                porter(jeu, EDUC, TABLIER)
            aller_a(jeu, numero("BOURG-01"), 9, 10)
            jeu.attendre(8)
            x, y = jeu.position()
            images.append((jeu.pb.screen.ndarray.copy(), x, y))
            if porte:
                st, sc = emplacements(jeu)
                v.verifier("la couleur 1 du CORPS est bien celle qui change, dans l'emplacement a elle", sc not in (7,), True)
                v.verifier("la palette 7 (la voiture) n'a pas change", lire(jeu, "wPalPersos", 64)[56:64], palettes_d_origine()[56:64])
                tc.copier_capture(jeu, "T68-apres-educatrice-voiture-couleur-bleue")
            jeu.fin()
    finally:
        shutil.rmtree(os.path.dirname(rom), True)
    (sans, x, y), (avec, _, _) = images
    hors = (sans != avec).any(axis=2)
    dedans = bool(hors[y:y + 16, x:x + 16].any())
    hors[y:y + 16, x:x + 16] = False
    v.verifier(f"la voiture, l'habitant et le decor ne changent pas ({int(hors.sum())} pixels)", int(hors.sum()), 0)
    v.verifier("Emilie, elle, change", dedans, True)


# ------------------------------------------------------------------ jour, nuit, changement de heros
def test_palette_heros_la_nuit_et_au_changement_de_heros(v):
    jeu = jeu_heros(EDUC)
    porter(jeu, EDUC, TABLIER)
    charger(jeu, "BOURG-01")
    jour = lire(jeu, "wPalPersos", 64)
    v.verifier("Emilie a BOURG-01 : emplacements a elle (ni 2 ni 7, pris par l'habitant et la voiture)",
               set(emplacements(jeu)) & {2, 7}, set())
    v.verifier("... et le tablier est dans SA palette", jour, attendu(EDUC, TABLIER, jeu=jeu))
    tsa.jouer_commande(jeu, "SC_MOMENT", S["MOMENT_NUIT"])
    nuit = lire(jeu, "wPalPersos", 64)
    v.verifier("la nuit : les palettes changent", nuit != jour, True)
    tsa.jouer_commande(jeu, "SC_MOMENT", S["MOMENT_JOUR"])
    v.verifier("retour au jour : exactement les couleurs d'avant", lire(jeu, "wPalPersos", 64), jour)
    # la palette de la voiture n'a jamais ete touchee, de jour comme de nuit
    voiture = palettes_d_origine()[7 * 8:7 * 8 + 8]
    v.verifier("la palette 7 (la voiture) est celle d'origine", jour[7 * 8:7 * 8 + 8], voiture)
    jeu.fin()


# --------------------------------------------------------------------------------------- les captures
def test_palette_heros_captures_apres(v):
    """Les captures du ticket (x3), a regarder : le heros porte son accessoire a cote de celui qui avait la meme palette.
    Les T68-avant-* viennent de la cartouche d'avant le ticket (meme scene)."""
    scenes = (("educatrice-tablier-voiture", EDUC, [TABLIER], "BOURG-01", 8, 10),
              ("eleve-gilet-habitant", ELEVE, [GILET], "BOURG-02", 10, 10),
              ("gendarme-casquette-jeanclaude", GEND, [CASQUETTE], "BOURG-12", 10, 8))
    for nom, h, objets, ident, col, lig in scenes:
        jeu = jeu_heros(h)
        obtenir(jeu, *objets)
        aller_a(jeu, numero(ident), col, lig)
        jeu.attendre(8)
        for o in objets:
            assert not basculer(jeu, o)
        jeu.attendre(8)
        tc.copier_capture(jeu, f"T68-apres-{nom}")
        v.verifier(f"capture {nom} faite", True, True)
        jeu.fin()
