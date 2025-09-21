"""
Smart Farming Platform - Main Entry Point

This file serves as the main entry point for the Smart Farming Platform application.
It initializes the Flask application and starts the server.
"""

import os
from backend.app import create_app

# Create the application instance
app = create_app()

if __name__ == '__main__':
    # Start the application
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)