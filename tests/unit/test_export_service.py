from app.services.batch_analysis_service import (
    BatchAnalysisService
)

from app.services.portfolio_service import (
    PortfolioService
)

from app.services.export_service import (
    ExportService
)


batch_service = (
    BatchAnalysisService()
)

portfolio_service = (
    PortfolioService()
)

export_service = (
    ExportService()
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


portfolio_summary = (
    portfolio_service
    .portfolio_summary(
        analyses
    )
)

role_results = (
    portfolio_service
    .best_project_per_role(
        analyses
    )
)


output_file = (
    export_service
    .export_executive_report(
        analyses=analyses,
        portfolio_summary=portfolio_summary,
        role_results=role_results
    )
)


print("\n" + "=" * 80)
print("EXECUTIVE REPORT GENERATED")
print("=" * 80)

print(
    f"\nProjects Analysed: "
    f"{len(analyses)}"
)

print(
    f"\nOutput File:\n"
    f"{output_file}"
)

print(
    "\nSheets Created:"
)

print(
    "1. All Repositories"
)

print(
    "2. Top Resume Projects"
)

print(
    "3. Best Project Per Role"
)

print(
    "4. Portfolio Summary"
)

print("\nDone.\n")