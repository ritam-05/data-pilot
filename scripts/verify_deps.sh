#!/bin/bash
# DataPilot Dependency Verification Script

set -e

echo "🔍 Verifying DataPilot dependencies..."

check_cmd() {
    if ! command -v "$1" &> /dev/null; then
        echo "❌ Error: $1 is not installed."
        echo "   Please install $1 and try again."
        exit 1
    else
        echo "✅ $1 is installed."
    fi
}

check_cmd "python3"
check_cmd "node"
check_cmd "npm"
check_cmd "docker"
check_cmd "docker-compose"

# Check Python version (Require 3.10+)
PY_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
if (( $(echo "$PY_VERSION < 3.10" | bc -l) )); then
    echo "❌ Error: Python 3.10 or higher is required. Found $PY_VERSION."
    exit 1
fi
echo "✅ Python version $PY_VERSION is compatible."

# Check Node version (Require 18+)
NODE_VERSION=$(node -v | cut -d 'v' -f 2 | cut -d '.' -f 1)
if [ "$NODE_VERSION" -lt 18 ]; then
    echo "❌ Error: Node.js 18 or higher is required. Found $NODE_VERSION."
    exit 1
fi
echo "✅ Node.js version $NODE_VERSION is compatible."

echo "🎉 All dependencies verified successfully!"