"""Petite bibliotheque de dessin en pixels pour le packaging de TIMSTAR.
Tout se dessine sur une grille « logique » (1 pixel logique = 1 pixel de jeu), puis s'agrandit
d'un coefficient ENTIER, au plus proche voisin (jamais lisse). Police, lettrage et personnages
viennent du jeu lui-meme (donnees/). Aucune police externe."""
import os, re, random, math
from PIL import Image, ImageDraw

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
D = os.path.join(RACINE, "donnees")

def rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

# --- palette sobre : celle de l'ecran titre + quelques couleurs de decor du jeu
NUIT = (24, 48, 112); NUIT2 = (14, 26, 74); NUIT3 = (8, 14, 44)
CREME = (248, 240, 176); OR = (232, 160, 32); BRUN = (64, 32, 16)
BLANC = (255, 255, 255); BLEU_PALE = (144, 168, 224); BLEU_CLAIR = rgb("6FB3E8"); CIEL = rgb("8FC7EE")
MARINE = rgb("26356E"); ARDOISE = rgb("3A4F9A"); ROUGE = rgb("D63A3A"); TUILE = rgb("C86038")
H1, H2, H3, H4 = rgb("7CC66F"), rgb("5FAE55"), rgb("2F8A3A"), rgb("185830")
MUR = rgb("F1E6C8"); MUR2 = rgb("CDBF9A"); BOIS = rgb("7A4A22"); JAUNE = rgb("F2D24B")
NOIR = (17, 17, 17); PEAU = rgb("F2C9A0")

class C:
    """Une toile logique."""
    def __init__(self, w, h, fond=NUIT):
        self.im = Image.new("RGB", (w, h), fond); self.d = ImageDraw.Draw(self.im); self.w, self.h = w, h
    def rect(self, x, y, w, h, c): self.d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)
    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h: self.im.putpixel((int(x), int(y)), c)
    def get(self, x, y): return self.im.getpixel((int(x), int(y)))
    def disc(self, cx, cy, r, c):
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + r * 0.4: self.px(x, y, c)
    def ell(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0: self.px(x, y, c)
    def poly(self, pts, c): self.d.polygon(pts, fill=c)
    def line(self, a, b, c): self.d.line([a, b], fill=c)
    def paste(self, img, x, y):
        img = img.convert("RGBA"); self.im.paste(img, (int(x), int(y)), img); self.d = ImageDraw.Draw(self.im)
    def cadre(self, x, y, w, h, c, ep=1):
        self.rect(x, y, w, ep, c); self.rect(x, y + h - ep, w, ep, c); self.rect(x, y, ep, h, c); self.rect(x + w - ep, y, ep, h, c)
    def agrandi(self, k): return self.im.resize((self.w * k, self.h * k), Image.NEAREST)

def mix(a, b, t): return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))

def eclaircir(c, x, y, cx, cy, r, couleur):
    d = math.hypot(x - cx, y - cy)
    if d > r: return
    if d < r * 0.35: t = 0.7
    elif d < r * 0.6: t = 0.5 if (x + y) % 2 == 0 else 0.2
    else: t = 0.3 if (x % 2 == 0 and y % 2 == 0) else 0
    if t: c.px(x, y, mix(c.get(x, y), couleur, t))

def lueur(c, cx, cy, r, couleur=(190, 225, 255)):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            if 0 <= x < c.w and 0 <= y < c.h: eclaircir(c, x, y, cx, cy, r, couleur)

# --- sprites du jeu (la couleur magenta est le « transparent »)
def sprite(nom, col=0, lig=0, taille=16):
    im = Image.open(os.path.join(D, "persos", nom + ".png")).convert("RGBA")
    if im.width > taille or im.height > taille: im = im.crop((col * taille, lig * taille, col * taille + taille, lig * taille + taille))
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][:3] == (255, 0, 255): px[x, y] = (0, 0, 0, 0)
    return im

def pose(nom, col=0, lig=0): return sprite(nom, col, lig)

def capture(chemin):
    """Capture du jeu (480x432 = 3 x 160x144) ramenee a la taille d'ecran du jeu, sans perte."""
    im = Image.open(os.path.join(RACINE, chemin)).convert("RGB")
    if im.size == (480, 432):
        im = im.resize((160, 144), Image.NEAREST)
    return im

# --- police du jeu
class Police:
    def __init__(self):
        self.planche = Image.open(os.path.join(D, "interface", "police.png")).convert("RGB")
        self.codes = {}
        for l in open(os.path.join(D, "interface", "police.txt"), encoding="utf-8"):
            m = re.match(r"car (\S+) ([0-9A-Fa-f]{2})\s*$", l.strip())
            if m:
                ch = m.group(1)
                if ch.startswith("U+"): ch = chr(int(ch[2:], 16))
                self.codes[ch] = int(m.group(2), 16); continue
            m = re.match(r"plage (\S) (\S) ([0-9A-Fa-f]{2})", l.strip())
            if m:
                a, b, n = m.group(1), m.group(2), int(m.group(3), 16)
                for i in range(ord(b) - ord(a) + 1): self.codes[chr(ord(a) + i)] = n + i
        self.codes.update({"’": 0x93, "…": 0x94, "°": 0x9C})
        self.sym = {"A": 0x9A, "B": 0x9B, "coeur": 0x9F, "coche": 0x9E}
        self.cache = {}
    def tuile(self, n, w=8):
        x, y = (n % 16) * 8, (n // 16) * 8
        t = self.planche.crop((x, y, x + 8, y + 8)); px = t.load()
        m = Image.new("L", (8, 8), 0); mp = m.load()
        for j in range(8):
            for i in range(8):
                if px[i, j] != (255, 255, 255) and px[i, j] != (255, 0, 255): mp[i, j] = 255
        return m
    def masque(self, ch):
        if ch not in self.cache: self.cache[ch] = self.tuile(self.codes[ch] if ch in self.codes else self.sym[ch])
        return self.cache[ch]
P = Police()

def largeur(s, k=1, adv=7): return len(s) * adv * k
def texte(c, x, y, s, k=1, col=CREME, ombre=None, adv=7, ancre="g"):
    """k = coefficient entier en pixels logiques. ancre g/c/d. Retourne la largeur."""
    w = largeur(s, k, adv)
    if ancre == "c": x -= w // 2
    elif ancre == "d": x -= w
    for i, ch in enumerate(s):
        if ch == " ": continue
        if ch not in P.codes and ch not in P.sym: raise KeyError("glyphe absent de la police du jeu : %r" % ch)
        m = P.masque(ch).resize((8 * k, 8 * k), Image.NEAREST)
        if ombre: c.im.paste(Image.new("RGB", m.size, ombre), (x + i * adv * k + k, y + k), m)
        c.im.paste(Image.new("RGB", m.size, col), (x + i * adv * k, y), m)
    c.d = ImageDraw.Draw(c.im)
    return w

def coupe(s, n):
    mots, lignes, cur = s.split(), [], ""
    for m in mots:
        if len(cur) + len(m) + (1 if cur else 0) <= n: cur = (cur + " " + m).strip()
        else: lignes.append(cur); cur = m
    if cur: lignes.append(cur)
    return lignes

def paragraphe(c, x, y, s, n, k=1, col=CREME, inter=3, ancre="g", ombre=None):
    for i, l in enumerate(coupe(s, n)):
        texte(c, x, y + i * (8 + inter) * k, l, k, col, ombre, ancre=ancre)
    return y + len(coupe(s, n)) * (8 + inter) * k

# --- lettrage TIMSTAR dessine a la main dans le jeu (donnees/interface/titre/lettrage.txt)
def lettres():
    L, cur = {}, None
    for l in open(os.path.join(D, "interface", "titre", "lettrage.txt"), encoding="utf-8"):
        l = l.strip()
        if l.startswith(";") or not l: continue
        if l.startswith("lettre "): cur = l.split()[1]; L[cur] = []
        elif cur and re.fullmatch(r"[0-3]{16}", l): L[cur].append(l)
    return L
LET = lettres()
def logo(c, x, y, k=1, mot="TIMSTAR", pal=(None, CREME, OR, BRUN), esp=0):
    """Dessine le titre avec les lettres du jeu. k entier. Retourne (largeur, hauteur)."""
    cx = x
    for ch in mot:
        rows = LET[ch]
        for j, r in enumerate(rows):
            for i, v in enumerate(r):
                if v != "0": c.rect(cx + i * k, y + j * k, k, k, pal[int(v)])
        cx += (14 + esp) * k   # les deux dernieres colonnes de chaque lettre sont vides
    return cx - x + 2 * k, 24 * k
def largeur_logo(k=1, mot="TIMSTAR", esp=0): return len(mot) * (14 + esp) * k + 2 * k

def etoile4(c, x, y, r, col=CREME, c2=None):
    c.px(x, y, col)
    for i in range(1, r + 1):
        for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)): c.px(x + dx, y + dy, col if i < r else (c2 or col))
    if r >= 2:
        for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)): c.px(x + dx, y + dy, col)

def etoile5(c, cx, cy, R, col, bord=None):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; r = R if i % 2 == 0 else R * 0.42
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    if bord: c.poly(pts, bord)
    pts2 = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; r = (R - 1) if i % 2 == 0 else (R - 1) * 0.42
        pts2.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    c.poly(pts2, col)
