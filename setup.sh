#!/bin/bash
# Setup script for Knowledge Bridge

echo "🌉 Setting up Knowledge Bridge..."

# Create .streamlit directory if it doesn't exist
mkdir -p .streamlit

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "✅ Setup complete!"
echo "To run the application: streamlit run app.py"
