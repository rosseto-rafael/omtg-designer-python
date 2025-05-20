"""
OMTG Class Model.
This module defines the class representation for OMT-G conceptual models.
"""

class OMTGClass:
    """
    Represents an OMT-G class in the schema.
    
    An OMT-G class can be either conventional (non-spatial) or one of several
    spatial types (point, line, polygon, etc.). Each class contains a collection
    of attributes and provides methods to identify its characteristics.
    """
    
    def __init__(self, name, class_type, attributes=None):
        """
        Initialize a new OMTGClass.
        
        Args:
            name (str): The name of the class
            class_type (str): The type of the class (conventional or spatial type)
            attributes (list): List of OMTGAttribute objects for this class
        """
        self.name = name
        self.type = class_type
        self.attributes = attributes or []
        
    def add_attribute(self, attribute):
        """
        Add an attribute to this class.
        
        Args:
            attribute (OMTGAttribute): The attribute to add
        """
        self.attributes.append(attribute)
        
    def get_primary_key(self):
        """
        Get the primary key attribute(s) of this class.
        
        Returns:
            list: List of OMTGAttribute objects marked as primary keys
        """
        return [attr for attr in self.attributes if attr.is_key]
    
    def is_tesselation(self):
        """
        Check if this class is a tesselation.
        
        Tesselation is a specific spatial type that represents a complete
        partition of a region into non-overlapping cells.
        
        Returns:
            bool: True if this class is a tesselation, False otherwise
        """
        return self.type.lower() == "tesselation"
    
    def is_conventional(self):
        """
        Check if this class is conventional (non-spatial).
        
        Returns:
            bool: True if this class is conventional, False otherwise
        """
        return self.type.lower() == "conventional"
    
    def is_spatial(self):
        """
        Check if this class is spatial (not conventional).
        
        Returns:
            bool: True if this class is spatial, False otherwise
        """
        return not self.is_conventional()
    
    def clone(self):
        """
        Create a copy of this class.
        
        Returns:
            OMTGClass: A new instance with the same properties and attributes
        """
        cloned_attributes = [attr.clone() for attr in self.attributes]
        return OMTGClass(self.name, self.type, cloned_attributes) 