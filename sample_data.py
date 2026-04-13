"""
Generate sample data for testing without a real GitHub repo
Run this to populate the database with realistic test data
"""
from src.database import Database
from datetime import datetime, timedelta
import random

def generate_sample_data(num_runs=50):
    """Generate sample workflow runs"""
    db = Database()
    db.init_schema()

    workflows = ["Tests", "Build", "Deploy", "Security Scan"]
    branches = ["main", "develop", "feature/auth", "feature/payment"]
    conclusions = ["success", "failure", "failure", "failure", "success", "success"]
    failure_types = ["transient", "environmental", "flaky", "critical"]

    print(f"📊 Generating {num_runs} sample workflow runs...\n")

    for i in range(num_runs):
        now = datetime.utcnow()
        created_at = (now - timedelta(days=random.randint(0, 7), hours=random.randint(0, 23))).isoformat() + "Z"
        updated_at = (datetime.fromisoformat(created_at.replace("Z", "+00:00")) + timedelta(minutes=random.randint(1, 30))).isoformat()

        conclusion = random.choice(conclusions)
        failure_type = random.choice(failure_types) if conclusion == "failure" else None
        severity = {"transient": 1, "environmental": 2, "flaky": 1, "critical": 3}.get(failure_type, 0)

        run_data = {
            "run_id": 1000000 + i,
            "workflow_name": random.choice(workflows),
            "status": "completed",
            "conclusion": conclusion,
            "created_at": created_at,
            "updated_at": updated_at,
            "duration": random.randint(30, 3600),
            "branch": random.choice(branches),
            "commit_sha": f"abc{'def'*13}"[:40],
            "run_number": i + 1
        }

        db.insert_workflow_run(run_data)

        if conclusion == "failure":
            db.update_failure_classification(run_data["run_id"], failure_type, severity, random.uniform(0.7, 1.0))
            if severity == 3:
                db.insert_alert(run_data["run_id"], "critical", f"Critical failure: {failure_type}")

        if (i + 1) % 10 == 0:
            print(f"  Generated {i + 1}/{num_runs} runs")

    # Show stats
    health = db.get_pipeline_health(days=7)
    print(f"\n📈 Sample Data Summary:")
    print(f"   Total runs: {health['total_runs']}")
    print(f"   Successful: {health['successful_runs']}")
    print(f"   Critical failures: {health['critical_failures']}")

    failures = db.get_recent_failures(limit=5)
    print(f"\n🚨 Recent Critical Failures:")
    for failure in failures:
        print(f"   - {failure['workflow_name']} ({failure['failure_type']}) on {failure['branch']}")

    db.close()
    print("\n✅ Sample data generated!")


if __name__ == "__main__":
    generate_sample_data(num_runs=50)
