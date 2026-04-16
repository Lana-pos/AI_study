#!/bin/bash

# Personal Study Agent - Quick Start Setup Script
# This script sets up the study agent environment and runs tests

set -e  # Exit on any error

echo "╔════════════════════════════════════════════════════════════╗"
echo "║                                                            ║"
echo "║  🎓 PERSONAL STUDY AGENT - QUICK START                   ║"
echo "║                                                            ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check Python version
echo "📋 Checking Python version..."
python3 --version

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cp template.env .env
    echo "✅ .env created. Please update it with your Vertex AI settings"
else
    echo "✅ .env file found"
fi

# Check Vertex AI config
if ! grep -q "PROJECT_ID" .env || ! grep -q "GOOGLE_APPLICATION_CREDENTIALS" .env; then
    echo ""
    echo "❌ ERROR: PROJECT_ID or GOOGLE_APPLICATION_CREDENTIALS not properly configured in .env"
    echo ""
    echo "📝 Next steps:"
    echo "  1. Create a service account key JSON file and save it as gcloud.json"
    echo "  2. Edit the .env file:"
    echo "     nano .env"
    echo "  3. Set PROJECT_ID and GOOGLE_APPLICATION_CREDENTIALS=gcloud.json"
    echo ""
    exit 1
fi

echo "✅ Vertex AI configuration found"
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "🔧 Creating Python virtual environment..."
    python3 -m venv .venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment found"
fi

# Activate virtual environment
echo "🚀 Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install -q -r <(python3 -c "
import toml
with open('pyproject.toml') as f:
    config = toml.load(f)
    for dep in config.get('project', {}).get('dependencies', []):
        print(dep)
")

echo "✅ Dependencies installed"
echo ""

# Run tests
echo "🧪 Running test suite..."
echo ""
python3 test_study_agent.py
TEST_EXIT_CODE=$?

echo ""
if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║                                                            ║"
    echo "║  ✅ SETUP COMPLETE! Ready to use the Study Agent         ║"
    echo "║                                                            ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo ""
    echo "🚀 Next steps:"
    echo ""
    echo "1. Start the API server:"
    echo "   python -m app.main"
    echo ""
    echo "2. Open your browser:"
    echo "   http://localhost:8000"
    echo ""
    echo "3. Try the test script:"
    echo "   python test_study_agent.py"
    echo ""
    echo "4. API Documentation:"
    echo "   http://localhost:8000/docs"
    echo ""
else
    echo "⚠️  Some tests failed. Please check the errors above."
    exit 1
fi
