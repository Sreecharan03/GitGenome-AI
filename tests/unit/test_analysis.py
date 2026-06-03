from app.services.analysis_service import RepositoryAnalyzer

analyzer = RepositoryAnalyzer()

result = analyzer.extract_repository_context(
    "/teamspace/studios/this_studio/github_repo_analyzer/data/repos/Agentic-RAG"
)

print()

print(
    result["repository_name"]
)

print()

print(
    f"Files Collected: {len(result['files'])}"
)

print()

for file in result["files"][:5]:
    print(file["file"])