from app.services.batch_analysis_service import (
    BatchAnalysisService
)

from app.services.ranking_service import (
    RankingService
)

batch_service = (
    BatchAnalysisService()
)

ranking_service = (
    RankingService()
)

result = (
    batch_service
    .analyze_all_repositories()
)

analyses = []

for item in result["results"]:

    if item["status"] in [
        "success",
        "cached"
    ]:

        analyses.append(
            item["analysis"]
        )

top_projects = (
    ranking_service
    .top_projects(
        analyses,
        5
    )
)

print("\nTOP PROJECTS\n")

for idx, project in enumerate(
    top_projects,
    start=1
):

    print(
        f"{idx}. "
        f"{project['project_name']} "
        f"({project['overall_score']})"
    )