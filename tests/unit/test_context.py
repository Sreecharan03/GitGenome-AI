# test_context.py

import json

from app.services.analysis_service import RepositoryAnalyzer

analyzer = RepositoryAnalyzer()

result = analyzer.extract_repository_context(
    "/teamspace/studios/this_studio/github_repo_analyzer/data/repos/Agentic-RAG"
)

print(json.dumps(result, indent=2)[:10000])