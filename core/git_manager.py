# core/git_manager.py
"""
Git repository operations.
Handles cloning and cleanup only.
"""

import git
import shutil
from pathlib import Path
from config.settings import CLONE_DEPTH


class GitManager:
    """Manages Git operations for repositories."""

    def clone_repository(self, repos_dir: str, repo_url: str) -> str:
        """
        Clone a GitHub repository or return existing path.

        Args:
            repos_dir: Directory to store repositories
            repo_url: GitHub repository URL

        Returns:
            Path to the cloned repository

        Raises:
            Exception: If cloning fails
        """
        repo_name = self.extract_repo_name(repo_url)
        repo_path = Path(repos_dir) / repo_name

        if repo_path.exists():
            print(f"✓ Repository already exists at: {repo_path}")
            return str(repo_path)

        print(f"Cloning repository: {repo_url}")
        try:
            git.Repo.clone_from(repo_url, str(repo_path), depth=CLONE_DEPTH)
            print(f"✓ Repository cloned to: {repo_path}")
            return str(repo_path)
        except Exception as e:
            self.cleanup(repo_path)
            raise Exception(f"Failed to clone repository: {str(e)}")

    def extract_repo_name(self, repo_url: str) -> str:
        """
        Extract repository name from URL.

        Args:
            repo_url: GitHub repository URL

        Returns:
            Repository name
        """
        return repo_url.rstrip('/').split('/')[-1].replace('.git', '')

    def cleanup(self, repo_path: Path) -> None:
        """
        Remove repository directory.

        Args:
            repo_path: Path to repository
        """
        if repo_path.exists():
            shutil.rmtree(repo_path, ignore_errors=True)
