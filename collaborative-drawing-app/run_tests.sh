#!/bin/bash

# Test runner script for Collaborative Drawing App

set -e  # Exit on error

echo "🧪 Running Collaborative Drawing App Tests"
echo "=========================================="
echo ""

# Check if virtual environment is activated
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo "⚠️  Warning: Virtual environment not detected"
    echo "Please activate your virtual environment first:"
    echo "  source venv/bin/activate"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo "❌ pytest not found. Installing test dependencies..."
    pip install -r backend/requirements.txt
fi

echo "📦 Test dependencies OK"
echo ""

# Run backend tests
echo "🔧 Running Backend Tests..."
echo "----------------------------"
pytest backend/tests/ -v --tb=short

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Backend tests passed!"
else
    echo ""
    echo "❌ Backend tests failed!"
    exit 1
fi

echo ""
echo "=========================================="
echo "✨ All backend tests completed successfully!"
echo ""
echo "📝 Frontend tests:"
echo "   Open frontend/tests/test_runner.html in your browser"
echo "   or visit: http://localhost:8000/static/../tests/test_runner.html"
echo ""
echo "📊 For coverage report, run:"
echo "   pytest backend/tests/ --cov=backend --cov-report=html"
echo "   Then open htmlcov/index.html"
