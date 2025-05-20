"""
Main application initialization module.
This module initializes the Flask application, configures CORS, and registers routes.
"""
from flask import Flask, send_from_directory
from flask_cors import CORS
import os

def create_app():
    """
    Create and configure the Flask application.
    
    Returns:
        Flask: The configured Flask application instance
    """
    # Initialize Flask app with static folder configuration
    app = Flask(__name__, static_folder='static', static_url_path='')
    
    # Enable Cross-Origin Resource Sharing for all routes
    CORS(app)
    
    # Register blueprints for API routes
    from app.routes import omtg_routes
    app.register_blueprint(omtg_routes.bp)
    
    # Define route to serve the frontend index.html
    @app.route('/')
    def index():
        """Serve the frontend index.html file"""
        return send_from_directory(app.static_folder, 'index.html')
    
    return app 