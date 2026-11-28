import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_apply import KIT, copy_kit, make_profile, run_apply

SCRIPTS = str(KIT / "skills" / "claude-devkit" / "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

from kitlib.business import (  # noqa: E402
    merge_business,
    normalize_business,
    render_business_summary,
    render_project_context,
)

CTX_PATH = ".claude/context/project.md"


class TestBusinessUnits(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize_business({"purpose": "  A  ", "users": " ", "x": "y"}), {"purpose": "A", "users": ""})
        self.assertEqual(normalize_business(None), {})
        with self.assertRaises(SystemExit):
            normalize_business({"purpose": 3})
        with self.assertRaises(SystemExit):
            normalize_business("text")

    def test_merge_overrides_per_field(self):
        self.assertEqual(merge_business({"purpose": "a", "users": "u"}, {"purpose": "b"}),
                         {"purpose": "b", "users": "u"})

    def test_merge_empty_incoming_clears_field(self):
        self.assertEqual(merge_business({"purpose": "a", "constraints": "HIPAA"}, {"constraints": ""}),
                         {"purpose": "a"})

    def test_render(self):
        self.assertEqual(render_project_context({}), "")
        self.assertEqual(render_business_summary({}), "")
        text = render_project_context({"purpose": "Bill", "rules": "No refunds"})
        self.assertIn("## Purpose", text)
        self.assertIn("## Business rules (never break)", text)
        self.assertNotIn("## Users", text)
        summary = render_business_summary({"purpose": "Line one\nline two"})
        self.assertIn("- Purpose: Line one line two", summary)
        self.assertTrue(summary.rstrip().endswith("@.claude/context/project.md"))


class TestBusinessApply(unittest.TestCase):
    def _setup(self, tmp):
        t = Path(tmp)
        kit = t / "kit"
        copy_kit(kit)
        make_profile(kit, "python")
        proj = t / "proj"
        proj.mkdir()
        return kit / "skills" / "claude-devkit" / "scripts" / "apply.py", proj

    def _apply(self, apply_bin, proj, ctx, *extra, check=True):
        return run_apply(apply_bin, "apply", "--project", str(proj), "--profiles", "python", *extra,
                         "--context", "-", input=json.dumps(ctx), check=check)

    def test_apply_writes_project_md_and_claude_md_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            apply_bin, proj = self._setup(tmp)
            self._apply(apply_bin, proj, {"business": {"purpose": "Invoicing API"}})
            self.assertIn("## Purpose", (proj / CTX_PATH).read_text(encoding="utf-8"))
            md = (proj / "CLAUDE.md").read_text(encoding="utf-8")
            self.assertIn("## Business context", md)
            self.assertIn("@.claude/context/project.md", md)
            data = json.loads((proj / ".claude" / "kit.json").read_text(encoding="utf-8"))
            self.assertEqual(data["business"]["purpose"], "Invoicing API")

    def test_without_business_keeps_placeholder_and_no_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            apply_bin, proj = self._setup(tmp)
            self._apply(apply_bin, proj, {})
            self.assertFalse((proj / CTX_PATH).exists())
            md = (proj / "CLAUDE.md").read_text(encoding="utf-8")
            self.assertIn("## Business context\n_To be completed._", md)

    def test_rerun_same_answers_no_proposed_and_edited_file_kept(self):
        with tempfile.TemporaryDirectory() as tmp:
            apply_bin, proj = self._setup(tmp)
            ctx = {"business": {"purpose": "Invoicing API"}}
            self._apply(apply_bin, proj, ctx)
            self._apply(apply_bin, proj, ctx)
            self.assertEqual(list(proj.rglob("*.proposed")), [])
            (proj / CTX_PATH).write_text("# mine\n", encoding="utf-8")
            self._apply(apply_bin, proj, ctx)
            self.assertEqual((proj / CTX_PATH).read_text(encoding="utf-8"), "# mine\n")
            self.assertEqual(list(proj.rglob("*.proposed")), [])

    def test_changed_answers_propose_not_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            apply_bin, proj = self._setup(tmp)
            self._apply(apply_bin, proj, {"business": {"purpose": "Invoicing API"}})
            (proj / CTX_PATH).write_text("# mine\n", encoding="utf-8")
            self._apply(apply_bin, proj, {"business": {"purpose": "Billing platform"}})
            self.assertEqual((proj / CTX_PATH).read_text(encoding="utf-8"), "# mine\n")
            self.assertIn("Billing platform", (proj / (CTX_PATH + ".proposed")).read_text(encoding="utf-8"))

    def test_sync_keeps_business(self):
        with tempfile.TemporaryDirectory() as tmp:
            apply_bin, proj = self._setup(tmp)
            self._apply(apply_bin, proj, {"business": {"purpose": "Invoicing API"}})
            before = (proj / CTX_PATH).read_text(encoding="utf-8")
            run_apply(apply_bin, "sync", "--project", str(proj))
            data = json.loads((proj / ".claude" / "kit.json").read_text(encoding="utf-8"))
            self.assertEqual(data["business"], {"purpose": "Invoicing API"})
            self.assertEqual((proj / CTX_PATH).read_text(encoding="utf-8"), before)

    def test_bad_business_aborts_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            apply_bin, proj = self._setup(tmp)
            res = self._apply(apply_bin, proj, {"business": {"purpose": 3}}, check=False)
            self.assertNotEqual(res.returncode, 0)
            self.assertFalse((proj / ".claude" / "kit.json").exists())

    def test_clearing_a_field_on_rerun(self):
        with tempfile.TemporaryDirectory() as tmp:
            apply_bin, proj = self._setup(tmp)
            self._apply(apply_bin, proj, {"business": {"purpose": "P", "constraints": "HIPAA"}})
            self._apply(apply_bin, proj, {"business": {"constraints": ""}})
            data = json.loads((proj / ".claude" / "kit.json").read_text(encoding="utf-8"))
            self.assertEqual(data["business"], {"purpose": "P"})

    def test_corrupt_kit_json_values_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            apply_bin, proj = self._setup(tmp)
            self._apply(apply_bin, proj, {})
            kit_file = proj / ".claude" / "kit.json"
            for key, bad in (("tooling_level", "heavy"), ("tooling_level", ["light"]), ("business", [])):
                data = json.loads(kit_file.read_text(encoding="utf-8"))
                data[key] = bad
                kit_file.write_text(json.dumps(data), encoding="utf-8")
                for cmd in ("doctor", "sync", "audit"):
                    res = run_apply(apply_bin, cmd, "--project", str(proj), check=False)
                    self.assertNotEqual(res.returncode, 0, (key, bad, cmd))
                    self.assertIn(key, res.stdout + res.stderr)
                del data[key]
                kit_file.write_text(json.dumps(data), encoding="utf-8")

    def test_local_mode_excludes_project_md(self):
        with tempfile.TemporaryDirectory() as tmp:
            apply_bin, proj = self._setup(tmp)
            subprocess.run(["git", "init", "-q", str(proj)], check=True)
            self._apply(apply_bin, proj, {"business": {"purpose": "Invoicing API"}}, "--local")
            exclude = (proj / ".git" / "info" / "exclude").read_text(encoding="utf-8")
            self.assertIn(CTX_PATH, exclude)

    def test_uninstall_leaves_project_md(self):
        with tempfile.TemporaryDirectory() as tmp:
            apply_bin, proj = self._setup(tmp)
            self._apply(apply_bin, proj, {"business": {"purpose": "Invoicing API"}})
            out = run_apply(apply_bin, "uninstall", "--project", str(proj)).stdout
            self.assertTrue((proj / CTX_PATH).is_file())
            self.assertIn("project.md", out)


if __name__ == "__main__":
    unittest.main()
