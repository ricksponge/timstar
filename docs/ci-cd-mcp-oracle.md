# Dispositif CI/CD & MCP Cloud — `gbc-oracle`

Ce document décrit l'architecture de compilation/validation continue et d'accès à la base documentaire Game Boy Color (`gbc_oracle.db`) via le serveur MCP distant `gbc-oracle`.

## 1. Vue d'ensemble du dispositif

- **Dépôt code & CI/CD (GitHub Actions)** : compilation de la ROM et exécution des tests automatisés (notamment via `pytest` et PyBoy) à chaque `push`.
- **Stockage base de données (Cloudflare R2)** : hébergement persistant de `gbc_oracle.db` (323 Mo) dans le bucket `gbc-oracle`.
- **Serveur MCP Cloud (Render)** : service web Dockerisé exposé en HTTPS à l'adresse `https://gbc-oracle-mcp.onrender.com/mcp`.
  - Au démarrage, `cloud_server.py` télécharge `gbc_oracle.db` dans `/tmp/gbc_oracle.db` si absent localement dans le conteneur.
  - La protection DNS rebinding de `FastMCP` est configurée (`TransportSecuritySettings(enable_dns_rebinding_protection=False)`) afin d'accepter les en-têtes `Host` des plateformes cloud.

## 2. Authentification et accès

Le serveur MCP est protégé côté middleware (`AuthMiddleware`) :
- **En-tête standard** : `Authorization: Bearer <MCP_TOKEN>` (utilisé notamment par Claude Code CLI, OpenCode CLI et Gemini CLI).
- **En-tête alternatif / paramètre** : `X-API-Key: <MCP_TOKEN>` ou `?token=<MCP_TOKEN>` (utile selon les clients distants, comme Claude.ai).

> **Note d'exploitation (Render Free)** : l'instance gratuite peut se mettre en veille après une période d'inactivité. Le premier appel après mise en veille peut nécessiter un temps de réveil et de chargement de la base depuis R2 avant que les requêtes suivantes ne soient rapides.

## 3. Consignes pour l'agent orchestrateur (Claude)

1. **Privilégier le MCP distant `gbc-oracle`** (`https://gbc-oracle-mcp.onrender.com/mcp`) plutôt que de chercher une base SQLite locale ou de lancer l'ancien script local en stdio si l'environnement est distant ou déconnecté de la machine locale.
2. **Vérifier la disponibilité du serveur** avant d'enchaîner plusieurs requêtes : si un premier appel échoue ou expire lors d'un réveil à froid, retenter après un court délai.
3. **Sécurité des secrets** : ne jamais écrire de jeton d'authentification (`MCP_TOKEN`) en clair dans les fichiers commités ; utiliser les variables d'environnement ou la configuration MCP locale/utilisateur.
4. **Respect du périmètre CI/CD** : s'appuyer sur les workflows GitHub Actions existants pour valider les changements de code et la ROM plutôt que de contourner les vérifications automatisées.
