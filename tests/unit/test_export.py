# test_export.py

from app.services.batch_analysis_service import (
    BatchAnalysisService
)

from app.services.export_service import (
    ExportService
)

batch_service = (
    BatchAnalysisService()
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
print(f"Analyses count: {len(analyses)}")
import json

print("\nFIRST ANALYSIS:\n")
print(json.dumps(analyses[0], indent=2)[:2000])
output_file = (
    export_service
    .export_excel(
        analyses
    )
)

print(
    f"\nExcel Created:\n{output_file}\n"
)