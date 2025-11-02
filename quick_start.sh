#!/bin/bash

# Cloudflare R2 Uploader - Quick Start Setup Script
# This script automates the initial setup process

set -e  # Exit on error

echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║              Cloudflare R2 Uploader - Quick Setup                  ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""

# Check if Python 3 is installed
echo "🔍 Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed!"
    echo "   Please install Python 3.7 or higher from https://www.python.org/"
    exit 1
fi

PYTHON_VERSION=$(python3 --version)
echo "✅ Found: $PYTHON_VERSION"
echo ""

# Check if pip is installed
echo "🔍 Checking pip installation..."
if ! command -v pip3 &> /dev/null && ! command -v pip &> /dev/null; then
    echo "❌ pip is not installed!"
    echo "   Please install pip: python3 -m ensurepip --upgrade"
    exit 1
fi
echo "✅ pip is available"
echo ""

# Create config.py from template if it doesn't exist
echo "📝 Setting up configuration..."
if [ -f "config.py" ]; then
    echo "⚠️  config.py already exists. Skipping creation."
else
    if [ -f "config.example.py" ]; then
        cp config.example.py config.py
        echo "✅ Created config.py from template"
    else
        echo "❌ config.example.py not found!"
        exit 1
    fi
fi
echo ""

# Install Python dependencies
echo "📦 Installing dependencies..."
if command -v pip3 &> /dev/null; then
    pip3 install -r requirements.txt
else
    pip install -r requirements.txt
fi
echo "✅ Dependencies installed successfully"
echo ""

# Make the uploader executable (optional)
if [ -f "r2_uploader.py" ]; then
    chmod +x r2_uploader.py
    echo "✅ Made r2_uploader.py executable"
fi
echo ""

# Display next steps
echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║                       Setup Complete! 🎉                           ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""
echo "Next steps:"
echo ""
echo "1. Edit config.py with your R2 credentials:"
echo "   nano config.py"
echo "   (or use your favorite text editor)"
echo ""
echo "2. Get your credentials from Cloudflare:"
echo "   - Account ID: Found in R2 dashboard URL"
echo "   - API Token: R2 > Manage R2 API Tokens > Create API Token"
echo "   - Bucket Name: The name of your R2 bucket"
echo ""
echo "3. Upload a file:"
echo "   python3 r2_uploader.py yourfile.glb"
echo ""
echo "4. Get help:"
echo "   python3 r2_uploader.py --help"
echo ""
echo "📖 For detailed documentation, see README.md"
echo ""
