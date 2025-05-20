"""
Application entry point.
This script creates and runs the Flask application for the OMTG Designer backend.
"""
from app import create_app

# Create the Flask application instance
app = create_app()

# Run the application when executed directly
if __name__ == '__main__':
    # Start the Flask development server
    # - debug=True enables debug mode for development
    # - host='0.0.0.0' makes the server accessible from any network interface
    # - port=8080 sets the server to listen on port 8080
    app.run(debug=True, host='0.0.0.0', port=8080) 