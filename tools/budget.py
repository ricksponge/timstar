#!/usr/bin/env python3
"""Mesure la place prise dans la cartouche, a partir de build/gendarme.map (fichier de rgblink). Ticket T23.

  budget.py                       tableaux de place : par type et par banque (map = build/gendarme.map)
  budget.py <fichier.map>         pareil, pour un autre fichier .map
  budget.py diff <avant.map> <apres.map>
                                  ce qu'un travail a ajoute, section par section (le cout d'une mission)

Rien n'est estime : chaque chiffre est la taille d'une SECTION lue dans le fichier .map. Un type est donne a une
section d'apres son nom (voir TYPES). Une section inconnue est rangee dans « non classe » : elle est comptee, jamais
perdue ; il suffit alors d'ajouter son nom a TYPES.

Les tests (tools/tests/test_budget.py) lisent ce module pour l'alarme de place en banque 0.
"""
import os
import re
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = os.path.join(RACINE, "build", "gendarme.map")
BANQUE_TAILLE = 0x4000

# Les types, dans l'ordre d'affichage. Chaque entree : (cle, libelle, motif du nom de section).
TYPES = [
    ("code", "Code du moteur", r"^(Drapeaux|VBlank|JeuxPersos|Boucle|Copies|CopiesCarte|Entete|Programme|Transition|"
                               r"Dialogue|DialogueTextes|Video|Carnet|Script|ScriptChoix|Ecran|Sauvegarde|Joueur|"
                               r"Personnages|Missions|InterruptionVBlank|FinMissionLancer|FinMission|Touches|"
                               r"CopieOAMModele|Banques|Banque1|FinDeCartouche|Lecture|Signal|[A-Za-z]+_moteur)$"),
    ("modules", "Modules du jalon 2 (fichiers vides de T25, remplis par les chantiers)",
     r"^(Heros|Titre|Choix|Intro|Prenom|Episode|Changement|CarnetPage[1-6]|CarnetPageBut|Coffre|Hasard|Collection|Croisements|Saisons|Voyage|"
     r"MiniJeux|Son|Bruitages)_.*$"),
    ("ecrans", "Donnees d'ecran (grille, portes, personnages)", r"^(Ecran_.*|TableEcrans|EcranDepart|EcranProvisoire)$"),
    ("tuiles", "Tuiles (dessins : police, personnages, zones)", r"^(DessinsPolice|TuilesPersos|Zone[A-Z].*)$"),
    ("tables", "Tables du decor et des personnages (blocs, poses, palettes)", r"^(Blocs[A-Z].*|DessinsPersos|TablesMoteur)$"),
    ("textes", "Textes (dialogues, titres et notes des missions)", r"^(Textes_banque\d+|TableTextes|MissionsTextes|MissionsTextesSuite)$"),
    ("scripts", "Scripts et table des missions", r"^(Scripts.*|TableMissions)$"),
]
LIBELLE_AUTRE = "Non classe"


def type_de(nom):
    for cle, _, motif in TYPES:
        if re.match(motif, nom):
            return cle
    return "autre"


def libelle(cle):
    return dict((c, l) for c, l, _ in TYPES).get(cle, LIBELLE_AUTRE)


class Carte:
    """Le contenu d'un fichier .map : sections ROM (nom, banque, taille) et place libre par banque."""

    def __init__(self, chemin=MAP):
        self.chemin = chemin
        self.sections = []      # (nom, banque, taille)
        self.libre = {}         # banque -> octets libres (TOTAL EMPTY)
        self.resume = {}        # "ROM0" -> (utilises, libres)
        banque = None
        with open(chemin, encoding="utf-8") as f:
            for ligne in f:
                m = re.match(r"^\t(ROM0|ROMX|WRAM0|HRAM): (\d+) bytes used / (\d+) free", ligne)
                if m:
                    self.resume[m.group(1)] = (int(m.group(2)), int(m.group(3)))
                    continue
                m = re.match(r"^(ROM0|ROMX) bank #(\d+):", ligne)
                if m:
                    banque = int(m.group(2))
                    continue
                if re.match(r"^\w+ bank #\d+:", ligne):
                    banque = None           # WRAM, HRAM : pas la cartouche
                    continue
                if banque is None:
                    continue
                m = re.match(r'^\tSECTION: \$[0-9a-f]+-\$[0-9a-f]+ \(\$([0-9a-f]+) bytes?\) \["(.*)"\]', ligne)
                if m:
                    self.sections.append((m.group(2), banque, int(m.group(1), 16)))
                    continue
                m = re.match(r"^\tTOTAL EMPTY: \$([0-9a-f]+) bytes?", ligne)
                if m:
                    self.libre[banque] = int(m.group(1), 16)
        if not self.sections or 0 not in self.libre:
            raise ValueError(f"{chemin} : aucune section lue (fichier .map de rgblink attendu)")

    def rom0_libre(self):
        return self.libre[0]

    def par_type(self):
        """{cle de type: octets} pour toute la cartouche."""
        out = {}
        for nom, _, taille in self.sections:
            out[type_de(nom)] = out.get(type_de(nom), 0) + taille
        return out

    def par_type_et_banque(self):
        """{(cle de type, banque): octets}."""
        out = {}
        for nom, banque, taille in self.sections:
            k = (type_de(nom), banque)
            out[k] = out.get(k, 0) + taille
        return out

    def dans_banque0(self, cle):
        return sum(t for nom, b, t in self.sections if b == 0 and type_de(nom) == cle)

    def utilise(self, banque):
        return BANQUE_TAILLE - self.libre.get(banque, BANQUE_TAILLE)

    def sections_inconnues(self):
        return sorted(nom for nom, _, _ in self.sections if type_de(nom) == "autre")


def ko(n):
    return f"{n / 1024:.1f} Ko"


def tableau_types(c):
    par = c.par_type()
    total = sum(par.values())
    o = ["| Type | Octets | Dont en banque 0 |", "|---|---:|---:|"]
    for cle, lib, _ in TYPES + [("autre", LIBELLE_AUTRE, "")]:
        if par.get(cle, 0) or cle != "autre":
            o.append(f"| {lib} | {par.get(cle, 0)} | {c.dans_banque0(cle)} |")
    o.append(f"| **Total** | **{total}** | **{sum(c.dans_banque0(k) for k in par)}** |")
    return o


def tableau_banques(c):
    o = ["| Banque | Utilise | Libre | Contenu |", "|---:|---:|---:|---|"]
    banques = sorted({b for _, b, _ in c.sections})
    for b in banques:
        noms = [n for n, bb, _ in c.sections if bb == b]
        types = []
        for n in noms:
            lib = libelle(type_de(n)).split(" (")[0].lower()
            if lib not in types:
                types.append(lib)
        o.append(f"| {b} | {c.utilise(b)} | {c.libre[b]} | {', '.join(types)} |")
    vides = sorted(b for b in c.libre if b not in banques)
    o.append(f"| autres ({len(vides)} banques vides) | 0 | {BANQUE_TAILLE * len(vides)} | |")
    return o


def diff(avant, apres):
    a = {n: (b, t) for n, b, t in avant.sections}
    d = {n: (b, t) for n, b, t in apres.sections}
    lignes, totaux = [], {}
    for nom in sorted(set(a) | set(d)):
        x, y = a.get(nom, (None, 0)), d.get(nom, (None, 0))
        if x[1] != y[1]:
            delta = y[1] - x[1]
            lignes.append(f"| {nom} | {type_de(nom)} | {y[0] if y[0] is not None else x[0]} | {x[1]} | {y[1]} | {delta:+d} |")
            totaux[type_de(nom)] = totaux.get(type_de(nom), 0) + delta
    o = ["| Section | Type | Banque | Avant | Apres | Difference |", "|---|---|---:|---:|---:|---:|"] + lignes
    o += ["", "| Type | Difference (octets) |", "|---|---:|"]
    for cle, n in totaux.items():
        o.append(f"| {libelle(cle)} | {n:+d} |")
    o.append(f"| **Total** | **{sum(totaux.values()):+d}** |")
    return o


def main(argv):
    if len(argv) >= 2 and argv[1] == "diff":
        if len(argv) != 4:
            print("usage : budget.py diff <avant.map> <apres.map>", file=sys.stderr)
            return 2
        print("\n".join(diff(Carte(argv[2]), Carte(argv[3]))))
        return 0
    c = Carte(argv[1] if len(argv) > 1 else MAP)
    print("\n".join(tableau_types(c)))
    print()
    print("\n".join(tableau_banques(c)))
    print()
    print(f"Place libre en banque 0 : {c.rom0_libre()} octets.")
    if c.sections_inconnues():
        print("Sections non classees (a ajouter a TYPES) : " + ", ".join(c.sections_inconnues()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
