---
name: narrative-timstar
description: Utiliser le serveur MCP narrative-timstar (Render + Cloudflare R2) pour concevoir, valider et exporter les scènes, dialogues, flags et documents de studio du jeu Game Boy Color TIMSTAR. Déclencher dès qu'il est question d'écrire une scène, un dialogue, un beat, un flag, un personnage, ou de mettre à jour la bible narrative / tools/textes.py.
---

# Skill : Narrative Design TIMSTAR (MCP `narrative-timstar`)

Tu pilotes le serveur MCP **`narrative-timstar`** (`https://mcp-narrative.onrender.com/mcp`) comme source de vérité unique pour la narration de *TIMSTAR*.

> **Note technique :** le serveur tourne sur Render (offre gratuite). Le premier appel après 15 min d'inactivité peut prendre 20 à 30 secondes (cold start + synchro R2). Si un premier appel expire, relance-le une fois.

## Règles absolues (moteur `tools/textes.py`)
Ne propose **jamais** un dialogue qui viole ces contraintes :
- **18 caractères max** par ligne (`{prenom}` compte pour **10 caractères**, interdit dans une réponse).
- **3 lignes max** par boîte, séparées par `---`.
- **4 boîtes max** par texte.
- **Locuteur (`@ Nom`) :** 16 caractères max.
- **Choix (`{choix}`) :** uniquement dans la dernière boîte, suivi de **2 à 3 réponses** (`> réponse`) de **16 caractères max**.
- **Zéro mot/sigle médical** (vérifié automatiquement par le linter).

## Workflow obligatoire (dans l'ordre)

1. **Charger le contexte avant d'écrire**
   - `get_pillars()` : vérifier les règles d'or et mots interdits.
   - `get_location_context(location_code)` : récupérer les repères visuels pixel art et le rôle ludique.
   - `get_voice_card(character_name)` : charger le registre (tutoiement/vouvoiement) et les règles d'écriture de chaque personnage.
   - *(Optionnel)* `list_unused_characters()` : piocher dans les personnages du cast pas encore utilisés.

2. **Structurer la scène**
   - Enregistrer la scène via `create_beat(...)` (`beat_type` : `texte`, `exploration`, `mini-jeu` ou `cinematique`).
   - Si la scène pose ou lit une progression/récompense, l'enregistrer avec `add_flag(...)`.

3. **Écrire et valider les dialogues**
   - Passer systématiquement par `write_dialogue(...)` (qui exécute `lint_gbc_dialogue` avant de sauvegarder sur R2).
   - En cas de rejet par le linter, corriger immédiatement jusqu'à obtenir `ok: true`.

4. **Auditer et exporter dans le dépôt `game_gend`**
   - Vérifier le rythme (objectif 50 % gameplay) avec `audit_pacing()` et l'absence de flags orphelins avec `check_continuity()`.
   - Pour mettre à jour la liasse documentaire : appeler `export_studio_docs()` et écrire les 6 fichiers dans `docs/narrative/`.
   - Pour intégrer au jeu : appeler `export_textes_timstar(episode=...)` et écrire/fusionner dans les fichiers sources de `tools/textes.py`.
