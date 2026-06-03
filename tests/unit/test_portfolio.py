from app.services.batch_analysis_service import (
    BatchAnalysisService
)

from app.services.portfolio_service import (
    PortfolioService
)

batch_service = (
    BatchAnalysisService()
)

portfolio_service = (
    PortfolioService()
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

print("\nPORTFOLIO SUMMARY\n")

print(
    portfolio_service
    .portfolio_summary(
        analyses
    )
)

print("\nBEST PROJECT PER ROLE\n")

role_results = (
    portfolio_service
    .best_project_per_role(
        analyses
    )
)

for role, data in role_results.items():

    print(
        f"{role}: "
        f"{data['project_name']} "
        f"({data['score']})"
    )

print("\nTOP RESUME PROJECTS\n")

for project in (
    portfolio_service
    .recommended_resume_projects(
        analyses,
        5
    )
):

    print(
        project[
            "project_name"
        ]
    )