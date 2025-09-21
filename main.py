"""
Smart Farming Platform - Main Entry Point

This file serves as the main entry point for the Smart Farming Platform application.
It initializes the Flask application and starts the server.
"""

from backend.app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)