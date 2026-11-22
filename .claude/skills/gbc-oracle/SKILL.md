---
name: gbc-oracle
description: Interroge la base technique Game Boy Color et les Pan Docs via le serveur MCP distant gbc-oracle sur Render. Utiliser systématiquement avant d'écrire ou corriger du code assembleur RGBDS, des accès registres matériels ($FF00-$FF7F), du banking ROM/VRAM/WRAM, des interruptions, du rendu PPU/LCD, de l'audio APU ou lors d'un échec de test PyBoy.
---

# Utilisation du serveur MCP distant `gbc-oracle`

Ce skill encadre l'accès à la base documentaire Game Boy Color (`gbc_oracle.db`, hébergée sur Cloudflare R2) via le serveur MCP HTTP distant `gbc-oracle` (`https://gbc-oracle-mcp.onrender.com/mcp`).

## 1. Quand déclencher ce skill
- Avant toute modification touchant aux registres matériels GBC (`LCDC`, `STAT`, `SCY`/`SCX`, `LY`/`LYC`, `BGP`/`OBP`, `BCPS`/`BCPD`, `OCPS`/`OCPD`, `VBK`, `SVBK`, `KEY1`, `HDMA1-5`, registres sonores `NR10-NR52`, etc.).
- Pour vérifier les timings cycles, les modes PPU (OAM Scan, Drawing, HBlank, VBlank), les contraintes DMA ou le comportement spécifique CGB vs DMG.
- Dès qu'un test automatisé (`pytest` / PyBoy) échoue sur un comportement matériel ou graphique.

## 2. Protocole d'interrogation du MCP
1. **Endpoint exclusif :** utiliser uniquement les outils exposés par le serveur MCP distant **`gbc-oracle`** (`https://gbc-oracle-mcp.onrender.com/mcp`). Ne jamais chercher une base SQLite locale ni lancer un script Python local en `stdio`.
2. **Gestion du cold start Render (offre gratuite) :** si le serveur était en veille, le premier appel peut prendre 20 à 30 secondes (réveil du conteneur + téléchargement de `gbc_oracle.db` depuis R2) ou renvoyer un timeout transitoire. En cas d'échec au premier appel, attendre 5 secondes et relancer la requête une seconde fois avant de conclure à une indisponibilité.
3. **Formulation des requêtes :** interroger avec des termes précis (nom du registre en majuscules, adresse hexadécimale comme `$FF40`, ou concept Pan Docs exact) et croiser les résultats si plusieurs registres interagissent.
4. **Sécurité :** ne jamais lire, afficher ni écrire la valeur de `MCP_TOKEN` dans les fichiers du dépôt ou les logs de sortie.

## 3. Boucle de validation après consultation
1. Appliquer la spécification matérielle issue de `gbc-oracle` dans le code RGBDS (`.asm` / `.inc`).
2. Compiler la ROM et exécuter la suite de tests `pytest` / PyBoy du dépôt pour valider le comportement réel avant tout commit.
