"""
One-time script: remove duplicate analysis_results rows from the DB.
Keeps the most recently updated row per repo_name.
Run from github_repo_analyzer/ directory:
    python3 dedup_db.py
"""
import sys
sys.path.insert(0, '.')

from sqlmodel import Session, select
from app.db.session import engine
from app.models.analysis import AnalysisResult

with Session(engine) as session:
    rows = session.exec(
        select(AnalysisResult).order_by(AnalysisResult.updated_at.desc())
    ).all()

    seen: dict = {}
    to_delete = []

    for row in rows:
        if row.repo_name in seen:
            to_delete.append(row)
        else:
            seen[row.repo_name] = row.id

    print(f"Total rows     : {len(rows)}")
    print(f"Unique repos   : {len(seen)}")
    print(f"Duplicates     : {len(to_delete)}")

    if to_delete:
        for row in to_delete:
            session.delete(row)
        session.commit()
        print("Duplicates deleted.")
    else:
        print("No duplicates found.")
