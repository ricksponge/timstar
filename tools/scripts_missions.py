"""T84 : un fichier de script par mission.

Chaque fichier `donnees/scripts/*.asm` est un script de mission ecrit avec les macros de src/script.inc.
Cet outil les controle, puis fabrique `build/donnees/scripts_missions.inc` : une ligne INCLUDE par fichier, dans l'ordre
alphabetique. src/main.asm inclut ce seul fichier fabrique : personne ne tient de liste a la main.

    python3 tools/scripts_missions.py <dossier donnees> <dossier de sortie> [<dossier src>]

Ce qu'il refuse, avec le fichier et la ligne (voir donnees/scripts/LISEZMOI.md) :
  - une ligne de code machine (ld, call, jp...) : un script n'est fait que de macros ;
  - une SECTION en banque 0 ou hors des banques de scripts ;
  - un fichier sans SECTION ;
  - une etiquette globale qui ne commence pas par Script_ ;
  - une etiquette ou une SECTION deja prise par un autre fichier (de donnees/scripts/ ou de src/).
Le fichier fabrique n'est reecrit que si son contenu change, pour ne pas refaire l'assemblage pour rien.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dessins  # noqa: E402

ENTETE = "; Fabrique par tools/scripts_missions.py (T84) : NE PAS MODIFIER. Un INCLUDE par fichier de donnees/scripts/."

# Les mots de l'assembleur de la console : un script n'en contient aucun (seulement les macros de src/script.inc).
MNEMONIQUES = {"ld", "ldh", "ldi", "ldd", "push", "pop", "add", "adc", "sub", "sbc", "and", "or", "xor", "cp", "inc", "dec",
               "call", "jp", "jr", "ret", "reti", "rst", "di", "ei", "halt", "stop", "nop", "swap", "sla", "sra", "srl",
               "rl", "rlc", "rr", "rrc", "rla", "rlca", "rra", "rrca", "bit", "res", "daa", "cpl", "ccf", "scf"}
BANQUES_OK = ("BANQUE_SCRIPTS", "BANQUE_SCRIPTS_SUITE")
RE_ETIQUETTE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)(::?)")
RE_SECTION = re.compile(r'^\s*SECTION\s+(?:\w+\s+)?"([^"]*)"\s*,\s*(\w+)\s*(?:,\s*BANK\[\s*(\w+)\s*\])?', re.I)


def fichiers_de(dossier_donnees):
    return sorted(glob.glob(os.path.join(dossier_donnees, "scripts", "*.asm")))


def _code(ligne):
    return ligne.split(";")[0].rstrip()


def _lire(chemin):
    with open(chemin, encoding="utf-8") as f:
        return f.read().split("\n")


def etiquettes_de_src(dossier_src):
    """{etiquette globale Script_xxx: (fichier court, ligne)} ecrites dans src/*.asm."""
    out = {}
    for chemin in sorted(glob.glob(os.path.join(dossier_src, "*.asm"))):
        for n, ligne in enumerate(_lire(chemin), 1):
            m = re.match(r"^(Script_[A-Za-z0-9_]+)::?", ligne)
            if m:
                out.setdefault(m.group(1), (os.path.join("src", os.path.basename(chemin)).replace("\\", "/"), n))
    return out


def controler(donnees, dossier_src=None):
    """Controle tous les fichiers de donnees/scripts/. Rend la liste triee des fichiers. Leve ErreurDessin."""
    racine = os.path.dirname(os.path.abspath(donnees))
    fichiers = fichiers_de(donnees)
    prises = etiquettes_de_src(dossier_src) if dossier_src and os.path.isdir(dossier_src) else {}
    sections = {}
    for chemin in fichiers:
        src = dessins.Source(chemin, racine)
        court = src.court.replace("\\", "/")
        lignes = _lire(chemin)
        vue_section = False
        for n, ligne in enumerate(lignes, 1):
            code = _code(ligne)
            if not code.strip():
                continue
            m = RE_SECTION.match(code)
            if m:
                nom, type_, banque = m.group(1), m.group(2).upper(), m.group(3)
                if type_ != "ROMX" or banque not in BANQUES_OK:
                    raise src.erreur(n, f"SECTION « {nom} » : un script va en banque, jamais en banque 0. Écrire "
                                        f'SECTION "{nom}", ROMX, BANK[BANQUE_SCRIPTS] (ou BANK[BANQUE_SCRIPTS_SUITE] '
                                        "si la banque 9 est pleine)")
                if nom in sections:
                    raise src.erreur(n, f"SECTION « {nom} » : ce nom est déjà pris par {sections[nom]} ; "
                                        "donner à chaque fichier un nom de section à lui (par exemple ScriptsNomDeLaMission)")
                sections[nom] = f"{court} ligne {n}"
                vue_section = True
                continue
            e = RE_ETIQUETTE.match(code)
            reste = code
            if e:
                nom = e.group(1)
                if not nom.startswith("Script_"):
                    raise src.erreur(n, f"étiquette « {nom} » : dans un fichier de mission, toute étiquette qui n'est pas "
                                        "locale (« .nom ») commence par « Script_ » (par exemple Script_NomMissionNomPersonnage)")
                if not vue_section:
                    raise src.erreur(n, f"« {nom} » est écrit avant toute ligne SECTION : commencer le fichier par "
                                        'SECTION "ScriptsNomDeLaMission", ROMX, BANK[BANQUE_SCRIPTS]')
                if nom in prises:
                    ou, k = prises[nom]
                    raise src.erreur(n, f"l'étiquette « {nom} » existe déjà ({ou} ligne {k}) : choisir un autre nom")
                prises[nom] = (court, n)
                reste = code[e.end():]
            mot = reste.strip().split(None, 1)
            if not mot:
                continue
            mot = mot[0].lower()
            if mot in MNEMONIQUES:
                raise src.erreur(n, f"« {mot} » est du code machine : un script n'est fait que des macros de src/script.inc "
                                    "(dire, choix, selon, si, poser, aller, fin...). Si une macro manque, c'est un ticket de moteur")
        if not vue_section:
            raise src.erreur(0, 'aucune ligne SECTION : commencer le fichier par '
                                'SECTION "ScriptsNomDeLaMission", ROMX, BANK[BANQUE_SCRIPTS]')
    return fichiers


def texte_inc(donnees, fichiers):
    racine = os.path.dirname(os.path.abspath(donnees))
    o = [ENTETE, ""]
    for chemin in fichiers:
        # le chemin est relatif a la racine du depot (rgbasm tourne depuis la racine, comme `make`)
        o.append(f'INCLUDE "{os.path.relpath(chemin, racine).replace(os.sep, "/")}"')
    if not fichiers:
        o.append("; (aucun fichier dans donnees/scripts/)")
    return "\n".join(o) + "\n"


def fabriquer(donnees, sortie, dossier_src=None):
    fichiers = controler(donnees, dossier_src)
    os.makedirs(sortie, exist_ok=True)
    chemin = os.path.join(sortie, "scripts_missions.inc")
    texte = texte_inc(donnees, fichiers)
    try:
        with open(chemin, encoding="utf-8", newline="") as f:
            if f.read() == texte:
                return len(fichiers)
    except OSError:
        pass
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)
    return len(fichiers)


def main(argv):
    if len(argv) not in (3, 4):
        print("usage : scripts_missions.py <dossier donnees> <dossier de sortie> [<dossier src>]", file=sys.stderr)
        return 2
    try:
        fabriquer(argv[1], argv[2], argv[3] if len(argv) == 4 else None)
    except dessins.ErreurDessin as e:
        print(f"ERREUR : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
