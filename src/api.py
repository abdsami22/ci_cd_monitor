"""
FastAPI dashboard for CI/CD health monitoring
"""
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from database import Database
from pydantic import BaseModel

app = FastAPI(title="CI/CD Health Monitor")


class HealthResponse(BaseModel):
    total_runs: int
    successful_runs: int
    critical_failures: int
    success_rate: float
    status: str


@app.get("/health", response_model=HealthResponse)
def get_pipeline_health():
    """Get overall pipeline health"""
    db = Database()
    stats = db.get_pipeline_health(days=7)
    db.close()

    total = stats["total_runs"] or 0
    successful = stats["successful_runs"] or 0
    critical = stats["critical_failures"] or 0
    success_rate = (successful / total * 100) if total > 0 else 0

    # Determine status
    if success_rate >= 90:
        status = "🟢 Healthy"
    elif success_rate >= 70:
        status = "🟡 Degraded"
    else:
        status = "🔴 Critical"

    return {
        "total_runs": total,
        "successful_runs": successful,
        "critical_failures": critical,
        "success_rate": success_rate,
        "status": status
    }


@app.get("/failures", response_class=HTMLResponse)
def get_failures():
    """Get recent critical failures"""
    db = Database()
    failures = db.get_recent_failures(limit=10)
    db.close()

    html = """
    <html>
        <head>
            <title>CI/CD Failures</title>
            <style>
                body { font-family: Arial; margin: 20px; background: #f5f5f5; }
                h1 { color: #333; }
                table { border-collapse: collapse; width: 100%; background: white; }
                th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
                th { background-color: #ff6b6b; color: white; }
                tr:nth-child(even) { background-color: #f9f9f9; }
            </style>
        </head>
        <body>
            <h1>🚨 Critical Failures (Last 7 days)</h1>
            <table>
                <tr>
                    <th>Run ID</th>
                    <th>Workflow</th>
                    <th>Branch</th>
                    <th>Type</th>
                    <th>Time</th>
                </tr>
    """

    for failure in failures:
        html += f"""
        <tr>
            <td>{failure['run_id']}</td>
            <td>{failure['workflow_name']}</td>
            <td>{failure['branch']}</td>
            <td>{failure['failure_type']}</td>
            <td>{failure['created_at']}</td>
        </tr>
        """

    html += """
            </table>
        </body>
    </html>
    """
    return html


@app.get("/")
def root():
    """Root endpoint with dashboard"""
    return {
        "message": "CI/CD Health Monitor API",
        "endpoints": {
            "/health": "Get pipeline health stats",
            "/failures": "View recent critical failures",
            "/docs": "Swagger documentation"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
