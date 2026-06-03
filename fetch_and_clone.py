"""
Full pipeline: fetch all repos from GitHub → clone locally → start analysis job.
Run from github_repo_analyzer/ directory:
    python3 fetch_and_clone.py --username <your_github_username>
"""
import argparse
import json
import sys
import time

import requests

BASE = "http://localhost:8000/api/v1"


def fetch_repos(username: str, token: str | None) -> list:
    print(f"\n[1/3] Fetching repositories for '{username}'...")
    payload = {
        "github_username": username,
        "include_private": bool(token),
    }
    if token:
        payload["github_token"] = token

    r = requests.post(f"{BASE}/repositories/fetch", json=payload, timeout=30)
    r.raise_for_status()
    data = r.json()
    repos = data["repositories"]
    print(f"     Found {data['total_repositories']} repositories.")
    return repos


def clone_repos(repos: list, username: str) -> None:
    print(f"\n[2/3] Cloning {len(repos)} repositories into data/repos/{username}/ ...")
    r = requests.post(
        f"{BASE}/repositories/clone",
        json={"repositories": repos, "github_username": username},
        timeout=600,
    )
    r.raise_for_status()
    data = r.json()
    success = sum(1 for x in data["results"] if x["status"] == "success")
    failed = [x for x in data["results"] if x["status"] == "failed"]

    print(f"     Cloned / already present: {success}")
    if failed:
        print(f"     Failed ({len(failed)}):")
        for f in failed:
            print(f"       - {f['repository']}: {f.get('error', '')}")


def start_job(username: str, force: bool) -> str:
    print(f"\n[3/3] Starting analysis job for '{username}' (force_reanalyze={force})...")
    r = requests.post(
        f"{BASE}/jobs/start",
        json={"force_reanalyze": force, "github_username": username},
        timeout=30,
    )
    r.raise_for_status()
    job = r.json()
    print(f"     Job ID  : {job['job_id']}")
    print(f"     Total   : {job['total']} repositories")
    return job["job_id"]


def poll_job(job_id: str) -> None:
    print(f"\n[Polling] job {job_id}")
    while True:
        r = requests.get(f"{BASE}/jobs/{job_id}", timeout=10)
        r.raise_for_status()
        job = r.json()
        status = job["status"]
        pct = job["progress_pct"]
        done = job["completed"]
        total = job["total"]
        failed = job["failed"]

        print(
            f"  {status.upper():10} | {pct:5.1f}% | {done}/{total} done | {failed} failed",
            flush=True,
        )

        if status in ("completed", "failed"):
            break
        time.sleep(10)

    if job["status"] == "completed":
        print(f"\n  Done. {done} repos analysed, {failed} failed.")
        print(f"\n  View results  : {BASE}/analysis")
        print(f"  Portfolio     : {BASE}/portfolio/summary")
        print(f"  Download Excel: {BASE}/portfolio/export/excel")
    else:
        print(f"\n  Job failed: {job.get('error')}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Fetch, clone, and analyse all GitHub repos.")
    parser.add_argument("--username", required=True, help="GitHub username")
    parser.add_argument("--token", default=None, help="GitHub PAT (for private repos)")
    parser.add_argument("--force", action="store_true", help="Re-analyse even if cached")
    parser.add_argument("--no-poll", action="store_true", help="Start job and exit without polling")
    args = parser.parse_args()

    repos = fetch_repos(args.username, args.token)
    clone_repos(repos, args.username)
    job_id = start_job(args.username, args.force)

    if not args.no_poll:
        poll_job(job_id)


if __name__ == "__main__":
    main()
