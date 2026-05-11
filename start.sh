#!/bin/bash
# Hackathon Tracker Start Script

echo "🚀 Starting Hackathon Tracker..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies if needed
if [ ! -f "venv/.installed" ]; then
    echo "📥 Installing dependencies..."
    pip install -r requirements.txt
    touch venv/.installed
fi

# Create data directory if it doesn't exist
mkdir -p data

echo "🌐 Starting Streamlit server..."
echo "📱 The app will open in your browser shortly..."
echo ""

# Run the app
streamlit run app.py
