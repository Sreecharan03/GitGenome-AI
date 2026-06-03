# test_batch_analysis.py

from app.services.batch_analysis_service import (
    BatchAnalysisService
)

service = BatchAnalysisService()

result = (
    service.analyze_all_repositories(
        force_reanalyze=False
    )
)

print()

print("SUMMARY")
print("-" * 50)

print(
    f"Total: {result['total_repositories']}"
)

print(
    f"Success: {result['successful']}"
)

print(
    f"Cached: {result['cached']}"
)

print(
    f"Failed: {result['failed']}"
)

print()