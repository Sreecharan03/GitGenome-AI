# inspect_results.py

from app.services.batch_analysis_service import (
    BatchAnalysisService
)

service = BatchAnalysisService()

result = service.analyze_all_repositories()

for repo in result["results"]:

    if repo["status"] in ["success", "cached"]:

        analysis = repo["analysis"]

        print("\n" + "=" * 80)

        print(
            analysis.get(
                "project_name",
                repo["repository"]
            )
        )

        print(
            analysis.get(
                "resume_priority"
            )
        )

        print(
            analysis.get(
                "complexity_score"
            )
        )

        print(
            analysis.get(
                "role_scores",
                {}
            )
        )