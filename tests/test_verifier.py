"""Tests du vérificateur de cohérence du dépôt (outils/verifier.py)."""

import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))

import verifier

DESCRIPTION = "Prépare Claude Code pour n'importe quel projet."

CHOIX_PAR_DEFAUT = [
    "Gestionnaire de paquets : modules Go",
    "Tests : `go test ./...`",
    "Linter : golangci-lint",
]
PRATIQUES = [
    "[outil] Erreur jamais ignorée : `errcheck` (presets/.golangci.yml.template).",
    "[jugement] Interfaces petites, définies côté consommateur.",
]


def fiche(
    cle="stack",
    valeur="go",
    sources=("https://go.dev/doc",),
    date="2026-11-28",
    choix=CHOIX_PAR_DEFAUT,
    pratiques=PRATIQUES,
    extra="",
):
    """Construit le texte d'une fiche ; `choix=None` omet la section."""
    lignes = (
        ["---", f"{cle}: {valeur}", extra] if extra else ["---", f"{cle}: {valeur}"]
    )
    lignes.append("sources:")
    lignes += [f"  - {s}" for s in sources]
    lignes += [f"derniere_verification: {date}", "---"]
    if choix is not None:
        lignes += (
            ["## Choix par défaut (projet neuf)"] + [f"- {c}" for c in choix] + [""]
        )
    lignes += ["## Pratiques"] + [f"- {p}" for p in pratiques]
    return "\n".join(lignes) + "\n"


def ecrire(racine, relatif, contenu):
    chemin = Path(racine) / relatif
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(contenu, encoding="utf-8")
    return chemin


def settings_valide():
    return {
        "permissions": {
            "allow": ["Bash(git status *)"],
            "deny": [
                "Read(**/.env)",
                "Read(**/.env.local)",
                "Read(**/.env.*.local)",
                "Read(**/secrets/**)",
                "Read(**/*.pem)",
                "Read(**/*.key)",
                "Bash(git push --force*)",
                "Bash(git reset --hard*)",
            ],
        }
    }


def manifestes_valides(racine):
    ecrire(
        racine,
        ".claude-plugin/plugin.json",
        json.dumps(
            {"name": "claude-devkit", "version": "2.0.0", "description": DESCRIPTION}
        ),
    )
    ecrire(
        racine,
        ".claude-plugin/marketplace.json",
        json.dumps(
            {
                "name": "claude-devkit",
                "owner": {"name": "Nathan Trioleyre"},
                "plugins": [
                    {
                        "name": "claude-devkit",
                        "source": "./",
                        "description": DESCRIPTION,
                    }
                ],
            }
        ),
    )


class TestLireFrontmatter(unittest.TestCase):
    def test_frontmatter_liste_et_scalaires(self):
        texte = "---\nstack: go\nsources:\n  - https://go.dev\n---\ncorps"
        self.assertEqual(
            verifier.lire_frontmatter(texte),
            ({"stack": "go", "sources": ["https://go.dev"]}, "corps"),
        )

    def test_sans_frontmatter_renvoie_le_texte_tel_quel(self):
        self.assertEqual(
            verifier.lire_frontmatter("juste du texte"), ({}, "juste du texte")
        )


class TestFicheStack(unittest.TestCase):
    def verifier(self, texte, stack="go"):
        with tempfile.TemporaryDirectory() as tmp:
            chemin = ecrire(tmp, f"pratiques/{stack}/pratiques.md", texte)
            return verifier.verifier_fiche_stack(chemin)

    def test_fiche_stack_valide_sans_erreur(self):
        self.assertEqual(self.verifier(fiche()), [])

    def test_fiche_stack_stack_different_du_dossier(self):
        erreurs = self.verifier(fiche(valeur="rust"))
        self.assertTrue(any("stack" in e for e in erreurs), erreurs)

    def test_fiche_stack_source_non_https(self):
        erreurs = self.verifier(fiche(sources=("http://go.dev/doc",)))
        self.assertTrue(any("sources" in e for e in erreurs), erreurs)

    def test_fiche_stack_sans_source(self):
        erreurs = self.verifier(fiche(sources=()))
        self.assertTrue(any("sources" in e for e in erreurs), erreurs)

    def test_fiche_stack_date_invalide(self):
        erreurs = self.verifier(fiche(date="2026-13-01"))
        self.assertTrue(any("derniere_verification" in e for e in erreurs), erreurs)

    def test_fiche_stack_choix_trop_longs(self):
        erreurs = self.verifier(fiche(choix=[f"Choix {i}" for i in range(6)]))
        self.assertTrue(any("Choix par défaut" in e for e in erreurs), erreurs)

    def test_fiche_stack_sans_choix(self):
        erreurs = self.verifier(fiche(choix=None))
        self.assertTrue(any("Choix par défaut" in e for e in erreurs), erreurs)

    def test_fiche_stack_21_pratiques(self):
        pratiques = [f"[jugement] Pratique numéro {i}." for i in range(21)]
        erreurs = self.verifier(fiche(pratiques=pratiques))
        self.assertTrue(any("Pratiques" in e for e in erreurs), erreurs)

    def test_fiche_stack_20_pratiques_acceptees(self):
        pratiques = [f"[jugement] Pratique numéro {i}." for i in range(20)]
        self.assertEqual(self.verifier(fiche(pratiques=pratiques)), [])

    def test_fiche_stack_puce_sans_etiquette(self):
        erreurs = self.verifier(fiche(pratiques=["Une pratique sans étiquette."]))
        self.assertTrue(any("étiquette" in e for e in erreurs), erreurs)

    def test_fiche_stack_outil_sans_regle_citee(self):
        erreurs = self.verifier(
            fiche(pratiques=["[outil] Une pratique sans règle de linter."])
        )
        self.assertTrue(any("backticks" in e for e in erreurs), erreurs)


class TestFicheVersion(unittest.TestCase):
    def verifier(self, texte, nom="21"):
        with tempfile.TemporaryDirectory() as tmp:
            chemin = ecrire(tmp, f"pratiques/angular/versions/{nom}.md", texte)
            return verifier.verifier_fiche_version(chemin)

    def version(self, extra="version: 21", **kw):
        return fiche(cle="stack", valeur="angular", choix=None, extra=extra, **kw)

    def test_fiche_version_valide_sans_erreur(self):
        self.assertEqual(self.verifier(self.version()), [])

    def test_fiche_version_9_pratiques_refusee(self):
        pratiques = [f"[jugement] Pratique numéro {i}." for i in range(9)]
        erreurs = self.verifier(self.version(pratiques=pratiques))
        self.assertTrue(any("Pratiques" in e for e in erreurs), erreurs)

    def test_fiche_version_avec_choix_refusee(self):
        texte = fiche(cle="stack", valeur="angular", extra="version: 21")
        erreurs = self.verifier(texte)
        self.assertTrue(any("Choix par défaut" in e for e in erreurs), erreurs)

    def test_fiche_version_version_differente_du_fichier(self):
        erreurs = self.verifier(self.version(extra="version: 22"))
        self.assertTrue(
            any("version « 22 » différent de « 21 »" in e for e in erreurs), erreurs
        )


class TestFicheGenerale(unittest.TestCase):
    def verifier(self, texte, nom="securite"):
        with tempfile.TemporaryDirectory() as tmp:
            chemin = ecrire(tmp, f"pratiques/general/{nom}.md", texte)
            return verifier.verifier_fiche_generale(chemin)

    def test_fiche_generale_valide_sans_erreur(self):
        texte = fiche(cle="theme", valeur="securite", choix=None)
        self.assertEqual(self.verifier(texte), [])

    def test_fiche_generale_theme_different_du_fichier(self):
        texte = fiche(cle="theme", valeur="tests", choix=None)
        erreurs = self.verifier(texte)
        self.assertTrue(any("theme" in e for e in erreurs), erreurs)


class TestSkill(unittest.TestCase):
    def verifier(self, contenu, dossier="mon-skill"):
        with tempfile.TemporaryDirectory() as tmp:
            ecrire(tmp, f"skills/{dossier}/SKILL.md", contenu)
            return verifier.verifier_skill(Path(tmp) / "skills" / dossier)

    def skill(
        self, nom="mon-skill", description="Fait quelque chose.", lignes_en_plus=0
    ):
        corps = "\n".join(f"ligne {i}" for i in range(lignes_en_plus))
        return f"---\nname: {nom}\ndescription: {description}\n---\n{corps}\n"

    def test_skill_valide_sans_erreur(self):
        self.assertEqual(self.verifier(self.skill()), [])

    def test_skill_sans_frontmatter_ligne_1(self):
        erreurs = self.verifier("\n" + self.skill())
        self.assertTrue(any("ligne 1" in e for e in erreurs), erreurs)

    def test_skill_nom_different_du_dossier(self):
        erreurs = self.verifier(self.skill(nom="autre-nom"))
        self.assertTrue(any("name" in e for e in erreurs), erreurs)

    def test_skill_description_trop_longue(self):
        erreurs = self.verifier(self.skill(description="x" * 1537))
        self.assertTrue(any("description" in e for e in erreurs), erreurs)

    def test_skill_description_de_1536_caracteres_acceptee(self):
        self.assertEqual(self.verifier(self.skill(description="x" * 1536)), [])

    def test_skill_description_vide(self):
        erreurs = self.verifier(self.skill(description=""))
        self.assertTrue(any("description" in e for e in erreurs), erreurs)

    def test_skill_500_lignes_refuse(self):
        # 4 lignes de frontmatter + 496 lignes de corps = 500 lignes
        erreurs = self.verifier(self.skill(lignes_en_plus=496))
        self.assertTrue(any("500" in e for e in erreurs), erreurs)

    def test_skill_499_lignes_accepte(self):
        self.assertEqual(self.verifier(self.skill(lignes_en_plus=495)), [])

    def test_skill_sans_fichier_skill_md(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "skills" / "vide").mkdir(parents=True)
            erreurs = verifier.verifier_skill(Path(tmp) / "skills" / "vide")
        self.assertTrue(any("SKILL.md" in e for e in erreurs), erreurs)


class TestManifestes(unittest.TestCase):
    def test_manifestes_valides(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifestes_valides(tmp)
            self.assertEqual(verifier.verifier_manifestes(Path(tmp)), [])

    def test_manifestes_absents(self):
        with tempfile.TemporaryDirectory() as tmp:
            erreurs = verifier.verifier_manifestes(Path(tmp))
        self.assertTrue(any("plugin.json" in e for e in erreurs), erreurs)
        self.assertTrue(any("marketplace.json" in e for e in erreurs), erreurs)

    def test_manifestes_version_non_semver(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifestes_valides(tmp)
            ecrire(
                tmp,
                ".claude-plugin/plugin.json",
                json.dumps(
                    {
                        "name": "claude-devkit",
                        "version": "2.0",
                        "description": DESCRIPTION,
                    }
                ),
            )
            erreurs = verifier.verifier_manifestes(Path(tmp))
        self.assertTrue(any("version" in e for e in erreurs), erreurs)

    def test_marketplace_source_differente(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifestes_valides(tmp)
            ecrire(
                tmp,
                ".claude-plugin/marketplace.json",
                json.dumps(
                    {
                        "name": "claude-devkit",
                        "owner": {"name": "Nathan Trioleyre"},
                        "plugins": [{"name": "claude-devkit", "source": "./autre"}],
                    }
                ),
            )
            erreurs = verifier.verifier_manifestes(Path(tmp))
        self.assertTrue(any("source" in e for e in erreurs), erreurs)


class TestSettingsModele(unittest.TestCase):
    def verifier(self, settings):
        with tempfile.TemporaryDirectory() as tmp:
            chemin = ecrire(
                tmp,
                "skills/configurer-projet/modeles/settings.json",
                json.dumps(settings),
            )
            return verifier.verifier_settings_modele(chemin)

    def test_settings_modele_valide(self):
        self.assertEqual(self.verifier(settings_valide()), [])

    def test_settings_modele_avec_hooks_refuse(self):
        settings = settings_valide()
        settings["hooks"] = {}
        erreurs = self.verifier(settings)
        self.assertTrue(any("hooks" in e for e in erreurs), erreurs)

    def test_settings_modele_deny_manquant(self):
        settings = settings_valide()
        settings["permissions"]["deny"].remove("Read(**/.env)")
        erreurs = self.verifier(settings)
        self.assertTrue(any("Read(**/.env)" in e for e in erreurs), erreurs)

    def test_settings_modele_laisse_env_example_lisible(self):
        for motif in ("Read(**/.env*)", "Read(./.env*)"):
            with self.subTest(motif=motif):
                settings = copy.deepcopy(settings_valide())
                settings["permissions"]["deny"].append(motif)
                erreurs = self.verifier(settings)
                self.assertTrue(any(".env.example" in e for e in erreurs), erreurs)

    def test_settings_modele_json_invalide(self):
        with tempfile.TemporaryDirectory() as tmp:
            chemin = ecrire(tmp, "settings.json", "{pas du json")
            erreurs = verifier.verifier_settings_modele(chemin)
        self.assertTrue(any("JSON" in e for e in erreurs), erreurs)


class TestMain(unittest.TestCase):
    def lancer(self, racine):
        with contextlib.redirect_stdout(io.StringIO()):
            return verifier.main([str(racine)])

    def test_main_renvoie_0_sur_depot_vide_valide(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifestes_valides(tmp)
            self.assertEqual(self.lancer(tmp), 0)

    def test_main_renvoie_1_si_erreur(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifestes_valides(tmp)
            ecrire(tmp, "pratiques/go/pratiques.md", fiche(valeur="rust"))
            self.assertEqual(self.lancer(tmp), 1)

    def test_depot_agrege_les_erreurs_de_toutes_les_familles(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifestes_valides(tmp)
            ecrire(tmp, "pratiques/go/pratiques.md", fiche(valeur="rust"))
            ecrire(tmp, "skills/mon-skill/SKILL.md", "pas de frontmatter\n")
            erreurs = verifier.verifier_depot(Path(tmp))
        self.assertTrue(
            any(e.startswith("pratiques/go/pratiques.md") for e in erreurs), erreurs
        )
        self.assertTrue(
            any(e.startswith("skills/mon-skill/SKILL.md") for e in erreurs), erreurs
        )


if __name__ == "__main__":
    unittest.main()
