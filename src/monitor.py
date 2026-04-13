"""
Main orchestration script for CI/CD health monitoring
"""
from github_collector import get_workflow_runs, parse_workflow_run, get_workflow_logs
from failure_classifier import FailureClassifier, TestScorer
from database import Database
from alerter import Alerter
import time


def process_workflow_runs():
    """Fetch and process workflow runs"""
    print("\n=== CI/CD Health Monitor ===")
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Starting health check...\n")

    db = Database()
    classifier = FailureClassifier()

    try:
        # Fetch recent runs
        print("📥 Fetching workflow runs...")
        runs = get_workflow_runs(days=7)
        print(f"   Found {len(runs)} runs\n")

        if not runs:
            print("No runs found")
            return

        # Process each run
        failure_count = 0
        critical_count = 0

        for run in runs:  # Process all runs
            parsed_run = parse_workflow_run(run)
            run_id = parsed_run["run_id"]

            # Store in DB
            db.insert_workflow_run(parsed_run)

            # Skip if not a failure
            if parsed_run["conclusion"] != "failure":
                continue

            failure_count += 1
            print(f"⚠️ Failure {failure_count}: {parsed_run['workflow_name']} ({parsed_run['branch']})")

            # Classify the failure
            try:
                log_content = get_workflow_logs(run_id)
            except Exception as e:
                print(f"   (Could not fetch logs: {str(e)[:80]})")
                log_content = ""

            failure_type, confidence = classifier.classify_failure(
                log_content,
                failure_reason=run.get("name", "")
            )
            severity = classifier.get_severity_score(failure_type)

            # Update DB with classification
            db.update_failure_classification(run_id, failure_type, severity, confidence)

            print(f"   → {failure_type.upper()} | Severity: {severity}/3 | Confidence: {confidence:.0%}")

            # Only alert on critical failures
            if severity == 3:
                critical_count += 1
                print(f"   🚨 CRITICAL - Sending Slack alert...")
                Alerter.send_slack_alert(
                    run_id=run_id,
                    failure_type=failure_type,
                    severity=severity,
                    branch=parsed_run["branch"],
                    workflow_name=parsed_run["workflow_name"]
                )

        # Get pipeline health
        print("\n📊 Pipeline Health (Last 7 days):")
        health = db.get_pipeline_health(days=7)
        total = health["total_runs"]
        successful = health["successful_runs"] or 0
        critical = health["critical_failures"] or 0

        if total > 0:
            health_pct = (successful / total) * 100
            print(f"   Total runs: {total}")
            print(f"   Success rate: {health_pct:.1f}%")
            print(f"   Critical failures: {critical}")

        print("\n✓ Health check complete\n")

    except Exception as e:
        print(f"✗ Error: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    # Initialize DB
    print("Initializing database...")
    db = Database()
    db.init_schema()
    db.close()
    print("✓ Database ready\n")

    # Run monitor
    process_workflow_runs()
