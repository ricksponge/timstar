"""T56 : la puce sonore allumee, et les trois premiers bruitages (valider, carnet, coffre).

Tout se MESURE dans les registres de la puce sonore de l'emulateur (rNR52 dit quelle voie sonne encore) :
rien n'est suppose bon. Les adresses des registres, les numeros de bruitage et le numero de la commande de
script sont LUS a la source (src/son.inc, src/materiel.inc, src/script.inc). La duree et la voie de chaque
bruitage sont lues dans les DONNEES de la cartouche (src/bruitages.asm, banque BANQUE_SON) : aucun chiffre
du jeu n'est recopie ici, donc une partition changee ne casse pas les tests.
"""
import os

from outils import Jeu, RACINE, ROM, lire_constantes, lire_symboles
import test_habitants as th
import test_scripts as ts

SRC = os.path.join(RACINE, "src")
# les adresses des registres : rNR52 est dans materiel.inc, les autres dans son.inc
REG = lire_constantes(os.path.join(SRC, "son.inc"), r"rNR[0-9]+")
REG.update(lire_constantes(os.path.join(SRC, "materiel.inc"), r"rNR52"))
SON = lire_constantes(os.path.join(SRC, "son.inc"),
                      r"SON_[A-Z_]+|VOIE_[A-Z]+|NR52_VOIE[0-9]|BRUIT_[A-Z]+|TIMBRE_[A-Z]+")
BANQUES = lire_constantes(os.path.join(SRC, "materiel.inc"), r"BANQUE_[A-Z_]+")
SC = lire_constantes(os.path.join(SRC, "script.inc"), r"SC_[A-Z]+")

# Les voies, et a qui elles sont (doc 06 partie 5). Les bruitages prennent 2 et 4 ; 1 et 3 sont a la musique (T57).
VOIES_BRUITAGES = (SON["VOIE_NOTE"], SON["VOIE_BRUIT"])
VOIES_MUSIQUE = (SON["VOIE_MELODIE"], SON["VOIE_BASSE"])
# BRUITAGES (25 nov. 2026) : tous les bruitages declares dans son.inc, pas seulement les trois premiers
NOMS = {valeur: nom for nom, valeur in SON.items()
        if nom.startswith("BRUIT_") and nom not in ("BRUIT_NB", "BRUIT_AUCUN")}
MARGE = 10          # images de patience en plus de la duree lue dans les donnees


# ---------- lire les bruitages dans la cartouche ----------

def octets_cartouche(banque, adresse, n):
    """Les octets d'une banque, lus dans le FICHIER de la cartouche."""
    with open(ROM, "rb") as f:
        rom = f.read()
    base = adresse if banque == 0 else banque * 0x4000 + (adresse - 0x4000)
    return list(rom[base:base + n])


def bruitage(numero):
    """Rend (voie, [pas]) du bruitage, d'apres les donnees de la cartouche. Un pas = [duree, r1, r2, r3, r4]."""
    banque, adresse = lire_symboles()["TableBruitages"]
    assert banque == BANQUES["BANQUE_SON"], f"TableBruitages est en banque {banque}, pas BANQUE_SON"
    table = octets_cartouche(banque, adresse, 2 * SON["BRUIT_NB"])
    ou = table[2 * numero] | (table[2 * numero + 1] << 8)
    brut = octets_cartouche(banque, ou, 1 + 64 * SON["SON_PAS_TAILLE"])
    voie, pas, i = brut[0], [], 1
    while brut[i]:
        pas.append(brut[i:i + SON["SON_PAS_TAILLE"]])
        i += SON["SON_PAS_TAILLE"]
    assert pas, f"bruitage {numero} : aucun pas"
    return voie, pas


def duree_totale(pas):
    return sum(p[0] for p in pas)


def bit(voie):
    return SON["NR52_VOIE%d" % voie]


# ---------- lire la puce dans l'emulateur ----------

def registre(jeu, nom):
    return jeu.pb.memory[REG[nom]]


def voies_qui_sonnent(jeu):
    """L'ensemble des voies (1 a 4) dont le bit est encore leve dans rNR52."""
    lu = registre(jeu, "rNR52")
    return {v for v in (1, 2, 3, 4) if lu & bit(v)}


def attendre_voie(jeu, voie, sonne, limite):
    """Avance image par image jusqu'a ce que la voie sonne (ou se taise). Rend le nombre d'images, ou None.
    Limite courte, calculee sur les donnees : jamais un nombre d'images au juge."""
    for n in range(limite + 1):
        if (voie in voies_qui_sonnent(jeu)) == sonne:
            return n
        jeu.attendre(1)
    return None


def demander(jeu, numero):
    """Demande un bruitage comme le jeu le fait : par DemanderBruitage (son.asm), depuis la boucle."""
    return th.appeler(jeu, "DemanderBruitage", A=numero)


def emplacement(jeu, voie):
    """Les 4 octets de l'emplacement de la voie dans wSonVoies (voie 2 = le premier, voie 4 = le second)."""
    debut = 0 if voie == SON["VOIE_NOTE"] else 4
    return th.lire(jeu, "wSonVoies", 8)[debut:debut + 4]


def libre(jeu, voie):
    """Une voie est rendue quand son pointeur de pas est a zero."""
    return emplacement(jeu, voie)[:2] == [0, 0]


# ---------- les tests ----------

def test_la_puce_sonore_est_allumee_au_demarrage(v):
    """demarrage.asm coupe rNR52 (a 0), puis appelle InitSon en dernier : la puce doit etre rallumee, le volume
    et les cotes regles. Mesure avant T56 : rNR52 = $70, donc bit 7 a 0 (silence total) et rNR50 = 0."""
    jeu = Jeu()
    jeu.attendre(120)
    v.verifier("rNR52 : la puce est allumee (bit 7)", registre(jeu, "rNR52") & SON["SON_ALLUME"], SON["SON_ALLUME"])
    v.verifier("rNR50 : volume a gauche et a droite", registre(jeu, "rNR50"), SON["SON_VOLUME"])
    v.verifier("rNR51 : les 4 voies des deux cotes", registre(jeu, "rNR51"), SON["SON_COTES"])
    v.verifier("au repos, aucune voie ne sonne", voies_qui_sonnent(jeu), set())
    v.verifier("au repos, rien a faire a la fin d'image", jeu.lire("hSonTravail"), 0)
    v.verifier("au repos, aucune demande en attente", jeu.lire("wSonDemande"), SON["BRUIT_AUCUN"])
    v.verifier("au demarrage, les bruitages ne sont pas coupes", jeu.lire("wSonCoupe"), 0)
    jeu.fin()


def test_chaque_bruitage_prend_sa_voie_puis_la_rend(v):
    """Le coeur du ticket : un bruitage demande occupe UNE voie, ecrit bien ses registres, puis la REND.
    La voie attendue et la duree viennent des donnees ; la limite d'attente est duree + 10 images."""
    for numero, nom in sorted(NOMS.items()):
        voie, pas = bruitage(numero)
        duree = duree_totale(pas)
        v.verifier(f"{nom} : sa voie est une voie de bruitage (2 ou 4)", voie in VOIES_BRUITAGES, True)
        jeu = Jeu()
        jeu.attendre(120)
        demander(jeu, numero)
        v.verifier(f"{nom} : la voie {voie} sonne en moins de {MARGE} images",
                   attendre_voie(jeu, voie, True, MARGE) is not None, True)
        v.verifier(f"{nom} : elle est la SEULE a sonner", voies_qui_sonnent(jeu), {voie})
        # le 2e registre de la voie (l'enveloppe) porte bien l'octet du premier pas
        enveloppe = {SON["VOIE_NOTE"]: "rNR22", SON["VOIE_BRUIT"]: "rNR42"}[voie]
        v.verifier(f"{nom} : {enveloppe} = l'enveloppe du 1er pas", registre(jeu, enveloppe), pas[0][2])
        v.verifier(f"{nom} : l'emplacement retient un pas en cours", libre(jeu, voie), False)
        images = attendre_voie(jeu, voie, False, duree + MARGE)
        v.verifier(f"{nom} : la voie est rendue en moins de {duree + MARGE} images (rendue apres {images})",
                   images is not None, True)
        v.verifier(f"{nom} : plus aucune voie ne sonne", voies_qui_sonnent(jeu), set())
        v.verifier(f"{nom} : l'emplacement est libre", libre(jeu, voie), True)
        v.verifier(f"{nom} : plus rien a faire a la fin d'image", jeu.lire("hSonTravail"), 0)
        jeu.fin()


def test_la_commande_de_script_son_joue_le_bruitage(v):
    """`son N` (SC_SON, numero 21, reserve par T25) : la voie du bruitage se prend, ET le script continue
    (si CmdSon ne lisait pas son parametre, le script se decalerait et le texte n'arriverait pas)."""
    numero = SON["BRUIT_COFFRE"]
    voie, pas = bruitage(numero)
    script = [SC["SC_SON"], numero] + ts.dire("essai_court") + [ts.SC_FIN]
    e = ts.Essai([th.entree(th.P_HABITANT, 9, 12, script=ts.ADR_ESSAI)], {ts.ADR_ESSAI: script})
    ts.appuyer_a(e.jeu)
    v.verifier(f"la voie {voie} sonne en moins de {MARGE} images",
               attendre_voie(e.jeu, voie, True, MARGE) is not None, True)
    e.jeu.attendre(30)
    v.verifier("le script continue : etat script et boite ouverte",
               (ts.etat(e.jeu), e.jeu.lire("hBoite")), (ts.ETAT_SCRIPT, 1))
    v.verifier(f"la voie {voie} est rendue a la fin du bruitage",
               attendre_voie(e.jeu, voie, False, duree_totale(pas) + MARGE) is not None, True)
    ts.finir_script(e.jeu)
    v.verifier("le script finit : retour a l'exploration", ts.etat(e.jeu), ts.ETAT_EXPLORATION)
    e.fin()


def test_l_option_son_coupe_fait_silence(v):
    """wSonCoupe = 1 (ce que la page « Personnages » du carnet reglera, T40) : plus un seul bruitage ne sort,
    et la demande est oubliee. Remise a 0, le son revient."""
    jeu = Jeu()
    jeu.attendre(120)
    jeu.pb.memory[jeu.adresse("wSonCoupe")] = 1
    for numero, nom in sorted(NOMS.items()):
        voie, pas = bruitage(numero)
        demander(jeu, numero)
        entendu = set()
        for _ in range(duree_totale(pas) + MARGE):
            jeu.attendre(1)
            entendu |= voies_qui_sonnent(jeu)
        v.verifier(f"son coupe : {nom} ne sort pas du tout", entendu, set())
        v.verifier(f"son coupe : {nom}, la demande est oubliee", jeu.lire("wSonDemande"), SON["BRUIT_AUCUN"])
        v.verifier(f"son coupe : {nom}, rien a faire a la fin d'image", jeu.lire("hSonTravail"), 0)
    jeu.pb.memory[jeu.adresse("wSonCoupe")] = 0
    numero = SON["BRUIT_COFFRE"]
    voie, pas = bruitage(numero)
    demander(jeu, numero)
    v.verifier(f"son rendu : la voie {voie} sonne de nouveau",
               attendre_voie(jeu, voie, True, MARGE) is not None, True)
    jeu.fin()


def test_les_voies_de_la_musique_ne_sont_jamais_prises(v):
    """Reservation du chantier S : les bruitages n'ecrivent QUE les voies 2 et 4 ; les voies 1 (melodie) et 3
    (basse) restent a la musique (T57). On fait sonner les voies 1 et 3 comme le ferait un morceau, on joue les
    trois bruitages, et on mesure qu'elles sonnent encore, registres inchanges."""
    jeu = Jeu()
    jeu.attendre(120)
    m = jeu.pb.memory
    # un morceau d'essai : une note sur la voie 1, une sur la voie 3 (volume fixe, longueur non limitee)
    m[REG["rNR11"]], m[REG["rNR12"]], m[REG["rNR13"]], m[REG["rNR14"]] = SON["TIMBRE_PLEIN"], 0xF0, 0x06, 0x87
    m[REG["rNR30"]], m[REG["rNR32"]], m[REG["rNR33"]], m[REG["rNR34"]] = 0x80, 0x20, 0x39, 0x87
    jeu.attendre(2)
    temoins = ["rNR10", "rNR11", "rNR12", "rNR14", "rNR30", "rNR31", "rNR32", "rNR34"]
    avant = {nom: registre(jeu, nom) for nom in temoins}
    v.verifier("les deux voies de la musique sonnent avant", set(VOIES_MUSIQUE) <= voies_qui_sonnent(jeu), True)
    toujours = set(VOIES_MUSIQUE)
    for numero in sorted(NOMS):
        voie, pas = bruitage(numero)
        demander(jeu, numero)
        for _ in range(duree_totale(pas) + MARGE):
            jeu.attendre(1)
            toujours &= voies_qui_sonnent(jeu)
    v.verifier("les voies 1 et 3 n'ont jamais ete coupees par un bruitage", toujours, set(VOIES_MUSIQUE))
    v.verifier("leurs registres sont inchanges", {nom: registre(jeu, nom) for nom in temoins}, avant)
    v.verifier("rNR50 et rNR51 non plus (regles une seule fois, au demarrage)",
               (registre(jeu, "rNR50"), registre(jeu, "rNR51")), (SON["SON_VOLUME"], SON["SON_COTES"]))
    jeu.fin()


def test_un_numero_de_bruitage_inconnu_ne_joue_rien(v):
    """BRUIT_NB et au-dela : aucun bruitage ecrit. Le jeu ne doit ni sonner, ni se bloquer, ni lire au hasard."""
    jeu = Jeu()
    jeu.attendre(120)
    for numero in (SON["BRUIT_NB"], SON["BRUIT_NB"] + 1, 200):
        demander(jeu, numero)
        entendu = set()
        for _ in range(MARGE):
            jeu.attendre(1)
            entendu |= voies_qui_sonnent(jeu)
        v.verifier(f"numero {numero} : aucune voie ne sonne", entendu, set())
        v.verifier(f"numero {numero} : rien a faire a la fin d'image", jeu.lire("hSonTravail"), 0)
    x = jeu.position()[0]
    jeu.tenir("right", 12)
    v.verifier("le jeu tourne toujours : le heros marche", jeu.position()[0] > x, True)
    jeu.fin()
