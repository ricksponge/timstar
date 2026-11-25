#!/usr/bin/env python3
"""Livre solution : fabrique le SITE STATIQUE (mobile d'abord) dans build/solution-site/.

Une commande :    python3 tools/solution/site.py          (relancable : le dossier de sortie est refait)
Entrees (lues, jamais modifiees) :
    docs/solution/*.md                          les pages (README.md = ordre des episodes)
    docs/archive/captures-solution/             les captures et parcours.json (chemin vraiment marche)
    tools/solution/masques/                     les modeles des zones a cacher dans les captures COPIEES (voir MASQUES)
    donnees/ecrans/*.txt, donnees/village.txt   les sorties et portes de chaque ecran (pour la carte)
Sortie : index.html + assets/ (style.css, app.js, img/...). Aucun appel reseau, aucune police distante, aucun CDN.
Python 3 standard + Pillow (le masque des captures, plus bas ; un petit convertisseur markdown est ecrit ici).
Les sources du site (modele HTML, CSS, JS) sont dans tools/solution/site_src/.
"""
import glob
import html
import json
import os
import re
import shutil
import sys

from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
SRC = os.path.join(ICI, "site_src")
PAGES = os.path.join(RACINE, "docs", "solution")
CAPTURES = os.path.join(RACINE, "docs", "archive", "captures-solution")
ECRANS = os.path.join(RACINE, "donnees", "ecrans")
VILLAGE = os.path.join(RACINE, "donnees", "village.txt")
SORTIE = os.path.join(RACINE, "build", "solution-site")
FIN_POURCENT = 70  # lu dans src/episode.asm (DEF FIN_POURCENT) ; verifie plus bas

# Mots qui ne doivent jamais apparaitre dans le site (consigne : pas de sante, pas de gendarmerie, pas de vraie rue).
INTERDITS = ["brigade", "gendarm", "diagnos", "trouble", "médic", "medic", "thérap", "therap", "santé", "handicap",
             "autis", "tdah", "psy", "http://", "https://", "romain rolland", "plessis", "fontenay", "issy"]
# Remplacements d'affichage (les sources ne sont pas modifiees).
REMPLACE = [
    (r"devant la brigade", "au bout du village"),
    (r"la brigade", "le village"),
]

# Masques des captures (finitions du 26 novembre 2026) : le dessin du parvis (MOU-05) et deux boites de dialogue montrent le nom d'un
# etablissement reel. Le jeu n'est pas touche, ni docs/archive/captures-solution (les sources) : SEULES les copies du site sont masquees.
# Chaque masque a un MODELE (tools/solution/masques/*.png : la zone telle qu'elle est dans une capture non masquee), la zone (x0, y0, x1, y1)
# dans la capture (480 x 432), et ce qui est de l'« encre » (clair sur fond bleu pour l'enseigne, sombre sur blanc pour une boite).
# Une capture contient la zone quand son contraste encre / fond atteint 90 % de celui du modele (taux_de_zone). Masquer = repeindre l'encre de la couleur du fond. Pour l'enseigne on ne repeint que les pixels d'encre du modele :
# un personnage qui passe devant (le heros, par exemple) reste visible. Pour une boite on repeint toute l'encre de la zone.
MASQUES = [
    dict(nom="enseigne du parvis", modele="parvis-enseigne.png", zone=(296, 136, 480, 200), encre="clair"),
    dict(nom="boite : nom du college", modele="boite-nom-du-college.png", zone=(16, 326, 432, 412), encre="sombre"),
    dict(nom="boite : le bon panneau", modele="boite-bon-panneau.png", zone=(16, 326, 432, 412), encre="sombre"),
]
SEUIL_MASQUE = 0.9      # une capture CONTIENT la zone a partir de ce taux
SEUIL_RESTE = 0.6       # apres masquage, un taux plus haut fait ECHOUER le generateur (un autre texte de boite monte jusqu a 0,5 : mesure)


def _lum(p):
    return (p[0] * 299 + p[1] * 587 + p[2] * 114) / 1000


def _est_encre(p, sorte):
    return _lum(p) > 150 if sorte == "clair" else _lum(p) < 110


def charger_masques():
    res = []
    for m in MASQUES:
        chemin = os.path.join(ICI, "masques", m["modele"])
        if not os.path.exists(chemin):
            sys.exit("ERREUR : le modele du masque %r manque : %s" % (m["nom"], chemin))
        modele = Image.open(chemin).convert("RGB")
        px = modele.load()
        w, h = modele.size
        x0, y0, x1, y1 = m["zone"]
        if (w, h) != (x1 - x0, y1 - y0):
            sys.exit("ERREUR : le modele du masque %r fait %dx%d, la zone %dx%d" % (m["nom"], w, h, x1 - x0, y1 - y0))
        encre = [(x, y) for x in range(w) for y in range(h) if _est_encre(px[x, y], m["encre"])]
        fond = [(x, y) for x in range(w) for y in range(h) if not _est_encre(px[x, y], m["encre"])]
        if not encre or not fond:
            sys.exit("ERREUR : le modele du masque %r n'a aucun pixel d'encre" % m["nom"])
        fond_couleurs = [px[x, y] for x, y in fond]
        contraste = abs(sum(_lum(px[x, y]) for x, y in encre) / len(encre) - sum(_lum(px[x, y]) for x, y in fond) / len(fond))
        res.append(dict(m, encre_pos=encre, fond_pos=fond, fond=max(set(map(tuple, fond_couleurs)), key=fond_couleurs.count), contraste=contraste))
    return res


def taux_de_zone(im, m):
    """Ressemblance de la zone de la capture avec le modele, de 0 a 1 : le CONTRASTE entre les pixels d'encre et les pixels de fond du
    modele (leur luminance moyenne), mesure dans la capture et divise par celui du modele. Il vaut ~1 quand la zone est la meme
    (meme si la lumiere du moment change les couleurs), et ~0 quand l'encre a ete repeinte ou que la zone montre autre chose."""
    x0, y0 = m["zone"][:2]
    px = im.load()
    lum_encre = sum(_lum(px[x0 + x, y0 + y]) for x, y in m["encre_pos"]) / len(m["encre_pos"])
    lum_fond = sum(_lum(px[x0 + x, y0 + y]) for x, y in m["fond_pos"]) / len(m["fond_pos"])
    signe = 1 if m["encre"] == "clair" else -1
    return max(0.0, min(1.0, signe * (lum_encre - lum_fond) / m["contraste"]))


def masquer_capture(chemin, masques):
    """Repeint, dans la COPIE `chemin`, chaque zone du MASQUES qu'elle contient. Rend la liste des masques appliques."""
    im = Image.open(chemin).convert("RGB")
    appliques = []
    for m in masques:
        if taux_de_zone(im, m) < SEUIL_MASQUE:
            continue
        x0, y0, x1, y1 = m["zone"]
        px = im.load()
        if m["encre"] == "sombre":
            cases = [(x, y) for x in range(x1 - x0) for y in range(y1 - y0) if _est_encre(px[x0 + x, y0 + y], m["encre"])]
        else:
            cases = [(x, y) for x, y in m["encre_pos"] if _est_encre(px[x0 + x, y0 + y], m["encre"])]
        for x, y in cases:
            px[x0 + x, y0 + y] = m["fond"]
        appliques.append(m["nom"])
    if appliques:
        im.save(chemin, optimize=True)
    return appliques


def verifier_masques(dossier, masques):
    """Echoue si une capture COPIEE contient encore une zone a cacher (masquage rate, nouvelle capture, modele change)."""
    restes = []
    for chemin in sorted(glob.glob(os.path.join(dossier, "**", "*.png"), recursive=True)):
        im = Image.open(chemin).convert("RGB")
        for m in masques:
            t = taux_de_zone(im, m)
            if t >= SEUIL_RESTE:
                restes.append("%s : %s (%.0f %%)" % (os.path.relpath(chemin, dossier), m["nom"], 100 * t))
    if restes:
        sys.exit("ERREUR : une capture du site montre encore une zone a cacher :\n  " + "\n  ".join(restes))


# Carte : (colonne, ligne) de chaque lieu dans son panneau. Les lieux de plein air suivent les sorties N/E/S/O des ecrans
# (verifie plus bas contre donnees/ecrans) ; les interieurs sont poses a la main, a cote de leur porte (carte schematique).
PANNEAUX = [
    ("Le quartier et le collège", 6),
    ("Le bourg et le village voisin", 4),
]
POS = {
    "MOU-11": (0, 0, 1), "MOU-15": (0, 2, 0),
    "MOU-07": (0, 0, 1), "MOU-08": (0, 1, 1), "MOU-09": (0, 2, 1), "MOU-10": (0, 3, 1),
    "MOU-06": (0, 0, 2), "MOU-12": (0, 1, 2), "MOU-13": (0, 2, 2),
    "MOU-05": (0, 0, 3), "MOU-14": (0, 2, 3),
    "MOU-03": (0, 0, 4), "MOU-02": (0, 1, 4), "INT-09": (0, 2, 4), "INT-10": (0, 3, 4),
    "MOU-01": (0, 0, 5), "INT-07": (0, 1, 5), "INT-11": (0, 2, 5),
    "BOURG-11": (1, 1, 0),
    "BOURG-12": (1, 0, 1), "BOURG-09": (1, 1, 1), "BOURG-10": (1, 2, 1), "INT-14": (1, 3, 1),
    "BOURG-06": (1, 0, 2), "BOURG-04": (1, 1, 2), "BOURG-13": (1, 2, 2), "BOURG-14": (1, 3, 2),
    "BOURG-01": (1, 0, 3), "BOURG-02": (1, 1, 3), "BOURG-16": (1, 2, 3), "BOURG-15": (1, 3, 3),
}
POS["MOU-11"] = (0, 1, 0)  # le self, au-dessus du hall
LABELS = {
    "MOU-01": "devant chez papa", "MOU-02": "le square", "MOU-03": "rue du collège", "MOU-05": "le parvis",
    "MOU-06": "grille et loge", "MOU-07": "la cour", "MOU-08": "le hall", "MOU-09": "le couloir",
    "MOU-10": "salle A12", "MOU-11": "le self", "MOU-12": "bureau de Lise", "MOU-13": "le CDI",
    "MOU-14": "permanence", "MOU-15": "vestiaire", "INT-07": "chez papa", "INT-09": "chez maman",
    "INT-10": "chambre maman", "INT-11": "chambre papa", "INT-14": "médiathèque",
    "BOURG-12": "tram T10", "BOURG-09": "Grande Rue", "BOURG-11": "la fresque", "BOURG-10": "Grand'Place",
    "BOURG-13": "le parc", "BOURG-14": "l'étang", "BOURG-15": "guinguette", "BOURG-16": "lisière du bois",
    "BOURG-02": "rue du village", "BOURG-04": "la mairie", "BOURG-06": "école Tilleuls", "BOURG-01": "bout du village",
}
# Passages entre deux panneaux : tracés par la marge gauche (x = 5), pour ne rien traverser.
VIA_MARGE = {("MOU-05", "BOURG-12")}

CW, RH, NW, NH, X0 = 86, 40, 78, 32, 14


def lire(chemin):
    with open(chemin, encoding="utf-8") as f:
        return f.read()


def nettoyer(t):
    """Retire les codes d'ecran (MOU-05...) et applique les remplacements d'affichage."""
    t = re.sub(r"\s*`(?:MOU|INT|BOURG)-\d+`", "", t)
    t = re.sub(r"\b(?:MOU|INT|BOURG)-\d+,\s*", "", t)
    t = re.sub(r"\s*\(?\b(?:MOU|INT|BOURG)-\d+\)?", "", t)
    for a, b in REMPLACE:
        t = re.sub(a, b, t)
    return t


def inline(t, slugs):
    """Mini convertisseur : **gras**, *italique*, `code`, [texte](page.md). Tout le reste est echappe."""
    t = nettoyer(t)
    sortie = []
    pos = 0
    motif = re.compile(r"\*\*(.+?)\*\*|`([^`]+)`|\[([^\]]+)\]\(([^)]+)\)|(?<![\w*])\*([^*]+)\*(?![\w*])")
    for m in motif.finditer(t):
        sortie.append(html.escape(t[pos:m.start()]))
        if m.group(1) is not None:
            sortie.append("<strong>%s</strong>" % html.escape(m.group(1)))
        elif m.group(2) is not None:
            sortie.append("<code>%s</code>" % html.escape(m.group(2)))
        elif m.group(3) is not None:
            cible = os.path.basename(m.group(4))[:-3] if m.group(4).endswith(".md") else None
            if cible in slugs:
                sortie.append('<a href="#/m/%s">%s</a>' % (cible, html.escape(m.group(3))))
            else:
                sortie.append(html.escape(m.group(3)))
        else:
            sortie.append("<em>%s</em>" % html.escape(m.group(5)))
        pos = m.end()
    sortie.append(html.escape(t[pos:]))
    return "".join(sortie)


def lire_sommaire():
    """README.md : episodes dans l'ordre, avec leurs missions (liens)."""
    episodes, courant = [], None
    for ligne in lire(os.path.join(PAGES, "README.md")).splitlines():
        m = re.match(r"\*\*(\d+) · (.+?)\*\*(?: \((.+?)\))?\s*$", ligne)
        if m:
            courant = {"n": int(m.group(1)), "titre": m.group(2), "quand": m.group(3) or "", "missions": []}
            episodes.append(courant)
            continue
        if ligne.strip() == "**Hors épisode**":
            courant = {"n": 0, "titre": "Hors épisode", "quand": "ne compte pas pour la fin", "missions": []}
            episodes.append(courant)
            continue
        m = re.match(r"- \[(.+?)\]\((\w+)\.md\)\s*$", ligne)
        if m and courant is not None:
            courant["missions"].append(m.group(2))
        elif ligne.startswith("## ") and courant is not None and ligne != "## Les missions par épisode":
            courant = None
    return episodes


def lire_lieux():
    """lieux.md : identifiant -> nom, et missions (titres) qui passent par chaque lieu."""
    lieux, courant = {}, None
    for ligne in lire(os.path.join(PAGES, "lieux.md")).splitlines():
        m = re.match(r"- \*\*((?:MOU|INT|BOURG)-\d+)\*\* (.+)$", ligne)
        if m:
            courant = m.group(1)
            lieux[courant] = {"nom": m.group(2).strip(), "titres": []}
            continue
        m = re.match(r"\s+- Missions : (.+)$", ligne)
        if m and courant:
            lieux[courant]["titres"] = [x.strip() for x in m.group(1).split(", ")]
    return lieux


def parse_page(slug, slugs):
    t = lire(os.path.join(PAGES, slug + ".md"))
    titre = re.search(r"^# (.+)$", t, re.M).group(1).strip()
    recompense = re.search(r"\*\*À la fin :\*\* (.+)$", t, re.M)
    episode = re.search(r"\*\*Épisode :\*\* (.+)$", t, re.M)
    qui = re.search(r"\*\*Qui la propose :\*\* (.+)$", t, re.M)
    sections = {}
    for bloc in re.split(r"^## ", t, flags=re.M)[1:]:
        nom, _, corps = bloc.partition("\n")
        sections[nom.strip()] = corps
    chemin_txt = sections.get("Chemin à pied depuis le parvis", "")
    chemins = []
    for para in [p.strip() for p in chemin_txt.split("\n\n") if "→" in p or "`" in p]:
        para = para.replace("Pendant la mission, tu passes ensuite par :", "").strip()
        if "*Mesuré" in para:
            continue
        chemins.append([nettoyer(x).strip() for x in para.split("→")])
    etapes = [inline(m.group(1), slugs) for m in re.finditer(r"^\d+\. (.+)$", sections.get("Les étapes", ""), re.M)]
    savoir = []
    for m in re.finditer(r"^- (.+)$", sections.get("À savoir", ""), re.M):
        if "captures du départ" in m.group(1) or "tools/" in m.group(1):
            continue
        savoir.append(inline(m.group(1), slugs))
    caps = []
    texte_caps = sections.get("Captures", "")
    for m in re.finditer(r"!\[(.*?)\]\(\.\./archive/captures-solution/(.+?)\)", texte_caps):
        if os.path.exists(os.path.join(CAPTURES, m.group(2))):
            caps.append({"alt": nettoyer(m.group(1)), "src": m.group(2)})
        else:
            print("  capture absente, ignorée : %s" % m.group(2))
    return {
        "titre": nettoyer(titre),
        "recompense": nettoyer(recompense.group(1).strip().rstrip(".")) if recompense else "",
        "episodeTxt": episode.group(1).strip() if episode else "",
        "qui": nettoyer(qui.group(1).strip()) if qui else "",
        "chemins": chemins,
        "etapes": etapes,
        "savoir": savoir,
        "caps": caps,
    }


def personnage(qui):
    q = qui.strip()
    if "pas de personnage" in q:
        return "sans personnage"
    if q.lower().startswith("l'étagère"):
        return "l'étagère"
    return q.split(",")[0].rstrip(".").strip()


def majuscule(s):
    return s[:1].upper() + s[1:]


def lire_graphe():
    """Sorties (N/E/S/O) et portes de chaque ecran : aretes non orientees, et directions pour verifier la carte."""
    aretes, compas = set(), []
    for f in sorted(glob.glob(os.path.join(ECRANS, "*.txt"))):
        t = lire(f)
        m = re.search(r"^ecran (\S+)", t, re.M)
        if not m:
            continue
        a = m.group(1)
        for d in ("nord", "est", "sud", "ouest"):
            mm = re.search(r"^%s (\S+)" % d, t, re.M)
            if mm and mm.group(1) != "aucun":
                aretes.add(tuple(sorted((a, mm.group(1)))))
                compas.append((a, d, mm.group(1)))
        for mm in re.finditer(r"^porte \d+ \d+ vers (\S+)", t, re.M):
            aretes.add(tuple(sorted((a, mm.group(1)))))
    return aretes, compas


def construire_carte(lieux, titre_vers_slug, slug_info):
    aretes, compas = lire_graphe()
    village = {l.strip() for l in lire(VILLAGE).splitlines() if l.strip() and not l.startswith(";")}
    # Verification : chaque sortie N/E/S/O entre deux lieux de la carte tombe bien du bon cote (meme panneau).
    delta = {"nord": (0, -1), "est": (1, 0), "sud": (0, 1), "ouest": (-1, 0)}
    ecarts = []
    for a, d, b in compas:
        if a in POS and b in POS and POS[a][0] == POS[b][0]:
            ok = (POS[b][1] - POS[a][1], POS[b][2] - POS[a][2]) == delta[d]
            if not ok:
                ecarts.append((a, d, b))
    ecart_msg = "ecarts de compas : %s" % ecarts if ecarts else "0 ecart de compas"
    # Position en pixels.
    oy, panneaux = 22, []
    for titre, lignes in PANNEAUX:
        panneaux.append({"titre": titre, "y": oy - 16, "h": lignes * RH + 16, "oy": oy})
        oy += lignes * RH + 34
    hauteur = oy - 12
    noeuds = {}
    for ident, (p, c, r) in POS.items():
        x, y = X0 + c * CW, panneaux[p]["oy"] + r * RH
        info = lieux.get(ident, {"nom": ident, "titres": []})
        slugs = []
        for t in info["titres"]:
            s = titre_vers_slug.get(t)
            if s and s not in slugs:
                slugs.append(s)
        noeuds[ident] = {"id": ident, "label": LABELS[ident], "nom": nettoyer(majuscule(info["nom"])), "p": p,
                         "x": x, "y": y, "w": NW, "h": NH, "voisin": ident in village, "missions": slugs}
    liens = []
    for a, b in sorted(aretes):
        if a in noeuds and b in noeuds:
            pts = None
            if (a, b) in VIA_MARGE or (b, a) in VIA_MARGE:
                ya, yb = noeuds[a]["y"] + NH // 2, noeuds[b]["y"] + NH // 2
                pts = [[5, ya], [5, yb]] if noeuds[a]["y"] < noeuds[b]["y"] else [[5, yb], [5, ya]]
                if noeuds[a]["y"] > noeuds[b]["y"]:
                    a, b = b, a
                    pts = [[5, noeuds[a]["y"] + NH // 2], [5, noeuds[b]["y"] + NH // 2]]
            liens.append({"a": a, "b": b, "via": pts})
    return {"w": 360, "h": hauteur, "panneaux": panneaux, "noeuds": list(noeuds.values()), "liens": liens,
            "depart": "MOU-05", "verif": ecart_msg}


def main():
    sommaire = lire_sommaire()
    slugs = [s for e in sommaire for s in e["missions"]]
    fichiers = sorted(os.path.basename(f)[:-3] for f in glob.glob(os.path.join(PAGES, "*.md"))
                      if os.path.basename(f) not in ("README.md", "lieux.md", "objets.md"))
    if sorted(slugs) != fichiers:
        sys.exit("ERREUR : le sommaire (README.md) et les pages ne correspondent pas : %s"
                 % sorted(set(slugs) ^ set(fichiers)))
    asm = lire(os.path.join(RACINE, "src", "episode.asm"))
    m = re.search(r"DEF FIN_POURCENT\s+EQU (\d+)", asm)
    if m and int(m.group(1)) != FIN_POURCENT:
        sys.exit("ERREUR : FIN_POURCENT vaut %s dans src/episode.asm (le site suppose %d)" % (m.group(1), FIN_POURCENT))
    parcours = json.loads(lire(os.path.join(CAPTURES, "parcours.json")))
    lieux = lire_lieux()
    pages = {s: parse_page(s, set(slugs)) for s in slugs}
    titre_vers_slug = {p["titre"]: s for s, p in pages.items()}
    # lieux.md utilise les titres des pages : on verifie qu'aucun titre n'est perdu.
    for ident, info in lieux.items():
        for t in info["titres"]:
            if nettoyer(t) not in titre_vers_slug:
                print("  titre de lieux.md inconnu (%s) : %s" % (ident, t))
    carte = construire_carte(lieux, {nettoyer(k): v for k, v in titre_vers_slug.items()}, pages)
    ids = {n["id"]: n for n in carte["noeuds"]}

    missions = {}
    for ep in sommaire:
        for s in ep["missions"]:
            p, par = pages[s], parcours.get(s, {})
            chemin = [x.replace("_", "-") for x in par.get("chemin", [])]
            chemin = [x for x in chemin if x in ids]
            dest = chemin[-1] if chemin else "MOU-05"
            lieu_nom = ids[dest]["nom"]
            missions[s] = {
                "slug": s, "titre": p["titre"], "episode": ep["n"], "recompense": p["recompense"],
                "qui": p["qui"], "perso": personnage(p["qui"]), "lieu": dest, "lieuNom": lieu_nom,
                "chemin": chemin, "cheminTxt": p["chemins"], "etapes": p["etapes"], "savoir": p["savoir"],
                "caps": p["caps"], "minijeu": bool(par.get("minijeu")),
            }
    total = sum(len(e["missions"]) for e in sommaire if e["n"] > 0)
    donnees = {
        "pct": FIN_POURCENT, "total": total, "carte": carte,
        "episodes": [{"n": e["n"], "titre": e["titre"], "quand": e["quand"], "missions": e["missions"]} for e in sommaire],
        "missions": missions,
    }

    # --- Ecriture ---
    if os.path.isdir(SORTIE):
        shutil.rmtree(SORTIE)
    os.makedirs(os.path.join(SORTIE, "assets", "img"))
    copiees = 0
    masques = charger_masques()
    masquees = {}
    for s, mi in missions.items():
        for c in mi["caps"]:
            src = os.path.join(CAPTURES, c["src"])
            dst = os.path.join(SORTIE, "assets", "img", c["src"])
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
            for nom_masque in masquer_capture(dst, masques):       # la COPIE seulement : la source n'est jamais modifiee
                masquees.setdefault(nom_masque, []).append(c["src"])
            c["src"] = "assets/img/" + c["src"]
            copiees += 1
    verifier_masques(os.path.join(SORTIE, "assets", "img"), masques)
    for nom in ("style.css", "app.js"):
        shutil.copyfile(os.path.join(SRC, nom), os.path.join(SORTIE, "assets", nom))
    modele = lire(os.path.join(SRC, "index.tpl.html"))
    blob = json.dumps(donnees, ensure_ascii=False).replace("</", "<\\/")
    sortie = modele.replace("/*DONNEES*/", blob)
    bas = sortie.lower()
    for mot in INTERDITS:
        if mot in bas:
            sys.exit("ERREUR : mot interdit dans le site : %r" % mot)
    for f in glob.glob(os.path.join(SORTIE, "assets", "*")):
        if os.path.isfile(f) and f.endswith((".css", ".js")):
            contenu = lire(f).lower()
            if re.search(r"https?://|@import|//cdn", contenu):
                sys.exit("ERREUR : adresse externe dans %s" % f)
    with open(os.path.join(SORTIE, "index.html"), "w", encoding="utf-8") as f:
        f.write(sortie)
    poids = sum(os.path.getsize(os.path.join(d, n)) for d, _, ns in os.walk(SORTIE) for n in ns)
    print("Site écrit dans %s" % os.path.relpath(SORTIE, RACINE))
    print("  %d missions (%d comptées pour la fin, seuil %d), %d lieux, %d captures copiées"
          % (len(missions), total, -(-total * FIN_POURCENT // 100), len(carte["noeuds"]), copiees))
    print("  carte : %s" % carte["verif"])
    print("  masques : %s" % (", ".join("%s (%d)" % (k, len(v)) for k, v in masquees.items()) or "aucune capture a masquer"))
    print("  poids total : %.0f Ko" % (poids / 1024))


if __name__ == "__main__":
    main()
