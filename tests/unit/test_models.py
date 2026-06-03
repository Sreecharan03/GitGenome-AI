from app.schemas.models import RepositoryFetchRequest

obj = RepositoryFetchRequest(
    github_username="coder-op",
    include_private=True
)

print(obj.model_dump())