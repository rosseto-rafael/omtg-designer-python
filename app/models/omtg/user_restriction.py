from app.models.omtg.relationship import OMTGRelationship

class OMTGUserRestriction(OMTGRelationship):
    """
    Represents a user-defined restriction relationship between two OMT-G classes.
    """
    
    def __init__(self, name, class1, class2, cardinality1, cardinality2, restriction=None):
        super().__init__(name, "user-restriction", class1, class2)
        self.cardinality1 = cardinality1
        self.cardinality2 = cardinality2
        self.restriction = restriction
        
    def get_cardinality1(self):
        """Get the cardinality of the first class"""
        return self.cardinality1
    
    def get_cardinality2(self):
        """Get the cardinality of the second class"""
        return self.cardinality2
    
    def get_restriction(self):
        """Get the user-defined restriction"""
        return self.restriction
    
    def set_restriction(self, restriction):
        """Set the user-defined restriction"""
        self.restriction = restriction 