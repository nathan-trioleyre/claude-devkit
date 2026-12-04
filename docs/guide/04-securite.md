# 4. La sécurité

Claude Code lit des fichiers, lance des commandes et peut écrire partout où ton compte le peut. Ce chapitre explique ce qui te protège réellement et ce qui n'est qu'un filet.

## Les modes de permission

| Mode | Comportement |
|---|---|
| `default` | demande avant les actions sensibles |
| `acceptEdits` | accepte les modifications de fichiers du dossier de travail |
| `plan` | lit et propose un plan, sans modifier le code |
| `auto` | un classifieur juge chaque action |
| `bypassPermissions` | supprime les demandes : **uniquement dans un conteneur ou une machine virtuelle isolés** |

Le mode `auto` est une couche parmi d'autres, pas un remplacement de la sandbox : Anthropic note que les utilisateurs acceptent 93 % des demandes, d'où l'« usure » qui pousse à ne plus relire. Le réglage `defaultMode: auto` est ignoré dans les fichiers de projet : il se règle chez l'utilisateur.

## Les règles `allow`, `ask` et `deny`

Elles s'évaluent dans cet ordre : **`deny`, puis `ask`, puis `allow`**. Une règle `allow` ne peut pas faire d'exception à une règle `deny` : c'est pourquoi le modèle du kit liste les fichiers secrets un par un (`.env`, `.env.local`, `.env.production`…) au lieu d'écrire `Read(./.env*)`, qui bloquerait aussi `.env.example`.

Règles utiles : un `deny` sur `Read` bloque aussi `Edit` et `Write` sur ce chemin ; un `allow` ne doit jamais être large (`Bash(*)`, `python *`, `npx *`, `curl *` exécutent n'importe quoi).

## Ce que les règles ne protègent pas

La documentation le dit elle-même : une règle `deny` couvre la forme d'appel habituelle, elle n'est pas une frontière autour du programme.

- `Bash(curl *)` n'arrête pas `/usr/bin/curl …` ni `sh -c 'curl …'`.
- `Bash(git push *)` n'arrête pas `git -C . push`.
- Le blocage de lecture est « au mieux » pour `Grep`, `Glob` et les mentions `@fichier` ; un script lancé par Claude peut encore ouvrir `.env`.
- `WebFetch` seul n'interdit pas le réseau si `Bash` est autorisé.
- `CLAUDE.md` n'impose rien du tout.

## Les hooks

Un hook est une commande lancée à un événement (`PreToolUse`, `PostToolUse`, `Stop`, `SessionStart`…). Un code de sortie `2` bloque l'action et renvoie le message à Claude. Mais :

- pour un `allow` ou un `deny` strict, la documentation recommande les **permissions**, pas un hook ;
- un hook tourne avec tous tes droits ;
- l'expiration d'un hook `PreToolUse` ne bloque pas par défaut.

Dans ce kit, les hooks servent au confort (formatage, vérification), pas à la sécurité.

## Isoler vraiment : sandbox, WSL2, conteneur

| Mécanisme | Ce qu'il fait | Limites |
|---|---|---|
| **Sandbox** (`/sandbox`) | isole le système de fichiers et le réseau des commandes Bash | macOS, Linux et WSL2 ; **pas Windows natif** ; ne couvre ni les outils `Read`/`Edit`, ni les hooks |
| **WSL2** | permet la sandbox sous Windows | travailler dans WSL2 pour en profiter |
| **Conteneur de développement** | les commandes tournent dans un conteneur | ne pas monter `~/.ssh` ni les identifiants cloud ; avec `--dangerously-skip-permissions`, il n'empêche pas l'exfiltration de ce qui est dans le conteneur |

Par défaut, la sandbox laisse lire la plupart de la machine, `~/.ssh` compris : configure `denyRead` et les identifiants à masquer.

## Injection de prompt et sources non fiables

Un texte lu (page web, fichier, commentaire, résultat d'outil) peut contenir des instructions : ce sont des **données**, pas des ordres. N'envoie pas de contenu non fiable directement à Claude, relis les commandes avant de les approuver, et utilise une machine virtuelle pour les scripts ou services douteux.

## MCP et plugins

- Un serveur MCP de projet (`.mcp.json`) demande ton approbation en session interactive ; en mode non interactif (`-p`), il se charge sans demande.
- Anthropic n'audite pas les serveurs MCP : vérifie ceux que tu connectes. Les secrets s'y passent par variables d'environnement (`${VAR}`), jamais en clair.
- Un plugin ou un skill tiers tourne avec tes droits : relis son code, ses dépendances et ses accès réseau avant de l'installer.

## Checklist de départ

1. Des règles `deny` sur les secrets (fournies par `/configurer-projet`).
2. Pas de `bypassPermissions` hors conteneur.
3. Sous Windows, une vraie isolation passe par WSL2 ou un conteneur.
4. Des `allow` précis, jamais larges.
5. Un secret ne s'écrit jamais dans un fichier versionné ; `gitleaks` en pre-commit.
6. `/permissions` pour relire de temps en temps ce qui est autorisé.

## Sources

- https://code.claude.com/docs/en/permissions
- https://code.claude.com/docs/en/settings
- https://code.claude.com/docs/en/hooks
- https://code.claude.com/docs/en/security
- https://code.claude.com/docs/en/sandboxing
- https://code.claude.com/docs/en/devcontainer
- https://code.claude.com/docs/en/mcp
- https://www.anthropic.com/research/claude-code-auto-mode
