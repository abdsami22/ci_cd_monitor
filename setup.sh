#!/bin/bash

echo "🚀 Setting up CI/CD Health Monitor V1"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required"
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Setup environment
if [ ! -f .env ]; then
    echo "⚙️  Copying .env.example to .env"
    cp .env.example .env
    echo "⚠️  Please update .env with your GitHub token and Slack webhook"
fi

# Initialize database
echo "🗄️  Initializing database..."
python src/database.py

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Edit .env with your configuration"
echo "  2. Run: python src/monitor.py"
echo "  3. Start dashboard: python src/api.py"
