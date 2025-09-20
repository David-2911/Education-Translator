#!/usr/bin/env python3
"""
Run script for the Educational Content Translator
This script starts the Flask application
"""

from backend.app import app

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
