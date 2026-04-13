import requests
import os
from dotenv import load_dotenv

load_dotenv()

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")


class Alerter:
    """Send alerts for critical failures"""

    @staticmethod
    def send_slack_alert(run_id, failure_type, severity, branch, workflow_name):
        """Send alert to Slack"""
        if not SLACK_WEBHOOK_URL:
            print("[SKIP] Slack webhook not configured")
            return

        color_map = {
            "critical": "#FF0000",
            "environmental": "#FFA500",
            "transient": "#FFFF00",
            "flaky": "#00AA00"
        }

        color = color_map.get(failure_type, "#808080")

        payload = {
            "attachments": [
                {
                    "fallback": f"CI/CD Alert: {failure_type}",
                    "color": color,
                    "title": f"🚨 {failure_type.upper()} Failure",
                    "fields": [
                        {"title": "Workflow", "value": workflow_name, "short": True},
                        {"title": "Branch", "value": branch, "short": True},
                        {"title": "Run ID", "value": str(run_id), "short": True},
                        {"title": "Severity", "value": f"Level {severity}/3", "short": True},
                        {"title": "Action", "value": get_recommended_action(failure_type), "short": False}
                    ]
                }
            ]
        }

        try:
            response = requests.post(SLACK_WEBHOOK_URL, json=payload)
            response.raise_for_status()
            print(f"✓ Alert sent for run {run_id}")
        except requests.exceptions.RequestException as e:
            print(f"✗ Failed to send alert: {e}")

    @staticmethod
    def send_daily_summary(health_stats):
        """Send daily health summary"""
        if not SLACK_WEBHOOK_URL:
            return

        total = health_stats.get("total_runs", 0)
        successful = health_stats.get("successful_runs", 0)
        critical = health_stats.get("critical_failures", 0)

        health_pct = (successful / total * 100) if total > 0 else 0

        status_emoji = "🟢" if health_pct >= 90 else "🟡" if health_pct >= 70 else "🔴"

        payload = {
            "attachments": [
                {
                    "fallback": "Daily CI/CD Health Report",
                    "color": "#36A64F" if health_pct >= 90 else "#FF9900" if health_pct >= 70 else "#FF0000",
                    "title": f"{status_emoji} Daily CI/CD Health Report",
                    "fields": [
                        {"title": "Total Runs", "value": str(total), "short": True},
                        {"title": "Success Rate", "value": f"{health_pct:.1f}%", "short": True},
                        {"title": "Critical Failures", "value": str(critical), "short": True},
                        {"title": "Successful Runs", "value": str(successful), "short": True}
                    ]
                }
            ]
        }

        try:
            requests.post(SLACK_WEBHOOK_URL, json=payload)
            print("✓ Daily summary sent")
        except requests.exceptions.RequestException as e:
            print(f"✗ Failed to send summary: {e}")


def get_recommended_action(failure_type: str) -> str:
    """Get recommended action for failure type"""
    actions = {
        "critical": "⚠️ Investigate immediately. Review logs and assign to on-call engineer.",
        "environmental": "🔧 Check environment configuration, dependencies, and resources.",
        "transient": "♻️ Retry the build. Likely a temporary network or service issue.",
        "flaky": "🧪 Test is flaky. Review test isolation and parallelization."
    }
    return actions.get(failure_type, "Review the failure details.")


if __name__ == "__main__":
    # Test alert
    Alerter.send_slack_alert(
        run_id=12345,
        failure_type="critical",
        severity=3,
        branch="main",
        workflow_name="Tests"
    )

    Alerter.send_daily_summary({
        "total_runs": 100,
        "successful_runs": 85,
        "critical_failures": 5
    })
