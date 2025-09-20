#!/bin/bash
# Educational Content Translator - Start Script
# This script activates the virtual environment and runs the application

echo "Starting Educational Content Translator..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Please run setup.sh first."
    echo "Command: ./setup.sh"
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Run the application
echo "Starting the application..."
python run.py

# Handle exit
echo "Application stopped."

# Deactivate virtual environment
deactivate