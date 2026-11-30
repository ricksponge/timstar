#!/usr/bin/env python3
"""Genere les tuiles 8x8 2bpp couleur (banque video 0) pour les 3 mini-jeux :
Foot (stade, filet, poteaux, gardien 16x32, ballon 16x16, viseur, jauge),
Karate (shoji dojo, tatami, karatekas 16x40, poing+impact, barre cible),
Mon sac (cartable 16x16, regle bois).
Ecrit build/donnees/minijeux_art.inc (inclus dans BANQUE_MINIJEUX, 0 octet en banque 0).
"""
import os

PAL_MAP = {'.': 0, '1': 1, '2': 2, '3': 3}

def enc_tile(rows):
    assert len(rows) == 8, f"Expected 8 rows, got {len(rows)}"
    out = []
    for r in rows:
        assert len(r) == 8, f"Expected 8 cols, got {len(r)}: {r}"
        lo = hi = 0
        for ch in r:
            v = PAL_MAP[ch]
            lo = (lo << 1) | (v & 1)
            hi = (hi << 1) | ((v >> 1) & 1)
        out.extend([lo, hi])
    return out

def flip_h(rows):
    return [r[::-1] for r in rows]

# ==============================================================================
#  1. FOOT : TIR AU BUT (tiles 0..22 in VRAM bank 0)
#  Pal 0 (pelouse/filet): 0=vert vif, 1=vert ombre, 2=blanc craie, 3=gris filet
#  Pal 1 (ballon/poteaux): 0=vert vif, 1=blanc, 2=gris clair, 3=bleu nuit/noir
#  Pal 2 (gardien):        0=vert vif, 1=peau, 2=maillot jaune/orange, 3=noir/gants
#  Pal 3 (viseur/jauge):   0=blanc, 1=bleu pale, 2=or vif, 3=marine
# ==============================================================================
FOOT_TILES = {
    "FT_HERBE": [
        "........",
        "..1.....",
        "......1.",
        "........",
        "....1...",
        ".1......",
        "........",
        ".....1..",
    ],
    "FT_HERBE_LIGNE": [
        "........",
        "22222222",
        "22222222",
        "11111111",
        "........",
        "..1.....",
        "......1.",
        "........",
    ],
    "FT_FILET": [
        "3...3...",
        ".3.3.3.3",
        "..3...3.",
        ".3.3.3.3",
        "3...3...",
        ".3.3.3.3",
        "..3...3.",
        ".3.3.3.3",
    ],
    "FT_BARRE": [
        "........",
        "33333333",
        "11111111",
        "11111111",
        "22222222",
        "33333333",
        ".2.2.2.2",
        "2.2.2.2.",
    ],
    "FT_COIN_G": [
        "........",
        ".3333333",
        ".3111111",
        ".3111111",
        ".3112222",
        ".3112333",
        ".3112.2.",
        ".31122.2",
    ],
    "FT_POTEAU_G": [
        ".3112.2.",
        ".31122.2",
        ".3112.2.",
        ".31122.2",
        ".3112.2.",
        ".31122.2",
        ".3112.2.",
        ".31122.2",
    ],
    # Gardien 16x32 (4 rows x 2 cols = 8 tiles, Pal 2: 0=herbe, 1=peau, 2=maillot or, 3=noir/cheveux)
    "FT_GARD_0": [
        "....3333",
        "...33333",
        "..333333",
        "..311111",
        "..313111",
        "..311111",
        "...31111",
        "....3311",
    ],
    "FT_GARD_2": [
        "33..3222",
        "31332222",
        "31322222",
        ".3322232",
        "...22222",
        "...32222",
        "...32222",
        "...33333",
    ],
    "FT_GARD_4": [
        "...33333",
        "...33333",
        "...3333.",
        "...3113.",
        "...3113.",
        "...3223.",
        "...3223.",
        "..33333.",
    ],
    "FT_GARD_6": [
        "..33333.",
        "..3333..",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
    ],
    # Ballon 16x16 (4 tiles, Pal 1: 0=herbe, 1=blanc, 2=gris, 3=noir)
    "FT_BAL_0": [
        ".....333",
        "...33113",
        "..311113",
        ".3113311",
        ".3133331",
        "31133331",
        "31113311",
        "33111112",
    ],
    "FT_BAL_2": [
        "33111122",
        "31112223",
        "31122233",
        ".3222332",
        ".3223322",
        "..322223",
        "...33233",
        ".....333",
    ],
    # Viseur (Pal 3: 0=blanc, 1=pale, 2=or, 3=marine)
    "FT_VISEUR_ON": [
        ".333333.",
        ".322223.",
        "..3223..",
        "..3223..",
        "...33...",
        "...33...",
        "........",
        "........",
    ],
    "FT_VISEUR_OFF": [
        "........",
        "..1111..",
        "...11...",
        "........",
        "........",
        "........",
        "........",
        "........",
    ],
    # Jauge de tirs (Pal 3)
    "FT_JAUGE_VIDE": [
        "33333333",
        "11111111",
        "11111111",
        "11111111",
        "11111111",
        "11111111",
        "33333333",
        "........",
    ],
    "FT_JAUGE_PLEINE": [
        "33333333",
        "22222222",
        "22222222",
        "22222222",
        "22222222",
        "32222223",
        "33333333",
        "........",
    ],
}
# Symmetric right-side tiles
FOOT_TILES["FT_COIN_D"]   = flip_h(FOOT_TILES["FT_COIN_G"])
FOOT_TILES["FT_POTEAU_D"] = flip_h(FOOT_TILES["FT_POTEAU_G"])
FOOT_TILES["FT_GARD_1"]   = flip_h(FOOT_TILES["FT_GARD_0"])
FOOT_TILES["FT_GARD_3"]   = flip_h(FOOT_TILES["FT_GARD_2"])
FOOT_TILES["FT_GARD_5"]   = flip_h(FOOT_TILES["FT_GARD_4"])
FOOT_TILES["FT_GARD_7"]   = flip_h(FOOT_TILES["FT_GARD_6"])
FOOT_TILES["FT_BAL_1"]    = flip_h(FOOT_TILES["FT_BAL_0"])
FOOT_TILES["FT_BAL_3"]    = flip_h(FOOT_TILES["FT_BAL_2"])

# Order tiles cleanly
FOOT_ORDER = [
    "FT_HERBE", "FT_HERBE_LIGNE", "FT_FILET", "FT_BARRE",
    "FT_COIN_G", "FT_COIN_D", "FT_POTEAU_G", "FT_POTEAU_D",
    "FT_GARD_0", "FT_GARD_1", "FT_GARD_2", "FT_GARD_3",
    "FT_GARD_4", "FT_GARD_5", "FT_GARD_6", "FT_GARD_7",
    "FT_BAL_0", "FT_BAL_1", "FT_BAL_2", "FT_BAL_3",
    "FT_VISEUR_ON", "FT_VISEUR_OFF", "FT_JAUGE_VIDE", "FT_JAUGE_PLEINE",
]

# ==============================================================================
#  2. KARATE (tiles 0..17 in VRAM bank 0)
#  Pal 0 (dojo shoji/tatami): 0=tatami clair, 1=tatami ombre, 2=bois dojo, 3=brun fonce
#  Pal 1 (Timothee):          0=tatami clair, 1=kimono blanc, 2=peau/ceinture or, 3=noir/cheveux
#  Pal 2 (Sensei Karim):      0=tatami clair, 1=kimono bleu clair, 2=peau/ceinture rouge, 3=noir
#  Pal 3 (barre piste):       0=tatami clair, 1=beige clair, 2=rouge/or curseur, 3=brun fonce
#  Pal 4 (zone verte):        0=tatami clair, 1=vert clair, 2=vert vif, 3=vert fonce
# ==============================================================================
KARATE_TILES = {
    "KT_SHOJI": [
        "22222222",
        "2......2",
        "2......2",
        "2..11..2",
        "2......2",
        "2......2",
        "2......2",
        "33333333",
    ],
    "KT_TATAMI": [
        "11111111",
        "........",
        "....1...",
        "........",
        ".1......",
        "........",
        "......1.",
        "22222222",
    ],
    # Karateka facing right (16x40 = 2 cols x 5 rows = 10 tiles)
    "KT_H0": [
        "...33333",
        "..333333",
        "..322222",
        "..322222",
        "..322232",
        "..322222",
        "...32222",
        "....3322",
    ],
    "KT_H1": [
        "333.....",
        "3333....",
        "2223....",
        "2233....",
        "2323....",
        "2223....",
        "223.....",
        "33......",
    ],
    "KT_H2": [
        "...31111",
        "..311113",
        "..311111",
        "..311111",
        "..311111",
        "..311111",
        "..322222",
        "..322222",
    ],
    "KT_H3": [
        "1133....",
        "1113....",
        "11133...",
        "11223...",
        "11223...",
        "1113....",
        "2223....",
        "223.....",
    ],
    "KT_H4": [
        "..311111",
        "..311111",
        "..311131",
        "..3113.3",
        "..3113..",
        "..3223..",
        ".32223..",
        ".33333..",
    ],
    "KT_H5": [
        "1113....",
        "1113....",
        "1113....",
        "1113....",
        ".113....",
        ".223....",
        ".2223...",
        ".3333...",
    ],
    # Poing tendu (2 tiles: bras + poing impact!)
    "KT_BRAS": [
        "........",
        "33333333",
        "11111111",
        "11111111",
        "11111111",
        "33333333",
        "........",
        "........",
    ],
    "KT_POING": [
        "...2..2.",
        "333223..",
        "1222232.",
        "122223..",
        "1222232.",
        "333223..",
        "...2..2.",
        "........",
    ],
    # Barre timing
    "KT_PISTE": [
        "33333333",
        "11111111",
        "11111111",
        "11111111",
        "11111111",
        "11111111",
        "33333333",
        "........",
    ],
    "KT_ZONE": [
        "33333333",
        "11111111",
        "22222222",
        "22122122",
        "22222222",
        "22222222",
        "33333333",
        "........",
    ],
    "KT_TRAIT": [
        "33333333",
        "32222223",
        "32111123",
        "32122123",
        "32111123",
        "32222223",
        "33333333",
        "..3223..",
    ],
}
# Sensei facing left = horizontal flip of Karateka!
KARATE_TILES["KT_S0"] = flip_h(KARATE_TILES["KT_H1"])
KARATE_TILES["KT_S1"] = flip_h(KARATE_TILES["KT_H0"])
KARATE_TILES["KT_S2"] = flip_h(KARATE_TILES["KT_H3"])
KARATE_TILES["KT_S3"] = flip_h(KARATE_TILES["KT_H2"])
KARATE_TILES["KT_S4"] = flip_h(KARATE_TILES["KT_H5"])
KARATE_TILES["KT_S5"] = flip_h(KARATE_TILES["KT_H4"])

KARATE_ORDER = [
    "KT_SHOJI", "KT_TATAMI",
    "KT_H0", "KT_H1", "KT_H2", "KT_H3", "KT_H4", "KT_H5",
    "KT_S0", "KT_S1", "KT_S2", "KT_S3", "KT_S4", "KT_S5",
    "KT_BRAS", "KT_POING",
    "KT_PISTE", "KT_ZONE", "KT_TRAIT",
]

# ==============================================================================
#  3. MON SAC (tiles 0..5 in VRAM bank 0)
#  Pal 1 (cartable bleu & or): 0=creme, 1=bleu cartable, 2=boucle or, 3=marine
#  Pal 0 (regle bois):         0=creme, 1=bois clair, 2=bois moyen, 3=brun
# ==============================================================================
SAC_TILES = {
    "SC_SAC_0": [
        "....3333",
        "...31111",
        "..311111",
        ".3111111",
        ".3111111",
        ".3333333",
        ".3112211",
        ".3112211",
    ],
    "SC_SAC_2": [
        ".3111111",
        ".3113333",
        ".3113222",
        ".3113111",
        ".3113111",
        ".3111111",
        "..333333",
        "........",
    ],
    "SC_REGLE": [
        "........",
        "33333333",
        "13113113",
        "11111111",
        "22222222",
        "33333333",
        "........",
        "........",
    ],
}
SAC_TILES["SC_SAC_1"] = flip_h(SAC_TILES["SC_SAC_0"])
SAC_TILES["SC_SAC_3"] = flip_h(SAC_TILES["SC_SAC_2"])

SAC_ORDER = ["SC_SAC_0", "SC_SAC_1", "SC_SAC_2", "SC_SAC_3", "SC_REGLE"]

def emit_group(lines, prefix, order, tiles_dict):
    for idx, name in enumerate(order):
        lines.append(f"DEF {name} EQU {idx}")
    lines.append(f"DEF {prefix}_TUILES_OCTETS EQU {len(order) * 16}")
    lines.append(f"{prefix}Tuiles:")
    for name in order:
        data = enc_tile(tiles_dict[name])
        hexs = ", ".join(f"${b:02X}" for b in data)
        lines.append(f"    db {hexs} ; {name}")
    lines.append("")

def main():
    out_path = os.path.join(os.path.dirname(__file__), "..", "build", "donnees", "minijeux_art.inc")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    lines = [
        "; Genere par tools/minijeux_art.py — Tuiles 8x8 4 couleurs des 3 mini-jeux (VRAM banque 0)",
        "",
    ]
    emit_group(lines, "Foot", FOOT_ORDER, FOOT_TILES)
    emit_group(lines, "Karate", KARATE_ORDER, KARATE_TILES)
    emit_group(lines, "Sac", SAC_ORDER, SAC_TILES)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"minijeux_art : {len(FOOT_ORDER)} Foot + {len(KARATE_ORDER)} Karate + {len(SAC_ORDER)} Sac tuiles -> {out_path}")

if __name__ == "__main__":
    main()
