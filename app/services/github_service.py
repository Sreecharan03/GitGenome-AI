import logging
from pathlib import Path

from github import Github
from github.GithubException import GithubException
from git import Repo

from app.core.config import REPOS_DIR, settings
from app.schemas.repository import RepositoryInfo, RepositoryFetchResponse

logger = logging.getLogger(__name__)


class GitHubService:

    def get_repositories(
        self,
        github_username: str,
        include_private: bool = False,
        github_token: str | None = None
    ) -> RepositoryFetchResponse:

        try:

            if include_private:

                if not github_token:
                    raise ValueError(
                        "GitHub token required for private repositories."
                    )

                github_client = Github(github_token)

                user = github_client.get_user()

                repos = user.get_repos()

            else:

                github_client = Github()

                user = github_client.get_user(github_username)

                repos = user.get_repos()

            repository_list = []

            for repo in repos:

                repository_list.append(
                    RepositoryInfo(
                        name=repo.name,
                        full_name=repo.full_name,
                        description=repo.description,
                        private=repo.private,
                        language=repo.language,
                        stars=repo.stargazers_count,
                        forks=repo.forks_count,
                        clone_url=repo.clone_url
                    )
                )

            return RepositoryFetchResponse(
                total_repositories=len(repository_list),
                repositories=repository_list
            )

        except GithubException as e:
            raise Exception(f"GitHub API Error: {str(e)}")

        except Exception as e:
            raise Exception(str(e))
    def clone_repository(
        self,
        clone_url: str,
        repo_name: str,
        github_username: str = "",
    ) -> str:
        base = REPOS_DIR / github_username if github_username else REPOS_DIR
        base.mkdir(parents=True, exist_ok=True)
        repo_path = base / repo_name

        try:
            if repo_path.exists():
                return str(repo_path)
            Repo.clone_from(clone_url, str(repo_path))
            return str(repo_path)
        except Exception as e:
            raise Exception(f"Failed to clone {repo_name}: {str(e)}")

    def clone_multiple_repositories(
        self,
        repositories: list,
        github_username: str = "",
    ):
        results = []
        for repo in repositories:
            try:
                local_path = self.clone_repository(
                    clone_url=repo.clone_url,
                    repo_name=repo.name,
                    github_username=github_username,
                )
                results.append({"repository": repo.name, "status": "success", "path": local_path})
            except Exception as e:
                results.append({"repository": repo.name, "status": "failed", "error": str(e)})
        return results