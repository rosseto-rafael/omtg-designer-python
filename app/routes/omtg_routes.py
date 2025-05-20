"""
OMTG API Routes Module.
This module defines the API endpoints for the OMTG Designer backend.
"""
from flask import Blueprint, request, Response, send_file
from io import BytesIO
import json
import traceback

from app.services.omtg2sql_service import OMTG2SQLService
from app.services.omtg2postgis_service import OMTG2PostgisService
from app.services.xml_importer_service import XMLImporterService

# Create a Blueprint for OMTG routes
bp = Blueprint('omtg', __name__)

@bp.route('/omtg2sql', methods=['POST'])
def omtg2sql():
    """
    Convert OMTG XML to Oracle SQL scripts and return as ZIP file.
    
    Request: Raw XML content in the request body
    Response: ZIP file containing SQL scripts (DDL, static constraints, dynamic constraints)
    
    Returns:
        Flask Response: ZIP file as attachment or error message
    """
    try:
        # Get the XML content from the request body
        xml_string = request.data.decode('utf-8')
        
        # Process the XML and generate SQL
        service = OMTG2SQLService()
        zip_bytes = service.process_xml(xml_string)
        
        # Return the ZIP file as an attachment
        return send_file(
            BytesIO(zip_bytes),
            mimetype='octet/stream',
            as_attachment=True,
            download_name='OMTG-SQL.zip'
        )
    except Exception as e:
        # Return any errors with a 500 status code
        return str(e), 500

@bp.route('/omtg2postgis', methods=['POST'])
def omtg2postgis():
    """
    Convert OMTG XML to PostGIS SQL scripts and return as ZIP file.
    
    Request: Raw XML content in the request body
    Response: ZIP file containing SQL scripts (DDL, static constraints, dynamic constraints)
    
    Returns:
        Flask Response: ZIP file as attachment or error message
    """
    try:
        # Get the XML content from the request body
        xml_string = request.data.decode('utf-8')
        
        # Process the XML and generate SQL
        service = OMTG2PostgisService()
        zip_bytes = service.process_xml(xml_string)
        
        # Return the ZIP file as an attachment
        return send_file(
            BytesIO(zip_bytes),
            mimetype='octet/stream',
            as_attachment=True,
            download_name='OMTG-Postgis.zip'
        )
    except Exception as e:
        # Add detailed error logging
        error_details = traceback.format_exc()
        print(f"Error in omtg2postgis: {str(e)}\n{error_details}")
        # Return any errors with a 500 status code
        return f"Error: {str(e)}\n\nStack trace: {error_details}", 500

@bp.route('/XMLImporter', methods=['POST'])
def xml_importer():
    """
    Import and validate XML file against the OMTG schema.
    
    Request: Raw XML content in the request body
    Response: JSON with validation status
      - Status 202 with {"valid": true, "message": "Valid XML document"} if valid
      - Status 400 with {"valid": false, "message": "Invalid XML document"} if invalid
    
    Returns:
        Flask Response: JSON response with validation result or error message
    """
    try:
        # Get the XML content from the request body
        xml_string = request.data.decode('utf-8')
        
        # Process and validate the XML
        service = XMLImporterService()
        result = service.validate_xml(xml_string)
        
        # Return appropriate status code based on validation result
        if result['valid']:
            return json.dumps(result), 202, {'Content-Type': 'application/json'}
        else:
            return json.dumps(result), 400, {'Content-Type': 'application/json'}
    except Exception as e:
        # Return any errors with a 500 status code
        return str(e), 500 