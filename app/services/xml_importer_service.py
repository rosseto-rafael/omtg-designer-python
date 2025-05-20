"""
XML Importer Service.
This module provides functionality to validate XML documents against the OMT-G schema.
"""
from app.utils.xml_validator import XMLValidator

class XMLImporterService:
    """
    Service for importing and validating XML files.
    
    This service is responsible for validating XML documents against the OMT-G schema.
    It provides a simple interface for the API routes to validate user-provided XML.
    """
    
    def __init__(self):
        """
        Initialize a new XMLImporterService.
        
        Creates a validator instance to perform XML validation.
        """
        self.validator = XMLValidator()
        
    def validate_xml(self, xml_string):
        """
        Validate an XML string against the OMTG schema.
        
        This method checks if the provided XML conforms to the OMT-G schema
        definition and returns a result dictionary with validation status.
        
        Args:
            xml_string (str): The XML string to validate
            
        Returns:
            dict: A dictionary with validation status and message
                  {'valid': bool, 'message': str}
        """
        is_valid = self.validator.validate_xml(xml_string)
        
        return {
            'valid': is_valid,
            'message': 'Valid XML document' if is_valid else 'Invalid XML document'
        } 