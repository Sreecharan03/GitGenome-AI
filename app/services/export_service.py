from pathlib import Path
from typing import List, Dict

import pandas as pd

from app.core.config import REPORTS_DIR


class ExportService:

    def __init__(self):

        self.report_dir = REPORTS_DIR

        self.report_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    def _flatten_analysis(
        self,
        analysis: Dict
    ) -> Dict:

        row = {

            "Repository": analysis.get(
                "project_name",
                ""
            ),

            "Domains": ", ".join(
                analysis.get(
                    "domains",
                    []
                )
            ),

            "Complexity Score": analysis.get(
                "complexity_score",
                0
            ),

            "Resume Priority": analysis.get(
                "resume_priority",
                ""
            ),

            "Resume Worthiness Score": analysis.get(
                "resume_worthiness_score",
                0
            ),

            "Portfolio Uniqueness Score": analysis.get(
                "portfolio_uniqueness_score",
                0
            ),

            "Uniqueness Level": analysis.get(
                "uniqueness_level",
                ""
            ),

            "Should Appear On Resume": analysis.get(
                "should_appear_on_resume",
                False
            ),

            "Executive Summary": analysis.get(
                "executive_summary",
                ""
            ),

            "Business Impact": analysis.get(
                "business_impact",
                ""
            ),

            "Tech Stack": ", ".join(
                analysis.get(
                    "tech_stack",
                    []
                )
            ),

            "Skills": ", ".join(
                analysis.get(
                    "skills",
                    []
                )
            )
        }

        role_scores = analysis.get(
            "role_scores",
            {}
        )

        for role, score in role_scores.items():

            row[role] = score

        return row

    def export_excel(
        self,
        analyses: List[Dict],
        file_name: str = "github_repo_analysis.xlsx"
    ):

        rows = []

        for analysis in analyses:

            rows.append(
                self._flatten_analysis(
                    analysis
                )
            )

        df = pd.DataFrame(rows)

        output_file = (
            self.report_dir /
            file_name
        )

        with pd.ExcelWriter(
            output_file,
            engine="openpyxl"
        ) as writer:

            df.to_excel(
                writer,
                index=False,
                sheet_name="All Repositories"
            )

        return str(output_file)

    def export_executive_report(
        self,
        analyses: List[Dict],
        portfolio_summary: Dict,
        role_results: Dict,
        file_name: str = "gitgenome_executive_report.xlsx"
    ):

        all_rows = []

        for analysis in analyses:

            all_rows.append(
                self._flatten_analysis(
                    analysis
                )
            )

        all_df = pd.DataFrame(
            all_rows
        )

        top_resume_df = pd.DataFrame(
            sorted(
                analyses,
                key=lambda x: (
                    x.get(
                        "resume_worthiness_score",
                        0
                    )
                ),
                reverse=True
            )
        )

        top_resume_df = top_resume_df[
            [
                "project_name",
                "resume_worthiness_score",
                "portfolio_uniqueness_score",
                "complexity_score",
                "resume_priority"
            ]
        ]

        top_resume_df.columns = [
            "Repository",
            "Resume Worthiness",
            "Uniqueness",
            "Complexity",
            "Priority"
        ]

        role_rows = []

        for role, data in role_results.items():

            role_rows.append(
                {
                    "Role": role,
                    "Project": data[
                        "project_name"
                    ],
                    "Score": data[
                        "score"
                    ]
                }
            )

        role_df = pd.DataFrame(
            role_rows
        )

        summary_df = pd.DataFrame(
            [
                {
                    "Metric":
                        "Total Projects",
                    "Value":
                        portfolio_summary[
                            "total_projects"
                        ]
                },
                {
                    "Metric":
                        "High Priority Projects",
                    "Value":
                        portfolio_summary[
                            "high_priority_projects"
                        ]
                },
                {
                    "Metric":
                        "Average Complexity",
                    "Value":
                        portfolio_summary[
                            "average_complexity"
                        ]
                },
                {
                    "Metric":
                        "Average Resume Score",
                    "Value":
                        portfolio_summary[
                            "average_resume_score"
                        ]
                }
            ]
        )

        output_file = (
            self.report_dir /
            file_name
        )

        with pd.ExcelWriter(
            output_file,
            engine="openpyxl"
        ) as writer:

            all_df.to_excel(
                writer,
                sheet_name="All Repositories",
                index=False
            )

            top_resume_df.to_excel(
                writer,
                sheet_name="Top Resume Projects",
                index=False
            )

            role_df.to_excel(
                writer,
                sheet_name="Best Project Per Role",
                index=False
            )

            summary_df.to_excel(
                writer,
                sheet_name="Portfolio Summary",
                index=False
            )

        return str(output_file)