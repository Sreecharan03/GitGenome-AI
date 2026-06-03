from typing import List, Dict


class RankingService:

    def calculate_overall_score(
        self,
        analysis: Dict
    ) -> float:

        resume_score = (
            analysis.get(
                "resume_worthiness_score",
                0
            )
        )

        uniqueness_score = (
            analysis.get(
                "portfolio_uniqueness_score",
                0
            )
        )

        complexity_score = (
            analysis.get(
                "complexity_score",
                0
            ) * 10
        )

        overall_score = (
            (resume_score * 0.4)
            +
            (uniqueness_score * 0.3)
            +
            (complexity_score * 0.3)
        )

        return round(
            overall_score,
            2
        )

    def rank_projects(
        self,
        analyses: List[Dict]
    ) -> List[Dict]:

        ranked = []

        for analysis in analyses:

            analysis[
                "overall_score"
            ] = (
                self.calculate_overall_score(
                    analysis
                )
            )

            ranked.append(
                analysis
            )

        ranked.sort(
            key=lambda x: x[
                "overall_score"
            ],
            reverse=True
        )

        return ranked

    def top_projects(
        self,
        analyses: List[Dict],
        n: int = 10
    ):

        ranked = (
            self.rank_projects(
                analyses
            )
        )

        return ranked[:n]

    def role_ranking(
        self,
        analyses: List[Dict],
        role: str,
        n: int = 10
    ):

        ranked = sorted(
            analyses,
            key=lambda x: (
                x.get(
                    "role_scores",
                    {}
                ).get(
                    role,
                    0
                )
            ),
            reverse=True
        )

        return ranked[:n]