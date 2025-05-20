"""
XML Validator for OMTG models.
This module provides functionality to validate XML documents against the OMT-G schema.
"""
import os
import xmlschema
from defusedxml.ElementTree import parse
from io import StringIO

class XMLValidator:
    """
    Validator for OMTG XML documents.
    
    This class is responsible for validating XML documents against the OMT-G schema.
    It loads the schema from the resources directory and provides methods to check
    if a given XML string conforms to the schema.
    """
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(XMLValidator, cls).__new__(cls)
            # Load the schema from resources
            current_dir = os.path.dirname(os.path.abspath(__file__))
            resources_dir = os.path.join(os.path.dirname(current_dir), 'resources')
            schema_path = os.path.join(resources_dir, 'omtg-schema-template.xsd')
            cls._instance.schema = xmlschema.XMLSchema(schema_path)
        return cls._instance
    
    def validate_xml(self, xml_string):
        """
        Validate an XML string against the OMTG schema.
        
        Args:
            xml_string (str): The XML string to validate
            
        Returns:
            bool: True if the XML is valid, False otherwise
        """
        try:
            # Parse the XML string
            xml_doc = StringIO(xml_string)
            
            # Validate against the schema
            return self.schema.is_valid(xml_doc)
        except Exception as e:
            print(f"Error validating XML: {str(e)}")
            return False 