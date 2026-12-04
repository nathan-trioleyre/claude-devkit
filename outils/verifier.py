#!/usr/bin/env python3
"""Vérificateur de cohérence du dépôt claude-devkit.

Contrôle les fiches de pratiques, les skills, les manifestes du plugin et le
modèle de settings. Bibliothèque standard uniquement (Python 3.9 ou plus).

Usage : python outils/verifier.py [racine]   (racine = dossier courant par défaut)
Code de sortie : 0 si tout est cohérent, 1 sinon.
"""

from __future__ import annotations

import datetime
import fnmatch
import json
import re
import sys
from pathlib import Path

NOM_PLUGIN = "claude-devkit"
LIMITE_DESCRIPTION = 1536
LIMITE_LIGNES_SKILL = 500
MAX_PRATIQUES = 20
MAX_PRATIQUES_VERSION = 8
CHOIX_MIN, CHOIX_MAX = 3, 5
TITRE_CHOIX = "Choix par défaut (projet neuf)"
TITRE_PRATIQUES = "Pratiques"
ETIQUETTES = ("[outil] ", "[jugement] ")
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
REGLE_ENTRE_BACKTICKS = re.compile(r"`[^`]+`")

DENY_REQUIS = (
    "Read(**/.env)",
    "Read(**/.env.local)",
    "Read(**/.env.*.local)",
    "Read(**/secrets/**)",
    "Read(**/*.pem)",
    "Read(**/*.key)",
    "Bash(git push --force*)",
    "Bash(git reset --hard*)",
)
FICHIERS_A_LAISSER_LISIBLES = (".env.example", "config/.env.example")


def _nom(chemin: Path) -> str:
    """Chemin lisible dans les messages : à partir de pratiques/, skills/ ou .claude-plugin/."""
    parties = chemin.parts
    for marqueur in ("pratiques", "skills", ".claude-plugin"):
        if marqueur in parties:
            return "/".join(parties[parties.index(marqueur) :])
    return chemin.name


def lire_frontmatter(texte: str) -> tuple[dict[str, object], str]:
    """Lit un frontmatter YAML minimal : `cle: valeur` et listes `  - item`."""
    texte = texte.replace("\r\n", "\n")
    if not texte.startswith("---\n"):
        return {}, texte
    fin = texte.find("\n---", 4)
    if fin == -1:
        return {}, texte
    donnees: dict[str, object] = {}
    liste_courante: list[str] | None = None
    for ligne in texte[4:fin].split("\n"):
        if re.match(r"^\s*-\s", ligne) and liste_courante is not None:
            liste_courante.append(ligne.strip()[1:].strip())
        elif ":" in ligne and not ligne.startswith(" "):
            cle, valeur = ligne.split(":", 1)
            valeur = valeur.strip()
            if valeur == "":
                liste_courante = []
                donnees[cle.strip()] = liste_courante
            else:
                liste_courante = None
                donnees[cle.strip()] = valeur.strip("\"'")
    corps = texte[fin + 4 :]
    return donnees, corps.removeprefix("\n")


def _puces(corps: str, titre: str) -> list[str] | None:
    """Puces de la section `## titre`, ou None si la section est absente."""
    puces: list[str] = []
    dans_la_section = False
    trouvee = False
    for ligne in corps.split("\n"):
        if ligne.startswith("## "):
            dans_la_section = ligne.strip() == f"## {titre}"
            trouvee = trouvee or dans_la_section
        elif dans_la_section and ligne.startswith("- "):
            puces.append(ligne[2:].strip())
    return puces if trouvee else None


def _verifier_entete(
    nom: str,
    donnees: dict[str, object],
    cle: str,
    attendu: str,
) -> list[str]:
    erreurs: list[str] = []
    if donnees.get(cle) != attendu:
        erreurs.append(
            f"{nom} : {cle} « {donnees.get(cle)} » différent de « {attendu} »"
        )
    sources = donnees.get("sources")
    if not isinstance(sources, list) or not sources:
        erreurs.append(f"{nom} : sources doit être une liste non vide d'URL")
    elif not all(isinstance(s, str) and s.startswith("https://") for s in sources):
        erreurs.append(f"{nom} : chaque élément de sources doit être une URL https://")
    date = donnees.get("derniere_verification")
    try:
        if not isinstance(date, str) or not DATE.match(date):
            raise ValueError(date)
        datetime.date.fromisoformat(date)
    except ValueError:
        erreurs.append(
            f"{nom} : derniere_verification doit être une date AAAA-MM-JJ valide"
        )
    return erreurs


def _verifier_pratiques(nom: str, corps: str, maximum: int) -> list[str]:
    puces = _puces(corps, TITRE_PRATIQUES)
    if puces is None:
        return [f"{nom} : section « {TITRE_PRATIQUES} » absente"]
    erreurs: list[str] = []
    if not 1 <= len(puces) <= maximum:
        erreurs.append(
            f"{nom} : section « {TITRE_PRATIQUES} » : {len(puces)} puces (de 1 à {maximum} attendues)"
        )
    for puce in puces:
        etiquette = next((e for e in ETIQUETTES if puce.startswith(e)), None)
        if etiquette is None:
            erreurs.append(
                f"{nom} : puce sans étiquette [outil] ou [jugement] : « {puce[:60]} »"
            )
        elif etiquette == "[outil] " and not REGLE_ENTRE_BACKTICKS.search(puce):
            erreurs.append(
                f"{nom} : puce [outil] sans règle citée entre backticks : « {puce[:60]} »"
            )
    return erreurs


def _verifier_sans_choix(nom: str, corps: str) -> list[str]:
    if _puces(corps, TITRE_CHOIX) is not None:
        return [
            f"{nom} : la section « {TITRE_CHOIX} » n'existe que dans les fiches de stack"
        ]
    return []


def verifier_fiche_stack(chemin: Path) -> list[str]:
    nom = _nom(chemin)
    donnees, corps = lire_frontmatter(chemin.read_text(encoding="utf-8"))
    if not donnees:
        return [f"{nom} : frontmatter absent"]
    erreurs = _verifier_entete(nom, donnees, "stack", chemin.parent.name)
    choix = _puces(corps, TITRE_CHOIX)
    if choix is None:
        erreurs.append(f"{nom} : section « {TITRE_CHOIX} » absente")
    elif not CHOIX_MIN <= len(choix) <= CHOIX_MAX:
        erreurs.append(
            f"{nom} : section « {TITRE_CHOIX} » : {len(choix)} puces ({CHOIX_MIN} à {CHOIX_MAX} attendues)"
        )
    return erreurs + _verifier_pratiques(nom, corps, MAX_PRATIQUES)


def verifier_fiche_version(chemin: Path) -> list[str]:
    nom = _nom(chemin)
    donnees, corps = lire_frontmatter(chemin.read_text(encoding="utf-8"))
    if not donnees:
        return [f"{nom} : frontmatter absent"]
    erreurs = _verifier_entete(nom, donnees, "version", chemin.stem)
    if donnees.get("stack") != chemin.parent.parent.name:
        erreurs.append(
            f"{nom} : stack « {donnees.get('stack')} » différent du dossier « {chemin.parent.parent.name} »"
        )
    return (
        erreurs
        + _verifier_sans_choix(nom, corps)
        + _verifier_pratiques(nom, corps, MAX_PRATIQUES_VERSION)
    )


def verifier_fiche_generale(chemin: Path) -> list[str]:
    nom = _nom(chemin)
    donnees, corps = lire_frontmatter(chemin.read_text(encoding="utf-8"))
    if not donnees:
        return [f"{nom} : frontmatter absent"]
    erreurs = _verifier_entete(nom, donnees, "theme", chemin.stem)
    return (
        erreurs
        + _verifier_sans_choix(nom, corps)
        + _verifier_pratiques(nom, corps, MAX_PRATIQUES)
    )


def verifier_skill(dossier: Path) -> list[str]:
    fichier = dossier / "SKILL.md"
    nom = _nom(fichier)
    if not fichier.is_file():
        return [f"{nom} : SKILL.md absent"]
    texte = fichier.read_text(encoding="utf-8")
    lignes = texte.splitlines()
    erreurs: list[str] = []
    if not lignes or lignes[0].strip() != "---":
        erreurs.append(f"{nom} : le frontmatter doit commencer par --- en ligne 1")
    donnees, _ = lire_frontmatter(texte)
    if donnees.get("name") != dossier.name:
        erreurs.append(
            f"{nom} : name « {donnees.get('name')} » différent du dossier « {dossier.name} »"
        )
    description = donnees.get("description")
    if not isinstance(description, str) or not description.strip():
        erreurs.append(f"{nom} : description absente ou vide")
    elif len(description) > LIMITE_DESCRIPTION:
        erreurs.append(
            f"{nom} : description de {len(description)} caractères (maximum {LIMITE_DESCRIPTION})"
        )
    if len(lignes) >= LIMITE_LIGNES_SKILL:
        erreurs.append(
            f"{nom} : {len(lignes)} lignes, il en faut moins de {LIMITE_LIGNES_SKILL}"
        )
    return erreurs


def _lire_json(chemin: Path, erreurs: list[str]) -> dict | None:
    nom = _nom(chemin)
    if not chemin.is_file():
        erreurs.append(f"{nom} : fichier absent")
        return None
    try:
        donnees = json.loads(chemin.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        erreurs.append(f"{nom} : JSON invalide ({exc})")
        return None
    if not isinstance(donnees, dict):
        erreurs.append(f"{nom} : JSON invalide (un objet est attendu)")
        return None
    return donnees


def verifier_manifestes(racine: Path) -> list[str]:
    erreurs: list[str] = []
    dossier = racine / ".claude-plugin"

    plugin = _lire_json(dossier / "plugin.json", erreurs)
    if plugin is not None:
        if plugin.get("name") != NOM_PLUGIN:
            erreurs.append(
                f".claude-plugin/plugin.json : name doit valoir « {NOM_PLUGIN} »"
            )
        version = plugin.get("version")
        if not isinstance(version, str) or not SEMVER.match(version):
            erreurs.append(
                ".claude-plugin/plugin.json : version doit être au format X.Y.Z"
            )
        description = plugin.get("description")
        if not isinstance(description, str) or not description.strip():
            erreurs.append(".claude-plugin/plugin.json : description absente ou vide")

    marketplace = _lire_json(dossier / "marketplace.json", erreurs)
    if marketplace is not None:
        nom = ".claude-plugin/marketplace.json"
        if marketplace.get("name") != NOM_PLUGIN:
            erreurs.append(f"{nom} : name doit valoir « {NOM_PLUGIN} »")
        proprietaire = marketplace.get("owner")
        if (
            not isinstance(proprietaire, dict)
            or not str(proprietaire.get("name", "")).strip()
        ):
            erreurs.append(f"{nom} : owner.name absent ou vide")
        plugins = marketplace.get("plugins")
        if not isinstance(plugins, list) or len(plugins) != 1:
            erreurs.append(f"{nom} : plugins doit contenir exactement un plugin")
        elif not isinstance(plugins[0], dict) or plugins[0].get("name") != NOM_PLUGIN:
            erreurs.append(f"{nom} : plugins[0].name doit valoir « {NOM_PLUGIN} »")
        elif plugins[0].get("source") != "./":
            erreurs.append(
                f"{nom} : plugins[0].source « {plugins[0].get('source')} » différent de « ./ »"
            )
    return erreurs


def _motif_bloque(motif: str, chemin: str) -> bool:
    """Vrai si un motif de règle Read(...) s'applique au chemin (approximation fnmatch)."""
    variantes = {motif}
    if motif.startswith("./"):
        variantes.add(motif[2:])
    if motif.startswith("**/"):
        variantes.add(motif[3:])
    return any(fnmatch.fnmatchcase(chemin, v) for v in variantes)


def verifier_settings_modele(chemin: Path) -> list[str]:
    erreurs: list[str] = []
    donnees = _lire_json(chemin, erreurs)
    if donnees is None:
        return erreurs
    nom = _nom(chemin)
    if "hooks" in donnees:
        erreurs.append(
            f"{nom} : la clé « hooks » est interdite (les hooks sont posés dans le projet)"
        )
    permissions = donnees.get("permissions")
    deny = permissions.get("deny", []) if isinstance(permissions, dict) else []
    for requis in DENY_REQUIS:
        if requis not in deny:
            erreurs.append(f"{nom} : règle deny manquante : {requis}")
    for regle in deny:
        correspondance = re.fullmatch(r"Read\((.*)\)", str(regle))
        if not correspondance:
            continue
        for fichier in FICHIERS_A_LAISSER_LISIBLES:
            if _motif_bloque(correspondance.group(1), fichier):
                erreurs.append(
                    f"{nom} : la règle deny « {regle} » bloque {fichier}, qui doit rester lisible"
                )
                break
    return erreurs


def verifier_depot(racine: Path) -> list[str]:
    erreurs = verifier_manifestes(racine)

    pratiques = racine / "pratiques"
    if pratiques.is_dir():
        for stack in sorted(
            p for p in pratiques.iterdir() if p.is_dir() and p.name != "general"
        ):
            fiche = stack / "pratiques.md"
            if fiche.is_file():
                erreurs += verifier_fiche_stack(fiche)
            else:
                erreurs.append(f"pratiques/{stack.name}/pratiques.md : fiche absente")
            for version in sorted((stack / "versions").glob("*.md")):
                erreurs += verifier_fiche_version(version)
        for generale in sorted((pratiques / "general").glob("*.md")):
            erreurs += verifier_fiche_generale(generale)

    skills = racine / "skills"
    if skills.is_dir():
        for dossier in sorted(p for p in skills.iterdir() if p.is_dir()):
            erreurs += verifier_skill(dossier)

    settings = skills / "configurer-projet" / "modeles" / "settings.json"
    if settings.is_file():
        erreurs += verifier_settings_modele(settings)
    return erreurs


def main(argv: list[str] | None = None) -> int:
    arguments = sys.argv[1:] if argv is None else argv
    racine = Path(arguments[0]) if arguments else Path(".")
    erreurs = verifier_depot(racine)
    for erreur in erreurs:
        print(erreur)
    if erreurs:
        print(f"\n{len(erreurs)} erreur(s) de cohérence.")
        return 1
    print("Dépôt cohérent.")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
