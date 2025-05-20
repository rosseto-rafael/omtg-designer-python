from app.models.omtg.relationship import OMTGRelationship
from app.models.omtg.cardinality import OMTGCardinality

class OMTGConventionalRelationship(OMTGRelationship):
    """
    Represents a conventional relationship between two OMT-G classes.
    """
    
    def __init__(self, name, class1, class2, cardinality1, cardinality2):
        super().__init__(name, "conventional-relationship", class1, class2)
        self.cardinality1 = cardinality1  # Cardinality of class1
        self.cardinality2 = cardinality2  # Cardinality of class2
        
    def get_cardinality1(self):
        """Get the cardinality of the first class"""
        return self.cardinality1
    
    def get_cardinality2(self):
        """Get the cardinality of the second class"""
        return self.cardinality2
    
    def cardinality_is_equal(self, cardinality_type):
        """Check if the relationship has a specific cardinality type"""
        if cardinality_type == OMTGCardinality.ONE_TO_ONE:
            return (self.cardinality1.max == "1" and self.cardinality2.max == "1")
        elif cardinality_type == OMTGCardinality.ONE_TO_MANY:
            return (self.cardinality1.max == "1" and self.cardinality2.max != "1")
        elif cardinality_type == OMTGCardinality.MANY_TO_ONE:
            return (self.cardinality1.max != "1" and self.cardinality2.max == "1")
        elif cardinality_type == OMTGCardinality.MANY_TO_MANY:
            return (self.cardinality1.max != "1" and self.cardinality2.max != "1")
        return False 