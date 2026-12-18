import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "repo_context.py"


class RepoContextTests(unittest.TestCase):
    def run_script(self, repo: Path, cwd: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--repo", str(repo), "--cwd", str(cwd)],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_root_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "AGENTS.md").write_text("ROOT\n", encoding="utf-8")
            result = self.run_script(repo, repo)
            self.assertEqual(result.returncode, 0)
            self.assertIn("ROOT", result.stdout)
            self.assertEqual(result.stdout.count("## AGENTS.md"), 1)

    def test_root_and_applicable_children(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "AGENTS.md").write_text("ROOT\n", encoding="utf-8")
            (repo / "factory").mkdir()
            (repo / "factory" / "AGENTS.md").write_text("FACTORY\n", encoding="utf-8")
            (repo / "factory" / "sub").mkdir()
            (repo / "factory" / "sub" / "AGENTS.md").write_text("SUB\n", encoding="utf-8")
            result = self.run_script(repo, repo / "factory" / "sub")
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout.count("## AGENTS.md"), 3)
            self.assertLess(result.stdout.index("ROOT"), result.stdout.index("FACTORY"))
            self.assertLess(result.stdout.index("FACTORY"), result.stdout.index("SUB"))

    def test_unrelated_sibling_not_included(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "AGENTS.md").write_text("ROOT\n", encoding="utf-8")
            (repo / "factory").mkdir()
            (repo / "factory" / "AGENTS.md").write_text("FACTORY\n", encoding="utf-8")
            (repo / "products").mkdir()
            (repo / "products" / "AGENTS.md").write_text("PRODUCTS\n", encoding="utf-8")
            result = self.run_script(repo, repo / "factory")
            self.assertEqual(result.returncode, 0)
            self.assertNotIn("PRODUCTS", result.stdout)

    def test_outside_repo_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            outside = root / "outside"
            repo.mkdir()
            outside.mkdir()
            (repo / "AGENTS.md").write_text("ROOT\n", encoding="utf-8")
            (outside / "AGENTS.md").write_text("OUTSIDE\n", encoding="utf-8")
            result = self.run_script(repo, outside)
            self.assertEqual(result.returncode, 2)
            self.assertIn("outside repo", result.stdout.lower())


if __name__ == "__main__":
    unittest.main()