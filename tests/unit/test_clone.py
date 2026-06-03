from app.services.github_service import GitHubService

service = GitHubService()

repos = service.get_repositories(
    github_username="Sreecharan03",
    include_private=False
)

selected_repos = repos.repositories[:3]

result = service.clone_multiple_repositories(
    selected_repos
)

print()

for item in result:
    print(item)

print()