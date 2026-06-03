from app.services.analysis_service import RepositoryAnalyzer
from app.services.llm_service import LLMService


repo_path = (
    "/teamspace/studios/"
    "this_studio/"
    "github_repo_analyzer/"
    "data/repos/"
    "Agentic-RAG"
)

analyzer = RepositoryAnalyzer()

context = (
    analyzer.extract_repository_context(
        repo_path
    )
)

llm = LLMService()

result = (
    llm.analyze_repository(
        context
    )
)

print(result)