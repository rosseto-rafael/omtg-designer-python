class OMTGRelationship:
    """
    Base class for all OMT-G relationships.
    """
    
    def __init__(self, name, rel_type, class1, class2=None):
        self.name = name
        self.type = rel_type
        self.class1 = class1  # First class in the relationship
        self.class2 = class2  # Second class in the relationship (if applicable)
        
    def get_class1(self):
        """Get the first class name in the relationship"""
        return self.class1
    
    def get_class2(self):
        """Get the second class name in the relationship"""
        return self.class2
    
    def type_equals(self, rel_type):
        """Check if this relationship is of a specific type"""
        return self.type.lower() == rel_type.lower() 