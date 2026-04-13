import requests
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_OWNER = os.getenv("GITHUB_OWNER")
GITHUB_REPO = os.getenv("GITHUB_REPO")
GITHUB_API = "https://api.github.com"

headers = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json"
}


def get_workflow_runs(days=7, limit=100):
    """Fetch workflow runs from the last N days"""
    url = f"{GITHUB_API}/repos/{GITHUB_OWNER}/{GITHUB_REPO}/actions/runs"

    runs = []
    # Use timezone-aware UTC datetime
    from datetime import timezone
    cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)

    for page in range(1, 10):  # Max 10 pages to avoid rate limits
        params = {
            "per_page": 100,
            "page": page
        }

        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()

        batch = data.get("workflow_runs", [])
        if not batch:
            break

        for run in batch:
            # Parse timestamp
            created_str = run["created_at"].replace("Z", "+00:00")
            created = datetime.fromisoformat(created_str)

            # Only include recent runs
            if created >= cutoff_date:
                runs.append(run)
                if len(runs) >= limit:
                    return runs[:limit]
            else:
                # Stop early since GitHub returns sorted by date
                return runs

    return runs


def get_workflow_logs(run_id):
    """Get detailed logs for a specific run"""
    url = f"{GITHUB_API}/repos/{GITHUB_OWNER}/{GITHUB_REPO}/actions/runs/{run_id}/logs"
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.text


def parse_workflow_run(run):
    """Extract relevant data from a workflow run"""
    return {
        "run_id": run["id"],
        "workflow_name": run["name"],
        "status": run["status"],
        "conclusion": run["conclusion"],
        "created_at": run["created_at"],
        "updated_at": run["updated_at"],
        "duration": (datetime.fromisoformat(run["updated_at"].replace("Z", "+00:00")) -
                    datetime.fromisoformat(run["created_at"].replace("Z", "+00:00"))).total_seconds(),
        "branch": run["head_branch"],
        "commit_sha": run["head_sha"],
        "run_number": run["run_number"]
    }


if __name__ == "__main__":
    runs = get_workflow_runs(days=7)
    print(f"Fetched {len(runs)} workflow runs")
    for run in runs[:3]:
        parsed = parse_workflow_run(run)
        print(parsed)
