import logging
from typing import List, Dict

from app.core.config import settings

logger = logging.getLogger(__name__)


class PortfolioService:

    def __init__(self):
        pass

    def recommended_resume_projects(
        self,
        analyses: List[Dict],
        top_n: int = 5
    ):

        ranked = sorted(
            analyses,
            key=lambda x: (
                x.get(
                    "resume_worthiness_score",
                    0
                )
            ),
            reverse=True
        )

        return ranked[:top_n]

    def best_project_per_role(
        self,
        analyses: List[Dict]
    ) -> Dict:

        roles = settings.TARGET_ROLES

        if not analyses:
            return {}

        result = {}

        for role in roles:

            best_project = max(
                analyses,
                key=lambda x, r=role: (
                    x.get("role_scores", {}).get(r, 0)
                )
            )

            result[role] = {
                "project_name": best_project.get(
                    "project_name",
                    ""
                ),
                "score": (
                    best_project
                    .get(
                        "role_scores",
                        {}
                    )
                    .get(
                        role,
                        0
                    )
                )
            }

        return result

    def portfolio_summary(
        self,
        analyses: List[Dict]
    ):

        total_projects = len(
            analyses
        )

        high_priority = len([
            x
            for x in analyses
            if x.get(
                "resume_priority",
                ""
            ) == "High"
        ])

        avg_complexity = round(
            sum(
                x.get(
                    "complexity_score",
                    0
                )
                for x in analyses
            ) / max(
                total_projects,
                1
            ),
            2
        )

        avg_resume_score = round(
            sum(
                x.get(
                    "resume_worthiness_score",
                    0
                )
                for x in analyses
            ) / max(
                total_projects,
                1
            ),
            2
        )

        return {
            "total_projects":
                total_projects,

            "high_priority_projects":
                high_priority,

            "average_complexity":
                avg_complexity,

            "average_resume_score":
                avg_resume_score
        }

    def domain_distribution(
        self,
        analyses: List[Dict]
    ):

        domain_counts = {}

        for analysis in analyses:

            for domain in analysis.get(
                "domains",
                []
            ):

                domain_counts[
                    domain
                ] = (
                    domain_counts.get(
                        domain,
                        0
                    ) + 1
                )

        return dict(
            sorted(
                domain_counts.items(),
                key=lambda x: x[1],
                reverse=True
            )
        )