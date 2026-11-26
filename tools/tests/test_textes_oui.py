"""TEXTES : Timothee redit « Oui » quand un personnage lui fait une offre (Louane, Malo).

Avant : « Oui » enchainait directement sur la suite, sans boite de Timothee. Maintenant : offre, puis la boite `offre_*_oui`
(dite par Timothee), puis la suite. Karim et Samia ne posent plus de question depuis SIMPL-B (rien a redire).
Les textes sont lus dans les fichiers de textes, jamais recopies.
"""
import test_b3 as b3
import test_quatre_coin_recre as qc
import test_visite as tv
import test_college as tc

BOITES_OUI = {"offre_louane_oui": ["Oui, je veux", "bien !"], "offre_malo_oui": ["Oui, allons-y !"]}


def test_les_textes_oui_sont_dits_par_timothee_et_tiennent_dans_une_boite(v):
    for nom, attendu in BOITES_OUI.items():
        t = tv.TEXTES.par_nom[nom]
        v.verifier(f"{nom} : le locuteur est Timothee", t.locuteur[0], "Timothée")
        v.verifier(f"{nom} : une boite, lignes <= 18 caracteres", (len(t.boites), max(len(l) for l in t.boites[0].lignes) <= 18), (1, True))
        v.verifier(f"{nom} : le texte", tv.boites_du_texte(nom), [attendu])


def test_louane_offre_puis_echo_de_timothee_puis_la_mission(v):
    jeu = qc.debut("MOU_05", 9, 13)
    j = tv.parler_a(jeu, b3.LOUANE, reponses=[0])
    brutes = j.boites_brutes
    q = tv.boites_du_texte("offre_louane")
    eco = tv.boites_du_texte("offre_louane_oui")
    i = next(k for k in range(len(brutes)) if brutes[k:k + len(q) - 1] == q[:-1])
    apres = brutes[i + len(q):]              # la boite des reponses (question + reponses), puis l'echo
    v.verifier("Louane : apres l'offre, la boite de Timothee « Oui »", [b for b in apres[:3] if b == eco[0]] != [], True)
    v.verifier("Louane : puis sa peur (la mission commence)", tv.boites_du_texte("aider_louane_debut")[0] in apres, True)
    jeu.fin()


def test_malo_offre_puis_echo_de_timothee_puis_les_cinq_lieux(v):
    jeu = tv.eleve_chez_maman()
    tc.aller_dans(jeu, "MOU_07", 9, 14)
    tv.etat_apres_la_mission_1(jeu)
    j = tv.parler_a(jeu, tv.MALO)
    brutes = j.boites_brutes
    eco = tv.boites_du_texte("offre_malo_oui")
    lieux = tv.boites_du_texte("visite_malo_lieux")
    i = brutes.index(eco[0])
    v.verifier("Malo : l'echo de Timothee vient juste avant la 1re boite de Malo", brutes[i + 1:i + 1 + len(lieux[:1])], lieux[:1])
    v.verifier("Malo : la mission 2 est commencee", tv.etat_mission(jeu, tv.M2), 1)
    jeu.fin()
