import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "skills/daily-git-coach/scripts/inspect_repo.py"


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


class InspectorTests(unittest.TestCase):
    def make_repo(self) -> Path:
        root = Path(tempfile.mkdtemp())
        bare = root / "remote.git"
        repo = root / "work"
        subprocess.check_call(
            ["git", "init", "--bare", "--initial-branch=main", str(bare)],
            stdout=subprocess.DEVNULL,
        )
        subprocess.check_call(
            ["git", "clone", str(bare), str(repo)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        git(repo, "config", "user.email", "test@example.com")
        git(repo, "config", "user.name", "Test User")
        (repo / "README.md").write_text("test\n")
        git(repo, "add", "README.md")
        git(repo, "commit", "-m", "Initial commit")
        git(repo, "push", "-u", "origin", "main")
        git(repo, "remote", "set-head", "origin", "-a")
        return repo

    def inspect(self, repo: Path) -> dict:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--repo", str(repo)],
            text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_clean_main(self):
        data = self.inspect(self.make_repo())
        self.assertEqual(data["default_branch"], "main")
        self.assertEqual(data["recommended_state"], "clean_default_branch_ready_to_fetch")
        self.assertTrue(data["clean"])

    def test_dirty_main_is_preserved(self):
        repo = self.make_repo()
        (repo / "draft.txt").write_text("unsaved work\n")
        data = self.inspect(repo)
        self.assertEqual(data["recommended_state"], "preserve_work_on_task_branch_before_update")
        self.assertTrue(data["untracked_files"])

    def test_remote_credentials_are_redacted(self):
        repo = self.make_repo()
        git(repo, "remote", "set-url", "origin", "https://person:secret@example.com/org/repo.git")
        data = self.inspect(repo)
        self.assertNotIn("secret", data["remote"])

    def test_missing_origin_stops(self):
        repo = self.make_repo()
        git(repo, "remote", "remove", "origin")
        data = self.inspect(repo)
        self.assertEqual(data["recommended_state"], "stop_missing_remote")

    def test_conflict_takes_priority_over_missing_origin(self):
        repo = self.make_repo()
        git(repo, "remote", "remove", "origin")
        git(repo, "switch", "-c", "other")
        (repo / "README.md").write_text("other\n")
        git(repo, "commit", "-am", "Other change")
        git(repo, "switch", "main")
        (repo / "README.md").write_text("main\n")
        git(repo, "commit", "-am", "Main change")
        subprocess.run(["git", "-C", str(repo), "merge", "other"], check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        data = self.inspect(repo)
        self.assertEqual(data["recommended_state"], "stop_incomplete_git_operation")


if __name__ == "__main__":
    unittest.main()
