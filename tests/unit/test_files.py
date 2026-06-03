from app.services.analysis_service import RepositoryAnalyzer

analyzer = RepositoryAnalyzer()

result = analyzer.extract_repository_context(
    "/teamspace/studios/this_studio/github_repo_analyzer/data/repos/Agentic-RAG"
)

print("\nFILES INCLUDED:\n")

for f in result["files"]:
    print(f["file"])