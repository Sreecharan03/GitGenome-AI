from app.services.github_service import GitHubService

service = GitHubService()

result = service.get_repositories(
    github_username="Sreecharan03",
    include_private=False
)

print(f"\nTotal Repositories: {result.total_repositories}\n")

for repo in result.repositories[:5]:
    print(repo.name)
