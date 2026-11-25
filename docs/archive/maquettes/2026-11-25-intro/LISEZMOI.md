# Maquette : l'intro (ticket INTRO-MUSIQUE, 25 novembre 2026)

Montree a l'auteur avant fusion. Les images sont de VRAIES captures du jeu (PyBoy), pas un dessin : `planche-intro.png` les reunit.

Ordre : titre, puis Start, puis l'intro (7 ecrans, appui sur A pour avancer, B ou Start pour tout passer), puis la chambre.
Elle n'a lieu qu'UNE fois, au debut d'une partie neuve ; une partie gardee va droit a la chambre.

| Ecran | Image | Texte (3 lignes de 18 caracteres au plus, centrees) |
|---|---|---|
| 1 | `1-nuit.png` | Il fait nuit. / Le ciel est plein / d'étoiles. |
| 2 | `2-etoile-en-vol-pas2.png`, `...pas5.png`, `2-etoile-posee.png` | Oh ! Regarde !   (une etoile filante traverse le ciel du haut a droite vers le milieu, en 8 pas, puis reste) |
| 3 | `3-tombee.png` | Une étoile est / tombée du ciel. |
| 4 | `4-elle-attend.png` | Elle attend celui / qui la méritera. |
| 5 | `5-timothee.png` | Timothée, / c'est toi. |
| 6 | `6-missions.png` | Fais des missions. / Trouve les / indices. |
| 7 | `7-reveille-toi.png` | Réveille-toi ! |

Ligne d'aide tout en bas : « A suite  B passer » (ecrans 1 a 6), « A pour commencer » (ecran 7).
Apres le dernier A : fondu vers le blanc, puis `8-la-chambre.png`.

Les etoiles du ciel scintillent doucement (deux groupes qui s'eclairent a tour de role). Les dessins sont originaux (`donnees/interface/intro/dessins.txt`).

## Musique (jamais entendue par l'agent : a ecouter)
- Titre : theme doux en do majeur, 17 s, BOUCLE. Il s'arrete quand on appuie sur Start.
- Intro : 15 s, UNE fois, calme, quelques notes qui brillent, une gamme qui descend pendant l'etoile (milieu), fin tres douce. Elle s'arrete si on passe l'intro.
- Fin (ecran du tresor) : 19 s, UNE fois, plus lumineux, finit sur un do tenu. Il s'arrete quand on ferme l'ecran du tresor.
- Partout ailleurs (exploration, missions, mini-jeux) : SILENCE, seuls les bruitages jouent.
