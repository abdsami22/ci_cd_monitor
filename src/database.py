import psycopg2
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
DB_NAME = os.getenv("DB_NAME", "cicd_health")


class Database:
    def __init__(self):
        self.conn = psycopg2.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )

    def init_schema(self):
        """Create tables if they don't exist"""
        with self.conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS workflow_runs (
                    id SERIAL PRIMARY KEY,
                    run_id BIGINT UNIQUE,
                    workflow_name VARCHAR(255),
                    status VARCHAR(50),
                    conclusion VARCHAR(50),
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP,
                    duration INTEGER,
                    branch VARCHAR(255),
                    commit_sha VARCHAR(40),
                    run_number INTEGER,
                    failure_type VARCHAR(50),
                    severity_score INTEGER,
                    confidence FLOAT
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS test_results (
                    id SERIAL PRIMARY KEY,
                    run_id BIGINT REFERENCES workflow_runs(run_id),
                    test_name VARCHAR(500),
                    passed BOOLEAN,
                    recorded_at TIMESTAMP DEFAULT NOW(),
                    flakiness_score FLOAT
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id SERIAL PRIMARY KEY,
                    run_id BIGINT REFERENCES workflow_runs(run_id),
                    severity VARCHAR(50),
                    message TEXT,
                    sent_at TIMESTAMP DEFAULT NOW(),
                    resolved BOOLEAN DEFAULT FALSE
                )
            """)

            self.conn.commit()

    def insert_workflow_run(self, run_data):
        """Insert a workflow run"""
        with self.conn.cursor() as cur:
            cur.execute("""
                INSERT INTO workflow_runs
                (run_id, workflow_name, status, conclusion, created_at, updated_at,
                 duration, branch, commit_sha, run_number)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (run_id) DO NOTHING
            """, (
                run_data["run_id"],
                run_data["workflow_name"],
                run_data["status"],
                run_data["conclusion"],
                run_data["created_at"],
                run_data["updated_at"],
                run_data["duration"],
                run_data["branch"],
                run_data["commit_sha"],
                run_data["run_number"]
            ))
            self.conn.commit()

    def update_failure_classification(self, run_id, failure_type, severity, confidence):
        """Update failure classification for a run"""
        with self.conn.cursor() as cur:
            cur.execute("""
                UPDATE workflow_runs
                SET failure_type = %s, severity_score = %s, confidence = %s
                WHERE run_id = %s
            """, (failure_type, severity, confidence, run_id))
            self.conn.commit()

    def insert_alert(self, run_id, severity, message):
        """Insert an alert"""
        with self.conn.cursor() as cur:
            cur.execute("""
                INSERT INTO alerts (run_id, severity, message)
                VALUES (%s, %s, %s)
            """, (run_id, severity, message))
            self.conn.commit()

    def get_recent_failures(self, limit=10):
        """Get recent critical failures"""
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT * FROM workflow_runs
                WHERE conclusion = 'failure' AND severity_score = 3
                ORDER BY created_at DESC LIMIT %s
            """, (limit,))
            return cur.fetchall()

    def get_pipeline_health(self, days=7):
        """Get overall pipeline health stats"""
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(f"""
                SELECT
                    COUNT(*) as total_runs,
                    SUM(CASE WHEN conclusion = 'success' THEN 1 ELSE 0 END) as successful_runs,
                    SUM(CASE WHEN conclusion = 'failure' AND severity_score = 3 THEN 1 ELSE 0 END) as critical_failures
                FROM workflow_runs
                WHERE created_at > NOW() - INTERVAL '{days} days'
            """)
            result = cur.fetchone()
            return result

    def close(self):
        self.conn.close()


if __name__ == "__main__":
    db = Database()
    db.init_schema()
    print("✓ Database initialized")
