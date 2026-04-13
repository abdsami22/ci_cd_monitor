# ML-Driven CI/CD Health Monitor - V1

A lightweight machine learning-based health monitor for GitHub Actions CI/CD pipelines.

## 🚀 Quick Start

### 1. Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env
# Edit .env with your GitHub token and Slack webhook
```

### 2. Database Setup

```bash
# Create PostgreSQL database
psql -U postgres
CREATE DATABASE cicd_health;
\q

# Initialize schema
python src/database.py
```

### 3. Run Monitor

```bash
# Run a health check
python src/monitor.py
```

### 4. Start Dashboard

```bash
# Start FastAPI server
python src/api.py

# Visit http://localhost:8000
```

## 📊 Features

- **Failure Classification**: Automatically classifies failures as critical, environmental, transient, or flaky
- **Test Scoring**: Tracks test stability and flakiness over time
- **Smart Alerting**: Only alerts on critical failures (reduces noise)
- **Pipeline Health**: Real-time health metrics and success rates
- **Web Dashboard**: Simple interface to view failures and health stats

## 🏗️ Architecture

```
src/
├── github_collector.py   # Fetch workflow runs from GitHub
├── failure_classifier.py # Classify failures and score tests
├── database.py          # PostgreSQL operations
├── alerter.py           # Send Slack notifications
├── monitor.py           # Main orchestration script
└── api.py               # FastAPI dashboard
```

## 🔧 Configuration

### Environment Variables

```env
GITHUB_TOKEN=ghp_xxxxx
GITHUB_OWNER=myorg
GITHUB_REPO=myrepo
DB_HOST=localhost
DB_USER=postgres
DB_PASSWORD=postgres
DB_NAME=cicd_health
SLACK_WEBHOOK_URL=https://hooks.slack.com/...
```

## 📈 Failure Classification Rules

| Type | Indicators | Action |
|------|-----------|--------|
| **Transient** | timeout, network error, rate limit | Auto-retry |
| **Environmental** | missing dependency, port in use | Check config |
| **Flaky** | intermittent failures | Review test |
| **Critical** | Everything else | Investigate |

## 🎯 Next Steps

- [ ] Train ML model for better classification
- [ ] Add test-specific flakiness tracking
- [ ] Implement auto-retry for transient failures
- [ ] Create Grafana dashboards
- [ ] Add webhook for automated deployments

## 📝 Notes

- V1 focuses on rule-based classification with simple heuristics
- ML model training will be added once we have labeled data
- Runs every 10 minutes (configure via cron or GitHub Actions)
